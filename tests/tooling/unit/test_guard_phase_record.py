"""Tests of what the phase guard records: only the Lead's calls, and shell variables in a
verify task (settle-guard-prompt-words; ADR-42, B-159)."""

import pytest

from support.hook_payloads import bash
from support.phase_guard import Guard, edit, send

CHANGES = "agent-team/phase-guard/changes.json"

# --- only the Lead's calls are recorded ---------------------------------------------


def sub(payload: dict[str, object]) -> dict[str, object]:
    return {**payload, "agent_id": "a1"}


@pytest.mark.parametrize("title", ["G1: c", "G2: c"])
def test_a_subagent_notice_records_nothing(guard: Guard, title: str) -> None:
    assert guard.call("record", sub(bash(send(title)))) is None
    folder = guard.state / "agent-team" / "phase-guard"
    assert not (folder / "changes.json").exists()
    session = folder / "session-s1.json"
    assert not session.exists() or title[:2].lower() not in session.read_text()


def test_a_subagent_verify_records_nothing(guard: Guard) -> None:
    guard.call("record", sub(bash("uv run python scripts/flow.py verify HEAD out")))
    session = guard.state / "agent-team" / "phase-guard" / "session-s1.json"
    assert not session.exists() or "verify_out" not in session.read_text()


def test_a_subagent_archive_keeps_the_changes_entry(guard: Guard) -> None:
    guard.bash_record(send("G1: c"))
    guard.call("record", sub(bash("openspec archive c")))
    assert "c" in (guard.state / CHANGES).read_text()


@pytest.mark.parametrize("tool", ["Write", "Edit"])
def test_a_subagent_acceptance_report_sets_no_g2(guard: Guard, tool: str) -> None:
    path = str(guard.project / "openspec/changes/c/acceptance.md")
    guard.call("record", sub(edit(path, tool)))
    session = guard.state / "agent-team" / "phase-guard" / "session-s1.json"
    assert not session.exists() or "g2" not in session.read_text()


def test_the_leads_own_acceptance_report_still_sets_g2(guard: Guard) -> None:
    path = str(guard.project / "openspec/changes/c/acceptance.md")
    guard.call("record", edit(path))
    assert guard.session_file()["g2"] == "c"  # passes today: boundary guard


# --- shell variables in a verify task -----------------------------------------------

VARIABLES = [
    (
        "S=/tmp/x; uv run python scripts/flow.py verify HEAD $S/verify 2>&1 | tail -15",
        "/tmp/x/verify",
    ),
    ("S=/tmp/x && uv run python scripts/flow.py verify HEAD ${S}/v", "/tmp/x/v"),
    ("A=1 B=/tmp/y; uv run python scripts/flow.py verify HEAD $B/v", "/tmp/y/v"),
    ("uv run python scripts/flow.py verify HEAD $MYOUT/v", "/tmp/env/v"),
    ("S=/tmp/x; uv run python scripts/flow.py verify HEAD $MYOUT/v", "/tmp/env/v"),
    ("MYOUT=/tmp/own; uv run python scripts/flow.py verify HEAD $MYOUT/v", "/tmp/own/v"),
    ("S=$MYOUT/s; uv run python scripts/flow.py verify HEAD $S/v", "/tmp/env/s/v"),
    ("A=/t; B=$A/x; uv run python scripts/flow.py verify HEAD $B/v", "/t/x/v"),
    ("export S=/tmp/x; uv run python scripts/flow.py verify HEAD $S/v", "/tmp/x/v"),
]


@pytest.mark.parametrize(("command", "expected"), VARIABLES)
def test_a_verify_out_folder_has_its_shell_variables_expanded(
    guard: Guard, monkeypatch: pytest.MonkeyPatch, command: str, expected: str
) -> None:
    monkeypatch.setenv("MYOUT", "/tmp/env")
    guard.bash_record(command)
    assert guard.session_file()["verify_out"] == expected


def test_a_command_with_an_assignment_in_front_is_not_an_assignment(guard: Guard) -> None:
    guard.bash_record("S=/tmp/x uv run python scripts/flow.py verify HEAD out")
    assert guard.session_file()["verify_out"] == str(guard.project / "out")


def test_a_variable_set_nowhere_stays_as_written(
    guard: Guard, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("NOWHERE", raising=False)
    guard.bash_record("uv run python scripts/flow.py verify HEAD $NOWHERE/v")
    assert guard.session_file()["verify_out"] == str(guard.project / "$NOWHERE" / "v")


def test_g2_goes_through_after_a_verify_with_a_shell_variable(guard: Guard) -> None:
    scratch = guard.project / "scr"
    guard.read("accept.md")
    guard.read("verify.md")
    command = bash(f"S={scratch}; uv run python scripts/flow.py verify HEAD $S/verify 2>&1 | tail")
    assert guard.check(command) is None
    assert guard.call("record", command) is None
    guard.touch("scr/verify/review.diff")
    assert guard.check(bash(send("G2: c"))) is None
