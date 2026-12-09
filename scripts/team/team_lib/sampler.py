"""Pick what the performance review reads: the roles to review, their runs, the Lead's stretches.

Pure functions over the rows of the cost ledger and the run times (every cell a string), and
over the Lead's session transcripts. ``agent_trace.py`` wires them to the ``sample`` action.
"""

import re
from pathlib import Path

from .csvfile import Row
from .kinds import Rules
from .kpi_measure import cost
from .lead_measures import read_window
from .lead_phases import PhaseState, phase_rows
from .pricing import ModelPrice
from .stretches import Stretch

__all__ = ["Stretch", "lead_stretches", "picks", "run_costs", "subjects"]

NOT_CHANGES = ("adhoc", "session")
RETRO = re.compile(r"retro-\d+")  # the name step 6 of team-retro gives a retro's runs


def subjects(runs: list[Row], since: str, minimum: int = 4) -> list[str]:
    """Return, sorted, the roles that ran in ``minimum`` or more changes from ``since`` on.

    A change is a run's change name other than ``adhoc``, ``session`` and a retro's name.
    """
    changes: dict[str, set[str]] = {}
    for run in runs:
        if (
            run["date"] >= since
            and run["change"] not in NOT_CHANGES
            and not RETRO.fullmatch(run["change"])
        ):
            changes.setdefault(run["agent"], set()).add(run["change"])
    return sorted(role for role, names in changes.items() if len(names) >= minimum)


def run_costs(runs: list[Row], role: str) -> dict[str, float]:
    """Return the cost of each run of ``role``, from the ledger rows (one per run and model)."""
    totals: dict[str, float] = {}
    for run in runs:
        if run["agent"] == role:
            totals[run["run_id"]] = totals.get(run["run_id"], 0.0) + cost(run)
    return totals


def picks(
    runs: list[Row], times: list[Row], role: str, boxes: dict[str, int], top: int = 5
) -> list[tuple[str, str]]:
    """Return up to ``top`` (run id, reasons) of ``role``: costliest, longest, overruns, median.

    A run picked for several reasons is listed once, the reasons joined by ``+``. When there
    are more than ``top``, the overruns are cut, the longest kept first.
    """
    costs = run_costs(runs, role)
    minutes = {row["run_id"]: float(row["minutes"]) for row in times}
    ids = list(costs)
    limit = boxes.get(role, boxes["other"])
    median = sorted(ids, key=lambda run: costs[run])[(len(ids) - 1) // 2]
    chosen: dict[str, list[str]] = {}
    chosen.setdefault(max(ids, key=lambda run: costs[run]), []).append("costliest")
    chosen.setdefault(max(ids, key=lambda run: minutes.get(run, 0.0)), []).append("longest")
    room = top - len({*chosen, median})
    for run in sorted((i for i in ids if minutes.get(i, 0.0) > limit), key=lambda i: -minutes[i]):
        if run in chosen:
            chosen[run].append("overrun")
        elif room > 0:
            chosen[run] = ["overrun"]
            room -= 1
    chosen.setdefault(median, []).append("median")
    return [(run, "+".join(reasons)) for run, reasons in chosen.items()][:top]


def lead_stretches(
    project: Path,
    since: str,
    top: int = 3,
    *,
    prices: dict[str, ModelPrice],
    rules: Rules,
) -> list[Stretch]:
    """Return the ``top`` costliest stretches of the Lead sessions from ``since`` on.

    The stretches are those of ``lead_phases``; one whose cost is unknown sorts last.
    """
    state = PhaseState()  # one state for all sessions, oldest first, as ``measures`` has it
    for measures, lines in read_window(project, since, None):
        phase_rows(lines, prices, rules, state, measures.session_id)
    found = state.stretches.values()
    return sorted(found, key=lambda s: (s.cost is None, -(s.cost or 0.0)))[:top]
