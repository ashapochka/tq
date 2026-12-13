"""Every decision a file mentions exists: the docs, the source and the scripts are read.

The checker is in ``tests/support/adr_checks.py``; its samples are in
``tests/records/unit/test_arch_docs.py``.
"""

from pathlib import Path

from support.adr_checks import Adr, check_references, parse_adr
from team_lib import records

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "docs" / "architecture"
DECISIONS = DOCS / "decisions"

SKIPPED_FILES = {"test_arch_docs.py", "test_architecture_candidates.py"}
"""Files whose samples name decisions that do not exist."""


def _adrs() -> list[Adr]:
    return [
        parse_adr(p.name, p.read_text(encoding="utf-8")) for p in sorted(DECISIONS.glob("*.md"))
    ]


def _reference_files() -> dict[str, str]:
    """Every file that may mention a decision, except the tests that use sample numbers."""
    paths = [ROOT / "CLAUDE.md", ROOT / "openspec" / "config.yaml", ROOT / "README.md"]
    # .claude/worktrees/ holds a mutation run's copy of the repository, ignored by git
    paths += [
        p
        for p in sorted((ROOT / ".claude").rglob("*.md"))
        if ".claude/worktrees/" not in p.as_posix()
    ]
    paths += sorted(DOCS.rglob("*.md"))
    for key in (records.CARRIED_RECORDS_KEY, records.RUN_RECORDS_KEY):
        home = records.map_path(key, ROOT / "STRUCTURE.md")
        paths += sorted((ROOT / home).rglob("*.md"))
    for folder in ("src", "tests", "scripts"):
        paths += [p for p in sorted((ROOT / folder).rglob("*.py")) if p.name not in SKIPPED_FILES]
    return {
        p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in paths if p.is_file()
    }


def test_every_mentioned_decision_exists() -> None:
    known = {a.num for a in _adrs()}
    assert check_references(_reference_files(), known) == []
