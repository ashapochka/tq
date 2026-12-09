"""Condense one transcript to one line per tool call, for the performance review (design D5).

Reads an agent run's transcript, or a Lead session's cut to a stretch of time. Never prints
a whole transcript: a call is its tool, a short target, the size of its result and its status;
the assistant's words are cut short. The format read is Claude Code's internal one.
"""

import json
from datetime import datetime
from pathlib import Path

from .lead_measures import read_lines
from .lead_work import Line, blocks, line_time

TARGET_KEYS = ("file_path", "command", "pattern", "description", "path", "url")
SEARCH_TOOLS = ("Grep", "Glob")
TARGET_CHARS = 80
TEXT_CHARS = 200


def _target(tool: str, tool_input: object) -> str:
    """What a call acted on, on one line, cut to 80.

    A Grep or Glob acts on its pattern and its path; any other tool on the first of the usual
    keys its input has. A tool whose input has none has no target.
    """
    given = tool_input if isinstance(tool_input, dict) else {}
    if tool in SEARCH_TOOLS:
        found = " ".join(str(given[key]) for key in ("pattern", "path") if given.get(key))
    else:
        found = next((str(given[key]) for key in TARGET_KEYS if given.get(key)), "")
    return found.replace("\n", " ")[:TARGET_CHARS]


def _size(content: object) -> int:
    """The characters of a result's content, a string or a list of blocks."""
    return len(content if isinstance(content, str) else str(content or ""))


def _in_range(line: Line, start: datetime | None, end: datetime | None) -> bool:
    return (start is None or line_time(line) >= start) and (end is None or line_time(line) <= end)


def condense(path: Path, start: datetime | None = None, end: datetime | None = None) -> list[str]:
    """Return the condensed transcript at ``path``, cut to ``start`` through ``end`` (included).

    One line per tool call, ``<n> <m> min <tool> <target> <size> <status>[ repeat]``; the
    assistant's text blocks as ``  > <text>``; and a closing summary.
    """
    everything = read_lines(path)
    lines = [line for line in everything if _in_range(line, start, end)]
    stamps = [line_time(line) for line in lines]
    results = {  # from the whole file: a result may come after the stretch's end
        block["tool_use_id"]: block
        for line in everything
        for block in blocks(line)
        if block.get("type") == "tool_result"
    }
    origin = stamps[0] if stamps else datetime.min
    out: list[str] = []
    counts: dict[str, int] = {}
    seen: set[tuple[str, str]] = set()
    repeats = errors = 0
    for line, stamp in zip(lines, stamps, strict=True):
        minutes = (stamp - origin).total_seconds() / 60
        for block in blocks(line):
            if line.get("type") == "assistant" and block.get("type") == "text":
                text = str(block.get("text", "")).replace("\n", " ")
                out.append(f"  > {text[:TEXT_CHARS]}{'...' if len(text) > TEXT_CHARS else ''}")
            if block.get("type") != "tool_use":
                continue
            tool = str(block.get("name"))
            target = _target(tool, block.get("input"))
            result = results.get(block.get("id"), {})
            failed = bool(result.get("is_error"))
            given = block.get("input")
            key = (tool, json.dumps(given, sort_keys=True, default=str))
            again = bool(given) and key in seen  # all parameters, never just the target
            seen.add(key)
            counts[tool] = counts.get(tool, 0) + 1
            repeats += again
            errors += failed
            number = sum(counts.values())
            status = "error" if failed else "ok"
            size = _size(result.get("content"))
            out.append(
                f"{number} {minutes:.1f} min {tool} {target} {size} {status}"
                f"{' repeat' if again else ''}"
            )
    kinds = ", ".join(f"{tool} {count}" for tool, count in counts.items())
    total = (stamps[-1] - origin).total_seconds() / 60 if stamps else 0.0
    out.append(
        f"Summary: {sum(counts.values())} calls ({kinds}), {repeats} repeats, "
        f"{errors} errors, {total:.1f} min"
    )
    return out
