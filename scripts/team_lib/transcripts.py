"""Read Claude Code's run transcripts into token usage records.

Claude Code keeps one folder per project under ``~/.claude/projects/``, named
after the project path with every non-alphanumeric character replaced by ``-``.
Inside it, ``<session>.jsonl`` is a main session (the Lead) and
``<session>/subagents/agent-<id>.jsonl`` with ``agent-<id>.meta.json`` is one
subagent run. This format is internal to Claude Code: it was read off real
files on 2026-11-26 and may change, so anything unreadable is skipped and
counted rather than fatal.
"""

import json
import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

PREFIX = re.compile(r"^\[([a-z0-9][a-z0-9-]*)\]")


@dataclass(frozen=True)
class MessageUsage:
    """The token usage of one API response."""

    model: str
    effort: str
    input: int
    output: int
    cache_read: int
    cache_write_5m: int
    cache_write_1h: int
    web_searches: int

    @property
    def prompt(self) -> int:
        """All prompt tokens, cached or not: what a long-prompt price tier is measured on."""
        return self.input + self.cache_read + self.cache_write_5m + self.cache_write_1h


@dataclass(frozen=True)
class RunUsage:
    """One agent run (or one Lead session) and the responses it consumed."""

    run_id: str
    date: str
    change: str
    agent: str
    messages: tuple[MessageUsage, ...]
    skipped: int


def project_dir(repo: Path, home: Path) -> Path:
    """Return the transcript folder of ``repo`` under ``home``; it may not exist."""
    return home / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(repo))


def change_of(description: str) -> str:
    """Return the change a run belongs to: its ``[name]`` prefix, otherwise ``adhoc``."""
    match = PREFIX.match(description)
    return match.group(1) if match else "adhoc"


def _usage(record: dict[str, Any]) -> MessageUsage:
    usage = record["message"]["usage"]
    split = usage.get("cache_creation")
    if split is None:  # older records give only the total, at the default 5-minute TTL
        split = {"ephemeral_5m_input_tokens": usage.get("cache_creation_input_tokens", 0)}
    return MessageUsage(
        model=record["message"]["model"],
        effort=str(record.get("effort") or ""),
        input=int(usage.get("input_tokens", 0)),
        output=int(usage.get("output_tokens", 0)),
        cache_read=int(usage.get("cache_read_input_tokens", 0)),
        cache_write_5m=int(split.get("ephemeral_5m_input_tokens", 0)),
        cache_write_1h=int(split.get("ephemeral_1h_input_tokens", 0)),
        web_searches=int((usage.get("server_tool_use") or {}).get("web_search_requests", 0)),
    )


def read_run(path: Path, run_id: str, agent: str, change: str) -> RunUsage:
    """Read one transcript file.

    Claude Code writes an API response once per content block, each copy with the
    same usage, so responses are counted once by ``message.id``. Records that are
    not assistant responses, and synthetic ones (model ``<...>``), are ignored;
    lines that are not JSON or lack usage are counted in ``skipped``. A file that
    cannot be read (Claude Code may delete it meanwhile) counts as one skipped
    line. The run's date is the UTC day of its last response, so a long session
    is found by ``--since``.
    """
    seen: dict[str, MessageUsage] = {}
    skipped, date = 0, ""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return RunUsage(run_id, date, change, agent, (), 1)
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            record = json.loads(line)
            if record.get("type") != "assistant" or record["message"]["model"].startswith("<"):
                continue
            usage = _usage(record)
        except (ValueError, KeyError, TypeError, AttributeError):
            skipped += 1
            continue
        # A record without an id gets a key of its own, so it is never merged with another.
        key = record["message"].get("id") or f"no-id-{len(seen)}"
        seen[str(key)] = usage
        date = str(record.get("timestamp", ""))[:10] or date
    return RunUsage(run_id, date, change, agent, tuple(seen.values()), skipped)


def _meta(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def runs(project: Path) -> Iterator[RunUsage]:
    """Yield every subagent run and every main session found in ``project``."""
    for session in sorted(project.glob("*.jsonl")):
        yield read_run(session, session.stem, "lead", "session")
    for path in sorted(project.glob("*/subagents/agent-*.jsonl")):
        run_id = path.stem.removeprefix("agent-")
        meta = _meta(path.with_name(f"{path.stem}.meta.json"))
        agent = str(meta.get("agentType") or "unknown")
        yield read_run(path, run_id, agent, change_of(str(meta.get("description") or "")))
