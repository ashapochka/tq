"""Choose the test sets a gate run needs from the changed files (ADR-36, design D2).

``areas_for`` maps one changed path to the areas whose tests it can affect, ``select``
joins them, ``changed_paths`` asks git for the changed files, and ``pytest_argv`` builds
the pytest command for the selected areas. A check script: only the Lead and the devops
engineer edit it.
"""

from __future__ import annotations

import subprocess
from collections.abc import Iterable
from pathlib import Path

AREAS: tuple[str, ...] = ("product", "tooling", "records", "team")
GIT_TIMEOUT = 30
PLAIN = ("uv", "run", "pytest", "--cov", "--numprocesses=auto", "--dist=loadfile")

# Product tests import this tooling module.
OLD_DATABASE = "scripts/qa_lib/old_database.py"
PRODUCT_PREFIXES = ("src/tq/", "tests/product/")
TEAM_PREFIXES = ("tests/team/",)  # matched before the tooling prefixes
TEAM_SHARED_PREFIXES = ("tests/team/team_support/", "tests/team/fixtures/")
TOOLING_PREFIXES = ("scripts/", "notebooks/", "tests/tooling/")
RECORD_FILES = ("BACKLOG.md", "PLAN.md", "README.md", "CLAUDE.md")
RECORD_PREFIXES = ("docs/", "openspec/", "qa/", ".claude/", "records/", "tests/records/")


def areas_for(path: str) -> frozenset[str]:
    """The areas one changed path selects (first matching row); an unknown path selects all."""
    if path == OLD_DATABASE:
        return frozenset({"product", "tooling"})
    if path == "STRUCTURE.md":  # the team scripts read the map at run time
        return frozenset({"records", "tooling"})
    if path.startswith(PRODUCT_PREFIXES):
        return frozenset({"product"})
    if path.startswith(TEAM_SHARED_PREFIXES):  # the adapters' tests import these too
        return frozenset({"team", "tooling"})
    if path.startswith(TEAM_PREFIXES):
        return frozenset({"team"})
    if path.startswith(TOOLING_PREFIXES):
        return frozenset({"tooling"})
    if path in RECORD_FILES or path.startswith(RECORD_PREFIXES):
        return frozenset({"records"})
    return frozenset(AREAS)


def select(paths: Iterable[str]) -> frozenset[str]:
    """The union of the areas of ``paths``; no paths at all selects every area."""
    areas: set[str] = set()
    for path in paths:
        areas |= areas_for(path)
    if "tooling" in areas:  # the adapter scripts import the core: tooling brings team (ADR-39)
        areas.add("team")
    return frozenset(areas) if areas else frozenset(AREAS)


def _git_lines(root: Path, *args: str) -> list[str] | None:
    """The output lines of ``git <args>`` run in ``root``; None when git fails or hangs."""
    try:
        done = subprocess.run(
            ("git", *args),
            cwd=root,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            check=False,
            timeout=GIT_TIMEOUT,
        )
    except (OSError, subprocess.TimeoutExpired):  # git is missing, or hangs past the timeout
        return None
    return done.stdout.splitlines() if done.returncode == 0 else None


def changed_paths(root: Path) -> list[str] | None:
    """Changed, staged and untracked files of the repository at ``root``, sorted, once each.

    None when git fails (no repository, no commit, git missing or hanging); [] when clean.
    """
    changed = _git_lines(root, "diff", "--name-only", "--no-renames", "HEAD")
    untracked = _git_lines(root, "ls-files", "--others", "--exclude-standard")
    if changed is None or untracked is None:
        return None
    return sorted(set(changed + untracked))


def coverage_options(areas: frozenset[str]) -> tuple[str, ...]:
    """Measure the code the selected areas' tests cover; records alone measure nothing."""
    if {"product", "tooling"} <= areas:
        return ("--cov",)
    if "tooling" in areas:
        return ("--cov=scripts",)
    options = (
        *(("--cov=tq",) if "product" in areas else ()),
        *(("--cov=scripts/team",) if "team" in areas else ()),
    )
    return options or ("--no-cov",)


def pytest_argv(areas: frozenset[str]) -> tuple[str, ...]:
    """The pytest command for ``areas``: the plain gate command when every area is selected."""
    if areas >= frozenset(AREAS):
        return PLAIN
    paths = tuple(f"tests/{area}" for area in AREAS if area in areas)
    return (
        "uv",
        "run",
        "pytest",
        *coverage_options(areas),
        "--numprocesses=auto",
        "--dist=loadfile",
        *paths,
        "tests/shared",
    )
