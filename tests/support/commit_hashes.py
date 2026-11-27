"""The ``commits`` field of a closed record (L-30): its value rule, shared by three format tests.

A closed backlog item, a fixed or verified defect and a closed risk each name the commits
that did the work: ``<hash>[, <hash>]``, every hash exactly 40 lowercase hex characters (the
full hash, never an abbreviation) that names a commit of this repository.
"""

import re
import subprocess
from collections.abc import Callable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HASH = re.compile(r"[0-9a-f]{40}")

CommitExists = Callable[[str], bool]


def git_commit_exists(name: str) -> bool:
    """Tell whether ``name`` names a commit in this repository (``git cat-file -e``)."""
    result = subprocess.run(
        ["git", "cat-file", "-e", f"{name}^{{commit}}"],
        cwd=ROOT,
        capture_output=True,
        check=False,
    )
    return result.returncode == 0


def commits_problem(value: str, commit_exists: CommitExists = git_commit_exists) -> str | None:
    """Return what is wrong with a ``commits`` value, or ``None`` if it is fine.

    Args:
        value: The text after ``- commits:``.
        commit_exists: Says whether a hash names a commit; replaced in sample tests.
    """
    for name in value.split(", "):
        if not HASH.fullmatch(name):
            return f"'{name}' must be 40 lowercase hex characters, separated by ', '"
        if not commit_exists(name):
            return f"'{name}' names no commit"
    return None
