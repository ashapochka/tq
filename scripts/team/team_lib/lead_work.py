"""What the Lead's transcript lines say about calls and background work.

The parts of ``lead_measures`` that read one transcript line or follow background work
(agents and background Bash runs), split from it to keep each module within its size.
"""

import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from itertools import pairwise
from typing import Any, cast

READ_TOOLS = ("Read", "Grep", "Glob")
READ_WORDS = ("cat", "head", "tail", "grep", "rg", "ls", "find", "wc", "read")
READ_GIT = ("show", "log", "diff", "status", "ls-files", "grep")
ASSIGNMENT = re.compile(r"\w+=")
TIMER = re.compile(r"sleep \d+")
TASK_ID = re.compile(r"(?:with ID|agentId): ([\w-]+)")
STOPPED = re.compile(r"Successfully stopped task: ([\w-]+)")

Line = dict[str, Any]


@dataclass
class Background:
    """A background start: work, or a timer (``sleep``) that is not work."""

    call_id: str
    start: datetime
    timer: bool
    task_id: str = ""
    end: datetime | None = None  # None: still running at the session's last line
    notified: bool = False  # ended by its own task notification, not by a stop

    def runs_at(self, when: datetime) -> bool:
        return self.start <= when and (self.end is None or self.end > when)


def read_time(line: Line) -> datetime | None:
    """Return the line's timestamp in UTC, or None if it has no readable one."""
    try:
        stamp = datetime.fromisoformat(line["timestamp"])
    except (KeyError, TypeError, ValueError):
        return None
    return stamp.replace(tzinfo=stamp.tzinfo or UTC).astimezone(UTC)


def line_time(line: Line) -> datetime:
    """Return the timestamp of a line already read by ``read_lines``."""
    return cast(datetime, read_time(line))


def message(line: Line) -> dict[str, Any]:
    """Return the line's message, or an empty one if it is not an object."""
    found = line.get("message")
    return found if isinstance(found, dict) else {}


def blocks(line: Line) -> list[dict[str, Any]]:
    content = message(line).get("content")
    return [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []


def tool_calls(line: Line) -> list[dict[str, Any]]:
    """Return the well-formed ``tool_use`` blocks of a line (string id and name, object input)."""
    return [
        b
        for b in blocks(line)
        if b.get("type") == "tool_use"
        and isinstance(b.get("id"), str)
        and isinstance(b.get("name"), str)
        and isinstance(b.get("input") or {}, dict)
    ]


def is_user_message(line: Line) -> bool:
    """Say whether the user typed the line (a string), not a tool result (a list)."""
    return line.get("type") == "user" and isinstance(message(line).get("content"), str)


def is_read_call(name: str, tool_input: dict[str, object]) -> bool:
    """Say whether a tool call reads or searches (a read tool, or a read-only Bash command)."""
    if name in READ_TOOLS or name.startswith("mcp__codegraph__"):
        return True
    if name != "Bash":
        return False
    parts = [part.strip() for part in str(tool_input.get("command", "")).split("&&")]
    while parts and parts[0].startswith("cd "):
        parts.pop(0)
    words = parts[0].split() if parts else []
    while words and (ASSIGNMENT.match(words[0]) or words[0] == "rtk"):
        words.pop(0)
    if not words:
        return False
    if words[0] == "sed":
        return words[1:2] == ["-n"]
    if words[0] == "git":
        return words[1:2] != [] and words[1] in READ_GIT
    return words[0] in READ_WORDS


def background_start(block: dict[str, Any], start: datetime) -> Background | None:
    """Return the work or timer a ``tool_use`` block starts, or None for any other call."""
    tool_input = block.get("input") or {}
    if block["name"] == "Agent":
        return Background(block["id"], start, timer=False)
    command = str(tool_input.get("command", "")).strip()
    if block["name"] != "Bash" or not tool_input.get("run_in_background"):
        return None
    if "notify.py watch" in command:
        return None
    return Background(block["id"], start, timer=bool(TIMER.fullmatch(command)))


def follow(open_runs: list[Background], line: Line) -> None:
    """Let one line end, or name the task of, each background run still open."""
    if not open_runs:
        return
    # A notification is matched as text: it lives in a queue-operation's content string.
    text = json.dumps(line)
    stopped = set(STOPPED.findall(text))
    results = {
        b["tool_use_id"]: b
        for b in blocks(line)
        if b.get("type") == "tool_result" and isinstance(b.get("tool_use_id"), str)
    }
    for run in open_runs:
        if f"<tool-use-id>{run.call_id}</tool-use-id>" in text:
            run.end, run.notified = line_time(line), True
        elif run.task_id in stopped:
            run.end = line_time(line)
        elif not run.task_id and run.call_id in results:
            found = TASK_ID.search(json.dumps(results[run.call_id].get("content")))
            if found:
                run.task_id = found.group(1)
            else:
                run.end = line_time(line)  # the start failed or ran in the foreground


def run_end(run: Background) -> datetime:
    return cast(datetime, run.end)  # a notified run has an end


def busy_at(work: list[Background], when: datetime) -> bool:
    return any(run.runs_at(when) for run in work)


def gaps(
    times: list[datetime], threshold: int, work: list[Background], users: list[datetime]
) -> list[float]:
    """Return the seconds of each gap over ``threshold`` that is a wait: work runs, no user."""
    found = []
    for first, second in pairwise(times):
        seconds = (second - first).total_seconds()
        if (
            seconds > threshold
            and busy_at(work, first)
            and not any(first < user < second for user in users)
        ):
            found.append(seconds)
    return found
