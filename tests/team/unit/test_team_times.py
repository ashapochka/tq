"""Tests of the time records: agent run times and Lead call times (D1).

The records are derived from Claude Code transcripts, which here are synthetic.
"""

from collections.abc import Callable
from pathlib import Path

import pytest

from team_lib import kinds, times
from team_lib.csvfile import Row
from team_lib.times import lead_calls
from team_lib.transcripts import TranscriptFile
from team_support.transcript_files import (
    attached_notification,
    bash_call,
    call_result,
    notification,
    queued_notification,
    text_block,
    write_jsonl,
)

# The one script a command below runs (D6): the rules come from its name.
RULES = kinds.kind_rules({"gate command": "gates.py"})

DAY = "2026-11-25"
T0 = "2026-11-25T10:00:00.000Z"
BAD = "not-a-time"


def transcript(path: Path, records: list[object], extra: tuple[str, ...] = ()) -> TranscriptFile:
    write_jsonl(path, records, extra_lines=extra)
    return TranscriptFile(path, "s1", "lead", "session")


def at(clock: str, day: str = DAY) -> str:
    return f"{day}T{clock}Z"


def stamped(timestamp: str) -> dict[str, object]:
    """A transcript line of a run, with this timestamp (a time, or BAD)."""
    return {"type": "user", "timestamp": timestamp, "message": {}}


def agent_row(tmp_path: Path, records: list[object], extra: tuple[str, ...] = ()) -> Row | None:
    """The agent_time of a run (agent x, change c) whose transcript holds these records."""
    path = tmp_path / "agent-a1.jsonl"
    write_jsonl(path, records, extra_lines=extra)
    return times.agent_time(TranscriptFile(path, "a1", "x", "c"))


def background_row(
    tmp_path: Path, *after: dict[str, object], command: str = "openspec list"
) -> Row:
    """The row of a background call c1 at 10:00:00, its start result and these later lines."""
    file = transcript(
        tmp_path / "s1.jsonl",
        [
            bash_call("c1", at("10:00:00.000"), command, background=True),
            call_result("c1", at("10:00:00.200")),
            *after,
        ],
    )
    (row,) = lead_calls(file, RULES)
    return row


# --- headers -------------------------------------------------------------------


def test_the_headers_are_those_of_the_records() -> None:
    assert times.AGENT_TIMES_HEADER == [
        "run_id", "date", "change", "agent", "start", "end", "minutes",
    ]  # fmt: skip
    assert times.LEAD_CALLS_HEADER == [
        "call_id", "session", "date", "change", "kind", "start", "seconds", "mode",
    ]  # fmt: skip


# --- agent_time ----------------------------------------------------------------


def test_agent_time_runs_from_the_first_to_the_last_timestamp(tmp_path: Path) -> None:
    records = [
        {"type": "user", "message": {}},
        stamped(at("10:00:00.000")),
        {"type": "assistant", "timestamp": at("10:07:30.500"), "message": {}},
        stamped(at("10:30:00.000")),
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


def prompt(clock: str, content: object = "Next task: do it") -> dict[str, object]:
    """A user line that holds a prompt: a string, or a list of blocks, with no tool result."""
    return {"type": "user", "timestamp": at(clock), "message": {"content": content}}


def worked(clock: str) -> dict[str, object]:
    return {
        "type": "assistant",
        "timestamp": at(clock),
        "message": {"content": [text_block("working")]},
    }


def minutes_of(tmp_path: Path, records: list[object]) -> str:
    row = agent_row(tmp_path, records)
    assert row is not None
    return row["minutes"]


def test_agent_time_leaves_out_the_wait_before_a_resume_prompt(tmp_path: Path) -> None:
    records = [
        prompt("10:00:00.000", "the brief"),
        worked("10:01:00.000"),
        call_result("h1", at("10:02:00.000")),
        prompt("10:46:00.000", "The coordinator sent a message while you were working: go"),
        worked("10:52:00.000"),
    ]
    row = agent_row(tmp_path, records)
    assert row is not None
    assert (row["start"], row["end"], row["minutes"]) == (
        at("10:00:00.000"),
        at("10:52:00.000"),
        "8.00",
    )


def test_agent_time_leaves_out_every_wait_of_several_resumptions(tmp_path: Path) -> None:
    records = [
        prompt("10:00:00.000", "the brief"),
        worked("10:01:00.000"),
        call_result("h1", at("10:02:00.000")),
        prompt("10:46:00.000"),
        worked("10:52:00.000"),
        call_result("h2", at("10:53:00.000")),
        prompt("11:53:00.000"),
        worked("11:58:00.000"),
    ]
    assert minutes_of(tmp_path, records) == "14.00"


@pytest.mark.parametrize(
    "content",
    [
        pytest.param([{"type": "text", "text": "Next task: do it"}], id="text blocks"),
        pytest.param([], id="no blocks"),
    ],
)
def test_agent_time_takes_a_resume_prompt_of_blocks_like_a_string(
    tmp_path: Path, content: list[object]
) -> None:
    records = [
        prompt("10:00:00.000", "the brief"),
        worked("10:01:00.000"),
        call_result("h1", at("10:02:00.000")),
        prompt("10:46:00.000", content),
        worked("10:52:00.000"),
    ]
    assert minutes_of(tmp_path, records) == "8.00"


def test_agent_time_skips_a_bad_timestamp_when_it_finds_the_line_before_a_resume(
    tmp_path: Path,
) -> None:
    records = [
        prompt("10:00:00.000", "the brief"),
        worked("10:01:00.000"),
        call_result("h1", at("10:02:00.000")),
        stamped(BAD),
        prompt("10:46:00.000"),
        worked("10:52:00.000"),
    ]
    assert minutes_of(tmp_path, records) == "8.00"


@pytest.mark.parametrize(
    "content",
    [
        pytest.param("[SYSTEM NOTIFICATION: background task done]", id="string"),
        pytest.param(
            [{"type": "text", "text": "[SYSTEM NOTIFICATION: background task done]"}],
            id="text blocks",
        ),
    ],
)
def test_agent_time_counts_the_wait_before_a_system_notification(
    tmp_path: Path, content: object
) -> None:
    records = [
        prompt("10:00:00.000", "the brief"),
        worked("10:01:00.000"),
        call_result("h1", at("10:02:00.000")),
        prompt("10:30:00.000", content),
        worked("10:31:00.000"),
    ]
    assert minutes_of(tmp_path, records) == "31.00"


def test_agent_time_does_not_split_at_a_tool_result(tmp_path: Path) -> None:
    records = [
        prompt("10:00:00.000", "the brief"),
        worked("10:01:00.000"),
        call_result("h1", at("10:30:00.000")),
    ]
    assert minutes_of(tmp_path, records) == "30.00"


def test_agent_time_does_not_split_at_prompts_before_the_first_assistant_line(
    tmp_path: Path,
) -> None:
    records = [
        prompt("10:00:00.000", "the brief"),
        prompt("10:01:00.000", "a skill load"),
        worked("10:02:00.000"),
    ]
    assert minutes_of(tmp_path, records) == "2.00"


def test_agent_time_skips_a_line_whose_timestamp_is_not_a_time(tmp_path: Path) -> None:
    row = agent_row(
        tmp_path,
        [stamped(BAD), stamped(at("10:00:00.000")), stamped(at("10:30:00.000")), stamped(BAD)],
    )
    assert row is not None
    assert (row["start"], row["end"], row["minutes"]) == (
        at("10:00:00.000"),
        at("10:30:00.000"),
        "30.00",
    )


def test_agent_time_with_only_bad_timestamps_has_no_row(tmp_path: Path) -> None:
    assert agent_row(tmp_path, [stamped(BAD)]) is None


def test_agent_time_is_dated_by_the_utc_day_of_its_end(tmp_path: Path) -> None:
    row = agent_row(
        tmp_path,
        [stamped(at("23:30:00.000")), stamped(at("00:15:20.000", "2026-11-26"))],
    )
    assert row is not None
    assert (row["date"], row["minutes"]) == ("2026-11-26", "45.33")


def test_agent_time_of_one_timestamp_is_zero_minutes(tmp_path: Path) -> None:
    row = agent_row(tmp_path, [stamped(T0)])
    assert row is not None
    assert (row["start"], row["end"], row["minutes"]) == (T0, T0, "0.00")


def test_agent_time_without_a_timestamp_has_no_row(tmp_path: Path) -> None:
    assert agent_row(tmp_path, [{"type": "user", "message": {}}], extra=("{not json", "")) is None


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
    row = background_row(
        tmp_path, notification("c1", at("10:02:03.000")), command="uv run python scripts/gates.py"
    )
    assert (row["kind"], row["mode"], row["seconds"]) == ("gates", "background", "123.0")


@pytest.mark.parametrize("form", [queued_notification, attached_notification])
def test_a_background_call_ends_at_a_queued_notification_record(
    tmp_path: Path, form: Callable[[str, str], dict[str, object]]
) -> None:
    row = background_row(tmp_path, form("c1", at("10:00:45.000")))
    assert (row["mode"], row["seconds"]) == ("background", "45.0")


def test_the_first_line_that_holds_the_notification_sets_the_end(tmp_path: Path) -> None:
    row = background_row(
        tmp_path,
        queued_notification("c1", at("10:00:20.000")),
        notification("c1", at("10:00:50.000")),
        attached_notification("c1", at("10:01:30.000")),
    )
    assert row["seconds"] == "20.0"


def test_a_notification_line_without_a_timestamp_is_skipped(tmp_path: Path) -> None:
    untimed = queued_notification("c1", "")
    del untimed["timestamp"]
    row = background_row(tmp_path, untimed, notification("c1", at("10:00:30.000")))
    assert row["seconds"] == "30.0"


def test_a_notification_line_with_a_bad_timestamp_is_skipped(tmp_path: Path) -> None:
    row = background_row(
        tmp_path, queued_notification("c1", BAD), notification("c1", at("10:00:30.000"))
    )
    assert row["seconds"] == "30.0"


def test_a_background_call_with_only_a_bad_notification_has_empty_seconds(
    tmp_path: Path,
) -> None:
    row = background_row(tmp_path, notification("c1", BAD))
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
    row = background_row(tmp_path)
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
