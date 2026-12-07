"""The tests of the agent cost script that read the real map and records (ADR-36 decision 6).

Split from ``tests/team/unit/test_agent_costs.py``: they load ``docs/team/prices.json``
(records) with the pricing code, or read this repository's map, so they lie in ``tests/shared``.
"""

from pathlib import Path

import agent_costs as script
from team_lib import pricing

ROOT_OF_REPO = Path(__file__).resolve().parents[3]


def test_the_real_price_table_loads() -> None:
    prices = pricing.load_prices(
        Path(__file__).resolve().parents[3] / "docs" / "team" / "prices.json"
    )
    assert {"claude-opus-5-5", "claude-sonnet-5-5"} <= set(prices)


def test_the_hidden_paths_come_from_the_two_record_homes() -> None:
    run_home = ROOT_OF_REPO / "records" / "team"
    carried_home = ROOT_OF_REPO / "docs" / "team"
    paths = script.hidden_paths()
    assert paths["ledger"] == run_home / "agent-runs.csv"
    assert paths["records"] == run_home / "work-records.csv"
    assert paths["agent-times"] == run_home / "agent-times.csv"
    assert paths["lead-calls"] == run_home / "lead-calls.csv"
    assert paths["defects"] == run_home / "defects.csv"
    assert paths["prices"] == carried_home / "prices.json"
    assert paths["kpis"] == carried_home / "kpis.md"
