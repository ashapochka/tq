"""Tests of the selector of the gate's test sets (ADR-36, D2): paths, areas, pytest argv."""

import subprocess
from pathlib import Path

import pytest

from gate_sets import AREAS, areas_for, changed_paths, pytest_argv, select
from support.git_repo import git

PLAIN = ("uv", "run", "pytest", "--cov", "--numprocesses=auto", "--dist=loadfile")
EVERY = frozenset(AREAS)


def test_the_areas_in_order() -> None:
    assert AREAS == ("product", "tooling", "records")


# --- areas_for ---------------------------------------------------------------------


@pytest.mark.parametrize(
    ("path", "areas"),
    [
        ("scripts/qa_lib/old_database.py", {"product", "tooling"}),
        ("src/tq/service.py", {"product"}),
        ("tests/product/unit/test_x.py", {"product"}),
        ("scripts/flow.py", {"tooling"}),
        ("scripts/qa_lib/other.py", {"tooling"}),
        ("notebooks/x.ipynb", {"tooling"}),
        ("tests/tooling/unit/test_x.py", {"tooling"}),
        ("BACKLOG.md", {"records"}),
        ("PLAN.md", {"records"}),
        ("README.md", {"records"}),
        ("STRUCTURE.md", {"records", "tooling"}),
        ("CLAUDE.md", {"records"}),
        ("docs/team/profile.md", {"records"}),
        ("openspec/specs/a/spec.md", {"records"}),
        ("qa/DEFECTS.md", {"records"}),
        ("records/team/agent-runs.csv", {"records"}),
        ("records/team/retro/R-07/README.md", {"records"}),
        ("recordsx/a.csv", set(AREAS)),
        (".claude/rules/testing.md", {"records"}),
        ("tests/records/unit/test_x.py", {"records"}),
        ("tests/shared/unit/test_x.py", set(AREAS)),
        ("tests/conftest.py", set(AREAS)),
        ("tests/support/git_repo.py", set(AREAS)),
        ("tests/fixtures/a.txt", set(AREAS)),
        ("pyproject.toml", set(AREAS)),
        ("uv.lock", set(AREAS)),
        (".gitignore", set(AREAS)),
        ("brand-new.txt", set(AREAS)),
        ("src/tqx/a.py", set(AREAS)),
        ("tests/productivity/x.py", set(AREAS)),
        ("scriptsx/a.py", set(AREAS)),
        ("docsx/a.md", set(AREAS)),
        (".claude-local/x", set(AREAS)),
        ("tests/recordsx/a.py", set(AREAS)),
    ],
)
def test_areas_for_each_row_of_the_table(path: str, areas: set[str]) -> None:
    assert areas_for(path) == frozenset(areas)


def test_the_old_database_row_wins_over_the_scripts_row() -> None:
    assert areas_for("scripts/qa_lib/old_database.py") == frozenset({"product", "tooling"})
    assert areas_for("scripts/qa_lib/old_database.pyc") == frozenset({"tooling"})


# --- select ------------------------------------------------------------------------


def test_select_is_the_union_of_the_areas() -> None:
    assert select(["src/tq/a.py", "BACKLOG.md"]) == frozenset({"product", "records"})


def test_select_of_no_paths_is_every_area() -> None:
    assert select([]) == EVERY


def test_one_unclaimed_path_selects_every_area() -> None:
    assert select(["src/tq/a.py", "uv.lock"]) == EVERY


def test_select_accepts_any_iterable() -> None:
    assert select(path for path in ["scripts/flow.py"]) == frozenset({"tooling"})


# --- changed_paths -----------------------------------------------------------------


def make_repo(root: Path) -> None:
    git(root, "init", "-q")
    (root / ".gitignore").write_text("ignored.txt\n", encoding="utf-8")
    for name in ("staged.txt", "unstaged.txt", "gone.txt", "old.txt", "same.txt"):
        (root / name).write_text("one\n", encoding="utf-8")
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "first")


def test_changed_paths_lists_every_kind_of_change_once_sorted(tmp_path: Path) -> None:
    make_repo(tmp_path)
    (tmp_path / "staged.txt").write_text("two\n", encoding="utf-8")
    git(tmp_path, "add", "staged.txt")
    (tmp_path / "unstaged.txt").write_text("two\n", encoding="utf-8")
    (tmp_path / "gone.txt").unlink()
    git(tmp_path, "mv", "old.txt", "new.txt")
    (tmp_path / "untracked.txt").write_text("x\n", encoding="utf-8")
    (tmp_path / "ignored.txt").write_text("x\n", encoding="utf-8")
    # same.txt is deleted in the index and untracked on disk: both git lists name it,
    # and it appears once.
    git(tmp_path, "rm", "-q", "--cached", "same.txt")
    assert changed_paths(tmp_path) == [
        "gone.txt",
        "new.txt",
        "old.txt",
        "same.txt",
        "staged.txt",
        "unstaged.txt",
        "untracked.txt",
    ]


def test_changed_paths_of_a_clean_repository_is_empty(tmp_path: Path) -> None:
    make_repo(tmp_path)
    assert changed_paths(tmp_path) == []


def test_changed_paths_of_a_folder_that_is_no_repository_is_none(tmp_path: Path) -> None:
    assert changed_paths(tmp_path) is None


def test_changed_paths_of_a_repository_without_a_commit_is_none(tmp_path: Path) -> None:
    # git diff HEAD fails here: None tells the caller git could not answer.
    git(tmp_path, "init", "-q")
    (tmp_path / "a.txt").write_text("x\n", encoding="utf-8")
    assert changed_paths(tmp_path) is None


def test_changed_paths_is_none_when_git_is_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def no_git(*args: object, **kwargs: object) -> None:
        raise FileNotFoundError("git")

    monkeypatch.setattr(subprocess, "run", no_git)
    assert changed_paths(tmp_path) is None


def test_changed_paths_is_none_when_git_hangs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def hang(*args: object, **kwargs: object) -> None:
        raise subprocess.TimeoutExpired("git", 30)

    monkeypatch.setattr(subprocess, "run", hang)
    assert changed_paths(tmp_path) is None


# --- pytest_argv -------------------------------------------------------------------


def test_every_area_gives_the_plain_gate_argv() -> None:
    assert pytest_argv(EVERY) == PLAIN


@pytest.mark.parametrize(
    ("areas", "cov", "paths"),
    [
        ({"product"}, "--cov=tq", ["tests/product"]),
        ({"tooling"}, "--cov=scripts", ["tests/tooling"]),
        ({"records"}, "--no-cov", ["tests/records"]),
        ({"product", "tooling"}, "--cov", ["tests/product", "tests/tooling"]),
        ({"product", "records"}, "--cov=tq", ["tests/product", "tests/records"]),
        ({"tooling", "records"}, "--cov=scripts", ["tests/tooling", "tests/records"]),
    ],
)
def test_a_part_of_the_areas_gives_its_paths_and_coverage_option(
    areas: set[str], cov: str, paths: list[str]
) -> None:
    assert pytest_argv(frozenset(areas)) == (
        "uv",
        "run",
        "pytest",
        cov,
        "--numprocesses=auto",
        "--dist=loadfile",
        *paths,
        "tests/shared",
    )
