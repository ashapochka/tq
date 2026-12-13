"""Tests of the phase guard (split-change-lifecycle, D9): modes, steps, gates and denial texts."""

import fcntl
import io
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

import guard_makers
import guard_phase
from support.hook_payloads import PROJECT, bash
from support.phase_guard import (
    ARCHIVE,
    G2_DENIAL,
    OFF,
    RESET_CONTEXT,
    SKILLS,
    Guard,
    agent,
    build_denial,
    close_denial,
    edit,
    read_denial,
    send,
)
from support.team_files import ROOT

SCRIPT = PROJECT / "scripts" / "guard_phase.py"


# --- each ungated row of the steps table: held while the phase file is unread -------

ROWS: list[tuple[str, dict[str, object], str, str]] = [
    ("agent", agent("[c] qa-engineer: run"), "agents.md", "Starting agents"),
    ("task", agent("[c] qa-engineer: run", "Task"), "agents.md", "Starting agents"),
    ("red", bash("uv run python scripts/flow.py red tfp mfp"), "build.md", "2. BUILD"),
    (
        "red-lane",
        bash("uv run python scripts/flow.py red a b --lane ops 1.1"),
        "build.md",
        "2. BUILD",
    ),
    (
        "green",
        bash("uv run python scripts/flow.py green mfp --save-test d"),
        "build.md",
        "2. BUILD",
    ),
    (
        "fp-save",
        bash("uv run python scripts/lane_fingerprint.py save test o"),
        "build.md",
        "2. BUILD",
    ),
    (
        "fp-check",
        bash("uv run python scripts/lane_fingerprint.py check code o"),
        "build.md",
        "2. BUILD",
    ),
    (
        "fp-restore",
        bash("uv run python scripts/lane_fingerprint.py restore ops o"),
        "build.md",
        "2. BUILD",
    ),
    (
        "fixes",
        bash("uv run python scripts/flow.py fixes snap out --since HEAD~1"),
        "verify.md",
        "3. VERIFY",
    ),
    (
        "qa-start",
        bash("uv run python scripts/flow.py qa-start d --change c"),
        "verify.md",
        "3. VERIFY",
    ),
    ("qa-end", bash("uv run python scripts/flow.py qa-end d"), "verify.md", "3. VERIFY"),
    (
        "logs",
        bash("uv run python scripts/flow.py --logs /tmp/x verify HEAD /tmp/out"),
        "verify.md",
        "3. VERIFY",
    ),
    (
        "cd",
        bash("cd /home/x/proj && uv run python scripts/flow.py verify HEAD out"),
        "verify.md",
        "3. VERIFY",
    ),
    ("verify", bash("uv run python scripts/flow.py verify HEAD out"), "verify.md", "3. VERIFY"),
    ("g1", bash(send("G1: c")), "propose.md", "1. INTAKE and PROPOSE"),
    ("grooming", bash(send("Grooming: 2026-12-08")), "groom.md", "7. GROOM"),
]


@pytest.mark.parametrize(("name", "payload", "file", "phase"), ROWS, ids=[r[0] for r in ROWS])
def test_a_step_is_held_until_its_phase_file_is_read(
    guard: Guard, name: str, payload: dict[str, object], file: str, phase: str
) -> None:
    assert guard.check(payload) == read_denial(file, phase)
    guard.read(file)
    assert guard.check(payload) is None


def test_reading_another_phase_file_does_not_release_a_step(guard: Guard) -> None:
    guard.read("verify.md")
    assert guard.check(bash("uv run python scripts/flow.py red tfp mfp")) == read_denial(
        "build.md", "2. BUILD"
    )


def test_a_read_in_another_session_does_not_release_a_step(guard: Guard) -> None:
    guard.read("build.md", session="other")
    assert guard.check(bash("uv run python scripts/flow.py red tfp mfp")) == read_denial(
        "build.md", "2. BUILD"
    )


def test_a_read_is_recorded_in_the_session_file(guard: Guard) -> None:
    guard.read("build.md")
    assert guard.session_file()["reads"] == ["build.md"]


# --- the BUILD gate -----------------------------------------------------------------


@pytest.mark.parametrize("role", ["test-engineer", "software-engineer", "devops-engineer"])
def test_a_maker_waits_for_apply_when_the_change_has_a_g1_notice(guard: Guard, role: str) -> None:
    guard.read("agents.md")
    guard.bash_record(send("G1: c"))
    assert guard.check(agent(f"[c] {role}: group 1")) == build_denial("c")


def test_apply_after_the_g1_notice_releases_the_makers(guard: Guard) -> None:
    guard.read("agents.md")
    guard.bash_record(send("G1: c"))
    guard.prompt("apply")
    assert guard.check(agent("[c] software-engineer: group 1")) is None


def test_apply_only_releases_the_change_of_the_g1_notice(guard: Guard) -> None:
    guard.read("agents.md")
    guard.bash_record(send("G1: d"))
    guard.bash_record(send("G1: c"))
    guard.prompt("apply")
    assert guard.check(agent("[d] software-engineer: group 1")) == build_denial("d")


def test_a_negated_apply_releases_nothing(guard: Guard) -> None:
    guard.read("agents.md")
    guard.bash_record(send("G1: c"))
    guard.prompt("don't apply yet")
    assert guard.check(agent("[c] software-engineer: x")) == build_denial("c")


def test_apply_without_a_g1_notice_releases_nothing(guard: Guard) -> None:
    guard.read("agents.md")
    guard.prompt("apply")
    guard.bash_record(send("G1: c"))
    assert guard.check(agent("[c] software-engineer: x")) == build_denial("c")


def test_deliver_releases_the_named_change(guard: Guard) -> None:
    guard.read("agents.md")
    guard.bash_record(send("G1: c"))
    guard.prompt("/deliver c")
    assert guard.check(agent("[c] test-engineer: x")) is None


@pytest.mark.parametrize("text", ["Apply!", "apply.", "APPLY, go", "apply:"])
def test_the_first_word_is_normalized_before_apply_matches(guard: Guard, text: str) -> None:
    guard.read("agents.md")
    guard.bash_record(send("G1: c"))
    guard.prompt(text)
    assert guard.check(agent("[c] software-engineer: x")) is None


def test_the_first_word_is_normalized_before_accept_matches(guard: Guard) -> None:
    guard.read("close.md")
    guard.touch("openspec/changes/c/acceptance.md")
    guard.bash_record(send("G2: c"))
    guard.prompt("Accept.")
    assert guard.check(ARCHIVE) is None


def test_apply_holds_in_a_later_session(guard: Guard) -> None:
    guard.read("agents.md")
    guard.bash_record(send("G1: c"))
    guard.prompt("apply")
    guard.read("agents.md", session="s2")
    assert guard.check(agent("[c] software-engineer: x"), session="s2") is None
    changes = json.loads((guard.state / "agent-team" / "phase-guard" / "changes.json").read_text())
    assert set(changes["c"]) >= {"g1", "applied"}


def test_a_checker_or_a_change_without_a_g1_notice_has_no_build_gate(guard: Guard) -> None:
    guard.touch("openspec/changes/fast-fix/proposal.md")  # a proposal file no longer matters
    guard.read("agents.md")
    guard.bash_record(send("G1: c"))
    assert guard.check(agent("[c] qa-engineer: x")) is None
    assert guard.check(agent("[fast-fix] software-engineer: x")) is None


def test_archive_removes_the_changes_entry(guard: Guard) -> None:
    guard.bash_record(send("G1: c"))
    guard.bash_record(send("G1: d"))
    guard.bash_record("openspec archive c")
    changes = json.loads((guard.state / "agent-team" / "phase-guard" / "changes.json").read_text())
    assert "c" not in changes
    assert "d" in changes


# --- the G2 gate --------------------------------------------------------------------

G2_STEPS = [
    ("report", bash("uv run python scripts/flow.py report c main")),
    ("notify", bash(send("G2: c"))),
    ("write", edit("{proj}/openspec/changes/c/acceptance.md", "Write")),
    ("edit", edit("{proj}/openspec/changes/c/acceptance.md", "Edit")),
]


def fill(guard: Guard, payload: dict[str, object]) -> dict[str, object]:
    raw = json.dumps(payload).replace("{proj}", str(guard.project))
    result: dict[str, object] = json.loads(raw)
    return result


@pytest.mark.parametrize(("name", "payload"), G2_STEPS, ids=[s[0] for s in G2_STEPS])
def test_g2_steps_are_held_until_accept_md_is_read_and_a_verify_passed(
    guard: Guard, name: str, payload: dict[str, object]
) -> None:
    payload = fill(guard, payload)
    assert guard.check(payload) == read_denial("accept.md", "4. G2")
    guard.read("accept.md")
    guard.read("verify.md")
    assert guard.check(payload) == G2_DENIAL
    run_verify(guard)
    assert guard.check(payload) == G2_DENIAL  # no review.diff yet
    guard.touch("out/review.diff")
    assert guard.check(payload) is None


def run_verify(guard: Guard) -> None:
    """The Lead's verify task: `check` lets it through, then `record` sees it."""
    command = bash("uv run python scripts/flow.py verify HEAD out")
    assert guard.check(command) is None
    assert guard.call("record", command) is None


def test_a_stale_review_diff_does_not_open_g2(guard: Guard) -> None:
    guard.read("accept.md")
    guard.read("verify.md")
    guard.touch("out/review.diff")
    os.utime(guard.project / "out" / "review.diff", (1000, 1000))
    run_verify(guard)
    assert guard.check(bash("uv run python scripts/flow.py report c main")) == G2_DENIAL
    started = guard.session_file()["verify_started"]
    assert isinstance(started, int | float)
    fresh = guard.project / "out" / "review.diff"
    os.utime(fresh, (started, started))  # exactly at the start counts
    assert guard.check(bash("uv run python scripts/flow.py report c main")) is None


def test_a_check_that_blocks_verify_does_not_set_verify_started(guard: Guard) -> None:
    assert guard.check(bash("uv run python scripts/flow.py verify HEAD out")) is not None
    folder = guard.state / "agent-team" / "phase-guard"
    for path in folder.glob("session-*.json"):
        assert "verify_started" not in json.loads(path.read_text()), path


def test_the_verify_out_folder_is_kept_in_the_session_file(guard: Guard) -> None:
    guard.bash_record("uv run python scripts/flow.py verify HEAD out")
    assert guard.session_file()["verify_out"] == str(guard.project / "out")


def test_the_verify_out_folder_is_found_after_logs_and_after_cd(guard: Guard) -> None:
    guard.bash_record("uv run python scripts/flow.py --logs /tmp/x verify HEAD out")
    assert guard.session_file()["verify_out"] == str(guard.project / "out")
    guard.bash_record(f"cd {guard.project} && uv run python scripts/flow.py verify HEAD out2")
    assert guard.session_file()["verify_out"] == str(guard.project / "out2")
    guard.bash_record("uv run python scripts/flow.py --logs /tmp/x verify HEAD /tmp/abs")
    assert guard.session_file()["verify_out"] == "/tmp/abs"


def test_an_unread_phase_file_is_denied_before_an_unmet_gate(guard: Guard) -> None:
    guard.bash_record(send("G1: c"))
    assert guard.check(agent("[c] software-engineer: x")) == read_denial(
        "agents.md", "Starting agents"
    )
    assert guard.check(bash("uv run python scripts/flow.py report c main")) == read_denial(
        "accept.md", "4. G2"
    )
    assert guard.check(ARCHIVE) == read_denial("close.md", "5. CLOSE")


def test_a_verify_in_another_session_does_not_open_g2(guard: Guard) -> None:
    guard.read("accept.md")
    guard.touch("out/review.diff")
    guard.bash_record("uv run python scripts/flow.py verify HEAD out", session="other")
    assert guard.check(bash("uv run python scripts/flow.py report c main")) == G2_DENIAL


# --- the CLOSE gate -----------------------------------------------------------------


def test_close_is_held_until_close_md_is_read(guard: Guard) -> None:
    assert guard.check(ARCHIVE) == read_denial("close.md", "5. CLOSE")


def test_close_waits_for_the_acceptance_report_and_the_users_accept(guard: Guard) -> None:
    guard.read("close.md")
    assert guard.check(ARCHIVE) == close_denial("c")
    guard.touch("openspec/changes/c/acceptance.md")
    assert guard.check(ARCHIVE) == close_denial("c")  # reported but not accepted
    guard.bash_record(send("G2: c"))
    assert guard.check(ARCHIVE) == close_denial("c")  # noticed but not accepted
    guard.prompt("accept")
    assert guard.check(ARCHIVE) is None
    assert guard.session_file()["accepted"] == "c"


def test_accept_without_a_report_is_not_enough(guard: Guard) -> None:
    guard.read("close.md")
    guard.bash_record(send("G2: c"))
    guard.prompt("accept")
    assert guard.check(ARCHIVE) == close_denial("c")


def test_accept_covers_only_the_change_of_the_g2_notice(guard: Guard) -> None:
    guard.read("close.md")
    guard.touch("openspec/changes/d/acceptance.md")
    guard.bash_record(send("G2: c"))
    guard.prompt("accept")
    assert guard.check(bash("openspec archive d")) == close_denial("d")


def test_accept_without_a_g2_notice_accepts_nothing(guard: Guard) -> None:
    guard.read("close.md")
    guard.touch("openspec/changes/c/acceptance.md")
    guard.prompt("accept")
    assert guard.check(ARCHIVE) == close_denial("c")


def test_an_accept_in_another_session_does_not_open_close(guard: Guard) -> None:
    guard.read("close.md")
    guard.touch("openspec/changes/c/acceptance.md")
    guard.bash_record(send("G2: c"), session="other")
    guard.prompt("accept", session="other")
    assert guard.check(ARCHIVE) == close_denial("c")


# --- a run the user picked (L-73) ---------------------------------------------------

MARKER = "Accepted by the Lead under L-73."
REPORT = "openspec/changes/c/acceptance.md"


def start_run(guard: Guard, answer: str = "1,3", session: str = "s1") -> None:
    guard.bash_record(send("Start: adhoc"), session=session)
    guard.prompt(answer, session=session)


def test_a_start_notice_is_recorded_in_the_session(guard: Guard) -> None:
    guard.bash_record(send("Start: adhoc"))
    assert guard.session_file()["start"] is True


def test_a_start_notice_of_a_subagent_records_nothing(guard: Guard) -> None:
    guard.read("close.md")
    assert guard.call("record", {**bash(send("Start: adhoc")), "agent_id": "a1"}) is None
    assert "start" not in guard.session_file()


def test_the_start_notice_is_not_a_held_step(guard: Guard) -> None:
    assert guard.check(bash(send("Start: adhoc"))) is None


@pytest.mark.parametrize(
    "answer",
    [
        "1,3",
        "1, 3, 4",
        "2 5",
        pytest.param(" 1,\t2 \n", id="tab-newline-and-surrounding-space"),
        pytest.param("1, 3 and 4", id="and-before-the-last-number"),
        pytest.param("1 and 3", id="and-between-two-numbers"),
        pytest.param("1,3,4.", id="one-full-stop-at-the-end"),
        pytest.param("1, 3, and 4", id="comma-and-and-before-the-last"),
        pytest.param("1 AND 3", id="and-in-capitals"),
    ],
)
def test_several_numbers_after_a_start_notice_start_a_run(guard: Guard, answer: str) -> None:
    start_run(guard, answer)
    session = guard.session_file()
    assert session["run"] is True
    assert "start" not in session


@pytest.mark.parametrize(
    "answer",
    [
        "1",
        "go",
        "GO",
        pytest.param("3,3", id="a-repeated-number-counts-once"),
        pytest.param("1.", id="one-pick-with-a-full-stop"),
    ],
)
def test_one_pick_or_go_answers_the_choice_without_a_run(guard: Guard, answer: str) -> None:
    start_run(guard, answer)
    session = guard.session_file()
    assert "start" not in session
    assert "run" not in session


@pytest.mark.parametrize(
    "answer",
    [
        "what is B-189?",
        "1a, 2b",
        pytest.param("1,3 please", id="numbers-with-a-word-after"),
        pytest.param("1..3", id="two-full-stops"),
    ],
)
def test_another_prompt_leaves_the_start_choice_open(guard: Guard, answer: str) -> None:
    start_run(guard, answer)
    session = guard.session_file()
    assert session["start"] is True
    assert "run" not in session


def test_the_latest_answer_to_a_start_choice_removes_an_earlier_run(guard: Guard) -> None:
    guard.read("close.md")
    start_run(guard, "1,3")
    start_run(guard, "1")
    assert "run" not in guard.session_file()
    guard.touch(REPORT, f"report\n{MARKER}\n")
    assert guard.check(ARCHIVE) == close_denial("c")


def test_another_notice_does_not_open_the_start_choice(guard: Guard) -> None:
    guard.read("close.md")
    guard.bash_record(send("G2: c"))
    guard.prompt("1,3")
    session = guard.session_file()
    assert "start" not in session
    assert "run" not in session


def test_numbers_without_a_start_notice_start_no_run(guard: Guard) -> None:
    guard.read("close.md")
    guard.prompt("1,3")
    assert "run" not in guard.session_file()


def test_the_lead_accepts_in_a_run_with_the_marker_as_last_line(guard: Guard) -> None:
    guard.read("close.md")
    start_run(guard)
    guard.touch(REPORT, f"report\n{MARKER}\n\n  \n")
    assert guard.check(ARCHIVE) is None


def test_a_run_without_the_marker_does_not_open_close(guard: Guard) -> None:
    guard.read("close.md")
    start_run(guard)
    guard.touch(REPORT, "report\n")
    assert guard.check(ARCHIVE) == close_denial("c")


def test_a_marker_that_is_not_the_last_line_does_not_open_close(guard: Guard) -> None:
    guard.read("close.md")
    start_run(guard)
    guard.touch(REPORT, f"{MARKER}\nmore\n")
    assert guard.check(ARCHIVE) == close_denial("c")


def test_the_marker_without_a_run_does_not_open_close(guard: Guard) -> None:
    guard.read("close.md")
    guard.touch(REPORT, f"report\n{MARKER}\n")
    assert guard.check(ARCHIVE) == close_denial("c")


def test_the_marker_after_a_single_pick_does_not_open_close(guard: Guard) -> None:
    guard.read("close.md")
    start_run(guard, "1")
    guard.touch(REPORT, f"report\n{MARKER}\n")
    assert guard.check(ARCHIVE) == close_denial("c")


def test_a_run_picked_in_another_session_does_not_open_close(guard: Guard) -> None:
    guard.read("close.md")
    start_run(guard, session="other")
    guard.touch(REPORT, f"report\n{MARKER}\n")
    assert guard.check(ARCHIVE) == close_denial("c")


# --- the user's override ------------------------------------------------------------


def test_phase_guard_off_and_on(guard: Guard) -> None:
    step = bash("uv run python scripts/flow.py red tfp mfp")
    assert guard.check(step) is not None
    guard.prompt("Phase-Guard OFF for this one")
    assert guard.session_file()["off"] is True
    assert guard.check(step) is None
    guard.prompt("phase-guard on")
    assert guard.check(step) == read_denial("build.md", "2. BUILD")


@pytest.mark.parametrize("text", ["phase-guard off", "phase-guard on", "apply", "accept"])
def test_the_prompt_mode_prints_nothing(guard: Guard, text: str) -> None:
    assert guard.call("prompt", {"prompt": text}) is None


def test_off_lifts_the_gates_too(guard: Guard) -> None:
    guard.prompt("phase-guard off")
    assert guard.check(ARCHIVE) is None
    assert guard.check(bash("uv run python scripts/flow.py report c main")) is None


def test_off_in_another_session_does_not_lift_the_guard(guard: Guard) -> None:
    guard.prompt("phase-guard off", session="other")
    assert guard.check(bash("uv run python scripts/flow.py red tfp mfp")) is not None


# --- reset --------------------------------------------------------------------------


def test_reset_empties_the_reads_and_adds_the_context(guard: Guard) -> None:
    step = bash("uv run python scripts/flow.py red tfp mfp")
    guard.read("build.md")
    assert guard.check(step) is None
    answer = guard.call("reset", {"source": "compact"})
    assert answer == {"hookEventName": "SessionStart", "additionalContext": RESET_CONTEXT}
    assert guard.session_file()["reads"] == []
    assert guard.check(step) == read_denial("build.md", "2. BUILD")


# --- fail open, and a state error on a held step ------------------------------------


@pytest.mark.parametrize(
    "payload",
    [
        bash("ls -la"),
        bash("git status"),
        bash("uv run python scripts/team/notify.py send --title 'Done: c' --text x"),
        agent("no change prefix"),
        agent("[c] qa-engineer", "Other"),
        edit("{proj}/README.md"),
        edit("{proj}/openspec/changes/c/proposal.md"),
        {"tool_name": "Read", "tool_input": {"file_path": "{proj}/x"}},
    ],
)
def test_a_call_matching_no_step_goes_through(guard: Guard, payload: dict[str, object]) -> None:
    assert guard.check(fill(guard, payload)) is None


@pytest.mark.parametrize("mode", ["prompt", "record", "reset", "check", "unknown", ""])
@pytest.mark.parametrize(
    "payload", ["not json", "", "[1, 2]", '{"tool_input": 5}', '{"prompt": 5}', "null"]
)
def test_malformed_input_prints_nothing(guard: Guard, mode: str, payload: str) -> None:
    assert guard.call(mode, payload) is None


def test_a_missing_mode_prints_nothing(guard: Guard, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("{}"))
    assert guard_phase.main(["guard_phase.py"]) == 0
    assert guard.capsys.readouterr().out == ""  # type: ignore[attr-defined]


def test_an_unreadable_state_denies_a_held_step_and_lets_others_through(guard: Guard) -> None:
    folder = guard.state / "agent-team" / "phase-guard"
    folder.mkdir(parents=True)
    (folder / "session-s1.json").write_text("{broken")
    reason = guard.check(bash("uv run python scripts/flow.py red tfp mfp"))
    assert reason is not None
    assert reason.startswith("The phase guard cannot read its state (")
    assert reason.endswith(f"), so it holds this step (L-69). {OFF}")
    assert guard.check(bash("ls")) is None


@pytest.mark.parametrize("value", [None, "", "relative/state"])
def test_the_state_folder_falls_back_to_the_home_folder(
    guard: Guard, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, value: str | None
) -> None:
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    if value is None:
        monkeypatch.delenv("XDG_STATE_HOME")
    else:
        monkeypatch.setenv("XDG_STATE_HOME", value)
    guard.read("build.md")
    assert (home / ".local/state/agent-team/phase-guard/session-s1.json").is_file()


def test_a_state_folder_that_cannot_be_made_denies_a_held_step(guard: Guard) -> None:
    guard.state.write_text("a file, not a folder")
    reason = guard.check(bash("uv run python scripts/flow.py red tfp mfp"))
    assert reason is not None
    assert reason.startswith("The phase guard cannot read its state (")


# --- what the record mode reads -----------------------------------------------------


def test_a_read_outside_the_lifecycle_skill_folder_is_not_recorded(
    guard: Guard, tmp_path: Path
) -> None:
    other = tmp_path / "other-project"
    guard.read("build.md", base=other)  # another project's skill folder
    elsewhere = guard.project / "docs" / "build.md"
    assert (
        guard.call("record", {"tool_name": "Read", "tool_input": {"file_path": str(elsewhere)}})
        is None
    )
    other_skill = guard.project / ".claude" / "skills" / "other" / "build.md"
    assert (
        guard.call("record", {"tool_name": "Read", "tool_input": {"file_path": str(other_skill)}})
        is None
    )
    assert guard.check(bash("uv run python scripts/flow.py red tfp mfp")) == read_denial(
        "build.md", "2. BUILD"
    )


def test_a_g1_and_a_g2_notice_are_kept_in_the_session_file(guard: Guard) -> None:
    guard.bash_record(send("G1: c"))
    guard.bash_record(send("G2: d"))
    state = guard.session_file()
    assert (state["g1"], state["g2"]) == ("c", "d")


def read_payload(guard: Guard, **extra: object) -> dict[str, object]:
    path = str(guard.project / SKILLS / "build.md")
    input_: dict[str, object] = {"file_path": path}
    payload: dict[str, object] = {"tool_name": "Read", "tool_input": input_}
    for key, value in extra.items():
        if key == "agent_id":
            payload[key] = value
        else:
            input_[key] = value
    return payload


@pytest.mark.parametrize(
    "extra",
    [{"agent_id": "sub1"}, {"offset": 10}, {"limit": 20}],
    ids=["subagent", "offset", "limit"],
)
def test_a_partial_or_subagent_read_is_not_recorded(guard: Guard, extra: dict[str, object]) -> None:
    guard.read("agents.md")
    assert guard.call("record", read_payload(guard, **extra)) is None
    assert guard.session_file()["reads"] == ["agents.md"]
    assert guard.check(bash("uv run python scripts/flow.py red tfp mfp")) == read_denial(
        "build.md", "2. BUILD"
    )


@pytest.mark.parametrize("tool", ["Write", "Edit"])
def test_writing_the_acceptance_report_sets_g2(guard: Guard, tool: str) -> None:
    path = str(guard.project / "openspec/changes/c/acceptance.md")
    assert guard.call("record", edit(path, tool)) is None
    assert guard.session_file()["g2"] == "c"


# --- the guard's own state is the user's ------------------------------------------------

STATE_DENIAL = (
    "The phase guard's state is the user's, not the Lead's: no call may change it, "
    "even with the guard off (L-69)."
)


@pytest.mark.parametrize(
    "payload",
    [
        edit("/home/x/.local/state/agent-team/phase-guard/session-s1.json", "Write"),
        edit("/home/x/.local/state/agent-team/phase-guard/changes.json", "Edit"),
        bash("echo '{}' > ~/.local/state/agent-team/phase-guard/session-s1.json"),
        bash("rm -r $XDG_STATE_HOME/agent-team/phase-guard"),
    ],
    ids=["write", "edit", "bash-redirect", "bash-rm"],
)
def test_a_call_naming_the_guards_state_is_denied_even_when_off(
    guard: Guard, payload: dict[str, object]
) -> None:
    assert guard.check(payload) == STATE_DENIAL
    guard.prompt("phase-guard off")
    assert guard.check(payload) == STATE_DENIAL


# --- the fitness tests of ADR-42 -----------------------------------------------------


def test_adr_42_c_all_five_modules_are_protected() -> None:
    assert guard_makers.PROTECTED_SCRIPTS[-5:] == (
        "scripts/guard_phase.py",
        "scripts/guard_phase_record.py",
        "scripts/guard_phase_report.py",
        "scripts/guard_phase_steps.py",
        "scripts/guard_phase_words.py",
    )


def test_adr_42_d_no_core_module_imports_the_phase_guard() -> None:
    names = ("guard_phase", "guard_phase_record", "guard_phase_steps", "guard_phase_words")
    for path in (ROOT / "scripts" / "team").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        for name in names:
            assert f"import {name}" not in text, path
            assert f"from {name}" not in text, path


# --- coverage gaps: odd input the guard ignores or fails open on --------------------

RED = "uv run python scripts/flow.py red tfp mfp"


def test_an_unknown_mode_with_a_good_payload_prints_nothing(guard: Guard) -> None:
    # guard_phase.py: the mode not in record/reset/prompt returns None
    assert guard.call("bogus", bash("ls")) is None


def test_a_prompt_that_is_not_a_string_changes_nothing(guard: Guard) -> None:
    # guard_phase.py: prompt mode with a non-string prompt skips user_words.prompt
    guard.read("agents.md")
    assert guard.call("prompt", {"prompt": 5}) is None
    assert guard.session_file() == {"reads": ["agents.md"]}


def test_a_session_file_that_is_not_an_object_denies_a_held_step(guard: Guard) -> None:
    # guard_phase_record.py: load raises StateError for JSON that is not an object
    folder = guard.state / "agent-team" / "phase-guard"
    folder.mkdir(parents=True)
    (folder / "session-s1.json").write_text("[]")
    reason = guard.check(bash(RED))
    assert reason is not None
    assert reason.startswith("The phase guard cannot read its state (")
    assert "not a JSON object" in reason


@pytest.mark.parametrize("mode", ["record", "prompt"])
def test_a_state_that_cannot_be_written_prints_nothing(
    guard: Guard, tmp_path: Path, mode: str
) -> None:
    # guard_phase_record.py: save turns an OSError into StateError, and main fails open
    guard.state.mkdir()
    (guard.state / "agent-team").symlink_to(tmp_path / "nowhere")  # dangling: no folder can be made
    payload = {"prompt": "phase-guard off"} if mode == "prompt" else bash("ls")
    assert guard.call(mode, payload) is None


@pytest.mark.skipif(os.geteuid() == 0, reason="root can write to a read-only folder")
def test_a_state_folder_that_can_be_locked_but_not_written_prints_nothing(guard: Guard) -> None:
    # covers save's OSError branch: it turns the error into a StateError, main fails open
    folder = guard.state / "agent-team" / "phase-guard"
    folder.mkdir(parents=True)
    (folder / "lock").write_text("")
    folder.chmod(0o555)
    try:
        guard.read("build.md")
    finally:
        folder.chmod(0o755)
    assert not (folder / "session-s1.json").exists()


@pytest.mark.parametrize(
    "payload",
    [
        edit("{proj}/README.md"),
        {"tool_name": "Bash", "tool_input": {}},
        {"tool_name": "Bash", "tool_input": {"command": 5}},
        {"tool_name": "Glob", "tool_input": {"pattern": "*"}},
    ],
    ids=["other-file", "no-command", "command-not-text", "unknown-tool"],
)
def test_the_record_mode_records_nothing_for_other_calls(
    guard: Guard, payload: dict[str, object]
) -> None:
    # guard_phase_record.py: Write/Edit of a non-report, Bash without a command, unknown tool
    assert guard.call("record", fill(guard, payload)) is None
    assert not (guard.state / "agent-team" / "phase-guard" / "session-s1.json").exists()


def test_a_check_of_a_call_that_is_no_step_writes_no_session_file(guard: Guard) -> None:
    assert guard.check(bash("ls -la")) is None
    assert not (guard.state / "agent-team" / "phase-guard" / "session-s1.json").exists()


def folder_of(guard: Guard) -> Path:
    return guard.state / "agent-team" / "phase-guard"


def test_a_record_waits_for_the_lock_on_the_state_folder(guard: Guard) -> None:
    guard.read("agents.md")
    lock = folder_of(guard) / "lock"
    path = guard.project / SKILLS / "build.md"
    payload = {"tool_name": "Read", "tool_input": {"file_path": str(path)}}
    fd = os.open(lock, os.O_RDWR | os.O_CREAT)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        thread = threading.Thread(target=guard.call, args=("record", payload))
        thread.start()
        time.sleep(0.2)
        assert guard.session_file()["reads"] == ["agents.md"]
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
    thread.join(timeout=10)
    assert guard.session_file()["reads"] == ["agents.md", "build.md"]


def test_a_save_leaves_only_the_state_files_and_the_lock(guard: Guard) -> None:
    guard.read("build.md")
    guard.bash_record(send("G1: c"))
    guard.prompt("phase-guard off")
    names = sorted(p.name for p in folder_of(guard).iterdir())
    assert names == ["changes.json", "lock", "session-s1.json"]


def test_the_state_rule_comes_before_reading_the_state(guard: Guard) -> None:
    folder = folder_of(guard)
    folder.mkdir(parents=True)
    (folder / "session-s1.json").write_text("{broken")
    command = f"rm {folder}/session-s1.json"
    assert "agent-team/phase-guard" in command
    assert guard.check(bash(command)) == STATE_DENIAL


def test_only_a_prompt_that_starts_with_the_words_lifts_the_guard(guard: Guard) -> None:
    step = bash(RED)
    guard.prompt("why did it ask for phase-guard off?")
    assert guard.check(step) == read_denial("build.md", "2. BUILD")
    guard.prompt("  Phase-Guard OFF.")
    assert guard.check(step) is None
    guard.prompt("phase-guard on, thanks")
    assert guard.check(step) == read_denial("build.md", "2. BUILD")


def test_a_word_that_only_starts_with_off_does_not_lift_the_guard(guard: Guard) -> None:
    # mutation: dropping the word boundary after "off" (a plain startswith) lifts the guard
    step = bash(RED)
    guard.prompt("phase-guard offline is odd")
    assert guard.check(step) == read_denial("build.md", "2. BUILD")


def test_a_word_that_only_starts_with_on_does_not_clear_off(guard: Guard) -> None:
    # mutation: dropping the word boundary after "on" (a plain startswith) clears off
    step = bash(RED)
    guard.prompt("phase-guard off")
    guard.prompt("phase-guard only for now")
    assert guard.check(step) is None


def test_verify_started_is_set_when_the_guard_is_off(guard: Guard) -> None:
    guard.prompt("phase-guard off")
    command = bash("uv run python scripts/flow.py verify HEAD out")
    assert guard.check(command) is None
    assert guard.call("record", command) is None
    assert "verify_started" in guard.session_file()
    guard.prompt("phase-guard on")
    guard.read("accept.md")
    guard.touch("out/review.diff")
    assert guard.check(bash("uv run python scripts/flow.py report c main")) is None


def test_every_step_of_a_compound_command_is_checked(guard: Guard) -> None:
    guard.read("verify.md")
    guard.read("accept.md")
    command = f"uv run python scripts/flow.py qa-end d && {send('G2: c')}"
    assert guard.check(bash(command)) == G2_DENIAL


@pytest.mark.parametrize("cut", ["\n", " |& "])
def test_a_line_break_and_a_pipe_with_ampersand_cut_commands(guard: Guard, cut: str) -> None:
    guard.read("verify.md")
    guard.read("accept.md")
    command = f"uv run python scripts/flow.py qa-end d{cut}{send('G2: c')}"
    assert guard.check(bash(command)) == G2_DENIAL


def test_a_hash_inside_a_word_starts_no_comment(guard: Guard) -> None:
    guard.read("verify.md")
    guard.read("accept.md")
    assert guard.check(bash(f"echo issue#3 && {send('G2: c')}")) == G2_DENIAL


def test_record_reads_every_simple_command_of_a_call(guard: Guard) -> None:
    guard.bash_record(
        "uv run python scripts/flow.py qa-end d && uv run python scripts/flow.py verify HEAD out"
    )
    assert guard.session_file()["verify_out"] == str(guard.project / "out")


def test_record_reads_every_notice_of_a_call(guard: Guard) -> None:
    guard.bash_record(f"{send('G1: a')} && {send('G2: b')}")
    state = guard.session_file()
    assert (state["g1"], state["g2"]) == ("a", "b")


def test_a_quoted_separator_stays_inside_its_word(guard: Guard) -> None:
    # boundary guard: kills cutting at `;` inside quotes
    guard.read("accept.md")
    command = "uv run python scripts/team/notify.py send --title 'G2: c' --text 'a; b'"
    assert guard.check(bash(command)) == G2_DENIAL


def test_logs_with_an_equals_sign_before_a_task(guard: Guard) -> None:
    command = "uv run python scripts/flow.py --logs=/x verify HEAD out"
    assert guard.check(bash(command)) == read_denial("verify.md", "3. VERIFY")
    guard.bash_record(command)
    assert guard.session_file()["verify_out"] == str(guard.project / "out")


def test_a_read_of_a_file_in_the_project_root_is_not_recorded(guard: Guard) -> None:
    # kills deleting `and name != path` in guard_phase_record.py
    path = str(guard.project / "build.md")
    assert guard.call("record", {"tool_name": "Read", "tool_input": {"file_path": path}}) is None
    assert guard.check(bash(RED)) == read_denial("build.md", "2. BUILD")


def test_an_archive_with_a_flag_is_held_like_one_without(guard: Guard) -> None:
    # kills dropping the `startswith("-")` filter in guard_phase_steps.archived_change
    guard.read("close.md")
    assert guard.check(bash("openspec archive -y c")) == close_denial("c")


def test_a_command_with_an_unbalanced_quote_is_still_held(guard: Guard) -> None:
    # guard_phase_steps.py: words falls back to splitting on spaces
    assert guard.check(bash("uv run python scripts/flow.py red a b 'x")) == read_denial(
        "build.md", "2. BUILD"
    )


def test_flow_py_followed_by_no_task_is_not_held(guard: Guard) -> None:
    # guard_phase_steps.py: flow_task keeps looking when the word after flow.py is no task
    assert guard.check(bash("uv run python scripts/flow.py --help")) is None


def test_a_notice_title_given_with_an_equals_sign_is_held(guard: Guard) -> None:
    # guard_phase_steps.py: _title reads --title=...
    command = "uv run python scripts/team/notify.py send --title='G1: c' --text x"
    assert guard.check(bash(command)) == read_denial("propose.md", "1. INTAKE and PROPOSE")


def test_a_notice_without_a_title_is_not_held(guard: Guard) -> None:
    # guard_phase_steps.py: _title returns "" when there is none
    assert guard.check(bash("uv run python scripts/team/notify.py send --text x")) is None


@pytest.mark.parametrize("file_path", ["", 5])
def test_a_write_without_a_usable_path_goes_through(guard: Guard, file_path: object) -> None:
    # guard_phase_steps.py: relative returns "" for an empty or non-string path
    payload = {"tool_name": "Write", "tool_input": {"file_path": file_path}}
    assert guard.check(payload) is None


# --- the session id -----------------------------------------------------------------


@pytest.mark.parametrize("session", ["../evil", "a/b", "a b", "", "x.json", "é"])
def test_a_session_id_outside_the_pattern_is_never_a_file_name(
    guard: Guard, tmp_path: Path, session: str
) -> None:
    guard.read("build.md", session=session)
    guard.prompt("phase-guard off", session=session)
    guard.call("reset", {}, session=session)
    guard.check(bash("uv run python scripts/flow.py red tfp mfp"), session=session)
    created = [p for p in tmp_path.rglob("*") if p.is_file()]
    assert [
        p
        for p in created
        if "evil" in p.name or p.parent != guard.state / "agent-team" / "phase-guard"
    ] == []
    assert [p for p in created if p.name.startswith("session-")] == []


def test_a_session_id_with_letters_digits_dash_and_underscore_is_a_file_name(guard: Guard) -> None:
    guard.read("build.md", session="Ab_9-z")
    assert guard.session_file("Ab_9-z")["reads"] == ["build.md"]


# --- the script as the hook runs it -------------------------------------------------


def run_script(
    mode: str, payload: dict[str, object], project: Path, state: Path
) -> subprocess.CompletedProcess[str]:
    # The rest of the environment is kept so that coverage can follow the run (ADR-18).
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(project), "XDG_STATE_HOME": str(state)}
    return subprocess.run(
        [sys.executable, str(SCRIPT), mode],
        input=json.dumps({"session_id": "sub", **payload}),
        capture_output=True,
        text=True,
        check=False,
        env=env,
    )


def test_the_script_runs_as_a_hook(tmp_path: Path) -> None:
    project, state = tmp_path / "proj", tmp_path / "state"
    project.mkdir()
    step = bash("uv run python scripts/flow.py red tfp mfp")
    denied = run_script("check", step, project, state)
    assert denied.returncode == 0, denied.stderr
    assert json.loads(denied.stdout) == {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": read_denial("build.md", "2. BUILD"),
        }
    }
    path = project / SKILLS / "build.md"
    read = run_script(
        "record", {"tool_name": "Read", "tool_input": {"file_path": str(path)}}, project, state
    )
    assert (read.returncode, read.stdout) == (0, "")
    allowed = run_script("check", step, project, state)
    assert (allowed.returncode, allowed.stdout) == (0, "")
    reset = run_script("reset", {}, project, state)
    assert json.loads(reset.stdout)["hookSpecificOutput"]["additionalContext"] == RESET_CONTEXT


def test_the_script_prints_nothing_for_input_that_is_not_json(tmp_path: Path) -> None:
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(tmp_path), "XDG_STATE_HOME": str(tmp_path / "s")}
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "check"],
        input="nope",
        capture_output=True,
        text=True,
        check=False,
        env=env,
    )
    assert (result.returncode, result.stdout) == (0, "")


# --- an open security blocker holds CLOSE (add-security-architect, D7) ---------------

SECURITY_DENIAL = (
    "CLOSE waits: acceptance.md lists an open security blocker "
    '(a line starting "Open security blocker:"). '
    "Fix it, or ask the user to waive it, then rewrite the line."
)
RECORD_LINE = "docs/reviews/security/2026-12-11-c.md F-01: a leaked key"


def accept_after_report(guard: Guard, text: str) -> None:
    guard.read("close.md")
    guard.touch(REPORT, text)
    guard.bash_record(send("G2: c"))
    guard.prompt("accept")


def test_an_open_security_blocker_holds_archive_after_the_users_accept(guard: Guard) -> None:
    accept_after_report(guard, f"report\n## Security\n\nOpen security blocker: {RECORD_LINE}\n")
    assert guard.check(ARCHIVE) == SECURITY_DENIAL


def test_an_open_security_blocker_holds_archive_in_a_picked_run(guard: Guard) -> None:
    guard.read("close.md")
    start_run(guard)
    guard.touch(REPORT, f"report\nOpen security blocker: {RECORD_LINE}\n{MARKER}\n")
    assert guard.check(ARCHIVE) == SECURITY_DENIAL


@pytest.mark.parametrize(
    "line",
    [
        pytest.param(f"Security blocker fixed: {RECORD_LINE} (working-tree)", id="fixed"),
        pytest.param(f"Security blocker waived by the user: {RECORD_LINE}", id="waived"),
    ],
)
def test_a_settled_security_blocker_lets_archive_through(guard: Guard, line: str) -> None:
    accept_after_report(guard, f"report\n## Security\n\n{line}\n")
    assert guard.check(ARCHIVE) is None


@pytest.mark.parametrize(
    "line",
    [
        pytest.param(f"- Open security blocker: {RECORD_LINE}", id="dash-list-item"),
        pytest.param(f"* Open security blocker: {RECORD_LINE}", id="star-list-item"),
        pytest.param(f"**Open security blocker:** {RECORD_LINE}", id="bold"),
        pytest.param(f"+ Open security blocker: {RECORD_LINE}", id="plus-list-item"),
        pytest.param(f"1. Open security blocker: {RECORD_LINE}", id="numbered-list-item"),
        pytest.param(f"*   Open security blocker: {RECORD_LINE}", id="star-with-spaces"),
    ],
)
def test_an_open_blocker_line_in_markdown_form_still_holds_archive(guard: Guard, line: str) -> None:
    # rules out: a start-of-line match that a list mark or bold marks defeat (F-06)
    accept_after_report(guard, f"report\n{line}\n")
    assert guard.check(ARCHIVE) == SECURITY_DENIAL


@pytest.mark.parametrize(
    "line",
    [
        pytest.param(f"Security blocker waived by the user: {RECORD_LINE}", id="plain"),
        pytest.param(f"- Security blocker waived by the user: {RECORD_LINE}", id="list-item"),
    ],
)
def test_a_waived_blocker_does_not_open_close_on_the_picked_run_line(
    guard: Guard, line: str
) -> None:
    # rules out: the Lead's L-73 line opening CLOSE over a waiver only the user may give (F-01),
    # and a denial that only repeats the generic CLOSE message (SA F-01, PA F-02)
    guard.read("close.md")
    start_run(guard)
    guard.touch(REPORT, f"report\n{line}\n{MARKER}\n")
    denial = guard.check(ARCHIVE)
    assert denial is not None
    assert denial != close_denial("c")
    assert "Security blocker waived by the user:" in denial
    assert "accept" in denial


def test_a_mid_sentence_mention_of_the_blocker_phrase_does_not_hold_archive(guard: Guard) -> None:
    # rules out: a substring match holding CLOSE for a line that only quotes the phrase (CR F-01)
    text = "report\nThe guard refuses while a line reads Open security blocker: x\n"
    accept_after_report(guard, text)
    assert guard.check(ARCHIVE) is None


def test_a_mid_sentence_mention_of_the_waiver_phrase_keeps_the_picked_run_path(
    guard: Guard,
) -> None:
    # rules out: a substring match turning off the L-73 path for a quoted phrase (CR F-01)
    guard.read("close.md")
    start_run(guard)
    text = f"report\nThe line Security blocker waived by the user: is the user's.\n{MARKER}\n"
    guard.touch(REPORT, text)
    assert guard.check(ARCHIVE) is None


def test_a_bold_picked_run_line_does_not_open_close(guard: Guard) -> None:
    # rules out: bold marks dropped from the L-73 last line too (CR F-04)
    guard.read("close.md")
    start_run(guard)
    guard.touch(REPORT, f"report\n**{MARKER}**\n")
    assert guard.check(ARCHIVE) == close_denial("c")


def test_a_waived_blocker_opens_close_on_the_users_own_accept(guard: Guard) -> None:
    # rules out: the waiver rule also refusing the user's own accept
    guard.read("close.md")
    start_run(guard)
    guard.touch(REPORT, f"report\nSecurity blocker waived by the user: {RECORD_LINE}\n{MARKER}\n")
    guard.bash_record(send("G2: c"))
    guard.prompt("accept")
    assert guard.check(ARCHIVE) is None


def test_a_settled_security_blocker_lets_a_picked_run_archive(guard: Guard) -> None:
    guard.read("close.md")
    start_run(guard)
    guard.touch(REPORT, f"report\nSecurity blocker fixed: {RECORD_LINE} (abc1234)\n{MARKER}\n")
    assert guard.check(ARCHIVE) is None
