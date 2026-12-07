"""Chart data from the time records: agent minutes, Lead calls and suite timings.

Pure functions over the rows the record readers return.
"""

from collections import defaultdict
from collections.abc import Mapping

from .analysis import ranked
from .csvfile import Row

ROLE_GROUPS: dict[str, tuple[str, ...]] = {
    "makers": ("test-engineer", "software-engineer", "devops-engineer"),
    "reviewers": (
        "spec-reviewer",
        "code-reviewer",
        "solution-architect",
        "ux-reviewer",
        "prompt-auditor",
        "subject-matter-expert",
    ),
    "QA engineer": ("qa-engineer",),
}
CALL_GROUPS = {
    "gate runs": ("gates",),
    "QA passes and fixes runs": ("qa pass", "qa pack", "fixes"),
}


def _minutes_by_agent(times: list[Row], changes: list[str]) -> dict[str, float]:
    minutes: defaultdict[str, float] = defaultdict(float)
    for row in times:
        if row["change"] in changes:
            minutes[row["agent"]] += float(row["minutes"])
    return minutes


def minutes_by_role(times: list[Row], changes: list[str]) -> list[tuple[str, float]]:
    """Return the agent minutes of the runs of ``changes`` summed by agent, largest first."""
    return ranked(_minutes_by_agent(times, changes))


def minutes_per_change(
    times: list[Row], window: Mapping[str, int]
) -> tuple[list[str], list[tuple[str, list[float]]]]:
    """Return the roles present and, per change of the window, its minutes per role."""
    roles = [role for role, _ in minutes_by_role(times, list(window))]
    stacks = []
    for change, minutes in window.items():
        by_role = _minutes_by_agent(times, [change])
        stacks.append((f"{change} ({minutes} min G1-G2)", [by_role.get(r, 0.0) for r in roles]))
    return roles, stacks


def where_time_goes(
    times: list[Row], calls: list[Row], changes: list[str]
) -> list[tuple[str, float]]:
    """Return minutes for the role groups, the other agents and the Lead's gate and QA calls."""
    by_agent = _minutes_by_agent(times, changes)
    grouped = {agent for agents in ROLE_GROUPS.values() for agent in agents}
    totals = {
        name: sum(by_agent.get(a, 0.0) for a in agents) for name, agents in ROLE_GROUPS.items()
    }
    totals["other agents"] = sum(m for agent, m in by_agent.items() if agent not in grouped)
    for name, kinds in CALL_GROUPS.items():
        seconds = [
            float(c["seconds"] or 0) for c in calls if c["change"] in changes and c["kind"] in kinds
        ]
        totals[name] = sum(seconds) / 60
    return ranked(totals)


def test_time_by(rows: list[Row], field: str, top: int) -> list[tuple[str, float]]:
    """Return the test seconds summed by ``layer`` or ``area``, the ``top`` largest."""
    totals: defaultdict[str, float] = defaultdict(float)
    for row in rows:
        totals[row[field]] += float(row["seconds"])
    return ranked(totals)[:top]


def slowest(rows: list[Row], label: str, top: int) -> list[tuple[str, float]]:
    """Return the ``top`` rows with the most seconds, labelled by the field ``label``."""
    return ranked({row[label]: float(row["seconds"]) for row in rows})[:top]


def qa_time_by_area(rows: list[Row], top: int) -> list[tuple[str, float]]:
    """Return the QA seconds per area, a scenario counting in each of its areas."""
    totals: defaultdict[str, float] = defaultdict(float)
    for row in rows:
        for area in row["areas"].split() or ["none"]:
            totals[area] += float(row["seconds"])
    return ranked(totals)[:top]
