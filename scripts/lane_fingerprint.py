"""Save, check and restore everything a maker must not touch (ADR-19, ADR-31, B-38, B-39).

Before a maker runs, ``save`` records every file outside its lane: one sha256 per file in
``<dir>/<lane>.sums`` (the ``sha256sum`` format) and a snapshot in ``<dir>/<lane>.tar``.
After the run, ``check`` lists those files again, so a file the run created is seen, and
reports what changed. ``restore`` deletes what was added, brings the snapshot back, and
checks again. The project is the current directory.

The guarded set is the git listing (tracked and untracked, not ignored) outside the lane's
roots, the protected scripts for the ops lane, and, for the test and code lanes, Python's
start-up files under ``.venv/`` (``*.pth``, ``sitecustomize.py``, ``usercustomize.py``):
git ignores them, yet code run by the tests could plant one that changes later gate runs.
The ops lane may change them by a sync; it records the check inputs and the start-up
files instead and reports their changes (``lane_ops``).

Usage: ``uv run python scripts/lane_fingerprint.py save|check|restore test|code|ops <dir>``.
Exit 0 when unchanged or restored, 1 when changed, 2 on a usage error. A check script: in
the devops engineer's lane, watched at G2.
"""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys
import tarfile
from collections.abc import Mapping, Sequence
from pathlib import Path

from guard_makers import CODE_ROOTS, OPS_FILES, OPS_ROOTS, PROTECTED_SCRIPTS, TEST_ROOTS
from lane_ops import (
    START_UP,
    UNREADABLE,
    differences,
    environment_lines,
    save_extras,
    start_up_paths,
    sums,
)

__all__ = ["LANES", "START_UP", "UNREADABLE", "differences", "guarded_paths", "main", "sums"]

# Each lane: its roots, the protected scripts inside them, and whether start-up files are guarded.
LANES: dict[str, tuple[tuple[str, ...], tuple[str, ...], bool]] = {
    "test": (TEST_ROOTS, (), True),
    "code": (CODE_ROOTS, (), True),
    "ops": (OPS_ROOTS + OPS_FILES, PROTECTED_SCRIPTS, False),
}


def guarded_paths(lane: str, project: Path) -> list[str]:
    """Every file the maker of ``lane`` must not touch, relative to ``project``, sorted."""
    roots, protected, start_up = LANES[lane]
    listing = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard", "-z", "--", "."]
        + [f":!{root}" for root in roots],
        cwd=project,
        capture_output=True,
        check=True,
    ).stdout.decode()
    # git still lists a tracked file that was deleted; only files on disk are guarded
    paths = {name for name in listing.split("\0") if name and (project / name).is_file()}
    paths.update(name for name in protected if (project / name).is_file())
    if start_up:
        paths.update(start_up_paths(project))
    return sorted(paths)


def main(argv: Sequence[str] | None = None) -> int:
    """Run ``save``, ``check`` or ``restore`` and return the exit status."""
    parser = argparse.ArgumentParser(description="Guard everything outside a maker's lane.")
    parser.add_argument("command", choices=("save", "check", "restore"))
    parser.add_argument("lane", choices=tuple(LANES))
    parser.add_argument("dir", type=Path)
    args = parser.parse_args(argv)
    try:
        return _run(args.command, args.lane, args.dir, Path.cwd())
    except subprocess.CalledProcessError as error:
        reason = error.stderr.decode("utf-8", errors="replace").strip()
        print(
            f"cannot {args.command}: git failed (exit {error.returncode}): {reason}",
            file=sys.stderr,
        )
        return 2
    except OSError as error:
        print(f"cannot {args.command}: {error}", file=sys.stderr)
        return 2


def _run(command: str, lane: str, folder: Path, project: Path) -> int:
    """Run one command, then, for ``check`` and ``restore`` of the ops lane, print the
    environment lines; errors reading files or git reach ``main``."""
    status = _command(command, lane, folder, project)
    if lane == "ops" and command != "save" and status != 2:
        try:
            lines = environment_lines(project, folder)
        except OSError as error:  # the result line above stands; only the record failed
            print(f"cannot read the environment record: {error}", file=sys.stderr)
            return 2
        for line in lines:
            print(line)
    return status


def _command(command: str, lane: str, folder: Path, project: Path) -> int:
    """Run ``save``, ``check`` or ``restore`` and return its exit status."""
    sums_file = folder / f"{lane}.sums"
    if command == "save":
        if sums_file.exists():
            print(f"{folder} already holds a {lane} fingerprint", file=sys.stderr)
            return 2
        return _save(lane, project, folder, sums_file)
    if not sums_file.exists():
        print(f"no {lane} fingerprint in {folder}", file=sys.stderr)
        return 2
    saved = _read_sums(sums_file)
    fingerprint = hashlib.sha256(sums_file.read_bytes()).hexdigest()[:12]
    changes = differences(saved, sums(guarded_paths(lane, project), project))
    if command == "restore":
        _restore(changes, project, folder / f"{lane}.tar")
        if not _changed(lane, saved, project):
            print(f"restored {len(changes)} files outside the {lane} lane: {fingerprint}")
            return 0
        return 1
    if changes:
        _print_changes(lane, changes)
        return 1
    print(f"unchanged: {fingerprint}")
    return 0


def _save(lane: str, project: Path, folder: Path, sums_file: Path) -> int:
    paths = guarded_paths(lane, project)
    folder.mkdir(parents=True, exist_ok=True)
    found = sums(paths, project)
    # The snapshot first, the sums last: a .sums file means the snapshot is complete.
    with tarfile.open(folder / f"{lane}.tar", "w") as tar:
        for path in paths:
            tar.add(project / path, arcname=path, recursive=False)
    extras = save_extras(project, folder) if lane == "ops" else []
    sums_file.write_text("".join(f"{found[p]}  {p}\n" for p in paths), encoding="utf-8")
    fingerprint = hashlib.sha256(sums_file.read_bytes()).hexdigest()[:12]
    print(f"saved {len(paths)} files outside the {lane} lane: {fingerprint}")
    for line in extras:
        print(line)
    return 0


def _read_sums(sums_file: Path) -> dict[str, str]:
    pairs = (line.split("  ", 1) for line in sums_file.read_text(encoding="utf-8").splitlines())
    return {path: digest for digest, path in pairs}


def _restore(changes: list[tuple[str, str]], project: Path, snapshot: Path) -> None:
    """Delete the added files, then extract the snapshot over the project."""
    for kind, path in changes:
        if kind == "added":
            (project / path).unlink()
    with tarfile.open(snapshot) as tar:
        tar.extractall(project, filter="data")


def _changed(lane: str, saved: Mapping[str, str], project: Path) -> bool:
    """Print and return True if the guarded files still differ from ``saved``."""
    changes = differences(saved, sums(guarded_paths(lane, project), project))
    if changes:
        _print_changes(lane, changes)
    return bool(changes)


def _print_changes(lane: str, changes: list[tuple[str, str]]) -> None:
    print(f"CHANGED outside the {lane} lane:")
    for kind, path in changes:
        print(f"  {kind:<9} {path}")


if __name__ == "__main__":
    sys.exit(main())
