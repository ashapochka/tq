"""The phase guard's step table: which lifecycle step a tool call takes (ADR-42).

Each step names the phase file it needs and its gate, if any. A call that matches no step is
not held. A Bash command is cut into its simple commands (``simple_commands``) and each is
matched as words, so a ``cd ... &&`` before a step does not hide it and a step after another
is checked too. Standard library only. A guard script: the Lead's lane.
"""

from __future__ import annotations

import re
import shlex
from dataclasses import dataclass
from pathlib import Path

SKILL_DIR = ".claude/skills/change-lifecycle"
STATE_MARK = "agent-team/phase-guard"

# Each phase file and the section it holds, as the core's Phase files table names them.
PHASES = {
    "agents.md": "Starting agents",
    "propose.md": "1. INTAKE and PROPOSE",
    "build.md": "2. BUILD",
    "verify.md": "3. VERIFY",
    "accept.md": "4. G2",
    "close.md": "5. CLOSE",
    "groom.md": "7. GROOM",
}
MAKERS = ("test-engineer", "software-engineer", "devops-engineer")
FLOW_TASKS = {
    "red": "build.md",
    "green": "build.md",
    "verify": "verify.md",
    "fixes": "verify.md",
    "qa-start": "verify.md",
    "qa-end": "verify.md",
    "report": "accept.md",
}
NOTICES = {"G1": "propose.md", "G2": "accept.md", "Grooming": "groom.md"}
FINGERPRINT_COMMANDS = ("save", "check", "restore")
PUNCTUATION = "();<>|&\n"  # what the shell lexer keeps apart from words
CUTS = frozenset(";|&\n")  # a run of punctuation holding one of these ends a simple command

AGENT_RUN = re.compile(r"^\[([^\]]+)\]\s+([a-z-]+)")
ACCEPTANCE = re.compile(r"^openspec/changes/([^/]+)/acceptance\.md$")


@dataclass(frozen=True)
class Step:
    """A step the guard holds: the phase file it needs, its gate (``applied``, ``verified``,
    ``accepted`` or none), the change the gate is about, and the workflow task it runs."""

    phase_file: str
    gate: str = ""
    change: str = ""
    task: str = ""


def words(command: str) -> list[str]:
    """The command's words, as the shell would split them, or by spaces if it cannot."""
    try:
        return shlex.split(command)
    except ValueError:
        return command.split()


def flow_task(command: str) -> tuple[str, list[str]]:
    """The workflow task a command runs and its arguments, or ``("", [])``."""
    found = words(command)
    for index, word in enumerate(found):
        if word.endswith("scripts/flow.py"):
            rest = found[index + 1 :]
            while rest and (rest[0] == "--logs" or rest[0].startswith("--logs=")):
                rest = rest[2:] if rest[0] == "--logs" else rest[1:]
            if rest and rest[0] in FLOW_TASKS:
                return rest[0], rest[1:]
    return "", []


def notice(command: str) -> tuple[str, str]:
    """The kind (``G1``, ``G2``, ``Grooming``) and change of a ``notify.py send`` title, or
    ``("", "")``."""
    kind, _, change = notice_title(command).partition(":")
    return (kind, change.strip()) if kind in NOTICES else ("", "")


def notice_title(command: str) -> str:
    """The title of a ``notify.py send`` command, or ``""``."""
    found = words(command)
    for index, word in enumerate(found):
        if word.endswith("notify.py") and found[index + 1 : index + 2] == ["send"]:
            return _title(found[index + 2 :])
    return ""


def _title(args: list[str]) -> str:
    for index, arg in enumerate(args):
        if arg == "--title" and index + 1 < len(args):
            return args[index + 1]
        if arg.startswith("--title="):
            return arg.removeprefix("--title=")
    return ""


def archived_change(command: str) -> str:
    """The change an ``openspec archive`` command names, or ``""``."""
    found = words(command)
    for index, word in enumerate(found):
        if word == "openspec" and found[index + 1 : index + 2] == ["archive"]:
            names = [name for name in found[index + 2 :] if not name.startswith("-")]
            return names[0] if names else ""
    return ""


def relative(file_path: object, project: Path) -> str:
    """A file path relative to the project, or ``""`` when outside it or not a path."""
    if not isinstance(file_path, str) or not file_path:
        return ""
    target = Path(file_path) if Path(file_path).is_absolute() else project / file_path
    try:
        return target.resolve().relative_to(project.resolve()).as_posix()
    except ValueError:
        return ""


def names_state(tool: str, tool_input: dict[str, object]) -> bool:
    """True when a Write, Edit or Bash call names the guard's state folder."""
    field = "command" if tool == "Bash" else "file_path" if tool in ("Write", "Edit") else ""
    value = tool_input.get(field) if field else None
    return isinstance(value, str) and STATE_MARK in value


def simple_commands(command: str) -> list[str]:
    """A command line's simple commands, cut outside quotes at ``&&``, ``||``, ``;``, ``|``,
    ``|&``, ``&`` and line breaks; ``#`` starts no comment, so nothing after it is lost. The
    whole line when the shell could not split it."""
    lexer = shlex.shlex(command, posix=True, punctuation_chars=PUNCTUATION)
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    try:
        tokens = list(lexer)
    except ValueError:
        return [command]
    parts: list[list[str]] = [[]]
    for token in tokens:
        if set(token) <= set(PUNCTUATION) and not CUTS.isdisjoint(token):
            parts.append([])
        else:
            parts[-1].append(token)
    return [shlex.join(part) for part in parts if part]


def steps_of(tool: str, tool_input: dict[str, object], project: Path) -> list[Step]:
    """The steps a tool call takes, in order; empty when the guard holds none of it."""
    if tool in ("Agent", "Task"):
        found = AGENT_RUN.match(str(tool_input.get("description", "")))
        if not found:
            return []
        change, role = found.groups()
        return [Step("agents.md", "applied", change) if role in MAKERS else Step("agents.md")]
    if tool in ("Write", "Edit"):
        report = ACCEPTANCE.match(relative(tool_input.get("file_path"), project))
        return [Step("accept.md", "verified", report.group(1))] if report else []
    command = tool_input.get("command")
    if tool != "Bash" or not isinstance(command, str):
        return []
    taken = [_bash_step(part) for part in simple_commands(command)]
    return [step for step in taken if step is not None]


def _bash_step(command: str) -> Step | None:
    task, _ = flow_task(command)
    if task == "report":
        return Step("accept.md", "verified", task=task)
    if task:
        return Step(FLOW_TASKS[task], task=task)
    found = words(command)
    for index, word in enumerate(found):
        following = found[index + 1] if index + 1 < len(found) else ""
        if word.endswith("lane_fingerprint.py") and following in FINGERPRINT_COMMANDS:
            return Step("build.md")
    kind, change = notice(command)
    if kind:
        return Step(NOTICES[kind], "verified", change) if kind == "G2" else Step(NOTICES[kind])
    change = archived_change(command)
    return Step("close.md", "accepted", change) if change else None
