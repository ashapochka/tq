"""Tests of the trajectory condenser (``trajectory.condense``, design D5).

A transcript is built with the Lead-line helpers: an assistant line holds the calls and
text, a user line holds each result. A call's minutes are counted from the first record of
the stretch; the results here arrive in the same second as their calls.
"""

from datetime import datetime, timedelta
from pathlib import Path

from team_lib import trajectory
from team_support.lead_lines import START, Line, asst, ts, use
from team_support.transcript_files import text_block, write_jsonl


def answer(sec: float, call_id: str, text: str, *, error: bool = False) -> Line:
    block: dict[str, object] = {"type": "tool_result", "tool_use_id": call_id, "content": text}
    if error:
        block["is_error"] = True
    return {
        "type": "user",
        "timestamp": ts(sec),
        "message": {"role": "user", "content": [block]},
    }


def call(
    sec: float, call_id: str, name: str, result: str = "ok", **tool_input: object
) -> list[Line]:
    """A call and its result, both at second ``sec``."""
    return [asst(sec, use(call_id, name, **tool_input)), answer(sec, call_id, result)]


def condensed(
    tmp_path: Path,
    lines: list[Line],
    start: datetime | None = None,
    end: datetime | None = None,
) -> list[str]:
    path = tmp_path / "run.jsonl"
    write_jsonl(path, list(lines))
    return trajectory.condense(path, start, end)


def test_one_line_per_call_then_the_summary(tmp_path: Path) -> None:
    lines = [
        *call(0, "c1", "Read", "hello", file_path="/a.py"),
        *call(90, "c2", "Bash", "twelve chars", command="ls"),
    ]
    assert condensed(tmp_path, lines) == [
        "1 0.0 min Read /a.py 5 ok",
        "2 1.5 min Bash ls 12 ok",
        "Summary: 2 calls (Read 1, Bash 1), 0 repeats, 0 errors, 1.5 min",
    ]


def test_a_grep_target_is_its_pattern(tmp_path: Path) -> None:
    got = condensed(tmp_path, call(0, "c1", "Grep", "x", pattern="def foo"))
    assert got[0] == "1 0.0 min Grep def foo 1 ok"


def test_a_command_target_is_cut_to_80_characters(tmp_path: Path) -> None:
    got = condensed(tmp_path, call(0, "c1", "Bash", "x", command="y" * 100))
    assert got[0] == f"1 0.0 min Bash {'y' * 80} 1 ok"


def test_a_command_of_exactly_80_characters_is_kept_whole(tmp_path: Path) -> None:
    got = condensed(tmp_path, call(0, "c1", "Bash", "x", command="y" * 80))
    assert got[0] == f"1 0.0 min Bash {'y' * 80} 1 ok"


def test_a_newline_in_a_target_becomes_a_space(tmp_path: Path) -> None:
    got = condensed(tmp_path, call(0, "c1", "Bash", "x", command="echo a\nb"))
    assert got[0] == "1 0.0 min Bash echo a b 1 ok"


def test_the_same_tool_and_target_again_is_marked_repeat(tmp_path: Path) -> None:
    lines = [
        *call(0, "c1", "Read", "x", file_path="/a.py"),
        *call(60, "c2", "Read", "x", file_path="/b.py"),
        *call(120, "c3", "Edit", "x", file_path="/a.py"),
        *call(180, "c4", "Read", "x", file_path="/a.py"),
    ]
    got = condensed(tmp_path, lines)
    assert got == [
        "1 0.0 min Read /a.py 1 ok",
        "2 1.0 min Read /b.py 1 ok",
        "3 2.0 min Edit /a.py 1 ok",
        "4 3.0 min Read /a.py 1 ok repeat",
        "Summary: 4 calls (Read 3, Edit 1), 1 repeats, 0 errors, 3.0 min",
    ]


def test_a_grep_with_another_output_mode_is_not_a_repeat(tmp_path: Path) -> None:
    lines = [
        *call(0, "c1", "Grep", "x", pattern="foo", path="/src", output_mode="files_with_matches"),
        *call(60, "c2", "Grep", "x", pattern="foo", path="/src", output_mode="content"),
    ]
    got = condensed(tmp_path, lines)
    assert not got[1].endswith("repeat")
    assert got[-1].startswith("Summary: 2 calls (Grep 2), 0 repeats")


def test_a_read_with_another_offset_is_not_a_repeat(tmp_path: Path) -> None:
    lines = [
        *call(0, "c1", "Read", "x", file_path="/a.py", offset=0),
        *call(60, "c2", "Read", "x", file_path="/a.py", offset=2000),
    ]
    got = condensed(tmp_path, lines)
    assert not got[1].endswith("repeat")
    assert got[-1].startswith("Summary: 2 calls (Read 2), 0 repeats")


def test_two_reads_with_identical_input_are_a_repeat(tmp_path: Path) -> None:
    lines = [
        *call(0, "c1", "Read", "x", file_path="/a.py", offset=5),
        *call(60, "c2", "Read", "x", file_path="/a.py", offset=5),
    ]
    got = condensed(tmp_path, lines)
    assert got[1].endswith("ok repeat")
    assert got[-1].startswith("Summary: 2 calls (Read 2), 1 repeats")


def test_an_error_result_has_the_status_error(tmp_path: Path) -> None:
    lines = [
        asst(0, use("c1", "Bash", command="false")),
        answer(0, "c1", "boom", error=True),
        *call(30, "c2", "Bash", "fine", command="true"),
    ]
    assert condensed(tmp_path, lines) == [
        "1 0.0 min Bash false 4 error",
        "2 0.5 min Bash true 4 ok",
        "Summary: 2 calls (Bash 2), 0 repeats, 1 errors, 0.5 min",
    ]


def test_a_text_block_is_cut_at_200_characters_with_dots(tmp_path: Path) -> None:
    lines = [
        *call(0, "c1", "Read", "x", file_path="/a.py"),
        asst(10, text_block("t" * 250)),
        *call(20, "c2", "Read", "x", file_path="/b.py"),
    ]
    got = condensed(tmp_path, lines)
    assert got[:3] == [
        "1 0.0 min Read /a.py 1 ok",
        f"  > {'t' * 200}...",
        "2 0.3 min Read /b.py 1 ok",
    ]


def test_a_text_block_of_exactly_200_characters_is_kept_whole(tmp_path: Path) -> None:
    lines = [asst(0, text_block("t" * 200)), *call(5, "c1", "Read", "x", file_path="/a.py")]
    assert condensed(tmp_path, lines)[0] == f"  > {'t' * 200}"


def test_a_short_text_block_is_one_indented_line(tmp_path: Path) -> None:
    lines = [asst(0, text_block("I will read it")), *call(5, "c1", "Read", "x", file_path="/a.py")]
    assert condensed(tmp_path, lines)[:2] == ["  > I will read it", "1 0.1 min Read /a.py 1 ok"]


def test_a_lead_stretch_is_cut_by_start_and_end_both_included(tmp_path: Path) -> None:
    lines = [
        *call(0, "c1", "Read", "x", file_path="/before.py"),
        *call(60, "c2", "Read", "x", file_path="/first.py"),
        *call(120, "c3", "Read", "x", file_path="/last.py"),
        *call(180, "c4", "Read", "x", file_path="/after.py"),
    ]
    got = condensed(
        tmp_path, lines, start=START + timedelta(seconds=60), end=START + timedelta(seconds=120)
    )
    assert got == [
        "1 0.0 min Read /first.py 1 ok",
        "2 1.0 min Read /last.py 1 ok",
        "Summary: 2 calls (Read 2), 0 repeats, 0 errors, 1.0 min",
    ]


def test_a_result_after_the_end_is_still_paired_with_its_call(tmp_path: Path) -> None:
    lines = [
        *call(0, "c1", "Read", "x", file_path="/a.py"),
        asst(60, use("c2", "Read", file_path="/b.py")),
        answer(61, "c2", "boom!", error=True),
    ]
    got = condensed(tmp_path, lines, end=START + timedelta(seconds=60))
    assert got[1] == "2 1.0 min Read /b.py 5 error"


def test_text_in_a_user_line_is_not_printed(tmp_path: Path) -> None:
    typed = {
        "type": "user",
        "timestamp": ts(0),
        "message": {"role": "user", "content": [text_block("typed by the user")]},
    }
    got = condensed(tmp_path, [typed, *call(5, "c1", "Read", "x", file_path="/a.py")])
    assert not any(line.startswith("  > ") for line in got)


def test_a_tool_without_a_target_is_never_a_repeat(tmp_path: Path) -> None:
    lines = [*call(0, "c1", "Skill", "x"), *call(10, "c2", "Skill", "x")]
    got = condensed(tmp_path, lines)
    assert not any(line.endswith("repeat") for line in got)
    assert got[-1].startswith("Summary: 2 calls (Skill 2), 0 repeats")


def test_a_grep_target_is_the_pattern_and_the_path(tmp_path: Path) -> None:
    lines = [
        *call(0, "c1", "Grep", "x", pattern="def foo", path="/src"),
        *call(10, "c2", "Grep", "x", pattern="def foo", path="/tests"),
        *call(20, "c3", "Glob", "x", pattern="*.py", path="/src"),
        *call(30, "c4", "Grep", "x", pattern="def foo", path="/src"),
    ]
    assert condensed(tmp_path, lines)[:4] == [
        "1 0.0 min Grep def foo /src 1 ok",
        "2 0.2 min Grep def foo /tests 1 ok",
        "3 0.3 min Glob *.py /src 1 ok",
        "4 0.5 min Grep def foo /src 1 ok repeat",
    ]


def test_a_repeat_before_the_start_is_not_counted(tmp_path: Path) -> None:
    lines = [
        *call(0, "c1", "Read", "x", file_path="/a.py"),
        *call(60, "c2", "Read", "x", file_path="/a.py"),
    ]
    got = condensed(tmp_path, lines, start=START + timedelta(seconds=60))
    assert got[0] == "1 0.0 min Read /a.py 1 ok"
