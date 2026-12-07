"""Guard: a test must not change files under the real records/ or docs/ folders."""

import os
from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
from pathlib import Path

import pytest

Stamp = tuple[int, int]


def snapshot(folders: Iterable[Path]) -> dict[Path, Stamp]:
    """Map every file below each folder to (st_mtime_ns, st_size).

    A folder that does not exist adds nothing.
    """
    stamps: dict[Path, Stamp] = {}
    # os.scandir is used for speed: this walk runs twice per test.
    pending = [str(folder) for folder in folders]
    while pending:
        current = pending.pop()
        try:
            entries = list(os.scandir(current))
        except (FileNotFoundError, NotADirectoryError):
            continue  # missing folder, or a folder removed while walking
        for entry in entries:
            try:
                if entry.is_dir(follow_symlinks=False):
                    pending.append(entry.path)
                else:
                    info = entry.stat(follow_symlinks=False)
                    stamps[Path(entry.path)] = (info.st_mtime_ns, info.st_size)
            except FileNotFoundError:
                continue  # removed while walking: treat as absent
    return stamps


def changes(before: Mapping[Path, Stamp], after: Mapping[Path, Stamp]) -> list[str]:
    """One line per differing path, sorted by path."""
    lines: list[str] = []
    for path in sorted(set(before) | set(after)):
        if path not in before:
            lines.append(f"added: {path}")
        elif path not in after:
            lines.append(f"removed: {path}")
        elif before[path] != after[path]:
            lines.append(f"changed: {path}")
    return lines


def verify(
    before: Mapping[Path, Stamp], folders: Iterable[Path], during: str = "this test"
) -> None:
    """Fail the running test when the folders differ from the earlier snapshot.

    ``during`` names the period in the message header.
    """
    found = changes(before, snapshot(folders))
    if found:
        header = f"the real records or docs changed while {during} ran:"
        lines = "\n".join(f"  {line}" for line in found)
        hint = (
            "  (if this test wrote them, write to tmp_path or set TEAM_RECORDS; "
            "a test on another worker, or an edit made during the run, also shows here)"
        )
        pytest.fail(f"{header}\n{lines}\n{hint}", pytrace=False)


def guarded_folders(root: Path) -> tuple[Path, Path]:
    """The folders no test may change."""
    return (root / "records", root / "docs")


@contextmanager
def records_kept(root: Path, during: str = "this test") -> Iterator[tuple[Path, Path]]:
    """Yield the guarded folders; fail when a file in them changes inside the block."""
    folders = guarded_folders(root)
    before = snapshot(folders)
    yield folders
    verify(before, folders, during)
