"""The decision log as seen by the candidates script, and the audit marker.

Reads ``docs/architecture``: counts decisions by status, finds ``ADR-nn``
mentions that name no record, and tracks which archived changes the last audit
covered (``docs/architecture/.audited``, one change name per line).
"""

import re
import sys
from collections import Counter
from pathlib import Path

from team_lib import records

DOCS = Path("docs") / "architecture"
MARKER = DOCS / ".audited"
_REFERENCE = re.compile(r"\bADR-(\d{2})\b")
_STATUS = re.compile(r"^- status: *(\w+)", re.MULTILINE)


def _mention_files(root: Path) -> list[Path]:
    """Files that may mention a decision: the guidance, the docs and the source."""
    paths = [root / "CLAUDE.md", root / "openspec" / "config.yaml"]
    paths += sorted((root / ".claude").rglob("*.md"))
    paths += sorted((root / DOCS).rglob("*.md"))
    for key in (records.CARRIED_RECORDS_KEY, records.RUN_RECORDS_KEY):
        paths += sorted((root / records.map_folder(key, root / "STRUCTURE.md")).rglob("*.md"))
    paths += sorted((root / "src").rglob("*.py"))
    return [p for p in paths if p.is_file()]


def decision_lines(root: Path) -> list[str]:
    """Summarize the decision log: counts by status, then unresolved ``ADR-nn`` mentions."""
    records = sorted((root / DOCS / "decisions").glob("*.md"))
    if not records:
        return ["decisions: none recorded"]
    statuses = Counter(
        m[1] if (m := _STATUS.search(p.read_text(encoding="utf-8"))) else "unknown" for p in records
    )
    summary = ", ".join(f"{status}: {n}" for status, n in sorted(statuses.items()))
    known = {p.name[:2] for p in records}
    lines = [f"decisions: {len(records)} ({summary})"]
    for path in _mention_files(root):
        text = path.read_text(encoding="utf-8")
        for number, line in enumerate(text.splitlines(), 1):
            lines += [
                f"unresolved: {path.relative_to(root).as_posix()}:{number}: ADR-{n}"
                for n in _REFERENCE.findall(line)
                if n not in known
            ]
    return lines


def archive_names(root: Path) -> list[str]:
    """List archived change names, sorted."""
    archive = root / "openspec" / "changes" / "archive"
    return sorted(p.name for p in archive.iterdir() if p.is_dir()) if archive.is_dir() else []


def archives_since_audit(root: Path) -> str:
    """Say how many archived changes are not listed in the audit marker."""
    names = archive_names(root)
    marker = root / MARKER
    if not marker.is_file():
        return f"never audited ({len(names)} archives)"
    audited = set(marker.read_text(encoding="utf-8").split())
    return f"{len([n for n in names if n not in audited])} archives since the last audit"


def mark(root: Path) -> int:
    """Write every archived change name to the marker file, one per line."""
    names = archive_names(root)
    if not names:
        print("no archived change to mark", file=sys.stderr)
        return 1
    (root / MARKER).parent.mkdir(parents=True, exist_ok=True)
    (root / MARKER).write_text("\n".join(names) + "\n", encoding="utf-8")
    print(f"marked {len(names)} archives as audited")
    return 0
