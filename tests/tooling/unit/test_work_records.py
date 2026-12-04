"""Tests of ``team_lib.work``: the work records file ``docs/team/work-records.csv``.

A work record is the three-line block an agent ends its report with. The module
parses it, turns one agent run into a CSV row, keeps the file and groups the
runs per backlog item and agent. Reports here are synthetic.
"""

from pathlib import Path

import pytest

from team_lib import work
from team_lib.transcripts import RunUsage

HEADER = "run_id,date,change,agent,backlog,tasks,findings,files,record"

MALFORMED = work.WorkRecord(backlog=(), tasks=(), findings=(), status="malformed")

GOOD = """Done.

## Work record
- backlog: B-19, B-31
- tasks: 2.1, 2.2
- findings: F-01 major, F-02 minor, F-03 minor
"""


def run(
    run_id: str = "r1",
    report: str = GOOD,
    files: tuple[str, ...] = (),
    agent: str = "software-engineer",
    date: str = "2026-11-27",
) -> RunUsage:
    return RunUsage(run_id, date, "demo", agent, (), 0, report, files)


def record_row(
    run_id: str = "r1",
    date: str = "2026-11-27",
    agent: str = "software-engineer",
    backlog: str = "",
    tasks: str = "",
    findings: str = "",
    files: str = "",
    record: str = "yes",
) -> dict[str, str]:
    return {
        "run_id": run_id,
        "date": date,
        "change": "demo",
        "agent": agent,
        "backlog": backlog,
        "tasks": tasks,
        "findings": findings,
        "files": files,
        "record": record,
    }


def cost_row(run_id: str, cost_usd: str) -> dict[str, str]:
    return {"run_id": run_id, "cost_usd": cost_usd}


# parse_record


def test_parse_record_reads_a_well_formed_record() -> None:
    parsed = work.parse_record(GOOD)
    assert parsed == work.WorkRecord(
        backlog=("B-19", "B-31"),
        tasks=("2.1", "2.2"),
        findings=(("F-01", "major"), ("F-02", "minor"), ("F-03", "minor")),
        status="yes",
    )


def test_parse_record_reads_none_as_empty() -> None:
    report = "## Work record\n- backlog: none\n- tasks: none\n- findings: none\n"
    parsed = work.parse_record(report)
    assert parsed == work.WorkRecord(backlog=(), tasks=(), findings=(), status="yes")


def test_parse_record_accepts_a_missing_final_newline() -> None:
    report = "## Work record\n- backlog: B-1\n- tasks: 1.1\n- findings: none"
    parsed = work.parse_record(report)
    assert (parsed.status, parsed.backlog) == ("yes", ("B-1",))


@pytest.mark.parametrize("report", ["", "Just prose, no block.\n", "## Work\n- backlog: B-1\n"])
def test_parse_record_without_a_block_is_missing(report: str) -> None:
    parsed = work.parse_record(report)
    assert parsed == work.WorkRecord(backlog=(), tasks=(), findings=(), status="missing")


def test_parse_record_with_a_missing_line_is_malformed() -> None:
    report = "## Work record\n- backlog: B-1\n- findings: none\n"
    assert work.parse_record(report) == MALFORMED


def test_parse_record_with_an_unknown_key_is_malformed() -> None:
    report = "## Work record\n- backlog: B-1\n- tasks: 1.1\n- findings: none\n- files: a.py\n"
    assert work.parse_record(report) == MALFORMED


def test_parse_record_with_a_replaced_key_is_malformed() -> None:
    report = "## Work record\n- backlog: B-1\n- tasks: 1.1\n- notes: none\n"
    assert work.parse_record(report) == MALFORMED


def test_parse_record_with_text_after_the_block_is_malformed() -> None:
    assert work.parse_record(GOOD + "\nOne more thing.\n") == MALFORMED


def block(findings: str) -> str:
    return f"## Work record\n- backlog: B-1\n- tasks: 1.1\n- findings: {findings}\n"


@pytest.mark.parametrize(
    "findings",
    ["F-01", "F-01: major", "F-01 (major)", "F-01 major (high)", "D-07 crash"],
)
def test_parse_record_with_a_bad_finding_is_malformed(findings: str) -> None:
    assert work.parse_record(block(findings)) == MALFORMED


@pytest.mark.parametrize(
    ("findings", "expected"),
    [
        ("F1 minor", (("F1", "minor"),)),
        ("D-07 major", (("D-07", "major"),)),
        ("F-01 blocker, F-02 minor", (("F-01", "blocker"), ("F-02", "minor"))),
    ],
)
def test_parse_record_accepts_a_finding_id_and_severity(
    findings: str, expected: tuple[tuple[str, str], ...]
) -> None:
    parsed = work.parse_record(block(findings))
    assert (parsed.status, parsed.findings) == ("yes", expected)


@pytest.mark.parametrize("none", ["None", "NONE", "none"])
def test_parse_record_reads_none_in_any_case_as_empty(none: str) -> None:
    report = f"## Work record\n- backlog: {none}\n- tasks: {none}\n- findings: {none}\n"
    parsed = work.parse_record(report)
    assert parsed == work.WorkRecord(backlog=(), tasks=(), findings=(), status="yes")


@pytest.mark.parametrize("fence", ["```", "```text"])
def test_parse_record_reads_a_fenced_record(fence: str) -> None:
    report = f"Done.\n\n{fence}\n{GOOD.split(chr(10), 2)[2]}{fence}\n"
    assert work.parse_record(report) == work.parse_record(GOOD)
    assert work.parse_record(report).status == "yes"


def test_parse_record_ignores_a_blank_line_after_the_heading() -> None:
    report = "## Work record\n\n- backlog: B-1\n\n- tasks: 1.1\n- findings: F-01 major\n"
    parsed = work.parse_record(report)
    assert parsed.status == "yes"
    assert (parsed.backlog, parsed.findings) == (("B-1",), (("F-01", "major"),))


def items_block(backlog: str, tasks: str) -> str:
    return f"## Work record\n- backlog: {backlog}\n- tasks: {tasks}\n- findings: none\n"


@pytest.mark.parametrize(
    ("backlog", "tasks"),
    [
        ("B-30.", "1.1"),
        ("B-19 and B-31", "1.1"),
        ("B-30", "1.1 (partly)"),
        ("30", "1.1"),
        ("B-30", "one"),
        ("B-30", "1."),
    ],
)
def test_parse_record_with_a_bad_backlog_or_task_item_is_malformed(
    backlog: str, tasks: str
) -> None:
    assert work.parse_record(items_block(backlog, tasks)) == MALFORMED


def test_parse_record_accepts_whole_task_numbers_and_several_items() -> None:
    parsed = work.parse_record(items_block("B-19, B-31", "4.1, 2"))
    assert (parsed.status, parsed.backlog, parsed.tasks) == ("yes", ("B-19", "B-31"), ("4.1", "2"))


def test_a_colon_after_a_finding_id_does_not_crash_the_report() -> None:
    row = work.row_for(run(report=block("F-01: major")))
    assert row["record"] == "malformed"
    (group,) = work.by_item([{**row, "backlog": "B-1"}], [])
    assert group.findings == ()


# row_for


def test_row_for_writes_a_record_run() -> None:
    row = work.row_for(run(files=("scripts/a.py", "tests/b.py")))
    assert row == {
        "run_id": "r1",
        "date": "2026-11-27",
        "change": "demo",
        "agent": "software-engineer",
        "backlog": "B-19 B-31",
        "tasks": "2.1 2.2",
        "findings": "F-01:major F-02:minor F-03:minor",
        "files": "scripts/a.py tests/b.py",
        "record": "yes",
    }


def test_row_for_a_none_record_has_empty_lists() -> None:
    report = "## Work record\n- backlog: none\n- tasks: none\n- findings: none\n"
    row = work.row_for(run(report=report))
    assert (row["backlog"], row["tasks"], row["findings"], row["record"]) == ("", "", "", "yes")


def test_row_for_a_run_without_a_record_keeps_its_files() -> None:
    row = work.row_for(run(report="All done.", files=("a.py",)))
    assert (row["record"], row["backlog"], row["files"]) == ("missing", "", "a.py")


def test_row_for_a_malformed_record_keeps_its_files() -> None:
    report = "## Work record\n- backlog: B-1\n"
    row = work.row_for(run(report=report, files=("a.py", "b.py")))
    assert (row["record"], row["files"]) == ("malformed", "a.py b.py")


# merge


def test_merge_replaces_a_run_keeps_the_others_and_sorts() -> None:
    old = [
        record_row("b", "2026-11-02", tasks="1.1"),
        record_row("a", "2026-11-01"),
        record_row("gone", "2026-10-01"),
    ]
    new = [record_row("b", "2026-11-02", tasks="9.9"), record_row("c", "2026-11-02")]
    merged = work.merge(old, new)
    assert [r["run_id"] for r in merged] == ["gone", "a", "b", "c"]
    assert next(r for r in merged if r["run_id"] == "b")["tasks"] == "9.9"


def test_merge_sorts_a_date_tie_by_run_id() -> None:
    merged = work.merge([record_row("z"), record_row("m")], [record_row("a")])
    assert [r["run_id"] for r in merged] == ["a", "m", "z"]


# read_records and write_records


def test_read_records_of_a_missing_file_is_empty(tmp_path: Path) -> None:
    assert work.read_records(tmp_path / "work-records.csv") == []


def test_write_then_read_round_trips(tmp_path: Path) -> None:
    path = tmp_path / "work-records.csv"
    rows = [
        record_row("a", backlog="B-1 B-2", findings="F-01:major F-02:minor", files="x.py y.py"),
        record_row("b", record="missing"),
    ]
    work.write_records(path, rows)
    assert work.read_records(path) == rows


def test_write_records_writes_the_header_first(tmp_path: Path) -> None:
    path = tmp_path / "work-records.csv"
    work.write_records(path, [record_row("a")])
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == HEADER
    assert len(lines) == 2


def test_write_records_leaves_no_temporary_file(tmp_path: Path) -> None:
    work.write_records(tmp_path / "work-records.csv", [record_row("a")])
    assert [p.name for p in tmp_path.iterdir()] == ["work-records.csv"]


def test_read_records_rejects_a_wrong_header(tmp_path: Path) -> None:
    path = tmp_path / "work-records.csv"
    path.write_text("run_id,date,change\nr1,2026-11-27,demo\n", encoding="utf-8")
    with pytest.raises(ValueError, match=r"work-records\.csv"):
        work.read_records(path)


def test_read_records_rejects_a_short_row(tmp_path: Path) -> None:
    path = tmp_path / "work-records.csv"
    path.write_text(f"{HEADER}\nr1,2026-11-27,demo\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 2"):
        work.read_records(path)


def test_read_records_rejects_a_long_row(tmp_path: Path) -> None:
    path = tmp_path / "work-records.csv"
    path.write_text(f"{HEADER}\nr1,2026-11-27,demo,a,b,c,d,e,yes,extra\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 2"):
        work.read_records(path)


def test_read_records_names_the_expected_header_when_it_is_wrong(tmp_path: Path) -> None:
    path = tmp_path / "work-records.csv"
    path.write_text("run_id,date,change\nr1,2026-11-27,demo\n", encoding="utf-8")
    with pytest.raises(ValueError, match="header") as raised:
        work.read_records(path)
    assert HEADER in str(raised.value)


@pytest.mark.parametrize(
    "field",
    [
        {"findings": "F-01"},
        {"findings": "F-01 major"},
        {"record": "maybe"},
        {"backlog": "B-30."},
        {"tasks": "1.1 (partly)"},
    ],
)
def test_read_records_rejects_a_hand_edited_value(tmp_path: Path, field: dict[str, str]) -> None:
    path = tmp_path / "work-records.csv"
    work.write_records(path, [record_row("r1"), record_row("r2", **field)])
    with pytest.raises(ValueError, match=r"work-records\.csv.*line 3"):
        work.read_records(path)


def test_read_records_accepts_the_stored_form_of_every_value(tmp_path: Path) -> None:
    path = tmp_path / "work-records.csv"
    rows = [
        record_row("a", backlog="B-1 B-2", tasks="1.1 2", findings="F-01:major D-7:minor"),
        record_row("b", record="malformed"),
        record_row("c", record="missing"),
    ]
    work.write_records(path, rows)
    assert work.read_records(path) == rows


# by_item


def test_by_item_groups_per_item_and_agent_and_sums_cost() -> None:
    records = [
        record_row("r1", agent="code-reviewer", backlog="B-30", findings="F-01:major F-02:minor"),
        record_row(
            "r2", agent="code-reviewer", backlog="B-30", findings="F-01:minor", files="a.py"
        ),
        record_row("r3", agent="software-engineer", backlog="B-30", tasks="1.2 2.2", files="a b c"),
    ]
    ledger_rows = [cost_row("r1", "1.000000"), cost_row("r2", "0.800000"), cost_row("r3", "0.4")]
    groups = work.by_item(records, ledger_rows)
    assert [(g.item, g.agent, g.runs) for g in groups] == [
        ("B-30", "code-reviewer", 2),
        ("B-30", "software-engineer", 1),
    ]
    reviewer, engineer = groups
    assert reviewer.cost == pytest.approx(1.8)
    assert reviewer.findings == (("F-01", "major"), ("F-02", "minor"), ("F-01", "minor"))
    assert reviewer.tasks == ()
    assert reviewer.files == 1
    assert reviewer.run_ids == ("r1", "r2")
    assert engineer.cost == pytest.approx(0.4)
    assert engineer.tasks == ("1.2", "2.2")
    assert engineer.files == 3


def test_by_item_sums_the_ledger_rows_of_a_run_with_several_models() -> None:
    records = [record_row("r1", backlog="B-1")]
    ledger_rows = [cost_row("r1", "0.25"), cost_row("r1", "0.50"), cost_row("other", "9")]
    (group,) = work.by_item(records, ledger_rows)
    assert group.cost == pytest.approx(0.75)


def test_by_item_counts_a_run_in_each_of_its_items() -> None:
    records = [record_row("r1", backlog="B-19 B-31", tasks="2.1", findings="F-01:major")]
    groups = work.by_item(records, [cost_row("r1", "2.0")])
    assert [(g.item, g.runs, g.cost) for g in groups] == [("B-19", 1, 2.0), ("B-31", 1, 2.0)]
    assert all(g.run_ids == ("r1",) for g in groups)
    assert all(g.findings == (("F-01", "major"),) for g in groups)


def test_by_item_puts_runs_without_a_backlog_item_under_no_item() -> None:
    records = [
        record_row("r1", backlog="", record="yes"),
        record_row("r2", backlog="", record="missing", files="a b"),
        record_row("r3", backlog="", record="malformed"),
        record_row("r4", backlog="B-30"),
    ]
    ledger_rows = [cost_row(r, "1") for r in ("r1", "r2", "r3", "r4")]
    groups = work.by_item(records, ledger_rows)
    assert [g.item for g in groups] == ["B-30", "no item"]
    none = groups[1]
    assert (none.runs, none.cost, none.files) == (3, 3.0, 2)
    assert none.run_ids == ("r1", "r2", "r3")


def test_by_item_orders_items_then_agents() -> None:
    records = [
        record_row("r1", agent="qa-engineer", backlog="B-30"),
        record_row("r2", agent="code-reviewer", backlog="B-30"),
        record_row("r3", agent="qa-engineer", backlog="B-19"),
        record_row("r4", agent="qa-engineer", backlog=""),
    ]
    groups = work.by_item(records, [])
    assert [(g.item, g.agent) for g in groups] == [
        ("B-19", "qa-engineer"),
        ("B-30", "code-reviewer"),
        ("B-30", "qa-engineer"),
        ("no item", "qa-engineer"),
    ]


def test_by_item_adds_nothing_for_a_run_without_ledger_rows_or_price() -> None:
    records = [record_row("r1", backlog="B-1"), record_row("r2", backlog="B-1")]
    (group,) = work.by_item(records, [cost_row("r1", "")])
    assert (group.runs, group.cost) == (2, 0.0)
    assert group.unpriced  # r1's ledger row has no price; r2 has no row and adds nothing


def test_by_item_does_not_flag_a_group_whose_runs_have_no_ledger_rows() -> None:
    (group,) = work.by_item([record_row("r2", backlog="B-1")], [])
    assert (group.cost, group.unpriced) == (0.0, False)


def test_table_lines_show_a_dash_for_a_group_and_total_with_an_unpriced_ledger_row() -> None:
    records = [
        record_row("r1", agent="qa-engineer", backlog="B-1"),
        record_row("r2", agent="code-reviewer", backlog="B-2"),
    ]
    ledger_rows = [cost_row("r1", ""), cost_row("r2", "0.5")]
    lines = work.table_lines(records, ledger_rows, None)
    assert lines[2].startswith("| B-1 | qa-engineer | 1 | - |")
    assert lines[3].startswith("| B-2 | code-reviewer | 1 | 0.50 |")
    assert lines[4].startswith("\nTotal - over 2 runs")


def test_table_lines_show_a_dash_when_only_one_of_several_ledger_rows_is_unpriced() -> None:
    records = [record_row("r1", backlog="B-1")]
    lines = work.table_lines(records, [cost_row("r1", "0.25"), cost_row("r1", "")], None)
    assert lines[2].startswith("| B-1 | software-engineer | 1 | - |")
    assert lines[3] == "\nTotal - over 1 runs"


def test_table_lines_pluralise_the_runs_without_a_record() -> None:
    records = [record_row("r1", record="missing"), record_row("r2", record="malformed")]
    assert work.table_lines(records, [], None)[-1].endswith("; 2 runs without a record")


def test_by_item_of_nothing_is_empty() -> None:
    assert work.by_item([], [cost_row("r1", "1")]) == []
