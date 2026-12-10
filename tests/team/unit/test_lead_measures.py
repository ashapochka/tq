"""Tests of the Lead session measures (``agent_costs.py measures``).

The transcripts are small and hand-built, shaped as the definitions of the design (D6)
read them: assistant lines with ``tool_use`` and ``text`` blocks, user lines typed as a
string or carrying a ``tool_result`` list, and task notifications that contain
``<tool-use-id>ID</tool-use-id>``. Times are seconds after a fixed UTC start.
"""

import json
from datetime import timedelta
from pathlib import Path

import pytest

from team_lib import kinds, lead_measures, pricing
from team_lib.lead_measures import SessionMeasures
from team_support.lead_lines import (
    START,
    Line,
    agent_start,
    asst,
    bash_start,
    notified,
    result,
    said,
    ts,
    typed,
    use,
)
from team_support.transcript_files import priced_call, prices_file


def measure(*lines: Line) -> SessionMeasures:
    measures = lead_measures.measure_session("abcdef123456", list(lines))
    assert measures is not None
    return measures


# --- calls and reads --------------------------------------------------------------------


def test_a_call_is_counted_once_per_tool_use_id() -> None:
    line = asst(0, use("c1", "Read", file_path="/x"), use("c2", "Edit", file_path="/x"))
    measures = measure(line, line, asst(5, use("c3", "Grep", pattern="x")))
    assert (measures.calls, measures.reads) == (3, 2)


def test_a_session_without_an_assistant_line_has_no_measures() -> None:
    assert lead_measures.measure_session("s", [typed(0)]) is None


@pytest.mark.parametrize("name", ["Read", "Grep", "Glob", "mcp__codegraph__codegraph_explore"])
def test_these_tools_are_read_calls(name: str) -> None:
    assert lead_measures.is_read_call(name, {}) is True


@pytest.mark.parametrize("name", ["Edit", "Write", "Agent", "mcp__other__x"])
def test_other_tools_are_not_read_calls(name: str) -> None:
    assert lead_measures.is_read_call(name, {}) is False


@pytest.mark.parametrize(
    "command",
    [
        "cat a",
        "head -5 a",
        "tail a",
        "grep -n x a",
        "rg x",
        "ls -la",
        "find . -name x",
        "wc -l a",
        "read x",
        "sed -n 1,5p a",
        "git show HEAD",
        "git log",
        "git diff",
        "git status",
        "git ls-files",
        "git grep x",
        "cd /repo && cat a",
        "XDG_DATA_HOME=/x cat a",
        "rtk grep x",
        "cd /repo && FOO=1 rtk ls",
    ],
)
def test_these_bash_commands_are_read_calls(command: str) -> None:
    assert lead_measures.is_read_call("Bash", {"command": command}) is True


@pytest.mark.parametrize(
    "command", ["uv run pytest", "git commit -m x", "git push", "sed -i s/a/b/ f", "rm a", ""]
)
def test_other_bash_commands_are_not_read_calls(command: str) -> None:
    assert lead_measures.is_read_call("Bash", {"command": command}) is False


# --- waits ------------------------------------------------------------------------------


def test_a_gap_over_120_seconds_with_work_running_is_a_wait() -> None:
    measures = measure(*agent_start(0), asst(200, use("c1", "Read", file_path="/x")))
    assert measures.waits == 1
    assert measures.wait_minutes == pytest.approx(200 / 60)
    assert measures.longest_wait_minutes == pytest.approx(200 / 60)


def test_the_longest_wait_is_the_longest_gap() -> None:
    measures = measure(
        *agent_start(0),
        asst(150, use("c1", "Read", file_path="/x")),
        asst(450, use("c2", "Read", file_path="/x")),
    )
    assert measures.waits == 2
    assert measures.wait_minutes == pytest.approx(450 / 60)
    assert measures.longest_wait_minutes == pytest.approx(5.0)


def test_a_gap_with_no_work_running_is_no_wait() -> None:
    measures = measure(asst(0, use("c1", "Read", file_path="/x")), asst(500, use("c2", "Edit")))
    assert (measures.waits, measures.wait_minutes) == (0, 0.0)


def test_a_gap_of_exactly_120_seconds_is_no_wait() -> None:
    assert measure(*agent_start(0), asst(120, use("c1", "Read"))).waits == 0
    assert measure(*agent_start(0), asst(121, use("c1", "Read"))).waits == 1


def test_a_user_message_inside_the_gap_cancels_the_wait() -> None:
    measures = measure(*agent_start(0), typed(100), asst(300, use("c1", "Read")))
    assert measures.waits == 0


def test_a_tool_result_inside_the_gap_is_not_a_user_message() -> None:
    measures = measure(*agent_start(0), result(100, "zz", "ok"), asst(300, use("c1", "Read")))
    assert measures.waits == 1


def test_a_background_bash_run_is_work_until_its_notification() -> None:
    lines = [*bash_start(0, "uv run pytest"), asst(50, use("c1", "Read")), notified(60, "B1")]
    assert measure(*lines, asst(70, use("c2", "Read")), asst(300, use("c3", "Read"))).waits == 0
    assert measure(*lines[:-1], asst(300, use("c3", "Read"))).waits == 1


def test_work_ended_by_a_notification_is_not_running_afterwards() -> None:
    lines = [*agent_start(0), asst(50, use("c1", "Read")), notified(60, "A1")]
    measures = measure(*lines, asst(70, use("c2", "Read")), asst(300, use("c3", "Read")))
    assert measures.waits == 0


def test_work_ended_by_a_stop_is_not_running_afterwards() -> None:
    stop = result(60, "S1", "Successfully stopped task: bt1")
    lines = [*bash_start(0, "uv run pytest"), asst(50, use("S1", "TaskStop", task_id="bt1")), stop]
    measures = measure(*lines, asst(70, use("c2", "Read")), asst(300, use("c3", "Read")))
    assert measures.waits == 0


def test_an_agent_stopped_by_its_agent_id_ends_its_work() -> None:
    stop = result(60, "S1", "Successfully stopped task: ag1")
    lines = [*agent_start(0), asst(50, use("S1", "TaskStop", task_id="ag1")), stop]
    measures = measure(*lines, asst(70, use("c2", "Read")), asst(300, use("c3", "Read")))
    assert measures.waits == 0


@pytest.mark.parametrize("kind", ["agent", "bash"])
def test_work_with_no_end_runs_to_the_last_timestamp(kind: str) -> None:
    start = agent_start(0) if kind == "agent" else bash_start(0, "uv run pytest")
    measures = measure(*start, asst(50, use("c1", "Read")), asst(300, use("c2", "Read")))
    assert measures.waits == 1


def test_a_sleep_timer_and_the_watchdog_are_not_work() -> None:
    lines = [
        *bash_start(0, "sleep 600", "T1", "tt1"),
        *bash_start(2, "uv run python scripts/notify.py watch", "W1", "wt1"),
    ]
    assert measure(*lines, asst(400, use("c1", "Read"))).waits == 0


def test_a_foreground_or_failed_agent_is_work_only_until_its_result() -> None:
    lines = [asst(0, use("A1", "Agent", prompt="x")), result(1, "A1", "done"), said(2)]
    assert measure(*lines, asst(300, use("c1", "Read"))).waits == 0


def test_a_background_bash_start_that_failed_is_work_only_until_its_result() -> None:
    call = use("B1", "Bash", command="uv run pytest", run_in_background=True)
    lines = [asst(0, call), result(1, "B1", "error: could not start"), said(2)]
    assert measure(*lines, asst(300, use("c1", "Read"))).waits == 0


def test_a_foreground_bash_call_is_not_work_for_a_wait() -> None:
    # Mutation: lead_work.py background_start, drop the run_in_background check.
    lines = [asst(0, use("F1", "Bash", command="uv run pytest")), result(200, "F1", "ok")]
    assert measure(*lines, asst(201, use("c1", "Read"))).waits == 0


# --- malformed lines and the start ------------------------------------------------------


def test_malformed_lines_are_skipped_not_raised() -> None:
    bad = asst(
        1,
        {"type": "tool_use", "name": "Read", "input": {}},
        {"type": "tool_use", "id": "m1", "input": {}},
        {"type": "tool_use", "id": "m2", "name": "Read", "input": "not an object"},
        use("ok1", "Read", file_path="/x"),
    )
    string_message: Line = {"type": "assistant", "timestamp": ts(2), "message": "plain text"}
    open_start = asst(0, use("A9", "Agent", prompt="x"))
    unhashable_id = result(3, "x", "y")
    unhashable_id["message"]["content"][0]["tool_use_id"] = ["x"]  # type: ignore[index]  # a malformed block
    measures = measure(asst(0, use("ok2", "Edit")), open_start, bad, string_message, unhashable_id)
    # The open Agent start is a well-formed call and counts; only the malformed blocks are skipped.
    assert (measures.calls, measures.reads) == (3, 1)


def test_the_start_is_the_first_line_of_the_session() -> None:
    measures = measure(typed(0), asst(30, use("c1", "Read")))
    assert measures.start == START


def test_sessions_are_ordered_by_their_first_line(tmp_path: Path) -> None:
    day = START + timedelta(days=1)
    write(tmp_path, "typed_first", [typed(2 * 86_400), asst(2 * 86_400 + 5, use("c1", "Read"))])
    write(tmp_path, "asst_first", [asst(0, use("c2", "Read"), base=day)])
    rows = lead_measures.select_sessions(tmp_path, None, None)
    assert [r.session_id for r in rows] == ["asst_first", "typed_first"]
    write(tmp_path, "typed_early", [typed(0), asst(3 * 86_400, use("c3", "Read"))])
    rows = lead_measures.select_sessions(tmp_path, None, None)
    assert rows[0].session_id == "typed_early"


# --- silent stretches -------------------------------------------------------------------


def test_text_lines_over_300_seconds_apart_are_a_silent_stretch() -> None:
    measures = measure(*agent_start(0), said(5), asst(100, use("c1", "Read")), said(400))
    assert measures.silent == 1
    assert measures.longest_silent_minutes == pytest.approx(395 / 60)


def test_a_gap_of_exactly_300_seconds_is_not_a_silent_stretch() -> None:
    assert measure(*agent_start(0), said(5), said(305)).silent == 0
    assert measure(*agent_start(0), said(5), said(306)).silent == 1


def test_text_lines_far_apart_with_no_work_running_are_no_silent_stretch() -> None:
    assert measure(said(0), said(400)).silent == 0


def test_a_user_message_inside_the_gap_cancels_the_silent_stretch() -> None:
    assert measure(*agent_start(0), said(5), typed(100), said(400)).silent == 0


# --- stale timers -----------------------------------------------------------------------


def test_a_timer_that_ends_by_itself_with_no_work_running_is_stale() -> None:
    lines = [*bash_start(0, "sleep 60", "T1", "tt1"), notified(60, "T1")]
    assert measure(*lines).stale_timers == 1


def test_a_timer_that_ends_while_work_runs_is_not_stale() -> None:
    lines = [*agent_start(0), *bash_start(2, "sleep 60", "T1", "tt1"), notified(62, "T1")]
    assert measure(*lines).stale_timers == 0


def test_a_stopped_timer_is_not_stale() -> None:
    stop = result(30, "S1", "Successfully stopped task: tt1")
    lines = [*bash_start(0, "sleep 60", "T1", "tt1"), asst(20, use("S1", "TaskStop")), stop]
    assert measure(*lines).stale_timers == 0


# --- reading the files ------------------------------------------------------------------


def write(folder: Path, name: str, lines: list[Line]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    text = "\n".join(json.dumps(line) for line in lines) + "\n"
    (folder / f"{name}.jsonl").write_text(text, encoding="utf-8")


def test_read_lines_skips_what_has_no_readable_timestamp(tmp_path: Path) -> None:
    good = asst(0, use("c1", "Read"))
    raw = "\n".join(
        [
            "{not json",
            "[1, 2]",
            json.dumps({"type": "assistant"}),
            json.dumps({"type": "assistant", "timestamp": "yesterday"}),
            json.dumps(good),
            "",
        ]
    )
    path = tmp_path / "s.jsonl"
    path.write_text(raw, encoding="utf-8")
    assert lead_measures.read_lines(path) == [good]


def test_read_lines_of_an_unreadable_file_is_empty(tmp_path: Path) -> None:
    assert lead_measures.read_lines(tmp_path / "gone.jsonl") == []


def test_select_sessions_orders_by_start_and_leaves_out_subagents(tmp_path: Path) -> None:
    write(tmp_path, "late", [asst(0, use("c1", "Read"), base=START + timedelta(days=1))])
    write(tmp_path, "early", [asst(0, use("c1", "Read"))])
    write(tmp_path / "early" / "subagents", "agent-a1", [asst(0, use("c2", "Read"))])
    rows = lead_measures.select_sessions(tmp_path, None, None)
    assert [r.session_id for r in rows] == ["early", "late"]
    assert [r.calls for r in rows] == [1, 1]


def test_since_keeps_a_session_with_an_assistant_line_on_or_after_it_and_measures_it_whole(
    tmp_path: Path,
) -> None:
    next_day = START + timedelta(days=1)
    write(tmp_path, "old", [asst(0, use("c1", "Read"))])
    write(tmp_path, "span", [asst(0, use("c2", "Read")), asst(0, use("c3", "Edit"), base=next_day)])
    rows = lead_measures.select_sessions(tmp_path, "2026-12-02", None)
    assert [(r.session_id, r.calls) for r in rows] == [("span", 2)]


def test_a_session_with_only_a_user_line_in_the_window_is_not_kept(tmp_path: Path) -> None:
    write(tmp_path, "s", [asst(0, use("c1", "Read")), typed(86_400)])
    assert lead_measures.select_sessions(tmp_path, "2026-12-02", None) == []


def test_session_keeps_the_one_whose_id_equals_it(tmp_path: Path) -> None:
    write(tmp_path, "abc", [asst(0, use("c1", "Read"))])
    write(tmp_path, "abcd", [asst(0, use("c1", "Read"))])
    assert [r.session_id for r in lead_measures.select_sessions(tmp_path, None, "abc")] == ["abc"]
    assert lead_measures.select_sessions(tmp_path, None, "nope") == []


def test_a_transcript_without_an_assistant_line_is_left_out_of_the_sessions(
    tmp_path: Path,
) -> None:
    write(tmp_path, "quiet", [typed(0)])
    write(tmp_path, "busy", [asst(0, use("c1", "Read"))])
    rows = lead_measures.select_sessions(tmp_path, None, None)
    assert [r.session_id for r in rows] == ["busy"]


def test_a_missing_folder_gives_no_sessions(tmp_path: Path) -> None:
    assert lead_measures.select_sessions(tmp_path / "none", None, None) == []


# --- the table --------------------------------------------------------------------------


def measures_row(**fields: object) -> SessionMeasures:
    base: dict[str, object] = {
        "session_id": "abcdef123456",
        "start": START,
        "calls": 2,
        "reads": 1,
        "waits": 3,
        "wait_minutes": 7.5,
        "longest_wait_minutes": 4.0,
        "silent": 1,
        "longest_silent_minutes": 6.5,
        "stale_timers": 2,
    }
    return SessionMeasures(**{**base, **fields})  # type: ignore[arg-type]  # a dict of fields


HEADER = (
    "| Session | Start | Calls | Read % | Waits | Wait min | Longest wait min "
    "| Silent >5 min | Longest silent min | Stale timers |"
)


def test_the_table_has_its_header_a_row_and_the_total_line() -> None:
    lines = lead_measures.format_table([measures_row()]).splitlines()
    assert lines[0] == HEADER
    assert lines[1] == "|---|---|---|---|---|---|---|---|---|---|"
    assert lines[2] == "| abcdef12 | 2026-12-01 10:00 | 2 | 50 | 3 | 7.5 | 4.0 | 1 | 6.5 | 2 |"
    assert lines[3] == ""
    assert lines[4] == (
        "Total: 1 sessions, 2 calls, 50% read or search, 3 waits (7.5 min), "
        "1 silent stretches, 2 stale timers"
    )


def test_the_read_share_rounds_halves_up_and_is_zero_with_no_call() -> None:
    eighth = lead_measures.format_table([measures_row(calls=8, reads=1)])
    assert "| 8 | 13 |" in eighth
    assert "13% read or search" in eighth
    none = lead_measures.format_table([measures_row(calls=0, reads=0)])
    assert "| 0 | 0 |" in none
    assert "0% read or search" in none


def test_the_total_sums_the_rows() -> None:
    rows = [
        measures_row(calls=4, reads=1, waits=1, wait_minutes=1.0, silent=0, stale_timers=0),
        measures_row(
            session_id="zzzzzzzz9", calls=4, reads=2, waits=2, wait_minutes=2.5, silent=3,
            stale_timers=1,
        ),
    ]  # fmt: skip
    total = lead_measures.format_table(rows).splitlines()[-1]
    assert total == (
        "Total: 2 sessions, 8 calls, 38% read or search, 3 waits (3.5 min), "
        "3 silent stretches, 1 stale timers"
    )


def test_a_report_prints_the_table_and_returns_0(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write(tmp_path, "abcdef123456", [asst(0, use("c1", "Read"), use("c2", "Edit"))])
    assert lead_measures.print_report(tmp_path, None, None, {}, ()) == 0
    out = capsys.readouterr().out
    assert out.splitlines()[0] == HEADER
    assert "| abcdef12 | 2026-12-01 10:00 | 2 | 50 | 0 | 0.0 | 0.0 | 0 | 0.0 | 0 |" in out
    assert "Total: 1 sessions, 2 calls, 50% read or search, 0 waits (0.0 min)," in out


@pytest.mark.parametrize("case", ["empty window", "unknown session", "missing folder"])
def test_a_report_with_no_session_says_so_and_returns_0(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], case: str
) -> None:
    write(tmp_path, "s1", [asst(0, use("c1", "Read"))])
    folder, since, session = tmp_path, None, None
    if case == "empty window":
        since = "2027-01-01"
    elif case == "unknown session":
        session = "nope"
    else:
        folder = tmp_path / "none"
    assert lead_measures.print_report(folder, since, session, {}, ()) == 0
    assert capsys.readouterr().out.strip() == "No Lead session in the window."


# --- the cost of one change in a session -------------------------------------------------


def _write_session(project: Path, lines: list[dict[str, object]]) -> None:
    (project / "sess.jsonl").write_text("\n".join(json.dumps(x) for x in lines), encoding="utf-8")


def _session_of_two_changes(project: Path) -> None:
    _write_session(
        project,
        [
            priced_call("m1", "[alpha] explore", 1_000_000),
            priced_call("m2", "[beta] explore", 3_000_000),
            priced_call("m3", "[alpha] build", 1_000_000),
        ],
    )


def _change_cost(project: Path, session: str, change: str) -> tuple[float, int, int] | None:
    prices = pricing.load_prices(prices_file(project))
    rules = kinds.kind_rules({"workflow tasks": "steps.py"})
    return lead_measures.change_cost(project, session, change, prices, rules)


def test_change_cost_sums_only_the_rows_of_the_named_change(tmp_path: Path) -> None:
    _session_of_two_changes(tmp_path)
    assert _change_cost(tmp_path, "sess", "alpha") == (pytest.approx(8.0), 0, 1)
    assert _change_cost(tmp_path, "sess", "beta") == (pytest.approx(12.0), 0, 1)


def test_change_cost_of_a_change_without_a_row_is_zero(tmp_path: Path) -> None:
    _session_of_two_changes(tmp_path)
    assert _change_cost(tmp_path, "sess", "gamma") == (0.0, 0, 0)


def test_change_cost_counts_an_unpriced_row_as_zero_and_reports_it(tmp_path: Path) -> None:
    _write_session(
        tmp_path,
        [
            priced_call("m1", "[alpha] explore", 1_000_000, model="mystery"),
            priced_call("m2", "[beta] explore", 3_000_000),
        ],
    )
    assert _change_cost(tmp_path, "sess", "alpha") == (0.0, 1, 1)
    assert _change_cost(tmp_path, "sess", "beta") == (pytest.approx(12.0), 0, 1)


def test_change_cost_of_a_missing_transcript_is_none(tmp_path: Path) -> None:
    assert _change_cost(tmp_path, "gone", "alpha") is None
