"""Tests of the Lead's calls and cost per lifecycle phase per change (``lead_phases``)."""

from pathlib import Path

import pytest

from team_lib import kinds, lead_phases, pricing
from team_lib.lead_phases import PhaseRow, PhaseState
from team_support.lead_lines import Line, asst, use
from team_support.transcript_files import prices_file

RULES = kinds.kind_rules({"workflow tasks": "steps.py"})


@pytest.fixture
def prices(tmp_path: Path) -> dict[str, pricing.ModelPrice]:
    return pricing.load_prices(prices_file(tmp_path))


def agent(call_id: str, description: str, subagent_type: str | None = None) -> dict[str, object]:
    if subagent_type is None:
        return use(call_id, "Agent", description=description, prompt="x")
    return use(call_id, "Agent", description=description, prompt="x", subagent_type=subagent_type)


def notice(call_id: str, what: str, change: str, quote: str = "'") -> dict[str, object]:
    command = (
        "uv run python scripts/team/notify.py send "
        f"--title {quote}{what}: {change}{quote} --text {quote}done{quote}"
    )
    return use(call_id, "Bash", command=command)


def bash(call_id: str, command: str) -> dict[str, object]:
    return use(call_id, "Bash", command=command)


def lines_of(*groups: list[dict[str, object]]) -> list[Line]:
    return [asst(i, *blocks) for i, blocks in enumerate(groups)]


def counts(
    groups: list[list[dict[str, object]]], prices: dict[str, pricing.ModelPrice]
) -> list[tuple[str, str, int]]:
    rows = lead_phases.phase_rows(lines_of(*groups), prices, RULES, PhaseState())
    return [(r.change, r.phase, r.calls) for r in rows]


def read(call_id: str) -> list[dict[str, object]]:
    return [use(call_id, "Read", file_path="/x")]


def test_the_phases_and_the_rituals_name() -> None:
    assert lead_phases.PHASES == ("PROPOSE", "BUILD", "VERIFY", "G2", "CLOSE")
    assert lead_phases.RITUALS == "rituals"


def test_the_change_comes_from_an_agent_description_prefix(
    prices: dict[str, pricing.ModelPrice],
) -> None:
    got = counts([[agent("a1", "[alpha] explore")], read("r1")], prices)
    assert got == [("alpha", "PROPOSE", 2)]


def test_the_change_comes_from_a_bash_description_prefix(
    prices: dict[str, pricing.ModelPrice],
) -> None:
    call = use("b1", "Bash", command="ls", description="[alpha] list")
    assert counts([[call], read("r1")], prices) == [("alpha", "PROPOSE", 2)]


@pytest.mark.parametrize("quote", ["'", '"'])
def test_the_change_comes_from_a_g1_notice_title(
    prices: dict[str, pricing.ModelPrice], quote: str
) -> None:
    got = counts([[notice("n1", "G1", "beta", quote)], read("r1")], prices)
    assert got == [("beta", "PROPOSE", 1), ("beta", "BUILD", 1)]


def test_a_description_without_a_prefix_keeps_the_change(
    prices: dict[str, pricing.ModelPrice],
) -> None:
    got = counts([[agent("a1", "[alpha] explore")], [agent("a2", "plain")]], prices)
    assert got == [("alpha", "PROPOSE", 2)]


def test_calls_before_any_marker_are_adhoc_rituals(
    prices: dict[str, pricing.ModelPrice],
) -> None:
    assert counts([read("r1"), read("r2")], prices) == [("adhoc", "rituals", 2)]


def test_a_call_is_counted_once_per_tool_use_id(prices: dict[str, pricing.ModelPrice]) -> None:
    line = asst(0, agent("a1", "[alpha] x"), *read("r1"))
    rows = lead_phases.phase_rows([line, line], prices, RULES, PhaseState())
    assert [(r.change, r.phase, r.calls) for r in rows] == [("alpha", "PROPOSE", 2)]


def test_a_test_engineer_run_starts_build(prices: dict[str, pricing.ModelPrice]) -> None:
    got = counts([[agent("a1", "[alpha] write tests", "test-engineer")], read("r1")], prices)
    assert got == [("alpha", "PROPOSE", 1), ("alpha", "BUILD", 1)]


def test_a_red_check_starts_build(prices: dict[str, pricing.ModelPrice]) -> None:
    red = bash("b2", "uv run python scripts/steps.py red alpha")
    got = counts([[agent("a1", "[alpha] plan")], [red], read("r1")], prices)
    assert got == [("alpha", "PROPOSE", 2), ("alpha", "BUILD", 1)]


def test_the_verify_task_starts_verify(prices: dict[str, pricing.ModelPrice]) -> None:
    verify = bash("b2", "uv run python scripts/steps.py verify alpha")
    got = counts([[notice("n1", "G1", "alpha")], [verify], read("r1")], prices)
    assert got == [("alpha", "PROPOSE", 1), ("alpha", "BUILD", 1), ("alpha", "VERIFY", 1)]


def test_a_review_diff_in_propose_does_not_start_verify(
    prices: dict[str, pricing.ModelPrice],
) -> None:
    verify = bash("b2", "uv run python scripts/steps.py verify alpha")
    got = counts([[agent("a1", "[alpha] plan")], [verify], read("r1")], prices)
    assert got == [("alpha", "PROPOSE", 3)]


def test_a_notice_title_is_matched_without_a_script_name(
    prices: dict[str, pricing.ModelPrice],
) -> None:
    call = bash("n1", "anything.py send --title 'G1: c' --text 'x'")
    assert counts([[call], read("r1")], prices) == [("c", "PROPOSE", 1), ("c", "BUILD", 1)]


def test_g2_starts_the_g2_phase(prices: dict[str, pricing.ModelPrice]) -> None:
    got = counts([[notice("n1", "G1", "alpha")], [notice("n2", "G2", "alpha")], read("r1")], prices)
    assert got == [("alpha", "PROPOSE", 1), ("alpha", "BUILD", 1), ("alpha", "G2", 1)]


def test_a_commit_after_g2_starts_close(prices: dict[str, pricing.ModelPrice]) -> None:
    commit = bash("b2", "git commit -m x")
    groups = [[notice("n1", "G2", "alpha")], [commit], read("r1")]
    got = counts(groups, prices)
    assert got == [("alpha", "PROPOSE", 1), ("alpha", "G2", 1), ("alpha", "CLOSE", 1)]


def test_a_commit_before_g2_does_not_start_close(prices: dict[str, pricing.ModelPrice]) -> None:
    commit = bash("b2", "git commit -m x")
    got = counts([[agent("a1", "[alpha] plan")], [commit], read("r1")], prices)
    assert got == [("alpha", "PROPOSE", 3)]


def usage_line(
    sec: int, msg_id: str, model: str, blocks: list[dict[str, object]], tokens: int
) -> Line:
    line = asst(sec, *blocks)
    message = line["message"]
    assert isinstance(message, dict)
    message["id"] = msg_id
    message["model"] = model
    message["usage"] = {"input_tokens": tokens, "output_tokens": 0}
    return line


def test_a_message_id_s_cost_is_counted_once(prices: dict[str, pricing.ModelPrice]) -> None:
    first = usage_line(0, "m1", "big", [agent("a1", "[alpha] x")], 1_000_000)
    second = usage_line(1, "m1", "big", read("r1"), 1_000_000)
    (row,) = lead_phases.phase_rows([first, second], prices, RULES, PhaseState())
    assert (row.calls, row.cost) == (2, pytest.approx(4.0))


def test_an_unpriced_model_gives_no_cost(prices: dict[str, pricing.ModelPrice]) -> None:
    priced = usage_line(0, "m1", "big", [agent("a1", "[alpha] x")], 1_000_000)
    unknown = usage_line(1, "m2", "mystery", read("r1"), 1_000_000)
    (row,) = lead_phases.phase_rows([priced, unknown], prices, RULES, PhaseState())
    assert row.cost is None


def test_merge_sums_the_same_change_and_phase_across_sessions() -> None:
    rows = [
        PhaseRow("a", "BUILD", 2, 1.5),
        PhaseRow("b", "BUILD", 1, 1.0),
        PhaseRow("a", "BUILD", 3, 2.0),
        PhaseRow("b", "BUILD", 4, None),
    ]
    assert lead_phases.merge(rows) == [
        PhaseRow("a", "BUILD", 5, 3.5),
        PhaseRow("b", "BUILD", 5, None),
    ]


def test_the_phase_table_text() -> None:
    rows = [
        PhaseRow("keep-tests-off-real-records", "BUILD", 40, 3.12),
        PhaseRow("keep-tests-off-real-records", "G2", 12, 9.36),
    ]
    assert lead_phases.format_phase_table(rows) == (
        f"{NEW_HEADING}\n"
        "\n"
        "| Change | Phase | Calls | Cost USD | Cost % |\n"
        "|---|---|---|---|---|\n"
        "| keep-tests-off-real-records | BUILD | 40 | 3.12 | 25 |\n"
        "| keep-tests-off-real-records | G2 | 12 | 9.36 | 75 |\n"
        "\n"
        "Total: 2 rows, 52 calls, $12.48"
    )


def test_an_unpriced_row_shows_dashes_and_stays_out_of_the_total() -> None:
    text = lead_phases.format_phase_table(
        [PhaseRow("a", "BUILD", 2, 4.0), PhaseRow("a", "G2", 3, None)]
    )
    assert "| a | BUILD | 2 | 4.00 | 100 |" in text
    assert "| a | G2 | 3 | - | - |" in text
    assert text.splitlines()[-1] == ("Total: 2 rows, 5 calls, $4.00; 1 row without a price")


NEW_HEADING = (
    "Lead calls and cost per phase (marked by the G1 and G2 notices, the first red check or "
    "test-engineer run, the first review diff after it, and the commit after G2; a call "
    "belongs to the change last named by a run, a notice or an [adhoc] run)"
)


def test_the_heading_states_the_markers_and_the_limit() -> None:
    assert lead_phases.HEADING == NEW_HEADING
    assert lead_phases.format_phase_table([]).splitlines()[0] == NEW_HEADING


def test_a_tool_block_without_input_or_with_null_input_is_counted_without_a_crash(
    prices: dict[str, pricing.ModelPrice],
) -> None:
    no_input: dict[str, object] = {"type": "tool_use", "id": "b1", "name": "Bash"}
    null_input: dict[str, object] = {"type": "tool_use", "id": "b2", "name": "Bash", "input": None}
    got = counts([[no_input], [null_input], read("r1")], prices)
    assert got == [("adhoc", "rituals", 3)]


def test_a_chained_commit_and_notice_still_starts_close(
    prices: dict[str, pricing.ModelPrice],
) -> None:
    chained = bash(
        "b2",
        "git commit -m x && uv run python scripts/team/anything.py send "
        "--title 'Committed: alpha' --text y",
    )
    got = counts([[notice("n1", "G2", "alpha")], [chained], read("r1")], prices)
    assert ("alpha", "CLOSE", 1) in got


def test_a_line_whose_model_is_null_adds_no_cost(prices: dict[str, pricing.ModelPrice]) -> None:
    line = usage_line(0, "m1", "big", read("r1"), 1_000_000)
    message = line["message"]
    assert isinstance(message, dict)
    message["model"] = None
    (row,) = lead_phases.phase_rows([line], prices, RULES, PhaseState())
    assert (row.calls, row.cost) == (1, 0.0)


def test_a_grooming_notice_moves_later_calls_to_adhoc_rituals(
    prices: dict[str, pricing.ModelPrice],
) -> None:
    groups = [[agent("a1", "[alpha] x")], [notice("n1", "Grooming", "adhoc")], read("r1")]
    assert counts(groups, prices) == [("alpha", "PROPOSE", 1), ("adhoc", "rituals", 2)]


def test_a_closed_notice_switches_the_change_without_moving_the_phase(
    prices: dict[str, pricing.ModelPrice],
) -> None:
    groups = [[notice("n1", "G1", "x")], [notice("n2", "Closed", "x")], read("r1")]
    assert counts(groups, prices) == [("x", "PROPOSE", 1), ("x", "BUILD", 2)]
    other = [[notice("n1", "G1", "alpha")], [notice("n2", "Closed", "x")], read("r1")]
    assert counts(other, prices) == [("alpha", "PROPOSE", 1), ("x", "PROPOSE", 2)]


def test_the_state_carries_across_sessions(prices: dict[str, pricing.ModelPrice]) -> None:
    state = PhaseState()
    first = lines_of([notice("n1", "G2", "alpha")])
    second = lines_of([bash("b2", "git commit -m x")], read("r1"))
    rows = lead_phases.phase_rows(first, prices, RULES, state)
    rows += lead_phases.phase_rows(second, prices, RULES, state)
    got = [(r.change, r.phase, r.calls) for r in lead_phases.merge(rows)]
    assert got == [("alpha", "PROPOSE", 1), ("alpha", "G2", 1), ("alpha", "CLOSE", 1)]


def test_a_line_repeated_in_a_second_session_is_counted_once(
    prices: dict[str, pricing.ModelPrice],
) -> None:
    state = PhaseState()
    line = usage_line(0, "m1", "big", [agent("a1", "[alpha] x")], 1_000_000)
    lead_phases.phase_rows([line], prices, RULES, state)
    assert lead_phases.phase_rows([line], prices, RULES, state) == []


@pytest.mark.parametrize("start", ["verify", "g2"])
def test_a_red_check_or_test_engineer_run_after_build_keeps_the_phase(
    prices: dict[str, pricing.ModelPrice], start: str
) -> None:
    marker = bash("b2", "uv run python scripts/steps.py verify alpha")
    if start == "g2":
        marker = notice("n2", "G2", "alpha")
    red = bash("b3", "uv run python scripts/steps.py red alpha")
    engineer = agent("a1", "[alpha] tests", "test-engineer")
    phase = "VERIFY" if start == "verify" else "G2"
    groups = [[notice("n1", "G1", "alpha")], [marker], [red], [engineer], read("r1")]
    got = counts(groups, prices)
    assert got == [("alpha", "PROPOSE", 1), ("alpha", "BUILD", 1), ("alpha", phase, 3)]


def test_merge_orders_the_phases_by_the_lifecycle() -> None:
    rows = [PhaseRow("a", "CLOSE", 1, 1.0), PhaseRow("a", "BUILD", 1, 1.0)]
    assert [row.phase for row in lead_phases.merge(rows)] == ["BUILD", "CLOSE"]


def test_change_total_sums_only_the_named_change_and_counts_the_unpriced_rows() -> None:
    rows = [
        PhaseRow("a", "BUILD", 2, 1.5),
        PhaseRow("b", "BUILD", 1, 9.0),
        PhaseRow("a", "G2", 3, None),
        PhaseRow("a", "CLOSE", 1, 2.0),
        PhaseRow("b", "G2", 1, None),
    ]
    assert lead_phases.change_total(rows, "a") == (3.5, 1, 3)
    assert lead_phases.change_total(rows, "b") == (9.0, 1, 2)
    assert lead_phases.change_total(rows, "c") == (0.0, 0, 0)


def test_the_total_line_counts_the_rows_without_a_price() -> None:
    one = lead_phases.format_phase_table(
        [PhaseRow("a", "BUILD", 2, 4.0), PhaseRow("a", "G2", 3, None)]
    )
    assert one.splitlines()[-1] == "Total: 2 rows, 5 calls, $4.00; 1 row without a price"
    two = lead_phases.format_phase_table(
        [PhaseRow("a", "BUILD", 2, None), PhaseRow("a", "G2", 3, None)]
    )
    assert two.splitlines()[-1] == "Total: 2 rows, 5 calls, $0.00; 2 rows without a price"


def test_the_table_still_has_one_row_per_change_and_phase_when_a_change_is_resumed(
    prices: dict[str, pricing.ModelPrice],
) -> None:
    """Boundary guard (D6): recording each stretch's session and times leaves the table alone."""
    groups = [
        [notice("n1", "G1", "alpha")],
        read("r1"),
        [agent("a1", "[beta] x")],
        [agent("a2", "[alpha] y")],
    ]
    rows = lead_phases.merge(lead_phases.phase_rows(lines_of(*groups), prices, RULES, PhaseState()))
    assert rows == [
        PhaseRow("alpha", "PROPOSE", 1, 0.0),
        PhaseRow("alpha", "BUILD", 2, 0.0),
        PhaseRow("beta", "PROPOSE", 1, 0.0),
    ]
    assert lead_phases.format_phase_table(rows).splitlines()[2:5] == [
        "| Change | Phase | Calls | Cost USD | Cost % |",
        "|---|---|---|---|---|",
        "| alpha | PROPOSE | 1 | 0.00 | - |",
    ]


def test_a_description_naming_test_engineer_is_no_marker(
    prices: dict[str, pricing.ModelPrice],
) -> None:
    got = counts([[agent("a1", "[alpha] test-engineer notes", "explorer")], read("r1")], prices)
    assert got == [("alpha", "PROPOSE", 2)]
