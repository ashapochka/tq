"""The Lead sessions' waits, silent stretches, stale timers, calls and read share.

Read by ``agent_costs.py measures`` from the session transcripts of Claude Code
(``<session>.jsonl`` in the project's transcript folder; subagent files are not Lead
lines). The transcript format is internal to Claude Code: a line that is not a JSON
object or has no readable ISO timestamp is skipped, and an unreadable file has no lines.
The definitions are those of the design of ``delegate-lead-drafting`` (D6); reading one
line and following background work are in ``lead_work``. The phase table's markers come
from the profile's command kinds (``kinds``), passed in as rules; see ``lead_phases``.
``change_cost`` gives one change's part of a session's cost, for ``kpis``.
"""

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from team_lib.kinds import Rules
from team_lib.lead_phases import PhaseState, change_total, format_phase_table, merge, phase_rows
from team_lib.lead_work import (
    Background,
    Line,
    background_start,
    blocks,
    busy_at,
    follow,
    gaps,
    is_read_call,
    is_user_message,
    line_time,
    read_time,
    run_end,
    tool_calls,
)
from team_lib.pricing import ModelPrice

WAIT_SECONDS = 120
SILENT_SECONDS = 300
NONE_FOUND = "No Lead session in the window."


@dataclass(frozen=True)
class SessionMeasures:
    session_id: str
    start: datetime
    calls: int
    reads: int
    waits: int
    wait_minutes: float
    longest_wait_minutes: float
    silent: int
    longest_silent_minutes: float
    stale_timers: int


def read_lines(path: Path) -> list[Line]:
    """Return the JSON objects of a transcript that have a readable timestamp."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    lines: list[Line] = []
    for raw in text.splitlines():
        try:
            line = json.loads(raw)
        except ValueError:
            continue
        if isinstance(line, dict) and read_time(line) is not None:
            lines.append(line)
    return lines


def measure_session(session_id: str, lines: list[Line]) -> SessionMeasures | None:
    """Measure one session; None if it has no assistant line."""
    assistant = [line for line in lines if line.get("type") == "assistant"]
    if not assistant:
        return None
    calls: set[str] = set()
    reads: set[str] = set()
    runs: list[Background] = []
    for line in lines:
        follow([run for run in runs if run.end is None], line)
        if line.get("type") == "assistant":
            for block in tool_calls(line):
                calls.add(block["id"])
                if is_read_call(block["name"], block.get("input") or {}):
                    reads.add(block["id"])
                started = background_start(block, line_time(line))
                if started and block["id"] not in {run.call_id for run in runs}:
                    runs.append(started)
    work = [run for run in runs if not run.timer]
    users = [line_time(line) for line in lines if is_user_message(line)]
    waits = gaps([line_time(line) for line in assistant], WAIT_SECONDS, work, users)
    texts = [line for line in assistant if any(b.get("type") == "text" for b in blocks(line))]
    silent = gaps([line_time(line) for line in texts], SILENT_SECONDS, work, users)
    stale = [r for r in runs if r.timer and r.notified and not busy_at(work, run_end(r))]
    return SessionMeasures(
        session_id=session_id,
        start=line_time(lines[0]),
        calls=len(calls),
        reads=len(reads),
        waits=len(waits),
        wait_minutes=sum(waits) / 60,
        longest_wait_minutes=max(waits, default=0) / 60,
        silent=len(silent),
        longest_silent_minutes=max(silent, default=0) / 60,
        stale_timers=len(stale),
    )


def read_window(
    project: Path, since: str | None, session: str | None
) -> list[tuple[SessionMeasures, list[Line]]]:
    """Read the Lead sessions of a transcript folder in the window, oldest first, with lines."""
    rows = []
    for path in sorted(project.glob("*.jsonl")):
        if session is not None and path.stem != session:
            continue
        lines = read_lines(path)
        if since is not None and not any(
            line.get("type") == "assistant" and line_time(line).date().isoformat() >= since
            for line in lines
        ):
            continue
        measures = measure_session(path.stem, lines)
        if measures is not None:
            rows.append((measures, lines))
    return sorted(rows, key=lambda row: row[0].start)


def select_sessions(project: Path, since: str | None, session: str | None) -> list[SessionMeasures]:
    """Measure the Lead sessions of a transcript folder, oldest first, in the window."""
    return [measures for measures, _ in read_window(project, since, session)]


def share(reads: int, calls: int) -> int:
    """Return the read share in percent, halves rounded up; 0 with no call."""
    return (200 * reads + calls) // (2 * calls) if calls else 0


def format_table(rows: list[SessionMeasures]) -> str:
    """Return the markdown table of the sessions and its total line."""
    out = [
        "| Session | Start | Calls | Read % | Waits | Wait min | Longest wait min "
        "| Silent >5 min | Longest silent min | Stale timers |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        cells = (
            r.session_id[:8],
            r.start.strftime("%Y-%m-%d %H:%M"),
            r.calls,
            share(r.reads, r.calls),
            r.waits,
            f"{r.wait_minutes:.1f}",
            f"{r.longest_wait_minutes:.1f}",
            r.silent,
            f"{r.longest_silent_minutes:.1f}",
            r.stale_timers,
        )
        out.append("| " + " | ".join(str(c) for c in cells) + " |")
    calls = sum(r.calls for r in rows)
    out.append("")
    out.append(
        f"Total: {len(rows)} sessions, {calls} calls, "
        f"{share(sum(r.reads for r in rows), calls)}% read or search, "
        f"{sum(r.waits for r in rows)} waits ({sum(r.wait_minutes for r in rows):.1f} min), "
        f"{sum(r.silent for r in rows)} silent stretches, "
        f"{sum(r.stale_timers for r in rows)} stale timers"
    )
    return "\n".join(out)


def change_cost(
    project: Path, session: str, change: str, prices: dict[str, ModelPrice], rules: Rules
) -> tuple[float, int, int] | None:
    """Return one change's cost, unpriced rows and rows in a session; None without a transcript."""
    lines = read_lines(project / f"{session}.jsonl")
    rows = phase_rows(lines, prices, rules, PhaseState())
    return change_total(rows, change) if lines else None


def print_report(
    project: Path,
    since: str | None,
    session: str | None,
    prices: dict[str, ModelPrice],
    rules: Rules,
) -> int:
    """Print the tables for the window, or say there is no session; always return 0."""
    found = read_window(project, since, session)
    if not found:
        print(NONE_FOUND)
        return 0
    print(format_table([measures for measures, _ in found]))
    state = PhaseState()  # one state for all sessions, oldest first
    phases = [row for _, lines in found for row in phase_rows(lines, prices, rules, state)]
    print()
    print(format_phase_table(merge(phases)))
    return 0
