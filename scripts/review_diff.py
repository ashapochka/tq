"""Write the diff a reviewer reads, from a git tree of the working tree.

A tree is built without touching the real index: ``git add -A`` (which honors
``.gitignore``) runs against a temporary index file, then ``git write-tree`` names what
it holds, new files included. ``openspec/changes`` is left out of every diff unless
``--with-changes`` is given; the snapshot is the same either way.

Usage (the project is the current directory):
    uv run python scripts/review_diff.py full  <base> <out> <snapshot>
        [--with-changes] [-- <path>...]
    uv run python scripts/review_diff.py since <snapshot> <out>
        [--with-changes] [-- <path>...]

``full`` writes the diff from ``<base>`` to the working tree to ``<out>`` and the tree id
to ``<snapshot>``. ``since`` writes only what changed after that tree to ``<out>``; it
does not update the snapshot. With paths, the diff and its counts cover only those paths;
the snapshot always holds the whole tree. Prints ``wrote <out>: <n> files, +<a> -<d>``.

Exit codes: 0 done, 2 bad arguments, an unknown base, or a missing or malformed snapshot.
"""

import argparse
import contextlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path

TREE_ID = re.compile(r"[0-9a-f]{40,64}")


def git(project: Path, *args: str, env: dict[str, str] | None = None) -> str:
    """Run git in ``project`` and return its output; raise CalledProcessError on failure."""
    result = subprocess.run(
        ["git", *args],
        cwd=project,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    return result.stdout


def snapshot_tree(project: Path) -> str:
    """Return the id of a tree holding the working tree, tracked and new files alike."""
    with tempfile.TemporaryDirectory(prefix="review-diff-") as scratch:
        temp_index = Path(scratch) / "index"
        # Seed with the real index so a force-added ignored file stays in the tree.
        real_index = project / git(project, "rev-parse", "--git-path", "index").strip()
        with contextlib.suppress(FileNotFoundError):  # a new repository has no index yet
            shutil.copyfile(real_index, temp_index)
        env = {**os.environ, "GIT_INDEX_FILE": str(temp_index)}
        git(project, "add", "-A", env=env)
        return git(project, "write-tree", env=env).strip()


def pathspec(paths: Sequence[str], with_changes: bool = False) -> tuple[str, ...]:
    """Return git's pathspec: the paths (the whole tree if none), less ``openspec/changes``
    unless ``with_changes``."""
    left_out = () if with_changes else (":!openspec/changes",)
    return ("--", *(paths or (".",)), *left_out)


def write_diff(
    project: Path,
    old: str,
    new: str,
    out: Path,
    paths: Sequence[str] = (),
    with_changes: bool = False,
) -> tuple[int, int, int]:
    """Write the diff from ``old`` to ``new``; return (files, added, deleted)."""
    spec = pathspec(paths, with_changes)
    out.write_text(git(project, "diff", old, new, *spec), encoding="utf-8")
    files = added = deleted = 0
    for line in git(project, "diff", "--numstat", old, new, *spec).splitlines():
        plus, minus, _name = line.split("\t", 2)
        files += 1
        if plus != "-":  # a binary file shows "-": a file with no lines
            added += int(plus)
            deleted += int(minus)
    return files, added, deleted


def saved_tree(snapshot: Path) -> str:
    """Read the tree id a snapshot file holds; raise ValueError if it holds none."""
    text = snapshot.read_text(encoding="utf-8").strip()
    if not TREE_ID.fullmatch(text):
        raise ValueError(f"{snapshot} holds no tree id")
    return text


def run(args: argparse.Namespace, project: Path) -> None:
    if args.mode == "full":
        new = snapshot_tree(project)
        counts = write_diff(project, args.base, new, args.out, args.paths, args.with_changes)
        args.snapshot.write_text(new + "\n", encoding="utf-8")
    else:
        old = saved_tree(args.snapshot)
        new = snapshot_tree(project)
        counts = write_diff(project, old, new, args.out, args.paths, args.with_changes)
    print(f"wrote {args.out}: {counts[0]} files, +{counts[1]} -{counts[2]}")


def parse(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    modes = parser.add_subparsers(dest="mode", required=True)
    full = modes.add_parser("full", help="diff from a base to the working tree")
    full.add_argument("base")
    full.add_argument("out", type=Path)
    full.add_argument("snapshot", type=Path)
    since = modes.add_parser("since", help="diff from a saved tree to the working tree")
    since.add_argument("snapshot", type=Path)
    since.add_argument("out", type=Path)
    for mode in (full, since):
        mode.add_argument(
            "--with-changes", action="store_true", help="keep openspec/changes in the diff"
        )
        mode.add_argument("paths", nargs="*", metavar="path", help="limit the diff to these paths")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse(argv)
    try:
        run(args, Path.cwd())
    except subprocess.CalledProcessError as error:
        print(f"git failed: {error.stderr.strip()}", file=sys.stderr)
        return 2
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
