"""The phase guard's state and what it records (ADR-42): the session and change files, the
``record`` mode (the main session's full read of a phase file, G1 or G2 notice, acceptance
report, ``verify`` task or archive; a subagent's call, marked by ``agent_id``, records
nothing) and the ``prompt`` mode (the user's own words). Standard library only. A guard
script: the Lead's lane.
"""

from __future__ import annotations

import fcntl
import json
import os
import re
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

import guard_phase_steps as steps
import guard_phase_words as user_words

DELIVER = re.compile(r"^\s*/deliver\s+(\S+)")
OVERRIDE = re.compile(r"phase-guard (off|on)\b")
ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")
VARIABLE = re.compile(r"\$(?:\{([A-Za-z_][A-Za-z0-9_]*)\}|([A-Za-z_][A-Za-z0-9_]*))")

State = dict[str, object]


class StateError(Exception):
    """The guard's state folder or files cannot be read or written."""


def state_folder() -> Path:
    """``$XDG_STATE_HOME/agent-team/phase-guard``; ``~/.local/state`` when that is unset,
    empty or relative."""
    base = os.environ.get("XDG_STATE_HOME", "")
    root = Path(base) if base.startswith("/") else Path.home() / ".local" / "state"
    return root / "agent-team" / "phase-guard"


def load(path: Path) -> State:
    """A state file's object; ``{}`` when it does not exist yet."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as error:
        raise StateError(f"{path}: {error}") from error
    if not isinstance(data, dict):
        raise StateError(f"{path}: not a JSON object")
    return data


def save(path: Path, data: State) -> None:
    """Write a state file through a temporary file and a rename, so no reader sees half of it."""
    temporary = path.with_name(path.name + ".tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary.write_text(json.dumps(data, sort_keys=True), encoding="utf-8")
        temporary.replace(path)
    except OSError as error:
        raise StateError(f"{path}: {error}") from error


@contextmanager
def locked() -> Iterator[None]:
    """Hold the state folder's exclusive lock: hooks run at once, and each loads, changes and
    saves whole files."""
    folder = state_folder()
    try:
        folder.mkdir(parents=True, exist_ok=True)
        handle = (folder / "lock").open("a", encoding="utf-8")
    except OSError as error:
        raise StateError(f"{folder}: {error}") from error
    with handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield


@contextmanager
def changing(path: Path) -> Iterator[State]:
    """A state file's object to change; saved afterwards only if it changed. Call it while
    holding the lock."""
    data = load(path)
    before = json.dumps(data, sort_keys=True)
    yield data
    if json.dumps(data, sort_keys=True) != before:
        save(path, data)


def change_entry(name: str) -> State:
    """A change's entry in the changes file: its ``g1`` and ``applied`` times, if any."""
    entry = load(state_folder() / "changes.json").get(name)
    return entry if isinstance(entry, dict) else {}


def _edit_changes(name: str, fields: State | None) -> None:
    """Add ``fields`` to a change's entry, or remove the entry when ``fields`` is None."""
    with changing(state_folder() / "changes.json") as changes:
        if fields is None:
            changes.pop(name, None)
        else:
            entry = changes.get(name)
            changes[name] = {**(entry if isinstance(entry, dict) else {}), **fields}


def _now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def record(payload: State, tool_input: State, session: State, project: Path) -> None:
    """Record a full read of a phase file, a notice, an acceptance report, a verify task or
    an archive, made by the main session (a subagent's call carries ``agent_id``)."""
    tool = payload.get("tool_name")
    if payload.get("agent_id"):
        return
    if tool == "Read":
        path = steps.relative(tool_input.get("file_path"), project)
        name = path.removeprefix(steps.SKILL_DIR + "/")
        whole = "offset" not in tool_input and "limit" not in tool_input
        reads = session.get("reads")
        known = list(reads) if isinstance(reads, list) else []
        if name in steps.PHASES and name != path and whole:
            session["reads"] = known if name in known else [*known, name]
    elif tool in ("Write", "Edit"):
        report = steps.ACCEPTANCE.match(steps.relative(tool_input.get("file_path"), project))
        if report:
            session["g2"] = report.group(1)
    elif tool == "Bash" and isinstance(tool_input.get("command"), str):
        _record_bash(str(tool_input["command"]), session, project)


def _record_bash(command: str, session: State, project: Path) -> None:
    """Record each simple command; one made only of ``NAME=value`` words sets those names
    for the commands after it on the line."""
    names: dict[str, str] = {}
    for part in steps.simple_commands(command):
        found = steps.words(part)
        if found[:1] == ["export"]:
            found = found[1:]
        if found and all(ASSIGNMENT.match(word) for word in found):
            for word in found:
                name, _, value = word.partition("=")
                names[name] = expand(value, names)
        else:
            _record_simple_command(part, session, project, names)


def expand(value: str, names: dict[str, str]) -> str:
    """``$NAME`` and ``${NAME}`` replaced by an assignment earlier on the line, else by the
    environment; a name set in neither stays as written."""

    def one(match: re.Match[str]) -> str:
        name = match.group(1) or match.group(2)
        return names.get(name, os.environ.get(name, match.group()))

    return VARIABLE.sub(one, value)


def _record_simple_command(
    command: str, session: State, project: Path, names: dict[str, str]
) -> None:
    kind, change = steps.notice(command)
    if kind in ("G1", "G2") and change:
        session[kind.lower()] = change
        if kind == "G1":
            _edit_changes(change, {"g1": _now()})
    task, args = steps.flow_task(command)
    if task == "verify" and len(args) >= 2:
        out = Path(expand(args[1], names))
        session["verify_out"] = str(out if out.is_absolute() else project / out)
    archived = steps.archived_change(command)
    if archived:
        _edit_changes(archived, None)


def prompt(text: str, session: State) -> None:
    """Record the user's own words: the override, "apply" or /deliver, and "accept". A
    message the harness injects (a task notice, an agent's report) starts with ``<`` and
    records nothing."""
    lowered = text.lower().strip()
    if lowered.startswith("<"):
        return
    override = OVERRIDE.match(lowered)  # only at the start: a quote lifts nothing
    if override:
        session["off"] = override.group(1) == "off"
    deliver = DELIVER.match(text)
    applied: object = ""
    if deliver:
        applied = deliver.group(1)
    elif user_words.says(text, "apply"):
        applied = session.get("g1")
    if isinstance(applied, str) and applied:
        _edit_changes(applied, {"applied": _now()})
    if user_words.says(text, "accept") and isinstance(session.get("g2"), str):
        session["accepted"] = session["g2"]
