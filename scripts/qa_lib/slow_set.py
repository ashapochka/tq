"""The slow set: the QA scenarios that wait on the real clock."""

from __future__ import annotations

from typing import TYPE_CHECKING

# type-only: selection imports this module at run time
if TYPE_CHECKING:
    from qa_lib.model import Scenario
    from qa_lib.selection import Areas

MAX_FAST_LOCK = 10  # seconds a scenario outside the slow set may hold a lock


def slow_set(scenarios: list[Scenario], areas: Areas) -> list[str]:
    """The IDs of the scenarios tagged with a slow area, in file order."""
    return [s.id for s in scenarios if set(s.tags) & set(areas.slow)]


def slow_set_problems(scenarios: list[Scenario], areas: Areas) -> list[str]:
    """What a scenario does that its place in or out of the slow set forbids.

    A slow scenario may not use ``@advance`` or ``@clock`` (the slow set runs on the real
    clock); any other scenario may not lock for over ten seconds (it should use ``@advance``).
    """
    slow = set(slow_set(scenarios, areas))
    problems: list[str] = []
    for scenario in scenarios:
        if scenario.id in slow:
            jump = next((c for c in scenario.commands if c.clock_offset > 0), None)
            pinned = next((c for c in scenario.commands if c.clock_at is not None), None)
            for name, found in (("@advance", jump), ("@clock", pinned)):
                if found is not None:
                    problems.append(
                        f"{scenario.id}: {name} in a slow scenario (line {found.line}); "
                        "the slow set runs on the real clock"
                    )
            continue
        for command in scenario.commands:
            if command.lock_seconds is not None and command.lock_seconds > MAX_FAST_LOCK:
                problems.append(
                    f"{scenario.id}: @lock {command.lock_seconds:g} outside the slow set "
                    f"(line {command.line}); use @advance, or a lock of "
                    f"{MAX_FAST_LOCK} seconds or less"
                )
    return problems


def split_slow(
    scenarios: list[Scenario], areas: Areas, wanted: set[str]
) -> tuple[list[str], list[str]]:
    """The IDs of the slow scenarios a wanted slow area picks, and of those it leaves out."""
    run: list[str] = []
    left: list[str] = []
    for scenario in scenarios:
        slow_tags = set(scenario.tags) & set(areas.slow)
        if slow_tags:
            (run if slow_tags & wanted else left).append(scenario.id)
    return run, left
