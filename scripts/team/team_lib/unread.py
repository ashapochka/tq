"""Find the transcripts the harvest does not read as agent runs, or reads as a Lead session.

Claude Code keeps workflow agent runs under ``<session>/subagents/workflows/`` and headless
agent sessions as top-level files like a Lead session. The harvest skips the first kind and
counts the second as a Lead session, so ``unread`` lists both for a warning.
"""

import json
from pathlib import Path


def _is_headless(path: Path) -> bool:
    """Return True if a line of the file is a JSON object of type ``agent-setting``."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    for line in text.splitlines():
        # a cheap text test first: most lines of a Lead transcript are long and need no parsing
        if "agent-setting" not in line:
            continue
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if isinstance(record, dict) and record.get("type") == "agent-setting":
            return True
    return False


def unread(project: Path) -> list[tuple[Path, str]]:
    """Return ``(path, reason)`` for each workflow or headless transcript, sorted by path.

    The reason is ``"workflow"`` or ``"headless"``.
    """
    found = [(path, "workflow") for path in project.glob("*/subagents/workflows/**/agent-*.jsonl")]
    found += [(path, "headless") for path in project.glob("*.jsonl") if _is_headless(path)]
    return sorted(found)
