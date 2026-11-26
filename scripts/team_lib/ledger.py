"""The cost ledger ``docs/team/agent-runs.csv``: rows, merging and summaries.

One row per run and model. The key is ``(run_id, model)``: a later harvest of
a run that grew replaces its row, and rows whose transcript is gone are kept,
so the ledger outlives Claude Code's transcript cleanup. Dates are UTC days.
"""

import csv
import os
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from team_lib.pricing import ModelPrice, cost
from team_lib.transcripts import MessageUsage, RunUsage

HEADER = [
    "run_id", "date", "change", "agent", "model", "effort", "messages", "input",
    "cache_write_5m", "cache_write_1h", "cache_read", "output", "web_searches", "cost_usd",
]  # fmt: skip
TOKENS = ("input", "cache_write_5m", "cache_write_1h", "cache_read", "output")
Row = dict[str, str]


@dataclass(frozen=True)
class Group:
    """Summed ledger rows of one agent, model and effort."""

    agent: str
    model: str
    effort: str
    runs: int
    rows: int
    tokens: int
    cost: float
    unpriced: int


def _total(field: str, messages: list[MessageUsage]) -> str:
    return str(sum(getattr(m, field) for m in messages))


def _row(
    run: RunUsage, model: str, messages: list[MessageUsage], prices: dict[str, ModelPrice]
) -> Row:
    efforts = {m.effort for m in messages}
    costs = [cost(m, prices) for m in messages]
    priced = [c for c in costs if c is not None]
    return {
        "run_id": run.run_id,
        "date": run.date,
        "change": run.change,
        "agent": run.agent,
        "model": model,
        "effort": efforts.pop() if len(efforts) == 1 else "mixed",
        "messages": str(len(messages)),
        **{field: _total(field, messages) for field in (*TOKENS, "web_searches")},
        "cost_usd": f"{sum(priced):.6f}" if len(priced) == len(costs) else "",
    }


def rows_for(run: RunUsage, prices: dict[str, ModelPrice]) -> tuple[list[Row], set[str]]:
    """Return the ledger rows of one run (one per model) and the models without a price."""
    by_model: dict[str, list[MessageUsage]] = defaultdict(list)
    for message in run.messages:
        by_model[message.model].append(message)
    rows = [_row(run, model, messages, prices) for model, messages in sorted(by_model.items())]
    return rows, {model for model in by_model if model not in prices}


def merge(existing: list[Row], new: list[Row]) -> list[Row]:
    """Replace existing rows by ``(run_id, model)``, keep the others, sort by date and key."""
    merged = {(r["run_id"], r["model"]): r for r in existing}
    merged.update({(r["run_id"], r["model"]): r for r in new})
    return sorted(merged.values(), key=lambda r: (r["date"], r["run_id"], r["model"]))


def _check(path: Path, number: int, row: Row) -> None:
    if None in row or None in row.values():
        raise ValueError(f"{path}: line {number} does not have the {len(HEADER)} ledger fields")
    try:
        for field in ("messages", *TOKENS, "web_searches"):
            int(row[field])
        if row["cost_usd"]:
            float(row["cost_usd"])
    except ValueError:
        raise ValueError(f"{path}: line {number} has a value that is not a number") from None


def read_ledger(path: Path) -> list[Row]:
    """Read the ledger; a missing file is an empty ledger.

    Raises:
        OSError: the file exists but cannot be read.
        ValueError: the header is not the ledger header, a row has more or fewer
            fields than the header, or a number column holds something else (for
            example after a hand edit). The message names the file and line, and
            nothing is rewritten.
    """
    if not path.exists():
        return []
    try:
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
            header = reader.fieldnames
    except csv.Error as error:
        raise ValueError(f"{path}: not a readable CSV file ({error})") from None
    if header != HEADER:
        raise ValueError(f"{path}: the header is not the ledger header")
    for number, row in enumerate(rows, start=2):
        _check(path, number, row)
    return rows


def write_ledger(path: Path, rows: list[Row]) -> None:
    """Write the ledger with its header, replacing the file only once it is complete."""
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=HEADER, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, path)


def select(
    rows: list[Row], change: str | None = None, since: str | None = None, run: str | None = None
) -> list[Row]:
    """Return the rows of one change, from a UTC date (``YYYY-MM-DD``) on, and/or of one run."""
    return [
        r
        for r in rows
        if (change is None or r["change"] == change)
        and (since is None or r["date"] >= since)
        and (run is None or r["run_id"] == run)
    ]


def summarize(rows: list[Row]) -> list[Group]:
    """Sum rows per agent, model and effort."""
    groups: dict[tuple[str, str, str], list[Row]] = defaultdict(list)
    for row in rows:
        groups[(row["agent"], row["model"], row["effort"])].append(row)
    return [
        Group(
            *key,
            runs=len({r["run_id"] for r in group}),
            rows=len(group),
            tokens=sum(int(r[f]) for r in group for f in TOKENS),
            cost=sum(float(r["cost_usd"]) for r in group if r["cost_usd"]),
            unpriced=sum(1 for r in group if not r["cost_usd"]),
        )
        for key, group in sorted(groups.items())
    ]
