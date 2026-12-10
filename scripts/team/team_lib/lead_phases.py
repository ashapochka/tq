"""The Lead's calls and cost per lifecycle phase, per change (B-141).

Read from the Lead's transcript lines by ``lead_measures``. A call belongs to the change
named by the latest ``[name]`` description prefix or notice title (``<what>: <name>``, any
``<what>``) before it, and to that change's phase; ``PhaseState`` carries both across the
sessions of a window. The phase is found from the lifecycle's markers: a G1 notice or the
first call of the kind ``red check`` (or an Agent run of type ``test-engineer``) starts
BUILD, a call of the kind ``review diff`` in BUILD starts VERIFY, a G2 notice starts G2, and
a call of the kind ``commit`` in G2 starts CLOSE. The kinds come from the profile's Scripts labels
(``team_lib.kinds``); no script is named here. A notice is found by its ``--title`` alone.
Calls outside any change are ``adhoc`` and count as ``rituals``.
"""

import re
from dataclasses import dataclass, field
from typing import Any

from team_lib import kinds, pricing, transcripts
from team_lib.lead_work import Line, line_time, message, tool_calls
from team_lib.stretches import Stretches, extend

PHASES = ("PROPOSE", "BUILD", "VERIFY", "G2", "CLOSE")
RITUALS = "rituals"
ADHOC = "adhoc"
NOTICE = re.compile(r"--title (['\"])([^'\":]+): ([a-z0-9][a-z0-9-]*)\1")
HEADING = (
    "Lead calls and cost per phase (marked by the G1 and G2 notices, the first red check or "
    "test-engineer run, the first review diff after it, and the commit after G2; a call "
    "belongs to the change last named by a run, a notice or an [adhoc] run)"
)


@dataclass(frozen=True)
class PhaseRow:
    change: str
    phase: str
    calls: int
    cost: float | None  # None when any response in the row has no price


@dataclass
class PhaseState:
    """What the sessions of a window share: the current change, each phase, the ids seen."""

    current: str = ADHOC
    phases: dict[str, str] = field(default_factory=dict)
    seen: set[str] = field(default_factory=set)  # response ids costed, tool_use ids counted
    stretches: Stretches = field(default_factory=dict)  # per session, change and phase


Totals = dict[tuple[str, str], PhaseRow]


def _add(totals: Totals, row: PhaseRow) -> None:
    """Add ``row`` to the row of its change and phase."""
    key = (row.change, row.phase)
    old = totals.get(key)
    if old is None:
        totals[key] = row
        return
    cost = None if old.cost is None or row.cost is None else old.cost + row.cost
    totals[key] = PhaseRow(row.change, row.phase, old.calls + row.calls, cost)


def _ordered(totals: Totals) -> list[PhaseRow]:
    """Order the rows by the first appearance of the change, then by phase."""
    changes = list(dict.fromkeys(change for change, _ in totals))
    order = (*PHASES, RITUALS)
    keys = sorted(totals, key=lambda key: (changes.index(key[0]), order.index(key[1])))
    return [totals[key] for key in keys]


def _tool_text(call: dict[str, Any], key: str) -> str:
    return str((call.get("input") or {}).get(key) or "")


def _change_in(call: dict[str, Any]) -> str | None:
    """Return the change a call names: a description prefix or any notice title."""
    named = None
    if call["name"] in ("Agent", "Bash"):
        prefix = transcripts.PREFIX.match(_tool_text(call, "description"))
        named = prefix.group(1) if prefix else None
    if call["name"] == "Bash":
        notice = NOTICE.search(_tool_text(call, "command"))
        named = notice.group(3) if notice else named
    return named


def _next_phase(call: dict[str, Any], phase: str, rules: kinds.Rules) -> str:
    """Return the phase a change is in after ``call``, which was made in ``phase``."""
    if call["name"] == "Agent" and _tool_text(call, "subagent_type") == "test-engineer":
        return "BUILD" if phase == "PROPOSE" else phase
    if call["name"] != "Bash":
        return phase
    command = _tool_text(call, "command")
    notice = NOTICE.search(command)
    kind = kinds.kind_of(command, rules)
    if notice and notice.group(2) in ("G1", "G2"):  # other notices fall through to the kinds
        return "BUILD" if notice.group(2) == "G1" else "G2"
    if kind == "red check" and phase == "PROPOSE":
        return "BUILD"
    if kind == "review diff" and phase == "BUILD":
        return "VERIFY"
    if kind == "commit" and phase == "G2":
        return "CLOSE"
    return phase


def _line_cost(
    line: Line, prices: dict[str, pricing.ModelPrice], seen: set[str]
) -> tuple[bool, float | None]:
    """Return whether the line holds a new billable response, and its cost (None: no price)."""
    try:  # a line without usage, id or model is malformed, as elsewhere: it adds no cost
        usage = transcripts.message_usage(line)
        response_id = str(message(line)["id"])
        synthetic = not isinstance(usage.model, str) or usage.model.startswith("<")
    except (ValueError, KeyError, TypeError, AttributeError):
        return False, None
    if synthetic or response_id in seen:
        return False, None
    seen.add(response_id)
    return True, pricing.cost(usage, prices)


def phase_rows(
    lines: list[Line],
    prices: dict[str, pricing.ModelPrice],
    rules: kinds.Rules,
    state: PhaseState,
    session: str = "",
) -> list[PhaseRow]:
    """Return the calls and cost per change and phase of one session's lines, in order.

    ``state`` is updated, so the next session of the window goes on from where this one ended;
    it also records the stretches of ``session`` (``state.stretches``).
    """
    totals: Totals = {}
    for line in lines:
        calls = tool_calls(line)
        for call in calls:
            state.current = _change_in(call) or state.current
        phase = state.phases.setdefault(state.current, "PROPOSE")
        new_calls = [call["id"] for call in calls if call["id"] not in state.seen]
        state.seen.update(new_calls)
        billable, cost = _line_cost(line, prices, state.seen)
        if new_calls or billable:
            shown = RITUALS if state.current == ADHOC else phase
            row = PhaseRow(state.current, shown, len(new_calls), cost if billable else 0.0)
            _add(totals, row)
            extend(state.stretches, session, state.current, shown, line_time(line), row.cost)
        for call in calls:
            state.phases[state.current] = _next_phase(call, state.phases[state.current], rules)
    return _ordered(totals)


def merge(rows: list[PhaseRow]) -> list[PhaseRow]:
    """Add up the rows of the same change and phase, as from several sessions."""
    totals: Totals = {}
    for row in rows:
        _add(totals, row)
    return _ordered(totals)


def change_total(rows: list[PhaseRow], change: str) -> tuple[float, int, int]:
    """Return one change's cost, its rows without a price (counted 0), and its rows."""
    own = [row for row in rows if row.change == change]
    return sum(row.cost or 0.0 for row in own), sum(1 for row in own if row.cost is None), len(own)


def format_phase_table(rows: list[PhaseRow]) -> str:
    """Return the markdown table of the phase rows and its total line."""
    total = sum(row.cost for row in rows if row.cost is not None)
    out = [HEADING, "", "| Change | Phase | Calls | Cost USD | Cost % |", "|---|---|---|---|---|"]
    for row in rows:
        cost, percent = "-", "-"
        if row.cost is not None:
            cost = f"{row.cost:.2f}"
            percent = f"{100 * row.cost / total:.0f}" if total else "-"
        out.append(f"| {row.change} | {row.phase} | {row.calls} | {cost} | {percent} |")
    calls = sum(row.calls for row in rows)
    summary = f"Total: {len(rows)} rows, {calls} calls, ${total:.2f}"
    unpriced = sum(1 for row in rows if row.cost is None)
    if unpriced:
        summary += f"; {unpriced} {'row' if unpriced == 1 else 'rows'} without a price"
    out += ["", summary]
    return "\n".join(out)
