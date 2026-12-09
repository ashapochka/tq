"""The KPI lines of one change, for the G2 report (``agent_costs.py kpis``).

Part of ``kpis.py``, which re-exports ``change_lines``.
"""

import statistics
from collections.abc import Callable
from dataclasses import dataclass

from .kpi_measure import (
    MET,
    NOT_MET,
    Records,
    box,
    cost,
    judge,
    over,
    pack_seconds,
    qa_engineer_minutes,
    runs_of,
    show,
    target_text,
)
from .kpi_records import PlanEstimate, Target


@dataclass(frozen=True)
class _Change:
    """What the lines of one change are computed from."""

    records: Records
    name: str
    target: Target
    boxes: dict[str, int]
    estimate: PlanEstimate | None
    minutes: int | None
    session_cost: float

    @property
    def agents_cost(self) -> float:
        return sum(cost(run) for run in self.records.runs if run["change"] == self.name)

    @property
    def title(self) -> str:
        return f"- {self.target.name}: "

    def verdict(self, value: float) -> str:
        """The ending of a line judged by the target: ``: met (<= 150 s)``, or `` (trend)``."""
        verdict = judge(self.target, value)
        return " (trend)" if verdict == "trend" else f": {verdict} ({target_text(self.target)})"


def _met(value: float, high: float) -> str:
    return MET if value <= high else NOT_MET


def _turnaround(c: _Change) -> str:
    if c.minutes is None:
        return f"{c.title}no G1 time; give --g1"
    line = f"{c.title}{c.minutes} min from G1, "
    if c.estimate is None:
        return f"{line}no estimate"
    estimate = f"{c.estimate.minutes_low}-{c.estimate.minutes_high}"
    return f"{line}estimate {estimate}: {_met(c.minutes, c.estimate.minutes_high)}"


def _cost_line(c: _Change) -> str:
    total = c.agents_cost + c.session_cost
    line = (
        f"{c.title}${total:.2f} (agents ${c.agents_cost:.2f}, Lead session ${c.session_cost:.2f}), "
    )
    if c.estimate is None:
        return f"{line}no estimate"
    estimate = f"${c.estimate.cost_low:g}-{c.estimate.cost_high:g}"
    return f"{line}estimate {estimate}: {_met(total, c.estimate.cost_high)}"


def _escapes_line(c: _Change) -> str:
    return f"{c.title}counted at retros, once found"


def _qa_pack_line(c: _Change) -> str:
    packs = pack_seconds(c.records, {c.name})
    if not packs:
        return f"{c.title}no qa-end pass"
    median = statistics.median(packs)
    passes = "pass" if len(packs) == 1 else "passes"
    head = f"{c.title}{show('s', median)}, the median of {len(packs)} qa-end {passes}"
    return head + c.verdict(median)


def _qa_engineer_line(c: _Change) -> str:
    minutes = qa_engineer_minutes(c.records, {c.name})
    if not minutes:
        return f"{c.title}no QA engineer run"
    longest = max(minutes)
    runs = "run" if len(minutes) == 1 else "runs"
    head = f"{c.title}{show('min', longest)}, the longest of {len(minutes)} {runs}"
    return head + c.verdict(longest)


def _lead_share_line(c: _Change) -> str:
    if c.estimate is None:
        return f"{c.title}no estimate"
    if c.estimate.kind is None:
        return f"{c.title}no kind in the work plan row; set its Kind to team or other"
    total = c.session_cost + c.agents_cost
    if total == 0:
        return f"{c.title}no cost recorded"
    share = 100 * c.session_cost / total
    return f"{c.title}{show('%', share)}{c.verdict(share)}"


def _overruns_line(c: _Change) -> str:
    runs = runs_of(c.records, {c.name})
    if not runs:
        return f"{c.title}no agent run"
    late = [run for run in runs if over(run, c.boxes)]
    share = 100 * len(late) / len(runs)
    noun = "run" if len(runs) == 1 else "runs"
    line = f"{c.title}{show('%', share)}, {len(late)} of {len(runs)} {noun}{c.verdict(share)}"
    names = [f"{r['agent']} {float(r['minutes']):.1f} min (box {box(r, c.boxes)})" for r in late]
    return f"{line}; over: {', '.join(names)}" if late else line


LINES: dict[str, Callable[[_Change], str]] = {
    "turnaround": _turnaround,
    "cost": _cost_line,
    "escapes": _escapes_line,
    "qa-pack": _qa_pack_line,
    "qa-engineer": _qa_engineer_line,
    "lead-share-team": _lead_share_line,
    "lead-share-other": _lead_share_line,
    "overruns": _overruns_line,
}


def _shows_another_kind(target: Target, kind: str | None) -> bool:
    """Whether the target is a lead share of a kind that the change does not have."""
    return (
        target.key.startswith("lead-share-")
        and kind is not None
        and target.key != f"lead-share-{kind}"
    )


def change_lines(
    records: Records,
    change: str,
    targets: list[Target],
    boxes: dict[str, int],
    estimate: PlanEstimate | None,
    minutes: int | None,
    session_cost: float,
) -> list[str]:
    """Return one line per target for ``change``, in the record's order (the G2 report).

    A lead-share target of the other kind than the change's is left out.
    """
    kind = estimate.kind if estimate else None
    return [
        LINES[target.key](_Change(records, change, target, boxes, estimate, minutes, session_cost))
        for target in targets
        if not _shows_another_kind(target, kind)
    ]
