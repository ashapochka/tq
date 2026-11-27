"""The pieces of the ``work`` report table: cost, findings and the total line.

A cost is the sum of the ledger rows of some runs. When any of those rows has no
price the sum would be too low, so it is shown as ``-``, as ``report`` does,
never as a false 0.00.
"""

from team_lib.csvfile import Row


def cost_of(run_ids: set[str], ledger_rows: list[Row]) -> tuple[float, bool]:
    """Return the sum of the priced ledger rows of the runs, and whether any of their
    rows has no price. A run without ledger rows adds nothing."""
    mine = [r for r in ledger_rows if r["run_id"] in run_ids]
    return sum(float(r["cost_usd"] or 0) for r in mine), any(not r["cost_usd"] for r in mine)


def cost_cell(cost: float, unpriced: bool) -> str:
    """Format a cost with two decimals, or ``-`` when it is unpriced."""
    return "-" if unpriced else f"{cost:.2f}"


def findings_cell(findings: tuple[tuple[str, str], ...]) -> str:
    """Format ``N (a blocker, b major, c minor)``, naming only the severities present."""
    severities = [severity for _, severity in findings]
    parts = [f"{severities.count(s)} {s}" for s in ("blocker", "major", "minor") if s in severities]
    return f"{len(findings)} ({', '.join(parts)})" if findings else "-"


def total_line(records: list[Row], ledger_rows: list[Row]) -> str:
    """Return the total over every given run once, with the runs lacking a record."""
    ids = {r["run_id"] for r in records}
    cost, unpriced = cost_of(ids, ledger_rows)
    line = f"\nTotal {cost_cell(cost, unpriced)} over {len(ids)} runs"
    without = sum(r["record"] != "yes" for r in records)
    if without:
        line += f"; {without} run{'' if without == 1 else 's'} without a record"
    return line
