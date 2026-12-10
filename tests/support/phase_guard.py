"""Support for the phase-guard tests: the `Guard` runner, payload helpers, denial texts and the
shared `guard` fixture (registered in tests/conftest.py)."""

import io
import json
import sys
from pathlib import Path

import pytest

import guard_phase
from support.hook_payloads import bash

SKILLS = ".claude/skills/change-lifecycle"
OFF = "Only the user can lift the guard, by starting a message with 'phase-guard off'."
Answer = dict[str, str] | None
ARCHIVE = bash("openspec archive c")


def read_denial(file: str, phase: str) -> str:
    return (
        f"Read {SKILLS}/{file} first: this step belongs to {phase}, and the phase guard "
        "holds a phase's steps until its file is read in this session, and again after a "
        f"compaction (L-69). {OFF}"
    )


def build_denial(change: str) -> str:
    return (
        f'BUILD of {change} waits for the user\'s "apply" (or /deliver {change}) to its G1 '
        f"brief, and the phase guard has none (L-69). {OFF}"
    )


G2_DENIAL = (
    "G2 waits for a passing verify task in this session, and the phase guard has none: "
    f"run the verify task (L-69). {OFF}"
)


def close_denial(change: str) -> str:
    return (
        f"CLOSE of {change} waits for its acceptance report (openspec/changes/{change}/"
        'acceptance.md) and the user\'s "accept" to it in this session, or, in a run the user '
        'picked in this session, the report\'s last line "Accepted by the Lead under L-73.", '
        f"and the phase guard has neither (L-69, L-73). {OFF}"
    )


RESET_CONTEXT = (
    "The context was compacted or resumed: before the next step of a phase, read again "
    f"`{SKILLS}/agents.md` and the file of the phase you are in (change-lifecycle, Phase "
    "files). The phase guard holds a phase's steps until you do."
)


class Guard:
    """Runs `main` on a hook payload, with the project and the state folder in `tmp_path`."""

    def __init__(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: object) -> None:
        self.project = tmp_path / "proj"
        self.project.mkdir()
        self.state = tmp_path / "state"
        self.capsys = capsys
        self.monkeypatch = monkeypatch
        monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(self.project))
        monkeypatch.setenv("XDG_STATE_HOME", str(self.state))

    def call(self, mode: str, payload: object, session: str = "s1") -> Answer:
        if isinstance(payload, dict):
            payload = {"session_id": session, **payload}
        self.monkeypatch.setattr(
            sys, "stdin", io.StringIO(payload if isinstance(payload, str) else json.dumps(payload))
        )
        assert guard_phase.main(["guard_phase.py", mode]) == 0
        out = self.capsys.readouterr().out  # type: ignore[attr-defined]
        return json.loads(out)["hookSpecificOutput"] if out else None

    def check(self, payload: object, session: str = "s1") -> str | None:
        answer = self.call("check", payload, session)
        if answer is None:
            return None
        assert answer["hookEventName"] == "PreToolUse"
        assert answer["permissionDecision"] == "deny"
        return answer["permissionDecisionReason"]

    def read(self, file: str, session: str = "s1", base: Path | None = None) -> None:
        path = (base or self.project) / SKILLS / file
        assert (
            self.call(
                "record", {"tool_name": "Read", "tool_input": {"file_path": str(path)}}, session
            )
            is None
        )

    def bash_record(self, command: str, session: str = "s1") -> None:
        assert self.call("record", bash(command), session) is None

    def prompt(self, text: str, session: str = "s1") -> None:
        self.call("prompt", {"prompt": text}, session)

    def session_file(self, session: str = "s1") -> dict[str, object]:
        return json.loads(
            (self.state / "agent-team" / "phase-guard" / f"session-{session}.json").read_text()
        )

    def touch(self, relative: str, text: str = "x\n") -> None:
        path = self.project / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


def agent(description: str, tool: str = "Agent") -> dict[str, object]:
    return {"tool_name": tool, "tool_input": {"description": description, "prompt": "go"}}


def edit(path: str, tool: str = "Write") -> dict[str, object]:
    return {"tool_name": tool, "tool_input": {"file_path": path}}


def send(title: str) -> str:
    return f"uv run python scripts/team/notify.py send --title '{title}' --text 'x'"


@pytest.fixture
def guard(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Guard:
    return Guard(tmp_path, monkeypatch, capsys)
