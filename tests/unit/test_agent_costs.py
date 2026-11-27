"""Tests of the agent cost script and its helper modules.

The script reads the run transcripts Claude Code stores under
``~/.claude/projects/<slug>/``, prices each API response from
``docs/team/prices.json`` and keeps one ledger row per run and model. The
transcripts here are synthetic: shaped like the real records (an ``assistant``
line with ``message.id``, ``message.model``, ``message.usage``, ``effort`` and
``timestamp``; the same response repeated once per content block) with
invented numbers.
"""

import json
from pathlib import Path

import pytest

import agent_costs as script
from team_lib import ledger, pricing, transcripts

REPO = Path("/work/my_repo")
PRICES = {
    "source": "test",
    "as_of": "2026-11-26",
    "models": {
        "big": {
            "input": 4,
            "output": 20,
            "cache_read": 0.2,
            "cache_write_5m": 5,
            "cache_write_1h": 8,
        },
        "small": {
            "input": 1,
            "output": 2,
            "cache_read": 0.1,
            "cache_write_5m": 1,
            "cache_write_1h": 2,
            "long_prompt": {
                "threshold": 100_000,
                "input": 10,
                "output": 20,
                "cache_read": 1,
                "cache_write_5m": 10,
                "cache_write_1h": 20,
            },
        },
    },
}


def response(
    msg_id: str,
    model: str = "big",
    effort: str = "high",
    *,
    inp: int = 0,
    out: int = 0,
    read: int = 0,
    w5: int = 0,
    w1: int = 0,
    web: int = 0,
    day: str = "2026-11-25",
) -> dict[str, object]:
    """One assistant record as Claude Code writes it."""
    return {
        "type": "assistant",
        "timestamp": f"{day}T10:00:00.000Z",
        "effort": effort,
        "message": {
            "id": msg_id,
            "model": model,
            "usage": {
                "input_tokens": inp,
                "output_tokens": out,
                "cache_read_input_tokens": read,
                "cache_creation_input_tokens": w5 + w1,
                "cache_creation": {
                    "ephemeral_5m_input_tokens": w5,
                    "ephemeral_1h_input_tokens": w1,
                },
                "server_tool_use": {"web_search_requests": web},
            },
        },
    }


def write_jsonl(path: Path, records: list[object], extra_lines: tuple[str, ...] = ()) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(r) for r in records] + list(extra_lines)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def project(home: Path) -> Path:
    return transcripts.project_dir(REPO, home)


def add_subagent(
    home: Path, session: str, agent_id: str, meta: dict[str, object], records: list[object]
) -> None:
    folder = project(home) / session / "subagents"
    write_jsonl(folder / f"agent-{agent_id}.jsonl", records)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"agent-{agent_id}.meta.json").write_text(json.dumps(meta), encoding="utf-8")


def add_session(home: Path, session: str, records: list[object]) -> None:
    write_jsonl(project(home) / f"{session}.jsonl", records)


def prices_file(tmp_path: Path) -> Path:
    path = tmp_path / "prices.json"
    path.write_text(json.dumps(PRICES), encoding="utf-8")
    return path


# --- transcripts ---------------------------------------------------------------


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
    runs = {r.run_id: r for r in transcripts.runs(project(tmp_path))}
    assert sorted(runs) == ["a1", "s1"]
    assert (runs["a1"].agent, runs["a1"].change, runs["a1"].date) == (
        "code-reviewer",
        "add-x",
        "2026-11-24",
    )
    assert (runs["s1"].agent, runs["s1"].change) == ("lead", "session")


def test_a_response_repeated_per_content_block_counts_once(tmp_path: Path) -> None:
    add_session(tmp_path, "s1", [response("m1", out=7)] * 3 + [response("m2", out=1)])
    (run,) = transcripts.runs(project(tmp_path))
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
    (run,) = transcripts.runs(project(tmp_path))
    assert [m.input for m in run.messages] == [3]
    assert run.skipped == 4


def test_a_transcript_that_vanishes_is_skipped_and_counted(tmp_path: Path) -> None:
    gone = tmp_path / "gone.jsonl"
    run = transcripts.read_run(gone, "x", "lead", "session")
    assert (run.messages, run.skipped) == ((), 1)


def test_a_run_is_dated_by_its_last_response_in_utc(tmp_path: Path) -> None:
    add_session(
        tmp_path, "s1", [response("m1", day="2026-11-24"), response("m2", day="2026-11-26")]
    )
    (run,) = transcripts.runs(project(tmp_path))
    assert run.date == "2026-11-26"


def test_a_subagent_without_meta_is_still_read(tmp_path: Path) -> None:
    write_jsonl(project(tmp_path) / "s1" / "subagents" / "agent-a9.jsonl", [response("m1")])
    (run,) = transcripts.runs(project(tmp_path))
    assert (run.run_id, run.agent, run.change) == ("a9", "unknown", "adhoc")


def test_usage_fields_are_read(tmp_path: Path) -> None:
    add_session(tmp_path, "s1", [response("m1", inp=1, out=2, read=3, w5=4, w1=5, web=6)])
    (run,) = transcripts.runs(project(tmp_path))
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
    (run,) = transcripts.runs(project(tmp_path))
    assert (run.messages[0].cache_write_5m, run.messages[0].cache_write_1h) == (9, 0)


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


def test_the_real_price_table_loads() -> None:
    prices = pricing.load_prices(
        Path(__file__).resolve().parents[2] / "docs" / "team" / "prices.json"
    )
    assert {"claude-opus-5-5", "claude-sonnet-5-5"} <= set(prices)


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
    assert "cannot read the prices" in capsys.readouterr().out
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
