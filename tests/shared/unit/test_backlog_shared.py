"""The real BACKLOG.md and the TODO markers of the source: the backlog is read with all code.

The checker is in ``tests/support/backlog_checks.py`` and is tested on samples in
``tests/records/unit/test_backlog.py``; the test here runs it on ``BACKLOG.md`` and on every
Python file of ``src/``, ``tests/`` and ``scripts/``.
"""

from pathlib import Path

from support.backlog_checks import check_backlog, todo_problems

ROOT = Path(__file__).resolve().parents[3]
BACKLOG = ROOT / "BACKLOG.md"
ARCHIVE = ROOT / "openspec" / "changes" / "archive"
SKIPPED_FILES = {
    Path(__file__).resolve(),
    ROOT / "tests" / "records" / "unit" / "test_backlog.py",
    ROOT / "tests" / "support" / "backlog_checks.py",
}
"""The files that hold the marker words as samples."""


def _source_files() -> dict[str, str]:
    files = {}
    for folder in ("src", "tests", "scripts"):
        for path in sorted((ROOT / folder).rglob("*.py")):
            if path.resolve() not in SKIPPED_FILES and "__pycache__" not in path.parts:
                files[path.relative_to(ROOT).as_posix()] = path.read_text(encoding="utf-8")
    return files


def test_the_real_backlog_is_well_formed_and_every_todo_points_at_it() -> None:
    assert BACKLOG.is_file(), "BACKLOG.md is missing from the repository root"
    archived = [p.name for p in ARCHIVE.iterdir() if p.is_dir()] if ARCHIVE.is_dir() else []
    problems, open_ids = check_backlog(BACKLOG.read_text(encoding="utf-8"), archived)
    problems += todo_problems(_source_files(), open_ids)
    assert problems == []
