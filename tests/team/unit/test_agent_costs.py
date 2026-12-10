"""Tests of the agent cost script and its helper modules.

The script reads the run transcripts Claude Code stores under
``~/.claude/projects/<slug>/``, prices each API response from
``docs/team/prices.json`` and keeps one ledger row per run and model. The
transcripts here are synthetic: shaped like the real records (an ``assistant``
line with ``message.id``, ``message.model``, ``message.usage``, ``effort`` and
``timestamp``; the same response repeated once per content block) with
invented numbers.
"""

import csv
import json
from pathlib import Path

import pytest

import agent_costs as script
import agent_kpis
from team_lib import csvfile, ledger, pricing, records, times, transcripts, unread, work
from team_lib.kpi_measure import show
from team_support.lead_lines import use
from team_support.transcript_files import (
    REPO,
    add_headless,
    add_session,
    add_subagent,
    add_workflow_agent,
    bash_call,
    call_result,
    priced_call,
    prices_file,
    project,
    response,
    stamp,
    text_block,
    tool_block,
    with_block,
    write_jsonl,
)

SAMPLE_PROFILE = """\
## Scripts

- gate command: `uv run python scripts/gates.py`
- QA runner: `scripts/qa/probe.py`
- review diff: `scripts/show_diff.py`
- workflow tasks: `scripts/wf.py`
- agent costs and work: `scripts/team/costs.py`
"""

# --- transcripts ---------------------------------------------------------------


def test_a_broken_map_ends_in_a_parser_error_not_a_traceback(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    message = 'STRUCTURE.md: the key "run records" names no path'

    def broken(*args: object, **kwargs: object) -> Path:
        raise ValueError(message)

    monkeypatch.setattr(records, "map_path", broken)
    monkeypatch.setattr("sys.argv", ["scripts/team/agent_costs.py"])
    with pytest.raises(SystemExit) as exited:
        script.main(["report"])
    assert exited.value.code == 2
    err = capsys.readouterr().err
    assert err.splitlines()[-1] == f"agent_costs.py: error: {message}"
    assert "Traceback" not in err


def test_the_project_folder_replaces_every_non_alphanumeric_character(tmp_path: Path) -> None:
    assert (
        transcripts.project_dir(REPO, tmp_path)
        == tmp_path / ".claude" / "projects" / "-work-my-repo"
    )


@pytest.mark.parametrize(
    ("description", "change"),
    [
        ("[add-x] code review", "add-x"),
        ("[fix-2] qa", "fix-2"),
        ("code review", "adhoc"),
        ("[Bad Name] x", "adhoc"),
    ],
)
def test_the_change_comes_from_the_description_prefix(description: str, change: str) -> None:
    assert transcripts.change_of(description) == change


def test_runs_reads_subagents_and_sessions(tmp_path: Path) -> None:
    add_subagent(
        tmp_path,
        "s1",
        "a1",
        {"agentType": "code-reviewer", "description": "[add-x] review"},
        [response("m1", inp=10, day="2026-11-24")],
    )
    add_session(tmp_path, "s1", [response("m2", out=5)])
    runs = {r.run_id: r for r in transcripts.runs(project(tmp_path), REPO)}
    assert sorted(runs) == ["a1", "s1"]
    assert (runs["a1"].agent, runs["a1"].change, runs["a1"].date) == (
        "code-reviewer",
        "add-x",
        "2026-11-24",
    )
    assert (runs["s1"].agent, runs["s1"].change) == ("lead", "session")


def test_a_response_repeated_per_content_block_counts_once(tmp_path: Path) -> None:
    add_session(tmp_path, "s1", [response("m1", out=7)] * 3 + [response("m2", out=1)])
    (run,) = transcripts.runs(project(tmp_path), REPO)
    assert [m.output for m in run.messages] == [7, 1]


def test_unreadable_and_other_lines_are_skipped_and_counted(tmp_path: Path) -> None:
    records = [
        {"type": "user", "message": {}},
        response("m1", inp=3),
        response("s", model="<synthetic>"),
    ]
    no_usage = json.dumps({"type": "assistant", "message": {"model": "big"}})
    null_model = json.dumps({"type": "assistant", "message": {"model": None, "usage": {}}})
    lines = ("{not json", "", "[1]", no_usage, null_model)
    write_jsonl(project(tmp_path) / "s1.jsonl", records, extra_lines=lines)
    (run,) = transcripts.runs(project(tmp_path), REPO)
    assert [m.input for m in run.messages] == [3]
    assert run.skipped == 4


def test_a_transcript_that_vanishes_is_skipped_and_counted(tmp_path: Path) -> None:
    gone = tmp_path / "gone.jsonl"
    run = transcripts.read_run(gone, "x", "lead", "session", REPO)
    assert (run.messages, run.skipped) == ((), 1)


def test_a_run_is_dated_by_its_last_response_in_utc(tmp_path: Path) -> None:
    add_session(
        tmp_path, "s1", [response("m1", day="2026-11-24"), response("m2", day="2026-11-26")]
    )
    (run,) = transcripts.runs(project(tmp_path), REPO)
    assert run.date == "2026-11-26"


def test_a_subagent_without_meta_is_still_read(tmp_path: Path) -> None:
    write_jsonl(project(tmp_path) / "s1" / "subagents" / "agent-a9.jsonl", [response("m1")])
    (run,) = transcripts.runs(project(tmp_path), REPO)
    assert (run.run_id, run.agent, run.change) == ("a9", "unknown", "adhoc")


def test_usage_fields_are_read(tmp_path: Path) -> None:
    add_session(tmp_path, "s1", [response("m1", inp=1, out=2, read=3, w5=4, w1=5, web=6)])
    (run,) = transcripts.runs(project(tmp_path), REPO)
    usage = run.messages[0]
    fields = (
        usage.input,
        usage.output,
        usage.cache_read,
        usage.cache_write_5m,
        usage.cache_write_1h,
    )
    assert (*fields, usage.web_searches, usage.prompt) == (1, 2, 3, 4, 5, 6, 13)


def test_cache_writes_without_a_split_count_as_five_minute_writes(tmp_path: Path) -> None:
    record = response("m1")
    usage = record["message"]["usage"]
    del usage["cache_creation"]  # older records have only the total
    usage["cache_creation_input_tokens"] = 9
    add_session(tmp_path, "s1", [record])
    (run,) = transcripts.runs(project(tmp_path), REPO)
    assert (run.messages[0].cache_write_5m, run.messages[0].cache_write_1h) == (9, 0)


def read_records(tmp_path: Path, records: list[object]) -> transcripts.RunUsage:
    """Read a synthetic subagent transcript; the repository root is REPO."""
    path = tmp_path / "agent-a1.jsonl"
    write_jsonl(path, records)
    return transcripts.read_run(path, "a1", "qa", "c", REPO)


def test_the_report_is_the_last_subagent_handback_message(tmp_path: Path) -> None:
    run = read_records(
        tmp_path,
        [
            with_block("m1", tool_block("SubagentHandback", message="first draft")),
            with_block("m2", text_block("thinking aloud")),
            with_block("m3", tool_block("SubagentHandback", message="final report")),
        ],
    )
    assert run.report == "final report"


def test_a_handback_wins_over_assistant_text_written_after_it(tmp_path: Path) -> None:
    run = read_records(
        tmp_path,
        [
            with_block("m1", tool_block("SubagentHandback", message="the report")),
            with_block("m2", text_block("a closing remark")),
        ],
    )
    assert run.report == "the report"


def test_without_a_handback_the_report_is_the_last_assistant_text(tmp_path: Path) -> None:
    run = read_records(
        tmp_path,
        [
            with_block("m1", text_block("early words")),
            with_block("m2", tool_block("Read", file_path="/work/my_repo/a.py")),
            with_block("m3", text_block("the last words")),
        ],
    )
    assert run.report == "the last words"


def test_a_run_with_no_handback_and_no_text_has_an_empty_report(tmp_path: Path) -> None:
    run = read_records(tmp_path, [with_block("m1", tool_block("Read", file_path="/x"))])
    assert (run.report, run.files) == ("", ())


def test_files_are_the_repository_relative_written_paths_deduplicated_and_sorted(
    tmp_path: Path,
) -> None:
    run = read_records(
        tmp_path,
        [
            with_block("m1", tool_block("Write", file_path="/work/my_repo/tests/b.py", content="")),
            with_block("m1", tool_block("Edit", file_path="/work/my_repo/src/a.py")),
            with_block("m2", tool_block("NotebookEdit", file_path="/work/my_repo/nb/n.ipynb")),
            with_block("m3", tool_block("Edit", file_path="/work/my_repo/tests/b.py")),
            with_block("m4", tool_block("Read", file_path="/work/my_repo/read_only.py")),
        ],
    )
    assert run.files == ("nb/n.ipynb", "src/a.py", "tests/b.py")


def test_files_outside_the_repository_are_left_out(tmp_path: Path) -> None:
    run = read_records(
        tmp_path,
        [
            with_block("m1", tool_block("Write", file_path="/tmp/scratch/notes.md")),
            with_block("m2", tool_block("Write", file_path="/work/my_repo2/x.py")),
            with_block("m3", tool_block("Write", file_path="/work/my_repo/inside.py")),
        ],
    )
    assert run.files == ("inside.py",)


@pytest.mark.parametrize(
    "bad",
    [
        {"type": "tool_use", "name": "Write", "input": {}},
        {"type": "tool_use", "name": "Write", "input": "not a dict"},
        {"type": "tool_use", "name": "Write", "input": {"file_path": 7}},
        {"type": "tool_use", "name": "SubagentHandback", "input": {}},
    ],
)
def test_a_malformed_tool_block_is_skipped_and_counted(
    tmp_path: Path, bad: dict[str, object]
) -> None:
    run = read_records(
        tmp_path,
        [
            with_block("m1", bad),
            with_block("m2", tool_block("Write", file_path="/work/my_repo/ok.py")),
        ],
    )
    assert run.files == ("ok.py",)
    assert run.report == ""
    assert run.skipped == 1
    assert [m.output for m in run.messages] == [1, 1]  # both responses' usage still counted


# --- pricing -------------------------------------------------------------------


def usage(model: str = "big", **tokens: int) -> transcripts.MessageUsage:
    base = dict.fromkeys(
        ("input", "output", "cache_read", "cache_write_5m", "cache_write_1h", "web_searches"), 0
    )
    return transcripts.MessageUsage(model=model, effort="high", **{**base, **tokens})


@pytest.mark.parametrize(
    ("tokens", "expected"),
    [
        ({"input": 1_000_000}, 4.0),
        ({"output": 1_000_000}, 20.0),
        ({"cache_read": 1_000_000}, 0.2),
        ({"cache_write_5m": 1_000_000}, 5.0),
        ({"cache_write_1h": 1_000_000}, 8.0),
        ({"web_searches": 3}, 0.0),
    ],
)
def test_each_usage_column_has_its_price(
    tmp_path: Path, tokens: dict[str, int], expected: float
) -> None:
    prices = pricing.load_prices(prices_file(tmp_path))
    assert pricing.cost(usage(**tokens), prices) == pytest.approx(expected)


@pytest.mark.parametrize(("prompt", "expected"), [(100_000, 0.1), (100_001, 1.00001)])
def test_the_long_prompt_tier_starts_above_its_threshold(
    tmp_path: Path, prompt: int, expected: float
) -> None:
    prices = pricing.load_prices(prices_file(tmp_path))
    assert pricing.cost(usage("small", input=prompt), prices) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("tokens", "expected"),
    [
        ({"cache_read": 100_000}, 0.01),
        ({"cache_read": 100_001}, 0.100001),
        ({"input": 50_000, "cache_write_5m": 50_001}, 1.00001),
    ],
)
def test_the_long_prompt_tier_counts_cached_tokens(
    tmp_path: Path, tokens: dict[str, int], expected: float
) -> None:
    prices = pricing.load_prices(prices_file(tmp_path))
    assert pricing.cost(usage("small", **tokens), prices) == pytest.approx(expected)


def test_an_unknown_model_has_no_price(tmp_path: Path) -> None:
    assert pricing.cost(usage("other", input=5), pricing.load_prices(prices_file(tmp_path))) is None


# --- ledger --------------------------------------------------------------------


def run_of(*messages: transcripts.MessageUsage, run_id: str = "a1") -> transcripts.RunUsage:
    return transcripts.RunUsage(
        run_id=run_id, date="2026-11-25", change="c", agent="qa", messages=messages, skipped=0
    )


def test_a_run_gives_one_row_per_model(tmp_path: Path) -> None:
    prices = pricing.load_prices(prices_file(tmp_path))
    run = run_of(usage(input=1_000_000), usage(output=1_000_000), usage("small", output=500_000))
    rows, unpriced = ledger.rows_for(run, prices)
    by_model = {r["model"]: r for r in rows}
    assert unpriced == set()
    assert (by_model["big"]["messages"], by_model["big"]["cost_usd"]) == ("2", "24.000000")
    assert (by_model["small"]["output"], by_model["small"]["cost_usd"]) == ("500000", "1.000000")
    assert list(rows[0]) == ledger.HEADER


def test_effort_is_the_single_value_or_mixed(tmp_path: Path) -> None:
    prices = pricing.load_prices(prices_file(tmp_path))
    mixed = transcripts.MessageUsage(**{**usage().__dict__, "effort": "xhigh"})
    assert ledger.rows_for(run_of(usage(), usage()), prices)[0][0]["effort"] == "high"
    assert ledger.rows_for(run_of(usage(), mixed), prices)[0][0]["effort"] == "mixed"


def test_an_unpriced_model_leaves_the_cost_empty(tmp_path: Path) -> None:
    rows, unpriced = ledger.rows_for(
        run_of(usage("other", input=1)), pricing.load_prices(prices_file(tmp_path))
    )
    assert (rows[0]["cost_usd"], unpriced) == ("", {"other"})


def row(run_id: str, model: str = "big", cost: str = "1.0", **fields: str) -> dict[str, str]:
    base = dict.fromkeys(ledger.HEADER, "0")
    return {
        **base,
        "run_id": run_id,
        "model": model,
        "cost_usd": cost,
        "date": "2026-11-25",
        **fields,
    }


def test_merge_replaces_by_key_and_keeps_the_rest() -> None:
    existing = [row("a1", cost="1.0"), row("gone", cost="5.0")]
    merged = ledger.merge(existing, [row("a1", cost="2.0"), row("a2")])
    assert [(r["run_id"], r["cost_usd"]) for r in merged] == [
        ("a1", "2.0"),
        ("a2", "1.0"),
        ("gone", "5.0"),
    ]


def test_the_ledger_round_trips(tmp_path: Path) -> None:
    path = tmp_path / "runs.csv"
    assert ledger.read_ledger(path) == []
    ledger.write_ledger(path, [row("a1")])
    assert path.read_text(encoding="utf-8").splitlines()[0] == ",".join(ledger.HEADER)
    assert ledger.read_ledger(path) == [row("a1")]


def test_summarize_groups_and_filters() -> None:
    rows = [
        row("a1", agent="qa", effort="high", change="c1", input="10", cost="1.5"),
        row("a2", agent="qa", effort="high", change="c1", output="5", cost="0.5"),
        row("a3", agent="qa", effort="high", change="c2", cost="", date="2026-11-20"),
    ]
    (group,) = ledger.summarize(ledger.select(rows, change="c1"))
    assert (group.agent, group.runs, group.tokens, group.cost, group.unpriced) == (
        "qa",
        2,
        15,
        2.0,
        0,
    )
    (late,) = ledger.summarize(ledger.select(rows, since="2026-11-21"))
    assert late.runs == 2
    (all_runs,) = ledger.summarize(rows)
    assert (all_runs.runs, all_runs.rows, all_runs.unpriced) == (3, 3, 1)


def test_a_malformed_ledger_row_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "runs.csv"
    ledger.write_ledger(path, [row("a1")])
    path.write_text(
        path.read_text(encoding="utf-8") + "a2,extra," + "x," * 20 + "\n", encoding="utf-8"
    )
    with pytest.raises(ValueError, match="line 3"):
        ledger.read_ledger(path)


def bad_ledger(path: Path, kind: str) -> None:
    """Write a ledger that a hand edit could leave behind."""
    ledger.write_ledger(path, [row("a1")])
    text = path.read_text(encoding="utf-8")
    if kind == "short row":
        text += "a2,2026-11-25\n"
    elif kind == "renamed column":
        text = text.replace("cost_usd", "cost", 1)
    elif kind == "bad number":
        ledger.write_ledger(path, [row("a1", input="seven")])
        text = path.read_text(encoding="utf-8")
    elif kind == "nul byte":
        text += "a3\0,x\n"
    path.write_text(text, encoding="utf-8")


@pytest.mark.parametrize("kind", ["short row", "renamed column", "bad number", "nul byte"])
def test_a_damaged_ledger_is_refused(tmp_path: Path, kind: str) -> None:
    path = tmp_path / "runs.csv"
    bad_ledger(path, kind)
    with pytest.raises(ValueError, match=r"runs\.csv"):
        ledger.read_ledger(path)


def test_writing_the_ledger_leaves_no_temporary_file(tmp_path: Path) -> None:
    path = tmp_path / "runs.csv"
    ledger.write_ledger(path, [row("a1")])
    assert sorted(p.name for p in tmp_path.iterdir()) == ["runs.csv"]


# --- the command ---------------------------------------------------------------


def defect_options(tmp_path: Path, log: str = "# Defects\n") -> list[str]:
    """Write a defect log and a profile; name them and the defects record in the harvest options."""
    (tmp_path / "DEFECTS.md").write_text(log, encoding="utf-8")
    return [
        "--defect-log", str(tmp_path / "DEFECTS.md"),
        "--defects", str(tmp_path / "defects.csv"),
        *profile_option(tmp_path),
    ]  # fmt: skip


def profile_option(tmp_path: Path) -> list[str]:
    """Write a sample profile and name it in the harvest options (``HarvestFiles.profile``)."""
    path = tmp_path / "profile.md"
    path.write_text(SAMPLE_PROFILE, encoding="utf-8")
    return ["--profile", str(path)]


def setup_home(tmp_path: Path) -> list[str]:
    add_subagent(
        tmp_path,
        "s1",
        "a1",
        {"agentType": "code-reviewer", "description": "[add-x] review"},
        [response("m1", inp=1_000_000)],
    )
    add_session(tmp_path, "s1", [response("m2", model="mystery", out=1)])
    return [
        "--repo", str(REPO), "--home", str(tmp_path),
        "--ledger", str(tmp_path / "runs.csv"), "--prices", str(prices_file(tmp_path)),
        "--records", str(tmp_path / "work.csv"),
        "--agent-times", str(tmp_path / "agent-times.csv"),
        "--lead-calls", str(tmp_path / "lead-calls.csv"),
        *defect_options(tmp_path),
    ]  # fmt: skip


def test_harvest_is_idempotent_and_warns_about_unpriced_models(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_home(tmp_path)
    assert script.main(["harvest", *args]) == 0
    first = (tmp_path / "runs.csv").read_text(encoding="utf-8")
    assert script.main(["harvest", *args]) == 0
    assert (tmp_path / "runs.csv").read_text(encoding="utf-8") == first
    out = capsys.readouterr().out
    assert "2 runs" in out
    assert "no price for: mystery" in out


def harvest_lines(args: list[str], capsys: pytest.CaptureFixture[str]) -> list[str]:
    assert script.main(["harvest", *args]) == 0
    return capsys.readouterr().out.splitlines()


def test_harvest_warns_about_a_workflow_agent_run(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_home(tmp_path)
    add_workflow_agent(tmp_path, "s1", "r2", "b2")
    add_workflow_agent(tmp_path, "s1", "r1", "b1")
    lines = harvest_lines(args, capsys)
    first = "s1/subagents/workflows/r1/agent-b1.jsonl"
    second = "s1/subagents/workflows/r2/agent-b2.jsonl"
    warnings = [line for line in lines if line.startswith("skipped (not read)")]
    assert warnings == [
        f"skipped (not read): {first} is a workflow agent run",
        f"skipped (not read): {second} is a workflow agent run",
    ]
    assert any(line.startswith("harvested 2 runs") for line in lines)
    summary = next(line for line in lines if line.startswith("copied "))
    assert lines.index(summary) < lines.index(warnings[0])
    assert lines.index(warnings[-1]) < lines.index("no price for: mystery")
    rows = ledger.read_ledger(tmp_path / "runs.csv")
    assert sorted(r["run_id"] for r in rows) == ["a1", "s1"]


def test_harvest_warns_about_a_headless_agent_session(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_home(tmp_path)
    add_headless(tmp_path, "h1")
    lines = harvest_lines(args, capsys)
    text = "counted as a Lead session: h1.jsonl is a headless agent session"
    warning = f"{text} (it has an agent-setting line)"
    assert warning in lines
    assert any(line.startswith("harvested 3 runs") for line in lines)
    summary = next(line for line in lines if line.startswith("copied "))
    assert lines.index(summary) < lines.index(warning)
    assert lines.index(warning) < lines.index("no price for: mystery")
    rows = ledger.read_ledger(tmp_path / "runs.csv")
    assert sorted(r["run_id"] for r in rows) == ["a1", "h1", "s1"]


def test_harvest_into_an_empty_folder_writes_each_run_record_with_its_header(
    tmp_path: Path,
) -> None:
    # Boundary guard (D6 d): a copy of the core starts with empty run records; the harvest
    # already writes each record it owns with its header (team_lib/harvest.py).
    home = tmp_path / "home"
    transcripts.project_dir(REPO, home).mkdir(parents=True)
    copy = tmp_path / "copy"
    copy.mkdir()
    (tmp_path / "DEFECTS.md").write_text("# Defects\n", encoding="utf-8")
    args = [
        "--repo", str(REPO), "--home", str(home), "--prices", str(prices_file(tmp_path)),
        "--ledger", str(copy / "agent-runs.csv"), "--records", str(copy / "work-records.csv"),
        "--agent-times", str(copy / "agent-times.csv"),
        "--lead-calls", str(copy / "lead-calls.csv"),
        "--defect-log", str(tmp_path / "DEFECTS.md"), "--defects", str(copy / "defects.csv"),
        *profile_option(tmp_path),
    ]  # fmt: skip
    assert script.main(["harvest", *args]) == 0
    headers = {
        "agent-runs.csv": ledger.HEADER,
        "work-records.csv": work.HEADER,
        "agent-times.csv": times.AGENT_TIMES_HEADER,
        "lead-calls.csv": times.LEAD_CALLS_HEADER,
        "defects.csv": ["id", "severity", "status", "escaped"],
    }
    for name, header in headers.items():
        with (copy / name).open(encoding="utf-8", newline="") as handle:
            assert next(csv.reader(handle)) == header, name


def test_harvest_on_a_normal_home_prints_no_such_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    lines = harvest_lines(setup_home(tmp_path), capsys)
    assert any(line.startswith("harvested 2 runs") for line in lines)
    assert not [line for line in lines if line.startswith(("skipped (not read)", "counted as"))]


def test_harvest_ignores_lines_that_are_not_json_in_the_headless_check(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_home(tmp_path)
    write_jsonl(project(tmp_path) / "bad.jsonl", [response("m9", inp=1)], ("{not json", "[1, 2]"))
    lines = harvest_lines(args, capsys)
    assert any(line.startswith("harvested 3 runs") for line in lines)
    assert not [line for line in lines if line.startswith("counted as")]


def test_unread_lists_workflow_and_headless_transcripts_with_their_reason(tmp_path: Path) -> None:
    add_subagent(tmp_path, "s1", "a1", {"agentType": "x"}, [response("m1")])
    add_session(tmp_path, "s1", [response("m2")])
    add_headless(tmp_path, "h1")
    workflow = add_workflow_agent(tmp_path, "s1", "r1", "b1")
    assert unread.unread(project(tmp_path)) == [
        (project(tmp_path) / "h1.jsonl", "headless"),
        (workflow, "workflow"),
    ]


def test_unread_ignores_a_session_that_cannot_be_read(tmp_path: Path) -> None:
    (project(tmp_path) / "dir.jsonl").mkdir(parents=True)
    write_jsonl(project(tmp_path) / "bad.jsonl", [], ("{not json",))
    assert unread.unread(project(tmp_path)) == []


SETTING_LINE = json.dumps({"type": "agent-setting", "agentSetting": "test-engineer"})


def test_unread_skips_a_bad_line_before_the_agent_setting_line(tmp_path: Path) -> None:
    path = project(tmp_path) / "h2.jsonl"
    write_jsonl(path, [], (SETTING_LINE[:-5], SETTING_LINE))
    assert unread.unread(project(tmp_path)) == [(path, "headless")]


def test_unread_ignores_json_lines_that_only_mention_agent_setting(tmp_path: Path) -> None:
    lines = (
        json.dumps({"type": "user", "message": "what is an agent-setting line?"}),
        json.dumps(["agent-setting"]),
    )
    write_jsonl(project(tmp_path) / "lead.jsonl", [], lines)
    assert unread.unread(project(tmp_path)) == []


def test_unread_survives_undecodable_bytes_before_the_agent_setting_line(tmp_path: Path) -> None:
    path = project(tmp_path) / "h3.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\xff\n" + SETTING_LINE.encode("utf-8") + b"\n")
    assert unread.unread(project(tmp_path)) == [(path, "headless")]


def test_a_grown_run_replaces_its_row(tmp_path: Path) -> None:
    args = setup_home(tmp_path)
    script.main(["harvest", *args])
    add_subagent(
        tmp_path,
        "s1",
        "a1",
        {"agentType": "code-reviewer", "description": "[add-x] review"},
        [response("m1", inp=1_000_000), response("m3", inp=1_000_000)],
    )
    script.main(["harvest", *args])
    rows = [r for r in ledger.read_ledger(tmp_path / "runs.csv") if r["run_id"] == "a1"]
    assert [(r["messages"], r["cost_usd"]) for r in rows] == [("2", "8.000000")]


def test_report_prints_the_change_table(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    args = setup_home(tmp_path)
    script.main(["harvest", *args])
    capsys.readouterr()
    assert script.main(["report", "--change", "add-x", *args]) == 0
    out = capsys.readouterr().out
    assert "API list-price equivalent" in out
    assert "code-reviewer" in out
    assert "4.00" in out
    assert "lead" not in out


def test_harvest_without_a_transcript_folder_fails(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = ["--repo", str(REPO), "--home", str(tmp_path), "--ledger", str(tmp_path / "r.csv")]
    assert script.main(["harvest", *args]) == 1
    assert "no transcripts" in capsys.readouterr().out


def test_measures_parses_with_since_and_session() -> None:
    args = script.parse(["measures", "--since", "2026-12-01", "--session", "abc"])
    assert (args.action, args.since, args.session) == ("measures", "2026-12-01", "abc")
    assert script.parse(["measures"]).session is None


def lead_session(tmp_path: Path) -> None:
    call = {"type": "tool_use", "id": "c1", "name": "Read", "input": {"file_path": "/x"}}
    edit = {"type": "tool_use", "id": "c2", "name": "Edit", "input": {"file_path": "/x"}}
    line = {
        "type": "assistant",
        "timestamp": stamp("2026-12-01", "10:00:00"),
        "message": {"content": [call, edit]},
    }
    add_session(tmp_path, "abcdef123456", [line])


def test_measures_prints_the_table_for_the_home_s_transcripts(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    lead_session(tmp_path)
    base = ["measures", "--repo", str(REPO), "--home", str(tmp_path), *profile_option(tmp_path)]
    assert script.main([*base, "--prices", str(prices_file(tmp_path))]) == 0
    out = capsys.readouterr().out
    assert "| abcdef12 | 2026-12-01 10:00 | 2 | 50 | 0 | 0.0 | 0.0 | 0 | 0.0 | 0 |" in out
    assert "Total: 1 sessions, 2 calls, 50% read or search" in out


def test_measures_prints_the_phase_table_after_the_sessions_table(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    lead_session(tmp_path)
    base = ["measures", "--repo", str(REPO), "--home", str(tmp_path), *profile_option(tmp_path)]
    assert script.main([*base, "--prices", str(prices_file(tmp_path))]) == 0
    lines = capsys.readouterr().out.splitlines()
    total = next(i for i, line in enumerate(lines) if line.startswith("Total: 1 sessions"))
    assert lines[total + 1] == ""
    assert lines[total + 2].startswith("Lead calls and cost per phase")
    assert "| adhoc | rituals | 2 |" in "\n".join(lines[total + 2 :])


def test_measures_carries_one_phase_state_across_the_sessions(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    def bash_line(call_id: str, at: str, command: str) -> dict[str, object]:
        block = {"type": "tool_use", "id": call_id, "name": "Bash", "input": {"command": command}}
        return {
            "type": "assistant",
            "timestamp": stamp("2026-12-01", at),
            "message": {"content": [block]},
        }

    notice = "uv run python scripts/team/anything.py send --title 'G2: alpha' --text y"
    add_session(tmp_path, "aaaaaa111111", [bash_line("c1", "10:00:00", notice)])
    after = bash_line("c3", "11:00:01", "ls")
    add_session(tmp_path, "bbbbbb222222", [bash_line("c2", "11:00:00", "git commit -m x"), after])
    base = ["measures", "--repo", str(REPO), "--home", str(tmp_path), *profile_option(tmp_path)]
    assert script.main([*base, "--prices", str(prices_file(tmp_path))]) == 0
    assert "| alpha | CLOSE | 1 |" in capsys.readouterr().out


def test_measures_session_and_since_narrow_the_table(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    lead_session(tmp_path)
    base = [
        "measures", "--repo", str(REPO), "--home", str(tmp_path),
        "--prices", str(prices_file(tmp_path)), *profile_option(tmp_path),
    ]  # fmt: skip
    assert script.main([*base, "--session", "other"]) == 0
    assert capsys.readouterr().out.strip() == "No Lead session in the window."
    assert script.main([*base, "--since", "2026-12-02"]) == 0
    assert capsys.readouterr().out.strip() == "No Lead session in the window."


def test_measures_without_a_transcript_folder_says_so_and_exits_0(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    base = ["measures", "--repo", str(REPO), "--home", str(tmp_path), *profile_option(tmp_path)]
    assert script.main([*base, "--prices", str(prices_file(tmp_path))]) == 0
    assert capsys.readouterr().out.strip() == "No Lead session in the window."


def test_measures_with_a_missing_prices_file_exits_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    base = ["measures", "--repo", str(REPO), "--home", str(tmp_path), *profile_option(tmp_path)]
    assert script.main([*base, "--prices", str(tmp_path / "none.json")]) == 3
    assert capsys.readouterr().out.startswith("cannot read the prices: ")


def test_measures_with_a_missing_profile_exits_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    base = ["measures", "--repo", str(REPO), "--home", str(tmp_path)]
    base += ["--prices", str(prices_file(tmp_path)), "--profile", str(tmp_path / "none.md")]
    assert script.main(base) == 3
    assert capsys.readouterr().out.startswith("cannot read the profile: ")


def test_bad_arguments_exit_with_2() -> None:
    with pytest.raises(SystemExit) as raised:
        script.main(["fly"])
    assert raised.value.code == 2


def test_the_total_counts_a_run_with_two_models_once(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_home(tmp_path)
    add_session(
        tmp_path, "s1", [response("m2", model="big", out=1), response("m3", model="mystery", out=1)]
    )
    script.main(["harvest", *args])
    capsys.readouterr()
    script.main(["report", *args])
    out = capsys.readouterr().out
    assert "over 2 runs" in out
    assert "1 rows without a price" in out


def test_report_since_counts_only_later_runs(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_home(tmp_path)
    add_session(tmp_path, "s2", [response("m9", day="2026-11-27", inp=1)])
    script.main(["harvest", *args])
    capsys.readouterr()
    assert script.main(["report", "--since", "2026-11-26", *args]) == 0
    out = capsys.readouterr().out
    assert "since 2026-11-26" in out
    assert "over 1 runs" in out


def test_report_with_both_filters_names_both(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_home(tmp_path)
    script.main(["harvest", *args])
    capsys.readouterr()
    script.main(["report", "--change", "add-x", "--since", "2026-11-01", *args])
    assert "change add-x, since 2026-11-01" in capsys.readouterr().out


@pytest.mark.parametrize("since", ["26-11-2026", "20261126", "2026-W48-4", "2026-02-30"])
def test_a_since_that_is_not_an_iso_date_exits_with_2(since: str) -> None:
    with pytest.raises(SystemExit) as raised:
        script.main(["report", "--since", since])
    assert raised.value.code == 2


def test_an_unpriced_group_shows_no_cost(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_home(tmp_path)
    script.main(["harvest", *args])
    capsys.readouterr()
    script.main(["report", *args])
    out = capsys.readouterr().out
    assert "| lead | mystery | high | 1 | 1 | - | - |" in out


def test_an_unreadable_price_table_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_home(tmp_path)
    (tmp_path / "prices.json").write_text("{}", encoding="utf-8")
    assert script.main(["harvest", *args]) == 3
    out = capsys.readouterr().out
    assert out.startswith(
        "cannot read the profile, the prices, the ledger, the work records, the time records "
        "or the defect log: "
    )
    assert not (tmp_path / "runs.csv").exists()


@pytest.mark.parametrize("action", ["harvest", "report"])
def test_a_damaged_ledger_exits_with_3_and_is_not_rewritten(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], action: str
) -> None:
    args = setup_home(tmp_path)
    bad_ledger(tmp_path / "runs.csv", "short row")
    before = (tmp_path / "runs.csv").read_bytes()
    assert script.main([action, *args]) == 3
    assert "cannot read" in capsys.readouterr().out
    assert (tmp_path / "runs.csv").read_bytes() == before


@pytest.mark.parametrize("models", ['{"m": {"input": null}}', "[]"])
def test_a_price_table_with_bad_values_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], models: str
) -> None:
    args = setup_home(tmp_path)
    (tmp_path / "prices.json").write_text('{"models": ' + models + "}", encoding="utf-8")
    assert script.main(["harvest", *args]) == 3
    out = capsys.readouterr().out
    assert "cannot read" in out
    assert "Error(" not in out


def test_report_run_shows_one_session(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    args = setup_home(tmp_path)
    add_session(tmp_path, "s2", [response("m9", inp=1_000_000)])
    script.main(["harvest", *args])
    capsys.readouterr()
    assert script.main(["report", "--run", "s2", *args]) == 0
    out = capsys.readouterr().out
    assert "run s2" in out
    assert "Total 4.00 over 1 runs" in out


def test_harvest_with_every_model_priced_prints_no_missing_price_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    add_session(tmp_path, "s1", [response("m1", inp=1_000_000)])
    args = [
        "--repo", str(REPO), "--home", str(tmp_path),
        "--ledger", str(tmp_path / "runs.csv"), "--prices", str(prices_file(tmp_path)),
        "--records", str(tmp_path / "work.csv"),
        "--agent-times", str(tmp_path / "agent-times.csv"),
        "--lead-calls", str(tmp_path / "lead-calls.csv"),
        *defect_options(tmp_path),
    ]  # fmt: skip
    assert script.main(["harvest", *args]) == 0
    out = capsys.readouterr().out
    assert "harvested 1 runs into 1 rows" in out
    assert "no price for" not in out


def test_a_ledger_that_csv_cannot_read_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "runs.csv"
    ledger.write_ledger(path, [row("a1")])
    huge = "x" * 200_000  # above the csv module's field size limit
    path.write_text(path.read_text(encoding="utf-8") + huge + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match=r"runs\.csv: not a readable CSV file"):
        ledger.read_ledger(path)


# --- work records: harvest and the work report ---------------------------------

RECORD = "Done.\n\n## Work record\n- backlog: B-30\n- tasks: 1.1, 1.2\n- findings: F-01 major\n"


def reviewer_run(tmp_path: Path, report: str) -> None:
    """Replace the subagent a1 by one that wrote a file and ended with ``report``."""
    handback = with_block("m1", tool_block("SubagentHandback", message=report))
    written = with_block("m2", tool_block("Write", file_path="/work/my_repo/src/a.py"))
    meta = {"agentType": "code-reviewer", "description": "[add-x] review"}
    add_subagent(tmp_path, "s1", "a1", meta, [written, handback])


def test_harvest_writes_one_work_record_row_per_subagent_run_and_none_for_sessions(
    tmp_path: Path,
) -> None:
    args = setup_home(tmp_path)
    reviewer_run(tmp_path, RECORD)
    assert script.main(["harvest", *args]) == 0
    (record,) = work.read_records(tmp_path / "work.csv")
    assert record["run_id"] == "a1"
    assert (record["agent"], record["change"]) == ("code-reviewer", "add-x")
    assert (record["backlog"], record["tasks"]) == ("B-30", "1.1 1.2")
    assert (record["findings"], record["files"]) == ("F-01:major", "src/a.py")
    assert record["record"] == "yes"


def test_a_second_harvest_replaces_a_runs_row_and_keeps_rows_whose_transcript_is_gone(
    tmp_path: Path,
) -> None:
    args = setup_home(tmp_path)
    gone = {
        **dict.fromkeys(work.HEADER, ""),
        "run_id": "gone",
        "date": "2026-11-01",
        "record": "missing",
    }
    work.write_records(tmp_path / "work.csv", [gone])
    reviewer_run(tmp_path, "no record here")
    script.main(["harvest", *args])
    reviewer_run(tmp_path, RECORD)
    assert script.main(["harvest", *args]) == 0
    rows = {r["run_id"]: r for r in work.read_records(tmp_path / "work.csv")}
    assert sorted(rows) == ["a1", "gone"]
    assert (rows["a1"]["record"], rows["a1"]["backlog"]) == ("yes", "B-30")


def rec(run_id: str, agent: str, backlog: str, **fields: str) -> dict[str, str]:
    """One work record row; change add-x on 2026-11-25 unless told otherwise."""
    base = dict.fromkeys(work.HEADER, "")
    base.update(date="2026-11-25", change="add-x", record="yes")
    return {**base, "run_id": run_id, "agent": agent, "backlog": backlog, **fields}


def work_args(tmp_path: Path) -> list[str]:
    """Write a records file and a ledger for the report; return the options naming them."""
    records = [
        rec("r1", "code-reviewer", "B-30", findings="F-01:major F-02:minor F-03:minor"),
        rec("r2", "code-reviewer", "B-30"),
        rec("r3", "software-engineer", "B-30 B-31", tasks="1.2 2.2", findings="F-04:minor",
            files="a.py b.py c.py d.py"),
        rec("r4", "qa-engineer", "", record="missing", files="x.py y.py"),
        rec("r5", "qa-engineer", "B-99", change="other"),
        rec("r6", "qa-engineer", "B-98", date="2026-11-20"),
    ]  # fmt: skip
    costs = [("r1", "1.5"), ("r2", "0.3"), ("r3", "0.3"), ("r3", "0.1"), ("r4", "0.1"),
             ("r5", "0.7"), ("r6", "0.9")]  # fmt: skip
    work.write_records(tmp_path / "work.csv", records)
    ledger_rows = [row(run, model=f"m{i}", cost=c) for i, (run, c) in enumerate(costs)]
    ledger.write_ledger(tmp_path / "runs.csv", ledger_rows)
    return ["--ledger", str(tmp_path / "runs.csv"), "--records", str(tmp_path / "work.csv")]


def test_work_prints_the_table_and_total_of_a_change(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = work_args(tmp_path)
    assert script.main(["work", "--change", "add-x", "--since", "2026-11-24", *args]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "Agent work, change add-x, since 2026-11-24 (USD, API list-price equivalent)"
    assert lines[1] == ""
    assert lines[2:7] == [
        "| Item | Agent | Runs | Cost | Tasks | Findings | Files |",
        "|---|---|---|---|---|---|---|",
        "| B-30 | code-reviewer | 2 | 1.80 | - | 3 (1 major, 2 minor) | 0 |",
        "| B-30 | software-engineer | 1 | 0.40 | 1.2, 2.2 | 1 (1 minor) | 4 |",
        "| B-31 | software-engineer | 1 | 0.40 | 1.2, 2.2 | 1 (1 minor) | 4 |",
    ]
    assert lines[7].startswith("| no item | qa-engineer | 1 | 0.10 | - |")
    assert lines[7].endswith("| 2 |")
    assert lines[8:] == ["", "Total 2.30 over 4 runs; 1 run without a record"]


def test_work_without_filters_covers_every_run(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert script.main(["work", *work_args(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert out.startswith("Agent work, all runs (USD, API list-price equivalent)")
    assert "| B-98 | qa-engineer |" in out
    assert "| B-99 | qa-engineer |" in out


def test_work_with_change_leaves_out_other_changes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert script.main(["work", "--change", "add-x", *work_args(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "| B-98 | qa-engineer |" in out
    assert "B-99" not in out


def test_work_with_since_leaves_out_earlier_runs(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert script.main(["work", "--since", "2026-11-24", *work_args(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "| B-99 | qa-engineer |" in out
    assert "B-98" not in out


def test_work_with_item_keeps_only_runs_naming_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert script.main(["work", "--item", "B-99", *work_args(tmp_path)]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "Agent work, item B-99 (USD, API list-price equivalent)"
    assert lines[4].startswith("| B-99 | qa-engineer | 1 | 0.70 | - |")
    assert lines[5:] == ["", "Total 0.70 over 1 runs"]


def test_work_with_item_shows_only_that_items_rows_and_totals_the_kept_runs(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Covers the `not item or g.item == item` filter in work.table_lines: a kept run that
    # also names B-97 must not appear under B-97. Mutation: replace the filter by `True`.
    work.write_records(
        tmp_path / "work.csv",
        [rec("r1", "qa-engineer", "B-99 B-97"), rec("r2", "qa-engineer", "B-97")],
    )
    ledger.write_ledger(
        tmp_path / "runs.csv", [row("r1", cost="0.4"), row("r2", model="m2", cost="0.2")]
    )
    args = ["--ledger", str(tmp_path / "runs.csv"), "--records", str(tmp_path / "work.csv")]
    assert script.main(["work", "--item", "B-99", *args]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[4].startswith("| B-99 | qa-engineer | 1 | 0.40 |")
    assert lines[5:] == ["", "Total 0.40 over 1 runs"]


def test_work_counts_a_run_in_several_items_once_in_the_total(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    work.write_records(tmp_path / "work.csv", [rec("r3", "software-engineer", "B-30 B-31")])
    ledger.write_ledger(tmp_path / "runs.csv", [row("r3", cost="0.4")])
    args = ["--ledger", str(tmp_path / "runs.csv"), "--records", str(tmp_path / "work.csv")]
    assert script.main(["work", *args]) == 0
    out = capsys.readouterr().out
    assert "| B-30 | software-engineer | 1 | 0.40 |" in out
    assert "| B-31 | software-engineer | 1 | 0.40 |" in out
    assert out.rstrip().endswith("Total 0.40 over 1 runs")


def test_work_on_a_damaged_records_file_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = work_args(tmp_path)
    (tmp_path / "work.csv").write_text("run_id,wrong\nr1,x\n", encoding="utf-8")
    assert script.main(["work", *args]) == 3
    assert "cannot read" in capsys.readouterr().out


def test_work_on_a_damaged_ledger_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = work_args(tmp_path)
    bad_ledger(tmp_path / "runs.csv", "short row")
    assert script.main(["work", *args]) == 3
    assert "cannot read" in capsys.readouterr().out


def one_run_args(
    tmp_path: Path, records: list[dict[str, str]], costs: list[tuple[str, str]]
) -> list[str]:
    """Write the given records and ledger costs; return the options naming them."""
    work.write_records(tmp_path / "work.csv", records)
    ledger_rows = [row(run, model=f"m{i}", cost=c) for i, (run, c) in enumerate(costs)]
    ledger.write_ledger(tmp_path / "runs.csv", ledger_rows)
    return ["--ledger", str(tmp_path / "runs.csv"), "--records", str(tmp_path / "work.csv")]


def test_work_since_shows_a_record_dated_on_that_very_day(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Covers agent_costs.py `r["date"] >= args.since`. Mutation: `>=` -> `>`.
    args = one_run_args(tmp_path, [rec("r1", "qa-engineer", "B-30")], [("r1", "0.5")])
    assert script.main(["work", "--since", "2026-11-25", *args]) == 0
    out = capsys.readouterr().out
    assert "| B-30 | qa-engineer | 1 | 0.50 |" in out
    assert out.rstrip().endswith("Total 0.50 over 1 runs")


def test_work_item_b3_does_not_match_b30(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Covers agent_costs.py `args.item in r["backlog"].split()`.
    # Mutation: drop `.split()` (substring match).
    args = one_run_args(
        tmp_path,
        [rec("r1", "qa-engineer", "B-3"), rec("r2", "qa-engineer", "B-30")],
        [("r1", "0.25"), ("r2", "4.00")],
    )
    assert script.main(["work", "--item", "B-3", *args]) == 0
    out = capsys.readouterr().out
    assert "| B-3 | qa-engineer | 1 | 0.25 |" in out
    assert out.rstrip().endswith("Total 0.25 over 1 runs")


def test_work_shows_a_dash_for_a_group_and_the_total_with_an_unpriced_row(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = one_run_args(
        tmp_path,
        [rec("r1", "qa-engineer", "B-1"), rec("r2", "code-reviewer", "B-2")],
        [("r1", ""), ("r2", "0.50")],
    )
    assert script.main(["work", *args]) == 0
    out = capsys.readouterr().out
    assert "| B-1 | qa-engineer | 1 | - |" in out
    assert "| B-2 | code-reviewer | 1 | 0.50 |" in out
    assert out.rstrip().endswith("Total - over 2 runs")


def test_work_names_the_expected_header_when_the_records_header_is_wrong(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = work_args(tmp_path)
    (tmp_path / "work.csv").write_text("run_id,wrong\nr1,x\n", encoding="utf-8")
    assert script.main(["work", *args]) == 3
    assert ",".join(work.HEADER) in capsys.readouterr().out


@pytest.mark.parametrize("action", ["work", "harvest"])
@pytest.mark.parametrize("cell", ["findings", "record"])
def test_a_hand_edited_records_value_exits_with_3_and_is_not_rewritten(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], action: str, cell: str
) -> None:
    args = setup_home(tmp_path)
    bad = {"findings": "F-01", "record": "maybe"}[cell]
    work.write_records(tmp_path / "work.csv", [rec("r1", "qa-engineer", "B-1", **{cell: bad})])
    before = (tmp_path / "work.csv").read_bytes()
    assert script.main([action, *args]) == 3
    out = capsys.readouterr().out
    assert "cannot read" in out
    assert "Traceback" not in out
    assert (tmp_path / "work.csv").read_bytes() == before
    # Covers agent_costs.py:77 (harvest reads the records before any write). Mutation: move
    # the work.read_records call to after ledger.write_ledger.
    assert not (tmp_path / "runs.csv").exists()


def test_a_written_path_that_climbs_out_of_the_repository_is_left_out(tmp_path: Path) -> None:
    run = read_records(
        tmp_path,
        [
            with_block("m1", tool_block("Write", file_path="/work/my_repo/../elsewhere/x.py")),
            with_block("m2", tool_block("Write", file_path="/work/my_repo/a/../b.py")),
            with_block("m3", tool_block("Write", file_path="/work/my_repo/../my_repo/c.py")),
        ],
    )
    assert run.files == ("b.py", "c.py")


def test_the_harvest_message_counts_unreadable_lines_or_blocks(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_home(tmp_path)
    bad = {"type": "tool_use", "name": "Write", "input": {}}
    add_session(tmp_path, "s1", [response("m2", out=1), with_block("m3", bad)])
    assert script.main(["harvest", *args]) == 0
    assert "skipped 1 unreadable lines or blocks" in capsys.readouterr().out


# --- the first call of a run -----------------------------------------------------


def test_a_failed_ledger_write_says_nothing_was_written_and_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    args = setup_home(tmp_path)

    def fail(path: Path, rows: list[dict[str, str]]) -> None:
        raise OSError(f"{path}: disk full")

    monkeypatch.setattr(ledger, "write_ledger", fail)
    assert script.main(["harvest", *args]) == 3
    assert capsys.readouterr().out.splitlines() == [
        f"cannot write the ledger: {tmp_path / 'runs.csv'}: disk full; nothing was written"
    ]
    assert not (tmp_path / "work.csv").exists()


def test_a_failed_work_records_write_says_to_run_harvest_again_and_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    args = setup_home(tmp_path)

    def fail(path: Path, rows: list[dict[str, str]]) -> None:
        raise OSError(f"{path}: disk full")

    monkeypatch.setattr(work, "write_records", fail)
    assert script.main(["harvest", *args]) == 3
    assert capsys.readouterr().out.splitlines() == [
        f"cannot write the work records: {tmp_path / 'work.csv'}: disk full; "
        "the ledger was written, so run harvest again to finish"
    ]
    assert (tmp_path / "runs.csv").exists()


def test_first_call_tokens_adds_input_cache_read_and_cache_writes_of_the_first_response(
    tmp_path: Path,
) -> None:
    path = tmp_path / "s.jsonl"
    write_jsonl(
        path,
        [
            {"type": "user", "message": {}},
            response("m1", inp=1000, read=40_000, w5=1000, w1=363, out=9),
            response("m1", inp=1000, read=40_000, w5=1000, w1=363, out=9),
            response("m2", inp=5, read=900_000),
        ],
    )
    assert transcripts.first_call_tokens(path) == 42_363


def test_first_call_tokens_of_a_missing_transcript_is_none(tmp_path: Path) -> None:
    assert transcripts.first_call_tokens(tmp_path / "gone.jsonl") is None


@pytest.mark.parametrize("kind", ["session", "subagent"])
def test_report_run_prints_the_first_call_of_the_runs_transcript(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], kind: str
) -> None:
    args = setup_home(tmp_path)
    records = [
        response("m1", inp=1000, read=40_000, w5=1000, w1=363),
        response("m2", inp=5, read=900_000),
    ]
    if kind == "session":
        add_session(tmp_path, "s2", records)
        run_id = "s2"
    else:
        meta = {"agentType": "code-reviewer", "description": "[add-x] review"}
        add_subagent(tmp_path, "s1", "a7", meta, records)
        run_id = "a7"
    script.main(["harvest", *args])
    capsys.readouterr()
    assert script.main(["report", "--run", run_id, *args]) == 0
    lines = capsys.readouterr().out.splitlines()
    line = "First call: 42,363 tokens of context."
    assert line in lines
    assert lines.index(line) > lines.index("|---|---|---|---|---|---|---|")


def test_report_run_without_the_transcript_says_so(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_home(tmp_path)
    add_session(tmp_path, "s2", [response("m9", inp=1_000_000)])
    script.main(["harvest", *args])
    (project(tmp_path) / "s2.jsonl").unlink()
    capsys.readouterr()
    assert script.main(["report", "--run", "s2", *args]) == 0
    out = capsys.readouterr().out
    assert "First call: unknown (transcript not found)." in out
    assert "run s2" in out


def test_report_without_run_prints_no_first_call_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = setup_home(tmp_path)
    script.main(["harvest", *args])
    capsys.readouterr()
    assert script.main(["report", "--change", "add-x", *args]) == 0
    out = capsys.readouterr().out
    assert "add-x" in out
    assert "First call" not in out


# --- the transcript files and the time records -----------------------------------


def test_files_lists_sessions_then_subagents_with_their_run_agent_and_change(
    tmp_path: Path,
) -> None:
    meta = {"agentType": "code-reviewer", "description": "[add-x] review"}
    add_subagent(tmp_path, "s1", "a2", meta, [response("m1")])
    add_subagent(tmp_path, "s1", "a1", meta, [response("m2")])
    add_session(tmp_path, "s2", [response("m3")])
    add_session(tmp_path, "s1", [response("m4")])
    found = list(transcripts.files(project(tmp_path)))
    base = project(tmp_path)
    assert found == [
        transcripts.TranscriptFile(base / "s1.jsonl", "s1", "lead", "session"),
        transcripts.TranscriptFile(base / "s2.jsonl", "s2", "lead", "session"),
        transcripts.TranscriptFile(
            base / "s1" / "subagents" / "agent-a1.jsonl", "a1", "code-reviewer", "add-x"
        ),
        transcripts.TranscriptFile(
            base / "s1" / "subagents" / "agent-a2.jsonl", "a2", "code-reviewer", "add-x"
        ),
    ]


def test_a_subagent_without_meta_is_listed_as_unknown_and_adhoc(tmp_path: Path) -> None:
    write_jsonl(project(tmp_path) / "s1" / "subagents" / "agent-a9.jsonl", [response("m1")])
    (found,) = transcripts.files(project(tmp_path))
    assert (found.run_id, found.agent, found.change) == ("a9", "unknown", "adhoc")


def test_a_transcript_file_cannot_be_changed(tmp_path: Path) -> None:
    found = transcripts.TranscriptFile(tmp_path / "x.jsonl", "x", "lead", "session")
    with pytest.raises(AttributeError):
        found.run_id = "y"  # type: ignore[misc]  # the assignment is the thing under test


def times_home(tmp_path: Path) -> list[str]:
    """One subagent run of 20 minutes and a Lead session with one gate run of 7 seconds."""
    start, end = stamp("2026-11-25", "10:00:00"), stamp("2026-11-25", "10:20:00")
    meta = {"agentType": "code-reviewer", "description": "[add-x] review"}
    records = [{**response("m1", inp=1), "timestamp": start}, {**response("m2"), "timestamp": end}]
    add_subagent(tmp_path, "s1", "a1", meta, records)
    add_session(
        tmp_path,
        "s1",
        [
            bash_call("c1", start, "uv run python scripts/gates.py", "[add-x] gates"),
            call_result("c1", stamp("2026-11-25", "10:00:07")),
            bash_call("c2", end, "ls"),
        ],
    )
    return [
        "--repo", str(REPO), "--home", str(tmp_path),
        "--ledger", str(tmp_path / "runs.csv"), "--prices", str(prices_file(tmp_path)),
        "--records", str(tmp_path / "work.csv"),
        "--agent-times", str(tmp_path / "agent-times.csv"),
        "--lead-calls", str(tmp_path / "lead-calls.csv"),
        *defect_options(tmp_path),
    ]  # fmt: skip


def test_harvest_writes_the_agent_times_and_the_lead_calls(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = times_home(tmp_path)
    assert script.main(["harvest", *args]) == 0
    agent_rows = read_csv(tmp_path / "agent-times.csv")
    assert agent_rows == [
        {
            "run_id": "a1",
            "date": "2026-11-25",
            "change": "add-x",
            "agent": "code-reviewer",
            "start": "2026-11-25T10:00:00.000Z",
            "end": "2026-11-25T10:20:00.000Z",
            "minutes": "20.00",
        }
    ]
    (call,) = read_csv(tmp_path / "lead-calls.csv")
    assert (call["call_id"], call["session"], call["change"]) == ("c1", "s1", "add-x")
    assert (call["kind"], call["seconds"], call["mode"]) == ("gates", "7.0", "foreground")
    lines = capsys.readouterr().out.splitlines()
    assert "timed 1 agent runs and 1 Lead calls" in lines
    assert lines.index("timed 1 agent runs and 1 Lead calls") == 1


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_a_second_harvest_merges_the_time_records_and_keeps_rows_whose_transcript_is_gone(
    tmp_path: Path,
) -> None:
    args = times_home(tmp_path)
    gone_run = "run_id,date,change,agent,start,end,minutes\n"
    gone_run += "old,2026-11-01,c,qa,2026-11-01T10:00:00.000Z,2026-11-01T10:01:00.000Z,1.00\n"
    (tmp_path / "agent-times.csv").write_text(gone_run, encoding="utf-8")
    gone_call = "call_id,session,date,change,kind,start,seconds,mode\n"
    gone_call += "oldc,s0,2026-11-01,c,gates,2026-11-01T10:00:00.000Z,3.0,foreground\n"
    (tmp_path / "lead-calls.csv").write_text(gone_call, encoding="utf-8")
    assert script.main(["harvest", *args]) == 0
    first = [
        (tmp_path / n).read_text(encoding="utf-8") for n in ("agent-times.csv", "lead-calls.csv")
    ]
    assert script.main(["harvest", *args]) == 0
    second = [
        (tmp_path / n).read_text(encoding="utf-8") for n in ("agent-times.csv", "lead-calls.csv")
    ]
    assert first == second
    assert [r["run_id"] for r in read_csv(tmp_path / "agent-times.csv")] == ["old", "a1"]
    assert [r["call_id"] for r in read_csv(tmp_path / "lead-calls.csv")] == ["oldc", "c1"]


def test_a_failed_time_records_write_says_to_run_harvest_again_and_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = times_home(tmp_path)
    args[args.index("--agent-times") + 1] = str(tmp_path / "no-such-folder" / "agent-times.csv")
    assert script.main(["harvest", *args]) == 3
    out = capsys.readouterr().out.strip()
    assert out.startswith("cannot write the time records: ")
    assert out.endswith(
        "; the ledger and the work records were written, so run harvest again to finish"
    )
    assert (tmp_path / "runs.csv").exists()
    assert (tmp_path / "work.csv").exists()


# --- the defects record ----------------------------------------------------------

DEFECT_LOG = """# Defect log

### D-14 A crash
- severity: crash
- status: fixed
- escaped: add-x

### D-15 A rough edge
- severity: rough
"""


def test_harvest_writes_one_defects_row_per_defect_in_log_order_with_empty_cells(
    tmp_path: Path,
) -> None:
    args = times_home(tmp_path)
    defect_options(tmp_path, DEFECT_LOG)
    assert script.main(["harvest", *args]) == 0
    text = (tmp_path / "defects.csv").read_text(encoding="utf-8")
    assert text.splitlines()[0] == "id,severity,status,escaped"
    assert read_csv(tmp_path / "defects.csv") == [
        {"id": "D-14", "severity": "crash", "status": "fixed", "escaped": "add-x"},
        {"id": "D-15", "severity": "rough", "status": "", "escaped": ""},
    ]


@pytest.mark.parametrize(
    ("escaped", "cell"),
    [
        ("2026-12-01-add-x", "add-x"),
        ("none", "none"),
        ("add-x", "add-x"),
        ("2026-12-01", "2026-12-01"),
    ],
)
def test_harvest_strips_a_leading_date_from_escaped(
    tmp_path: Path, escaped: str, cell: str
) -> None:
    args = times_home(tmp_path)
    log = f"# Defect log\n\n### D-14 A crash\n- severity: crash\n- escaped: {escaped}\n"
    defect_options(tmp_path, log)
    assert script.main(["harvest", *args]) == 0
    assert [r["escaped"] for r in read_csv(tmp_path / "defects.csv")] == [cell]


def test_harvest_rewrites_the_defects_record_whole(tmp_path: Path) -> None:
    args = times_home(tmp_path)
    (tmp_path / "defects.csv").write_text(
        "id,severity,status,escaped\nD-99,crash,open,old\n", encoding="utf-8"
    )
    defect_options(tmp_path, DEFECT_LOG)
    assert script.main(["harvest", *args]) == 0
    assert [r["id"] for r in read_csv(tmp_path / "defects.csv")] == ["D-14", "D-15"]
    defect_options(tmp_path, "# Defect log\n")
    assert script.main(["harvest", *args]) == 0
    assert (tmp_path / "defects.csv").read_text(encoding="utf-8").splitlines() == [
        "id,severity,status,escaped"
    ]


def test_harvest_says_how_many_defects_it_copied_after_the_timed_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = times_home(tmp_path)
    defect_options(tmp_path, DEFECT_LOG)
    assert script.main(["harvest", *args]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[lines.index("timed 1 agent runs and 1 Lead calls") + 1] == (
        "copied 2 defects into the defects record"
    )


def test_a_missing_defect_log_exits_with_3_and_writes_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = times_home(tmp_path)
    args += ["--defect-log", str(tmp_path / "gone" / "DEFECTS.md")]
    assert script.main(["harvest", *args]) == 3
    out = capsys.readouterr().out
    assert out.startswith(
        "cannot read the profile, the prices, the ledger, the work records, the time records "
        "or the defect log: "
    )
    assert not (tmp_path / "runs.csv").exists()
    assert not (tmp_path / "defects.csv").exists()


def test_a_failed_defects_record_write_says_to_run_harvest_again_and_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = times_home(tmp_path)
    args += ["--defects", str(tmp_path / "no-such-folder" / "defects.csv")]
    assert script.main(["harvest", *args]) == 3
    out = capsys.readouterr().out.strip()
    assert out.startswith("cannot write the defects record: ")
    assert out.endswith(
        "; the ledger, the work records and the time records were written, "
        "so run harvest again to finish"
    )
    assert "copied" not in out
    assert (tmp_path / "agent-times.csv").exists()
    assert (tmp_path / "lead-calls.csv").exists()


# --- the kpis action -------------------------------------------------------------

KPIS_MD = """# KPIs

## KPIs

| Key | KPI | Measure | Unit | Target | Grounded on | Owner |
|---|---|---|---|---|---|---|
| turnaround | Turnaround | minutes | % | >= 80 | QS-09 | Lead |
| cost | Cost per change | cost | % | >= 90 | QS-10 | Lead |
| escapes | Escaped defects | count | defects | <= 0 | rules | qa-engineer |
| qa-pack | QA pack time | median | s | <= 150 | QS-11 | qa-engineer |
| qa-engineer | QA engineer time | longest | min | <= 20 | QS-11 | qa-engineer |
| lead-share-team | Lead's share of cost, team changes | share | % | <= 70 | none yet | Lead |
| lead-share-other | Lead's share of cost, other changes | share | % | <= 40 | none yet | Lead |
| overruns | Time-box overruns | runs | % | <= 10 | L-40 | every agent |

## Time boxes

| Role | Minutes |
|---|---|
| test-engineer | 10 |
| devops-engineer | 10 |
| other | 20 |

## Agent KPIs

| Key | KPI | Measure | Unit | Target | Roles |
|---|---|---|---|---|---|
| findings-kept | Findings kept | share | % | - | code-reviewer, qa-engineer |
| runs-per-group | Runs per task group | runs | runs | - | test-engineer, software-engineer |
| role-overruns | Role overruns | runs over | % | - | every role |
| cost-per-run | Cost per run | median | $ | - | every role |
"""

PLAN_MD = """| # | Change | Items | Status | Size | Kind | Cost USD | Time min | What it gives |
|---|---|---|---|---|---|---|---|---|
| 1 | chg | B-1 | planned | medium | team | 10-23 | 45-90 | text |
"""


def time_record(run_id: str, change: str, agent: str, start: str, minutes: str) -> dict[str, str]:
    return {
        "run_id": run_id,
        "date": start[:10],
        "change": change,
        "agent": agent,
        "start": start,
        "end": start,
        "minutes": minutes,
    }


def call_record(call_id: str, kind: str, seconds: str) -> dict[str, str]:
    return {
        "call_id": call_id,
        "session": "sess",
        "date": "2026-12-03",
        "change": "chg",
        "kind": kind,
        "start": "2026-12-03T10:00:00.000Z",
        "seconds": seconds,
        "mode": "foreground",
    }


LONG_SESSION = "0a1b2c3d-4e5f-6789-abcd-ef0123456789"


def kpis_home(tmp_path: Path, plan: str = PLAN_MD, session: str = "sess") -> list[str]:
    """Write the records of change chg and return the kpis options naming them."""
    (tmp_path / "kpis.md").write_text(KPIS_MD, encoding="utf-8")
    (tmp_path / "PLAN.md").write_text(plan, encoding="utf-8")
    ledger.write_ledger(
        tmp_path / "runs.csv",
        [
            row("a1", model="m1", cost="4.00", agent="code-reviewer", change="chg"),
            row("a2", model="m2", cost="2.10", agent="software-engineer", change="chg"),
            row(session, model="m3", cost="12.30", agent="lead", change="session"),
            row("a9", model="m4", cost="99.00", agent="code-reviewer", change="other"),
        ],
    )
    start = "2026-12-03T09:30:00.000Z"
    agent_rows = [
        time_record("t1", "chg", "test-engineer", "2026-12-03T10:00:00.000Z", "5.00"),
        time_record("t2", "chg", "test-engineer", start, "5.00"),
        time_record("t0", "other", "test-engineer", "2026-12-03T08:00:00.000Z", "5.00"),
        time_record("s1", "chg", "spec-reviewer", "2026-12-03T09:00:00.000Z", "5.00"),
        time_record("q1", "chg", "qa-engineer", "2026-12-03T10:30:00.000Z", "8.20"),
        time_record("d1", "chg", "devops-engineer", "2026-12-03T10:10:00.000Z", "14.10"),
    ]
    csvfile.write_rows(tmp_path / "agent-times.csv", times.AGENT_TIMES_HEADER, agent_rows)
    calls = [call_record("c1", "qa pack", "120.0"), call_record("c2", "qa pack", "138.0")]
    calls.append(call_record("c3", "qa pass", "1.0"))
    csvfile.write_rows(tmp_path / "lead-calls.csv", times.LEAD_CALLS_HEADER, calls)
    (tmp_path / "defects.csv").write_text("id,severity,status,escaped\n", encoding="utf-8")
    return [
        "--change", "chg", "--run", session,
        "--kpis", str(tmp_path / "kpis.md"), "--plan", str(tmp_path / "PLAN.md"),
        "--defects", str(tmp_path / "defects.csv"), "--ledger", str(tmp_path / "runs.csv"),
        "--agent-times", str(tmp_path / "agent-times.csv"),
        "--lead-calls", str(tmp_path / "lead-calls.csv"),
        "--repo", str(REPO), "--home", str(tmp_path / "home"),
        "--prices", str(prices_file(tmp_path)), *profile_option(tmp_path),
    ]  # fmt: skip


def test_kpis_charges_the_change_its_own_part_of_the_session(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = kpis_home(tmp_path, session=LONG_SESSION)
    lines = [
        priced_call("m1", "[chg] explore", 1_000_000),
        priced_call("m2", "[other] explore", 3_000_000),
    ]
    add_session(tmp_path / "home", LONG_SESSION, lines)
    assert script.main(["kpis", *args, "--g1", "2026-12-03T10:00Z"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("KPIs of chg (targets: ")
    assert out[1] == "Lead: $4.00, this change's part of session 0a1b2c3d ($12.30 in all)"
    assert "- Cost per change: $10.10 (agents $6.10, Lead $4.00), estimate $10-23: met" in out


def test_kpis_names_the_phase_rows_counted_as_zero_for_an_unpriced_response(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = kpis_home(tmp_path, session=LONG_SESSION)
    lines = [
        priced_call("m1", "[chg] explore", 1_000_000, model="mystery"),
        priced_call("m2", "[other] explore", 3_000_000),
    ]
    add_session(tmp_path / "home", LONG_SESSION, lines)
    assert script.main(["kpis", *args, "--g1", "2026-12-03T10:00Z"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[1] == (
        "Lead: $0.00, this change's part of session 0a1b2c3d ($12.30 in all); "
        "1 phase row with an unpriced response counted as $0"
    )


def test_kpis_names_two_unpriced_phase_rows_of_the_change(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Covers the plural wording: a G1 notice splits the change into two phases."""
    args = kpis_home(tmp_path, session=LONG_SESSION)
    g1 = response("m2", "mystery", inp=1_000_000)
    message = g1["message"]
    assert isinstance(message, dict)
    command = "uv run python scripts/team/notify.py send --title 'G1: chg' --text 'done'"
    message["content"] = [use("c-g1", "Bash", command=command)]
    lines = [
        priced_call("m1", "[chg] explore", 1_000_000, model="mystery"),
        g1,
        priced_call("m3", "[chg] build", 1_000_000, model="mystery"),
    ]
    add_session(tmp_path / "home", LONG_SESSION, lines)
    assert script.main(["kpis", *args, "--g1", "2026-12-03T10:00Z"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[1] == (
        "Lead: $0.00, this change's part of session 0a1b2c3d ($12.30 in all); "
        "2 phase rows with an unpriced response counted as $0"
    )


def test_kpis_hints_when_the_session_never_names_the_change(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = kpis_home(tmp_path, session=LONG_SESSION)
    add_session(tmp_path / "home", LONG_SESSION, [priced_call("m2", "[other] explore", 3_000_000)])
    assert script.main(["kpis", *args, "--g1", "2026-12-03T10:00Z"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[1] == (
        "Lead: $0.00, this change's part of session 0a1b2c3d ($12.30 in all); "
        "the session never names chg: check the change name, "
        "or give the session that worked on it with --run"
    )


def test_kpis_without_a_transcript_charges_the_whole_session(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = kpis_home(tmp_path, session=LONG_SESSION)
    assert script.main(["kpis", *args, "--g1", "2026-12-03T10:00Z"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[1] == "Lead: $12.30, the whole session 0a1b2c3d (its transcript was not found)"
    assert "- Cost per change: $18.40 (agents $6.10, Lead $12.30), estimate $10-23: met" in out


@pytest.mark.parametrize("option", ["--prices", "--profile"], ids=["prices", "profile"])
def test_kpis_with_unreadable_prices_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], option: str
) -> None:
    args = kpis_home(tmp_path)
    args[args.index(option) + 1] = str(tmp_path / "gone" / "missing")
    assert script.main(["kpis", *args, "--g1", "2026-12-03T10:00Z"]) == 3
    out = capsys.readouterr().out
    assert out.startswith("cannot read the records for the KPIs: ")
    assert "KPIs of" not in out


@pytest.mark.parametrize(
    "g1", ["2026-12-03T10:00Z", "2026-12-03T10:00:00+00:00", "2026-12-03T12:00:00+02:00"]
)
def test_kpis_prints_the_kpi_lines_of_the_change(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], g1: str
) -> None:
    args = kpis_home(tmp_path)
    assert script.main(["kpis", *args, "--g1", g1, "--g2", "2026-12-03T11:02Z"]) == 0
    assert capsys.readouterr().out.splitlines() == [
        f"KPIs of chg (targets: {tmp_path / 'kpis.md'})",
        "Lead: $12.30, the whole session sess (its transcript was not found)",
        "- Turnaround: 62 min from G1, estimate 45-90: met",
        "- Cost per change: $18.40 (agents $6.10, Lead $12.30), estimate $10-23: met",
        "- Escaped defects: counted at retros, once found",
        "- QA pack time: 129 s, the median of 2 qa-end passes: met (≤ 150 s)",
        "- QA engineer time: 8.2 min, the longest of 1 run: met (≤ 20 min)",
        "- Lead's share of cost, team changes: 67%: met (≤ 70%)",
        "- Time-box overruns: 20%, 1 of 5 runs: not met (≤ 10%); "
        "over: devops-engineer 14.1 min (box 10)",
    ]


def test_kpis_of_an_other_change_prints_only_the_other_share_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    plan = PLAN_MD.replace("| team |", "| other |")
    args = kpis_home(tmp_path, plan)
    assert (
        script.main(["kpis", *args, "--g1", "2026-12-03T10:00Z", "--g2", "2026-12-03T11:02Z"]) == 0
    )
    out = capsys.readouterr().out.splitlines()
    assert "- Lead's share of cost, other changes: 67%: not met (≤ 40%)" in out
    assert not [line for line in out if "team changes" in line]


def test_kpis_header_gives_a_targets_file_inside_the_repository_relative_to_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    args = kpis_home(tmp_path)
    (tmp_path / "STRUCTURE.md").write_text(
        "- `out/runs/` (key: run records): the run records.\n"
        "- `out/` (key: team folder): the team folder.\n"
        "- `logs/DEFECT-LOG.md` (key: defect log): the defects.\n"
        "- `plans/ROADMAP.md` (key: work plan): the plan.\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(records, "repository", lambda: tmp_path)
    monkeypatch.setattr(agent_kpis, "repository", lambda: tmp_path)
    args[args.index("--kpis") + 1] = str(tmp_path / "kpis.md")
    script.main(["kpis", *args, "--g1", "2026-12-03T10:00Z", "--g2", "2026-12-03T11:02Z"])
    first = capsys.readouterr().out.splitlines()[0]
    assert first == "KPIs of chg (targets: kpis.md)"


def test_kpis_takes_the_smallest_start_of_the_changes_test_engineer_runs_as_g1(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = kpis_home(tmp_path)
    assert script.main(["kpis", *args, "--g2", "2026-12-03T10:42:00+00:00"]) == 0
    assert (
        "- Turnaround: 72 min from G1, estimate 45-90: met" in capsys.readouterr().out.splitlines()
    )


def test_kpis_g1_after_g2_is_a_usage_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = kpis_home(tmp_path)
    g1, g2 = "2026-12-03T12:00Z", "2026-12-03T11:00:00+00:00"
    with pytest.raises(SystemExit) as raised:
        script.main(["kpis", *args, "--g1", g1, "--g2", g2])
    assert raised.value.code == 2
    assert f"--g1 {g1} is after G2 {g2}" in capsys.readouterr().err


def test_kpis_a_defaulted_g1_after_a_given_g2_is_a_usage_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = kpis_home(tmp_path)
    with pytest.raises(SystemExit) as raised:
        script.main(["kpis", *args, "--g2", "2026-12-03T08:00Z"])
    assert raised.value.code == 2
    expected = "kpis: G1 2026-12-03T09:30:00+00:00 is after G2 2026-12-03T08:00:00+00:00"
    assert expected in capsys.readouterr().err


def test_kpis_a_given_g1_after_a_defaulted_g2_is_a_usage_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = kpis_home(tmp_path)
    with pytest.raises(SystemExit) as raised:
        script.main(["kpis", *args, "--g1", "2999-01-01T00:00Z"])
    assert raised.value.code == 2
    err = capsys.readouterr().err
    assert "kpis: G1 " in err
    assert " is after G2 " in err


def test_kpis_g1_equal_to_g2_is_accepted(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = kpis_home(tmp_path)
    argv = ["kpis", *args, "--g1", "2026-12-03T11:00Z", "--g2", "2026-12-03T11:00:00+00:00"]
    assert script.main(argv) == 0
    lines = capsys.readouterr().out.splitlines()
    assert any(line.startswith("- Turnaround: 0 min from G1") for line in lines)


def test_kpis_with_a_default_g1_that_is_not_a_time_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = kpis_home(tmp_path)
    bad = time_record("t3", "chg", "test-engineer", "garbage", "5.00")
    csvfile.write_rows(tmp_path / "agent-times.csv", times.AGENT_TIMES_HEADER, [bad])
    assert script.main(["kpis", *args]) == 3
    out = capsys.readouterr().out
    assert out.startswith("cannot read the records for the KPIs: ")
    assert "KPIs of" not in out


def test_kpis_without_g1_or_a_test_engineer_run_asks_for_g1(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = kpis_home(tmp_path)
    csvfile.write_rows(tmp_path / "agent-times.csv", times.AGENT_TIMES_HEADER, [])
    assert script.main(["kpis", *args]) == 0
    assert "- Turnaround: no G1 time; give --g1" in capsys.readouterr().out.splitlines()


def test_kpis_g2_defaults_to_now(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    args = kpis_home(tmp_path)
    assert script.main(["kpis", *args, "--g1", "2020-01-01T00:00Z"]) == 0
    lines = capsys.readouterr().out.splitlines()
    (turnaround,) = [line for line in lines if line.startswith("- Turnaround: ")]
    assert turnaround.endswith(" min from G1, estimate 45-90: not met")


def test_kpis_of_a_change_without_a_plan_row_says_no_estimate(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = kpis_home(tmp_path, plan="# Plan\n")
    assert (
        script.main(["kpis", *args, "--g1", "2026-12-03T10:00Z", "--g2", "2026-12-03T11:02Z"]) == 0
    )
    lines = capsys.readouterr().out.splitlines()
    assert "- Turnaround: 62 min from G1, no estimate" in lines
    assert any(line.endswith("Lead $12.30), no estimate") for line in lines)


@pytest.mark.parametrize("missing", ["--change", "--run"])
def test_kpis_without_change_or_run_is_a_usage_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], missing: str
) -> None:
    args = kpis_home(tmp_path)
    at = args.index(missing)
    del args[at : at + 2]
    with pytest.raises(SystemExit) as raised:
        script.main(["kpis", *args])
    assert raised.value.code == 2
    assert "kpis needs --change and --run" in capsys.readouterr().err


@pytest.mark.parametrize("option", ["--g1", "--g2"])
@pytest.mark.parametrize("text", ["2026-12-03T10:16", "2026-12-03", "yesterday"])
def test_kpis_refuses_a_time_without_a_zone_or_that_is_not_a_time(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], option: str, text: str
) -> None:
    args = kpis_home(tmp_path)
    with pytest.raises(SystemExit) as raised:
        script.main(["kpis", *args, option, text])
    assert raised.value.code == 2
    assert f"not an ISO time with a zone: {text}" in capsys.readouterr().err


@pytest.mark.parametrize(
    "option", ["--kpis", "--plan", "--defects", "--ledger", "--agent-times", "--lead-calls"]
)
def test_kpis_with_an_unreadable_record_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], option: str
) -> None:
    args = kpis_home(tmp_path)
    args[args.index(option) + 1] = str(tmp_path / "gone" / "record")
    assert script.main(["kpis", *args, "--g1", "2026-12-03T10:00Z"]) == 3
    out = capsys.readouterr().out
    assert out.startswith("cannot read the records for the KPIs: ")
    assert "KPIs of" not in out


def test_kpis_with_a_damaged_ledger_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = kpis_home(tmp_path)
    bad_ledger(tmp_path / "runs.csv", "short row")
    assert script.main(["kpis", *args]) == 3
    assert capsys.readouterr().out.startswith("cannot read the records for the KPIs: ")


# --- the roles action ------------------------------------------------------------

ESTIMATES_MD = (
    "# Estimates\n\n"
    "| Change | Archived | Size | Kind | Groups | Files | Estimate USD | Actual USD "
    "| Estimate min | Actual min |\n"
    "|---|---|---|---|---|---|---|---|---|---|\n"
    "| 2026-12-01-a | 2026-12-01 | small | team | 1 | 2 | 8-12 | 5.0 | 40-60 | 50 |\n"
    "| 2026-12-02-b | 2026-12-02 | small | team | 1 | 2 | 8-12 | 5.0 | 40-60 | 50 |\n"
)
REVIEWS_MD = (
    "## Reviews\n\n"
    "| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |\n"
    "|---|---|---|---|---|---|---|\n"
    "| code-reviewer | opus / high | 4 | 3 | 0 | 0 | 1 |\n"
)


def roles_home(tmp_path: Path) -> list[str]:
    """Write the records of two changes and return the roles options naming them.

    The reviews are read from ``<archive>/<change>/acceptance.md`` (option ``--archive``).
    """
    (tmp_path / "kpis.md").write_text(KPIS_MD, encoding="utf-8")
    (tmp_path / "estimates.md").write_text(ESTIMATES_MD, encoding="utf-8")
    for change in ("2026-12-01-a", "2026-12-02-b"):
        folder = tmp_path / "archive" / change
        folder.mkdir(parents=True)
        (folder / "acceptance.md").write_text(REVIEWS_MD, encoding="utf-8")
    ledger.write_ledger(
        tmp_path / "runs.csv",
        [
            row("a1", cost="1.00", agent="test-engineer", change="2026-12-01-a"),
            row("a2", cost="3.00", agent="test-engineer", change="2026-12-02-b"),
            row("a3", cost="4.00", agent="code-reviewer", change="2026-12-02-b"),
        ],
    )
    agent_rows = [
        time_record("t1", "2026-12-01-a", "test-engineer", "2026-12-01T10:00:00.000Z", "5.00"),
        time_record("t2", "2026-12-02-b", "test-engineer", "2026-12-02T10:00:00.000Z", "12.00"),
        time_record("c1", "2026-12-02-b", "code-reviewer", "2026-12-02T11:00:00.000Z", "4.00"),
    ]
    csvfile.write_rows(tmp_path / "agent-times.csv", times.AGENT_TIMES_HEADER, agent_rows)
    csvfile.write_rows(tmp_path / "lead-calls.csv", times.LEAD_CALLS_HEADER, [])
    (tmp_path / "defects.csv").write_text("id,severity,status,escaped\n", encoding="utf-8")
    csvfile.write_rows(tmp_path / "work-records.csv", work.HEADER, [])
    return [
        "--kpis", str(tmp_path / "kpis.md"), "--estimates", str(tmp_path / "estimates.md"),
        "--ledger", str(tmp_path / "runs.csv"), "--archive", str(tmp_path / "archive"),
        "--agent-times", str(tmp_path / "agent-times.csv"),
        "--lead-calls", str(tmp_path / "lead-calls.csv"),
        "--defects", str(tmp_path / "defects.csv"),
        "--records", str(tmp_path / "work-records.csv"),
    ]  # fmt: skip


def test_roles_reads_the_work_records_from_the_records_option(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = roles_home(tmp_path)
    base = dict.fromkeys(work.HEADER, "")
    rows = [
        {**base, "run_id": "t1", "change": "2026-12-01-a", "agent": "test-engineer"},
        {**base, "run_id": "t2", "change": "2026-12-02-b", "agent": "test-engineer"},
    ]
    rows[0]["tasks"] = "1.1, 2.1"
    rows[1]["tasks"] = "1.1, 2.1"
    csvfile.write_rows(tmp_path / "work-records.csv", work.HEADER, rows)
    assert script.main(["roles", *args]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert f"| test-engineer | 2 | - | {show('runs', 0.5)} | 50% | {show('$', 2.0)} |" in lines


def test_roles_prints_the_newest_window_with_a_row_per_role(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert script.main(["roles", *roles_home(tmp_path)]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == (
        "**Newest window, changes 1-2:** 2 roles with runs; every KPI is a trend (no target yet)."
    )
    assert (
        "| Role | Runs | Findings kept | Runs per group | Role overruns | Cost per run |" in lines
    )
    assert f"| test-engineer | 2 | - | - | 50% | {show('$', 2.0)} |" in lines
    # 8 findings over the two changes, 2 dismissed; the `other` box of 20 minutes
    assert f"| code-reviewer | 1 | 75% | - | 0% | {show('$', 4.0)} |" in lines


def test_roles_window_0_is_the_default_and_names_the_same_window(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = roles_home(tmp_path)
    assert script.main(["roles", *args]) == 0
    default = capsys.readouterr().out
    assert script.main(["roles", *args, "--window", "0"]) == 0
    assert capsys.readouterr().out == default


def test_roles_window_beyond_the_windows_exits_with_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert script.main(["roles", *roles_home(tmp_path), "--window", "1"]) == 2
    captured = capsys.readouterr()
    assert "roles: no window 1" in captured.err
    assert captured.out == ""


def test_roles_with_a_negative_window_is_a_usage_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as raised:
        script.main(["roles", *roles_home(tmp_path), "--window", "-1"])
    assert raised.value.code == 2
    assert "--window" in capsys.readouterr().err


@pytest.mark.parametrize(
    "option",
    [
        "--kpis",
        "--estimates",
        "--ledger",
        "--agent-times",
        "--lead-calls",
        "--defects",
        "--records",
    ],
)
def test_roles_with_an_unreadable_record_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], option: str
) -> None:
    args = roles_home(tmp_path)
    args[args.index(option) + 1] = str(tmp_path / "gone" / "record")
    assert script.main(["roles", *args]) == 3
    assert capsys.readouterr().out.startswith("cannot read the records for the roles: ")


def test_roles_with_a_record_without_the_agent_table_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = roles_home(tmp_path)
    (tmp_path / "kpis.md").write_text(KPIS_MD.split("## Agent KPIs")[0], encoding="utf-8")
    assert script.main(["roles", *args]) == 3
    out = capsys.readouterr().out
    assert out.startswith("cannot read the records for the roles: ")
    assert "no agent KPI table" in out


def test_roles_has_no_work_option(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    args = [*roles_home(tmp_path), "--work", str(tmp_path / "work-records.csv")]
    with pytest.raises(SystemExit) as raised:
        script.main(["roles", *args])
    assert raised.value.code == 2
    assert "--work" in capsys.readouterr().err


def test_roles_with_an_agent_table_missing_a_key_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    args = roles_home(tmp_path)
    lines = KPIS_MD.splitlines()
    kept = [line for line in lines if not line.startswith("| cost-per-run")]
    assert kept != lines
    path = tmp_path / "kpis.md"
    path.write_text("\n".join(kept) + "\n", encoding="utf-8")
    assert script.main(["roles", *args]) == 3
    expected = f"cannot read the records for the roles: {path}: no agent KPI 'cost-per-run'\n"
    assert capsys.readouterr().out == expected


@pytest.mark.parametrize(
    ("old", "new", "error"),
    [
        pytest.param(
            " Dismissed |",
            " Gone |",
            "the Reviews table has no 'Dismissed' column",
            id="no Dismissed column",
        ),
        pytest.param(
            " Findings |",
            " Found |",
            "the Reviews table has no 'Findings' column",
            id="no Findings column",
        ),
        pytest.param(
            "| 4 | 3 | 0 | 0 | 1 |\n",
            "| 4 |\n",
            "a Reviews row has fewer cells than its header",
            id="a short row",
        ),
    ],
)
def test_roles_with_an_unreadable_reviews_table_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], old: str, new: str, error: str
) -> None:
    args = roles_home(tmp_path)
    file = tmp_path / "archive" / "2026-12-01-a" / "acceptance.md"
    assert old in REVIEWS_MD
    file.write_text(REVIEWS_MD.replace(old, new), encoding="utf-8")
    assert script.main(["roles", *args]) == 3
    assert capsys.readouterr().out == f"cannot read the records for the roles: {file}: {error}\n"
