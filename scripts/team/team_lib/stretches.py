"""The stretches of the Lead's sessions: one change in one phase of one session.

``lead_phases`` records them while it splits the calls into phases; ``sampler`` picks the
costliest. A stretch runs from the first to the last call it holds (a line that adds a row).
"""

from dataclasses import dataclass, replace
from datetime import datetime


@dataclass(frozen=True)
class Stretch:
    session: str
    start: datetime
    end: datetime
    change: str
    phase: str
    cost: float | None  # None when any response in the stretch has no price


Stretches = dict[tuple[str, str, str], Stretch]  # by (session, change, phase)


def extend(
    found: Stretches, session: str, change: str, phase: str, when: datetime, cost: float | None
) -> None:
    """Add a line at ``when``, costing ``cost``, to the stretch of its session, change and phase."""
    key = (session, change, phase)
    old = found.get(key)
    if old is None:
        found[key] = Stretch(session, when, when, change, phase, cost)
        return
    total = None if old.cost is None or cost is None else old.cost + cost
    found[key] = replace(old, end=when, cost=total)
