"""Tests of the time records: agent run times and Lead call times (D1).

The records are derived from Claude Code transcripts, which here are synthetic.
"""

from collections.abc import Callable
from pathlib import Path

import pytest

from team_lib import kinds, times
from team_lib.times import lead_calls
from team_lib.transcripts import TranscriptFile
from team_support.transcript_files import (
    attached_notification,
    bash_call,
    call_result,
    notification,
    queued_notification,
    write_jsonl,
)

# The profile's names for the scripts the commands below run (D6): the rules come from them.
RULES = kinds.kind_rules(
    {
        "gate command": "gates.py",
        "QA runner": "probe.py",
        "review diff": "rdiff.py",
        "workflow tasks": "wf.py",
        "agent costs and work": "agent_costs.py",
    }
)


def kind_of(command: str) -> str | None:
    return kinds.kind_of(command, RULES)


DAY = "2026-11-25"
T0 = "2026-11-25T10:00:00.000Z"
BAD = "not-a-time"


def transcript(path: Path, records: list[object], extra: tuple[str, ...] = ()) -> TranscriptFile:
    write_jsonl(path, records, extra_lines=extra)
    return TranscriptFile(path, "s1", "lead", "session")


def at(clock: str, day: str = DAY) -> str:
    return f"{day}T{clock}Z"


# --- headers -------------------------------------------------------------------


def test_the_headers_are_those_of_the_records() -> None:
    assert times.AGENT_TIMES_HEADER == [
        "run_id", "date", "change", "agent", "start", "end", "minutes",
    ]  # fmt: skip
    assert times.LEAD_CALLS_HEADER == [
        "call_id", "session", "date", "change", "kind", "start", "seconds", "mode",
    ]  # fmt: skip


# --- kind_of -------------------------------------------------------------------


@pytest.mark.parametrize(
    ("command", "kind"),
    [
        ("uv run python scripts/wf.py fixes add-x", "fixes"),
        ("uv run python scripts/gates.py", "gates"),
        ("uv run python scripts/wf.py green add-x", "gates"),
        ("uv run python scripts/wf.py qa-start D --change add-x", "qa pass"),
        ("uv run python scripts/wf.py qa-end D --since HEAD", "qa pack"),
        ("uv run python scripts/probe.py all", "qa pass"),
        ("uv run python scripts/probe.py --check-defects", "qa pass"),
        ("cd /p && uv run python scripts/wf.py qa-end D", "qa pack"),
        ("uv run python scripts/wf.py red add-x @ids", "red check"),
        ("uv run python scripts/wf.py verify add-x", "review diff"),
        ("uv run python scripts/rdiff.py add-x", "review diff"),
        ("uv run python scripts/wf.py report add-x", "cost report"),
        ("uv run python scripts/agent_costs.py harvest", "cost report"),
        ("uv run pytest tests/unit -q", "targeted tests"),
        ("openspec validate --all --strict", "openspec"),
        ("uv tool install .", "install"),
        ("git commit -m 'a message'", "commit"),
        ("rtk bypass uv run python scripts/wf.py qa-end D --since HEAD", "qa pack"),
        ("rtk uv run python scripts/gates.py", "gates"),
        ("rtk bypass uv run python scripts/wf.py red A B --lane ops X", "red check"),
        ("rtk bypass uv run pytest tests/unit/x.py -q", "targeted tests"),
        ("rtk openspec validate --all --strict", "openspec"),
        ("rtk bypass uv tool install --reinstall .", "install"),
        ("rtk git commit -m x", "commit"),
    ],
)
def test_kind_of_names_each_known_command(command: str, kind: str) -> None:
    assert kind_of(command) == kind


@pytest.mark.parametrize(
    ("command", "kind"),
    [
        ("git commit -m 'run gates.py first'", "commit"),
        ('git commit -m "Fix qa-end"', "commit"),
        ("S=1 git commit -m m", "commit"),
        (".venv/bin/python scripts/wf.py fixes S OUT", "fixes"),
        ("cd /p && uv run python scripts/wf.py qa-start D --change x", "qa pass"),
        ("python3 scripts/rdiff.py full A B C", "review diff"),
        ("uv tool install --force .", "install"),
    ],
)
def test_kind_of_a_script_row_matches_a_simple_command_that_runs_it(
    command: str, kind: str
) -> None:
    assert kind_of(command) == kind


@pytest.mark.parametrize(
    "command",
    [
        "grep -n gates.py README.md",
        "grep -n probe.py README.md",
        "cat scripts/wf.py",
        "qa-start add-x",
        "uv run python scripts/notify.py send --text 'wf.py fixes ran'",
        "echo uv tool install",
        "echo rtk bypass",
    ],
)
def test_kind_of_a_script_row_ignores_a_mere_mention(command: str) -> None:
    assert kind_of(command) is None


@pytest.mark.parametrize(
    ("command", "kind"),
    [
        ("uv run pytest && python scripts/wf.py fixes c", "fixes"),
        ("python scripts/gates.py; qa-start c", "gates"),
        ("python scripts/wf.py qa-start c; python scripts/wf.py red c", "qa pass"),
        ("python scripts/wf.py red c; python scripts/wf.py verify c", "red check"),
        ("python scripts/wf.py verify c; python scripts/wf.py report c", "review diff"),
        ("python scripts/wf.py report c; uv run pytest", "cost report"),
        ("uv run pytest; openspec list", "targeted tests"),
        ("openspec list; uv tool install .", "openspec"),
        ("uv tool install .; git commit -m x", "install"),
    ],
)
def test_kind_of_takes_the_first_rule_that_matches(command: str, kind: str) -> None:
    assert kind_of(command) == kind


@pytest.mark.parametrize(
    "command",
    [
        "openspec validate --all --strict",
        "ls x; openspec validate y",
        "cd /p && openspec archive z",
        "S=1 openspec list",
    ],
)
def test_kind_of_openspec_matches_a_simple_command_that_starts_with_it(command: str) -> None:
    assert kind_of(command) == "openspec"


@pytest.mark.parametrize(
    "command",
    [
        "cat openspec/changes/x/tasks.md",
        "ls openspec/specs",
        "grep -n openspec CLAUDE.md",
        "sed -i 's/a/b/' openspec/changes/x/tasks.md",
    ],
)
def test_kind_of_openspec_ignores_a_mere_mention(command: str) -> None:
    assert kind_of(command) is None


@pytest.mark.parametrize(
    "command",
    [
        "uv run pytest tests/unit -q",
        "pytest -q",
        "uv run python -m pytest x",
        ".venv/bin/python -m pytest x",
        "ls && uv run pytest y | tail -3",
    ],
)
def test_kind_of_targeted_tests_matches_a_simple_command_that_runs_pytest(command: str) -> None:
    assert kind_of(command) == "targeted tests"


@pytest.mark.parametrize(
    "command",
    [
        "grep -n pytest pyproject.toml",
        "cat tests/unit/test_x.py",
        "echo pytest",
        "uv run python scripts/x.py --pytest",
    ],
)
def test_kind_of_targeted_tests_ignores_a_mere_mention(command: str) -> None:
    assert kind_of(command) is None


def test_kind_of_a_script_kind_wins_over_pytest_in_a_later_piece() -> None:
    assert kind_of("uv run python scripts/gates.py; uv run pytest x") == "gates"


@pytest.mark.parametrize("command", ["ls -la", "git status", ""])
def test_kind_of_a_command_of_no_known_kind_is_none(command: str) -> None:
    assert kind_of(command) is None


# --- agent_time ----------------------------------------------------------------


def test_agent_time_runs_from_the_first_to_the_last_timestamp(tmp_path: Path) -> None:
    records = [
        {"type": "user", "message": {}},
        {"type": "user", "timestamp": at("10:00:00.000"), "message": {}},
        {"type": "assistant", "timestamp": at("10:07:30.500"), "message": {}},
        {"type": "user", "timestamp": at("10:30:00.000"), "message": {}},
    ]
    path = tmp_path / "agent-a1.jsonl"
    write_jsonl(path, records, extra_lines=("{not json",))
    row = times.agent_time(TranscriptFile(path, "a1", "qa-engineer", "add-x"))
    assert row == {
        "run_id": "a1",
        "date": DAY,
        "change": "add-x",
        "agent": "qa-engineer",
        "start": at("10:00:00.000"),
        "end": at("10:30:00.000"),
        "minutes": "30.00",
    }


def test_agent_time_skips_a_line_whose_timestamp_is_not_a_time(tmp_path: Path) -> None:
    records = [
        {"type": "user", "timestamp": BAD, "message": {}},
        {"type": "user", "timestamp": at("10:00:00.000"), "message": {}},
        {"type": "user", "timestamp": at("10:30:00.000"), "message": {}},
        {"type": "user", "timestamp": BAD, "message": {}},
    ]
    path = tmp_path / "agent-a1.jsonl"
    write_jsonl(path, records)
    row = times.agent_time(TranscriptFile(path, "a1", "x", "c"))
    assert row is not None
    assert (row["start"], row["end"], row["minutes"]) == (
        at("10:00:00.000"),
        at("10:30:00.000"),
        "30.00",
    )


def test_agent_time_with_only_bad_timestamps_has_no_row(tmp_path: Path) -> None:
    path = tmp_path / "agent-a1.jsonl"
    write_jsonl(path, [{"type": "user", "timestamp": BAD, "message": {}}])
    assert times.agent_time(TranscriptFile(path, "a1", "x", "c")) is None


def test_agent_time_is_dated_by_the_utc_day_of_its_end(tmp_path: Path) -> None:
    path = tmp_path / "agent-a1.jsonl"
    write_jsonl(
        path,
        [
            {"type": "user", "timestamp": at("23:30:00.000"), "message": {}},
            {"type": "user", "timestamp": at("00:15:20.000", "2026-11-26"), "message": {}},
        ],
    )
    row = times.agent_time(TranscriptFile(path, "a1", "x", "c"))
    assert row is not None
    assert (row["date"], row["minutes"]) == ("2026-11-26", "45.33")


def test_agent_time_of_one_timestamp_is_zero_minutes(tmp_path: Path) -> None:
    path = tmp_path / "agent-a1.jsonl"
    write_jsonl(path, [{"type": "user", "timestamp": T0, "message": {}}])
    row = times.agent_time(TranscriptFile(path, "a1", "x", "c"))
    assert row is not None
    assert (row["start"], row["end"], row["minutes"]) == (T0, T0, "0.00")


def test_agent_time_without_a_timestamp_has_no_row(tmp_path: Path) -> None:
    path = tmp_path / "agent-a1.jsonl"
    write_jsonl(path, [{"type": "user", "message": {}}], extra_lines=("{not json", ""))
    assert times.agent_time(TranscriptFile(path, "a1", "x", "c")) is None


def test_agent_time_of_a_missing_file_has_no_row(tmp_path: Path) -> None:
    assert times.agent_time(TranscriptFile(tmp_path / "gone.jsonl", "a1", "x", "c")) is None


# --- lead_calls ----------------------------------------------------------------


def test_a_foreground_call_lasts_until_its_tool_result(tmp_path: Path) -> None:
    file = transcript(
        tmp_path / "s1.jsonl",
        [
            bash_call("c1", at("10:00:00.000"), "uv run pytest tests -q"),
            call_result("c1", at("10:00:12.500")),
        ],
    )
    assert lead_calls(file, RULES) == [
        {
            "call_id": "c1",
            "session": "s1",
            "date": DAY,
            "change": "adhoc",
            "kind": "targeted tests",
            "start": at("10:00:00.000"),
            "seconds": "12.5",
            "mode": "foreground",
        }
    ]


def test_a_background_call_lasts_until_its_task_notification(tmp_path: Path) -> None:
    file = transcript(
        tmp_path / "s1.jsonl",
        [
            bash_call("c1", at("10:00:00.000"), "uv run python scripts/gates.py", background=True),
            call_result("c1", at("10:00:00.200")),
            notification("c1", at("10:02:03.000")),
        ],
    )
    (row,) = lead_calls(file, RULES)
    assert (row["kind"], row["mode"], row["seconds"]) == ("gates", "background", "123.0")


@pytest.mark.parametrize("form", [queued_notification, attached_notification])
def test_a_background_call_ends_at_a_queued_notification_record(
    tmp_path: Path, form: Callable[[str, str], dict[str, object]]
) -> None:
    file = transcript(
        tmp_path / "s1.jsonl",
        [
            bash_call("c1", at("10:00:00.000"), "openspec list", background=True),
            call_result("c1", at("10:00:00.200")),
            form("c1", at("10:00:45.000")),
        ],
    )
    (row,) = lead_calls(file, RULES)
    assert (row["mode"], row["seconds"]) == ("background", "45.0")


def test_the_first_line_that_holds_the_notification_sets_the_end(tmp_path: Path) -> None:
    file = transcript(
        tmp_path / "s1.jsonl",
        [
            bash_call("c1", at("10:00:00.000"), "openspec list", background=True),
            call_result("c1", at("10:00:00.200")),
            queued_notification("c1", at("10:00:20.000")),
            notification("c1", at("10:00:50.000")),
            attached_notification("c1", at("10:01:30.000")),
        ],
    )
    (row,) = lead_calls(file, RULES)
    assert row["seconds"] == "20.0"


def test_a_notification_line_without_a_timestamp_is_skipped(tmp_path: Path) -> None:
    untimed = queued_notification("c1", "")
    del untimed["timestamp"]
    file = transcript(
        tmp_path / "s1.jsonl",
        [
            bash_call("c1", at("10:00:00.000"), "openspec list", background=True),
            call_result("c1", at("10:00:00.200")),
            untimed,
            notification("c1", at("10:00:30.000")),
        ],
    )
    (row,) = lead_calls(file, RULES)
    assert row["seconds"] == "30.0"


def test_a_notification_line_with_a_bad_timestamp_is_skipped(tmp_path: Path) -> None:
    file = transcript(
        tmp_path / "s1.jsonl",
        [
            bash_call("c1", at("10:00:00.000"), "openspec list", background=True),
            call_result("c1", at("10:00:00.200")),
            queued_notification("c1", BAD),
            notification("c1", at("10:00:30.000")),
        ],
    )
    (row,) = lead_calls(file, RULES)
    assert row["seconds"] == "30.0"


def test_a_background_call_with_only_a_bad_notification_has_empty_seconds(
    tmp_path: Path,
) -> None:
    file = transcript(
        tmp_path / "s1.jsonl",
        [
            bash_call("c1", at("10:00:00.000"), "openspec list", background=True),
            call_result("c1", at("10:00:00.200")),
            notification("c1", BAD),
        ],
    )
    (row,) = lead_calls(file, RULES)
    assert (row["mode"], row["seconds"]) == ("background", "")


def test_a_call_record_with_a_bad_timestamp_gives_no_row(tmp_path: Path) -> None:
    file = transcript(
        tmp_path / "s1.jsonl",
        [
            bash_call("c1", BAD, "git commit -m x"),
            call_result("c1", at("10:00:04.000")),
            bash_call("c2", at("10:01:00.000"), "git commit -m y"),
            call_result("c2", at("10:01:02.000")),
        ],
    )
    assert [(r["call_id"], r["seconds"]) for r in lead_calls(file, RULES)] == [("c2", "2.0")]


def test_a_result_line_with_a_bad_timestamp_does_not_end_the_call(tmp_path: Path) -> None:
    file = transcript(
        tmp_path / "s1.jsonl",
        [
            bash_call("c1", at("10:00:00.000"), "git commit -m x"),
            call_result("c1", BAD),
        ],
    )
    (row,) = lead_calls(file, RULES)
    assert (row["call_id"], row["seconds"]) == ("c1", "")


def test_a_background_call_without_a_notification_has_empty_seconds(tmp_path: Path) -> None:
    file = transcript(
        tmp_path / "s1.jsonl",
        [
            bash_call("c1", at("10:00:00.000"), "openspec list", background=True),
            call_result("c1", at("10:00:00.200")),
        ],
    )
    (row,) = lead_calls(file, RULES)
    assert (row["mode"], row["seconds"]) == ("background", "")


def test_a_foreground_call_without_a_result_has_empty_seconds(tmp_path: Path) -> None:
    file = transcript(tmp_path / "s1.jsonl", [bash_call("c1", T0, "git commit -m x")])
    (row,) = lead_calls(file, RULES)
    assert (row["kind"], row["mode"], row["seconds"]) == ("commit", "foreground", "")


def test_a_result_belongs_to_the_call_with_its_id(tmp_path: Path) -> None:
    file = transcript(
        tmp_path / "s1.jsonl",
        [
            bash_call("c1", at("10:00:00.000"), "openspec list"),
            bash_call("c2", at("10:00:01.000"), "git commit -m x"),
            call_result("c2", at("10:00:03.000")),
            call_result("c1", at("10:00:10.000")),
        ],
    )
    assert [(r["call_id"], r["seconds"]) for r in lead_calls(file, RULES)] == [
        ("c1", "10.0"),
        ("c2", "2.0"),
    ]


def test_the_change_is_the_latest_prefix_up_to_and_including_the_call(tmp_path: Path) -> None:
    file = transcript(
        tmp_path / "s1.jsonl",
        [
            bash_call("c1", at("10:00:00.000"), "openspec list", "plain words"),
            bash_call("c2", at("10:01:00.000"), "ls", "[add-x] look around"),
            bash_call("c3", at("10:02:00.000"), "openspec list", "no prefix"),
            bash_call("c4", at("10:03:00.000"), "openspec list", "[adhoc] side job"),
            bash_call("c5", at("10:04:00.000"), "openspec list", "[add-y] next change"),
        ],
    )
    assert [(r["call_id"], r["change"]) for r in lead_calls(file, RULES)] == [
        ("c1", "adhoc"),
        ("c3", "add-x"),
        ("c4", "add-x"),
        ("c5", "add-y"),
    ]


def test_calls_of_no_known_kind_are_left_out(tmp_path: Path) -> None:
    file = transcript(
        tmp_path / "s1.jsonl",
        [
            bash_call("c1", at("10:00:00.000"), "ls -la"),
            bash_call("c2", at("10:00:01.000"), "git commit -m x"),
        ],
    )
    assert [r["call_id"] for r in lead_calls(file, RULES)] == ["c2"]


def test_unreadable_lines_are_skipped(tmp_path: Path) -> None:
    file = transcript(
        tmp_path / "s1.jsonl",
        [
            bash_call("c1", at("10:00:00.000"), "git commit -m x"),
            call_result("c1", at("10:00:04.000")),
        ],
        extra=("{not json", "[1]", ""),
    )
    assert [(r["call_id"], r["seconds"]) for r in lead_calls(file, RULES)] == [("c1", "4.0")]


def test_lead_calls_of_a_missing_file_is_empty(tmp_path: Path) -> None:
    assert lead_calls(TranscriptFile(tmp_path / "gone.jsonl", "s1", "lead", "session"), RULES) == []


# --- merge ---------------------------------------------------------------------


def test_merge_replaces_a_row_by_its_key_and_keeps_the_others() -> None:
    existing = [
        {"run_id": "a1", "date": "2026-11-25", "minutes": "1.00"},
        {"run_id": "gone", "date": "2026-11-20", "minutes": "5.00"},
    ]
    new = [
        {"run_id": "a1", "date": "2026-11-25", "minutes": "2.00"},
        {"run_id": "a2", "date": "2026-11-24", "minutes": "3.00"},
    ]
    merged = times.merge(existing, new, "run_id")
    assert [(r["run_id"], r["minutes"]) for r in merged] == [
        ("gone", "5.00"),
        ("a2", "3.00"),
        ("a1", "2.00"),
    ]


def test_merge_sorts_by_date_then_key() -> None:
    new = [
        {"call_id": "b", "date": "2026-11-25"},
        {"call_id": "a", "date": "2026-11-25"},
        {"call_id": "z", "date": "2026-11-24"},
    ]
    assert [r["call_id"] for r in times.merge([], new, "call_id")] == ["z", "a", "b"]


def test_merge_does_not_change_its_arguments() -> None:
    existing = [{"run_id": "a1", "date": "2026-11-25"}]
    new = [{"run_id": "a1", "date": "2026-11-26"}]
    times.merge(existing, new, "run_id")
    assert existing == [{"run_id": "a1", "date": "2026-11-25"}]
    assert new == [{"run_id": "a1", "date": "2026-11-26"}]
