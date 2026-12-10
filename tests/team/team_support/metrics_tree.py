"""The small tree the code metrics tests measure, its hand-counted figures and its coverage data.

``tests/team/fixtures/metrics-tree/`` is copied to a temporary folder (``copy_tree``); the
figures below are counted by hand from radon's definitions (loc = sloc + blank + multi +
single comments; ``assert``, ``if``, ``for``, boolean operators and ternaries add 1 to a
function's complexity; a nested function is a block of its own) and from coverage.py's
(statements are the lines of code, a branch is each exit of a line with two). The coverage
data is written with coverage.py's own data API, so no traced process is needed.
"""

import os
import shutil
from collections.abc import Sequence
from pathlib import Path

import coverage

from team_support.git_repo import git

FIXTURE = Path(__file__).resolve().parent.parent / "fixtures" / "metrics-tree"
AREAS = ("src", "tests", "scripts")  # the fixture map's order, which is not alphabetical

# area -> radon figures counted by hand (cc_mean and cc_max None: no function).
# src: outer (assert +1, if +1, `and` +1 = 4), its closure inner (ternary = 2), Box.size
# (for +1, if +1 = 3). scripts: run (ternary = 2), pick (if +1, two `or` +2 = 4), one (1): a
# skewed set, mean 2.33 against median 2. tests: `PAIR` is one statement over four lines, so
# its logical lines differ from its code lines.
# mi_mean and mi_min are radon's own figures for these files (`radon mi -j`, which no hand
# count reproduces: the index is a formula of volume, complexity and lines); they are pinned
# as literals so that a change of the mean or of the minimum is seen.
EXPECTED_FIGURES: dict[str, dict[str, int | float | None]] = {
    "src": {
        "files": 2,
        "functions": 3,
        "lines": 19,
        "code": 14,
        "logical": 14,
        "comments": 1,
        "multiline_strings": 0,
        "blank": 4,
        "cc_mean": 3.0,
        "cc_max": 4,
        "mi_mean": 86.6,
        "mi_min": 76.29,
    },
    "scripts": {
        "files": 2,
        "functions": 3,
        "lines": 10,
        "code": 8,
        "logical": 8,
        "comments": 0,
        "multiline_strings": 0,
        "blank": 2,
        "cc_mean": 2.33,
        "cc_max": 4,
        "mi_mean": 87.11,
        "mi_min": 74.21,
    },
    "tests": {
        "files": 2,
        "functions": 0,
        "lines": 9,
        "code": 5,
        "logical": 3,
        "comments": 0,
        "multiline_strings": 3,
        "blank": 1,
        "cc_mean": None,
        "cc_max": None,
        "mi_mean": 100.0,
        "mi_min": 100.0,
    },
}

# area -> (statements, covered, branches, covered branches) for the arcs below (tool.py's
# `one` is never run).
EXPECTED_COVERAGE = {
    "src": (14, 9, 6, 4),
    "scripts": (8, 5, 2, 1),
}

# The arcs the fixture's coverage data holds: alpha takes the `if` once (6 -> 7 but not
# 6 -> 9), beta never takes the `if` back to the loop (5 -> 4), helper takes 2 -> 3 only.
ARCS = {
    "src/alpha.py": [(-1, 4), (4, -1), (-4, 5), (5, 6), (6, 7), (7, -4)],
    "src/beta.py": [(3, 4), (4, 5), (5, 6), (6, 4), (4, 7), (7, -2)],
    "scripts/tool.py": [(1, 2)],
    "scripts/helper.py": [(1, 2), (2, 3)],
}


def fake_interpreter(folder: Path, body: str) -> str:
    """A shell script that stands in for the interpreter (``sys.executable``); return its path."""
    script = folder / "fake-python"
    script.write_text(f"#!/bin/sh\n{body}\n", encoding="utf-8")
    script.chmod(0o755)
    return str(script)


def copy_tree(tmp_path: Path) -> Path:
    """Copy the fixture tree to ``tmp_path/repo`` and return that folder."""
    root = tmp_path / "repo"
    shutil.copytree(FIXTURE, root)
    return root


def commit_tree(root: Path) -> str:
    """Make ``root`` a git repository with one commit; return the 40-character hash."""
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "tree")
    return git(root, "rev-parse", "HEAD").strip()


def write_coverage(
    root: Path, name: str = ".coverage", measured: Sequence[str] | None = None
) -> Path:
    """Write ``root/<name>`` for ``ARCS`` (only the files in ``measured``, when given).

    The file is newer than every ``.py`` file of the tree.
    """
    data = coverage.CoverageData(basename=str(root / name))
    data.add_arcs(
        {
            str(root / file): arcs
            for file, arcs in ARCS.items()
            if measured is None or file in measured
        }
    )
    data.write()
    data.close()
    path = root / name
    newest = max(file.stat().st_mtime for file in root.rglob("*.py"))
    os.utime(path, (newest + 100, newest + 100))
    return path


def touch_after(path: Path, coverage_file: Path, seconds: int = 50) -> None:
    """Make ``path`` newer than the coverage data by ``seconds``."""
    stamp = coverage_file.stat().st_mtime + seconds
    os.utime(path, (stamp, stamp))
