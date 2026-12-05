"""The test of the agent cost script that reads the real price table (area rule, ADR-36 decision 6).

Split from ``tests/tooling/unit/test_agent_costs.py``: it loads ``docs/team/prices.json``
(records) with the pricing code (tooling), so it lies in ``tests/shared``.
"""

from pathlib import Path

from team_lib import pricing


def test_the_real_price_table_loads() -> None:
    prices = pricing.load_prices(
        Path(__file__).resolve().parents[3] / "docs" / "team" / "prices.json"
    )
    assert {"claude-opus-5-5", "claude-sonnet-5-5"} <= set(prices)
