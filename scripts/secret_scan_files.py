"""The files and git history a secret scan reads (ADR-46, D3): git listing, tree copy, mirror.

Used by ``scripts/secret_scan.py``; it has no command line of its own.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

TIMEOUT = 120  # seconds, for every subprocess
IGNORE_FILE = ".gitleaksignore"
IGNORE_COPY = "gitleaksignore.txt"  # the name its copy has in the scanned tree


class ScanError(Exception):
    """The scan could not run; the message is the reason, in the user's terms."""


def git_output(root: Path, *args: str) -> str:
    """Run git in ``root`` and return its standard output.

    A git failure becomes a ScanError naming the subcommand and git's own words.
    """
    done = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="surrogateescape",
        check=False,
        timeout=TIMEOUT,
    )
    if done.returncode != 0:
        reason = " ".join(done.stderr.split())
        raise ScanError(f"git {args[0]} failed: {reason}")
    return done.stdout


def candidate_files(root: Path) -> list[str]:
    """List the files a commit could carry: tracked or untracked, not ignored, not deleted.

    Names are decoded with surrogateescape, so a name that is not UTF-8 still works as a path.
    """
    listed = git_output(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    names = [name for name in listed.split("\0") if name]
    return [n for n in names if (root / n).is_file() and not (root / n).is_symlink()]


def copy_tree(root: Path, tree: Path) -> int:
    """Copy the candidate files to ``tree``; the top-level .gitleaksignore gets another name.

    Under that name (``IGNORE_COPY``) gitleaks scans its text but does not load it.
    Returns how many files were copied.
    """
    files = candidate_files(root)
    tree.mkdir()
    for name in files:
        target = tree / (IGNORE_COPY if name == IGNORE_FILE else name)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / name, target)
    return len(files)


def clone_mirror(root: Path, mirror: Path) -> int:
    """Clone ``root`` as a bare mirror (it has no .gitleaksignore) and return its commit count."""
    commits = int(git_output(root, "rev-list", "--all", "--count"))
    git_output(root, "clone", "--quiet", "--mirror", str(root.resolve()), str(mirror))
    return commits
