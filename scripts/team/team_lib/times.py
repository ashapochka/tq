"""Time records derived from the run transcripts: how long agents and Lead calls took.

Two records, both written by ``agent_costs.py harvest``: one row per agent run
(first to last timestamp of its transcript) and one row per Lead Bash call of a
known kind. A transcript line that is not JSON, or has no timestamp, is skipped:
the format is Claude Code's own and may change.
"""

import json
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path
from typing import Any

from .csvfile import Row
from .kinds import Rules, kind_of
from .transcripts import TranscriptFile, change_of

AGENT_TIMES_HEADER = ["run_id", "date", "change", "agent", "start", "end", "minutes"]
LEAD_CALLS_HEADER = ["call_id", "session", "date", "change", "kind", "start", "seconds", "mode"]


def _lines(path: Path) -> Iterator[tuple[str, dict[str, Any]]]:
    """Yield each line of a transcript with its record; skip what is unreadable."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return
    for raw in text.splitlines():
        try:
            record = json.loads(raw)
        except ValueError:
            continue
        if isinstance(record, dict):
            yield raw, record


def _stamp(record: dict[str, Any]) -> str | None:
    """Return the record's timestamp when it is an ISO time, else None (the line is skipped)."""
    stamp = record.get("timestamp")
    if not isinstance(stamp, str):
        return None
    try:
        datetime.fromisoformat(stamp)
    except ValueError:
        return None
    return stamp


def _seconds(start: str, end: str) -> float:
    return (datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds()


def agent_time(file: TranscriptFile) -> Row | None:
    """Return the time row of an agent run, or None when no line has a timestamp."""
    stamps = [s for _, record in _lines(file.path) if (s := _stamp(record))]
    if not stamps:
        return None
    start, end = stamps[0], stamps[-1]
    return {
        "run_id": file.run_id,
        "date": end[:10],
        "change": file.change,
        "agent": file.agent,
        "start": start,
        "end": end,
        "minutes": f"{_seconds(start, end) / 60:.2f}",
    }


class _Session:
    """The Lead calls of one session, built line by line."""

    def __init__(self, session: str, rules: Rules) -> None:
        self.session = session
        self.rules = rules
        self.change = "adhoc"
        self.rows: dict[str, Row] = {}
        self.starts: dict[str, str] = {}
        self.waiting: dict[str, str] = {}  # background call id -> the text that ends it

    def read(self, raw: str, record: dict[str, Any]) -> None:
        """Take one line: end the background calls it announces, then open or close calls."""
        stamp = _stamp(record)
        if stamp is None:
            return
        for call_id, marker in list(self.waiting.items()):
            if marker in raw:
                self._finish(call_id, stamp)
                del self.waiting[call_id]
        message = record.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        for block in content if isinstance(content, list) else []:
            self._block(block, stamp)

    def _finish(self, call_id: str, stamp: str) -> None:
        self.rows[call_id]["seconds"] = f"{_seconds(self.starts[call_id], stamp):.1f}"

    def _block(self, block: dict[str, Any], stamp: str) -> None:
        """Take one content block: a tool result closes a foreground call, a tool use may open one.

        Only a result has a ``tool_use_id`` and only a use has an ``input``; any other
        block matches no call and has no command, so it changes nothing.
        """
        call_id = str(block.get("tool_use_id"))
        if call_id in self.rows and self.rows[call_id]["mode"] == "foreground":
            self._finish(call_id, stamp)
        tool_input = block.get("input", {})
        name = change_of(str(tool_input.get("description", "")))
        if name != "adhoc":  # a call without a change prefix belongs to the latest one
            self.change = name
        kind = kind_of(str(tool_input.get("command", "")), self.rules)
        if kind is None:
            return
        call_id = str(block["id"])
        background = bool(tool_input.get("run_in_background"))
        self.starts[call_id] = stamp
        self.rows[call_id] = {
            "call_id": call_id,
            "session": self.session,
            "date": stamp[:10],
            "change": self.change,
            "kind": kind,
            "start": stamp,
            "seconds": "",
            "mode": "background" if background else "foreground",
        }
        if background:
            self.waiting[call_id] = f"<tool-use-id>{call_id}</tool-use-id>"


def lead_calls(file: TranscriptFile, rules: Rules) -> list[Row]:
    """Return one row for each Bash call of a known kind in a Lead session, in order."""
    session = _Session(file.run_id, rules)
    for raw, record in _lines(file.path):
        session.read(raw, record)
    return list(session.rows.values())


def merge(existing: list[Row], new: list[Row], key: str) -> list[Row]:
    """Replace rows by ``key``, keep the others, and sort by (date, key)."""
    by_key = {row[key]: row for row in existing}
    by_key.update({row[key]: row for row in new})
    return sorted(by_key.values(), key=lambda row: (row["date"], row[key]))
