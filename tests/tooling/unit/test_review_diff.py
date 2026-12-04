"""Tests of the review-diff command: the diff a reviewer reads, written against a base.

``full`` writes the diff of the working tree (tracked changes and new files) against a base,
without ``openspec/changes``, plus the id of the tree it covers; ``since`` writes only what
changed after that snapshot. Neither may touch the real index. Every test works in a
throwaway git repository under ``tmp_path``. The command runs in-process through
``main(argv)``; one test runs the file as a command.
"""

import json
import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import pytest

import review_diff
import review_notebook
from support.git_repo import git

PROJECT = Path(__file__).resolve().parents[3]
SCRIPT = PROJECT / "scripts" / "review_diff.py"


def put(repo: Path, name: str, text: str) -> None:
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.fixture(scope="module")
def template(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A repository with one commit (a.txt, openspec/changes/c/tasks.md) and a .gitignore."""
    root = tmp_path_factory.mktemp("template") / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    put(root, "a.txt", "one\ntwo\n")
    put(root, ".gitignore", "ignored.txt\n")
    put(root, "openspec/changes/c/tasks.md", "- [ ] 1\n")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "base")
    return root


@pytest.fixture
def repo(template: Path, tmp_path: Path) -> Path:
    """A copy of the template repository."""
    root = tmp_path / "repo"
    shutil.copytree(template, root, symlinks=True)
    return root


@dataclass
class Result:
    returncode: int
    stdout: str
    stderr: str


Runner = Callable[..., Result]


@pytest.fixture
def run(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> Runner:
    """Run ``main(args)`` with the repository as the current folder."""

    def call(repo: Path, *args: str) -> Result:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
        monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
        monkeypatch.chdir(repo)
        try:
            code = review_diff.main(list(args))
        except SystemExit as error:  # argparse: a usage error
            code = error.code if isinstance(error.code, int) else 1
        captured = capsys.readouterr()
        return Result(code, captured.out, captured.err)

    return call


def edit(repo: Path) -> None:
    """a.txt: +2 -1; new.txt: +2; a change under openspec/changes; an ignored file."""
    put(repo, "a.txt", "one\nTWO\nthree\n")
    put(repo, "new.txt", "x\ny\n")
    put(repo, "openspec/changes/c/tasks.md", "- [x] 1\n")
    put(repo, "openspec/changes/c/new.md", "text\n")
    put(repo, "ignored.txt", "secret\n")


# --- the command as a script ------------------------------------------------------------


def test_the_script_runs_as_a_command(repo: Path, tmp_path: Path) -> None:
    """The one subprocess test: the file runs as a command and imports from scripts/."""
    edit(repo)
    out = tmp_path / "d.diff"
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "full", "HEAD", str(out), str(tmp_path / "snap")],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
        # The rest of the environment is kept so that coverage can follow the run (ADR-18).
        env={**os.environ},
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"wrote {out}: 2 files, +4 -1"


# --- full -------------------------------------------------------------------------------


def test_full_writes_the_diff_of_tracked_changes_and_new_files(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    edit(repo)
    out, snap = tmp_path / "d.diff", tmp_path / "snap"
    result = run(repo, "full", "HEAD", str(out), str(snap))
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"wrote {out}: 2 files, +4 -1"
    diff = out.read_text(encoding="utf-8")
    assert "+TWO" in diff
    assert "-two" in diff
    assert "+++ b/new.txt" in diff
    assert "+x" in diff
    # openspec/changes and ignored files are left out
    assert "openspec/changes" not in diff
    assert "ignored.txt" not in diff


def test_full_writes_the_id_of_the_tree_it_covers(run: Runner, repo: Path, tmp_path: Path) -> None:
    edit(repo)
    out, snap = tmp_path / "d.diff", tmp_path / "snap"
    run(repo, "full", "HEAD", str(out), str(snap))
    tree = snap.read_text(encoding="utf-8").strip()
    assert git(repo, "cat-file", "-t", tree).strip() == "tree"
    names = git(repo, "ls-tree", "-r", "--name-only", tree).split()
    assert "new.txt" in names
    assert "ignored.txt" not in names


def test_full_does_not_touch_the_real_index(run: Runner, repo: Path, tmp_path: Path) -> None:
    edit(repo)
    before = (git(repo, "status", "--porcelain"), git(repo, "diff", "--cached", "--name-only"))
    run(repo, "full", "HEAD", str(tmp_path / "d.diff"), str(tmp_path / "snap"))
    after = (git(repo, "status", "--porcelain"), git(repo, "diff", "--cached", "--name-only"))
    assert after == before
    assert after[1] == ""
    assert "?? new.txt" in after[0]


def test_full_counts_a_binary_file_as_a_file_with_no_lines(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    (repo / "blob.bin").write_bytes(b"\x00\x01\x02\x00")
    out = tmp_path / "d.diff"
    result = run(repo, "full", "HEAD", str(out), str(tmp_path / "snap"))
    assert result.stdout.strip() == f"wrote {out}: 1 files, +0 -0"


def test_full_against_the_working_tree_with_no_change_writes_an_empty_diff(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    out = tmp_path / "d.diff"
    result = run(repo, "full", "HEAD", str(out), str(tmp_path / "snap"))
    assert result.returncode == 0
    assert result.stdout.strip() == f"wrote {out}: 0 files, +0 -0"
    assert out.read_text(encoding="utf-8") == ""


def test_a_force_added_ignored_file_stays_in_the_tree_and_no_edits_give_an_empty_diff(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    # F-06: the temporary index starts from a copy of the real one.
    put(repo, "ignored.txt", "kept\n")
    git(repo, "add", "-f", "ignored.txt")
    git(repo, "commit", "-q", "-m", "force-add an ignored file")
    out, snap = tmp_path / "d.diff", tmp_path / "snap"
    result = run(repo, "full", "HEAD", str(out), str(snap))
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"wrote {out}: 0 files, +0 -0"
    assert out.read_text(encoding="utf-8") == ""
    tree = snap.read_text(encoding="utf-8").strip()
    assert "ignored.txt" in git(repo, "ls-tree", "-r", "--name-only", tree).split()


# --- since ------------------------------------------------------------------------------


def test_since_writes_only_what_changed_after_the_snapshot(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    edit(repo)
    first, snap = tmp_path / "first.diff", tmp_path / "snap"
    run(repo, "full", "HEAD", str(first), str(snap))
    saved = snap.read_text(encoding="utf-8")
    put(repo, "a.txt", "one\nTWO\nthree\nfour\n")
    put(repo, "later.txt", "late\n")
    out = tmp_path / "fix.diff"
    result = run(repo, "since", str(snap), str(out))
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"wrote {out}: 2 files, +2 -0"
    diff = out.read_text(encoding="utf-8")
    assert "+four" in diff
    assert "+late" in diff
    assert "new.txt" not in diff
    assert "-two" not in diff
    assert snap.read_text(encoding="utf-8") == saved  # the snapshot is not updated


def test_since_with_nothing_new_writes_an_empty_diff(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    edit(repo)
    snap = tmp_path / "snap"
    run(repo, "full", "HEAD", str(tmp_path / "first.diff"), str(snap))
    out = tmp_path / "fix.diff"
    result = run(repo, "since", str(snap), str(out))
    assert result.stdout.strip() == f"wrote {out}: 0 files, +0 -0"
    assert out.read_text(encoding="utf-8") == ""


def test_since_leaves_out_openspec_changes_and_the_real_index_alone(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    snap = tmp_path / "snap"
    run(repo, "full", "HEAD", str(tmp_path / "first.diff"), str(snap))
    put(repo, "openspec/changes/c/tasks.md", "- [x] later\n")
    put(repo, "b.txt", "b\n")
    out = tmp_path / "fix.diff"
    run(repo, "since", str(snap), str(out))
    diff = out.read_text(encoding="utf-8")
    assert "+b" in diff
    assert "openspec/changes" not in diff
    assert git(repo, "diff", "--cached", "--name-only") == ""


# --- the path filter --------------------------------------------------------------------


def test_full_with_paths_limits_the_diff_and_the_counts_to_them(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    edit(repo)
    out, snap = tmp_path / "d.diff", tmp_path / "snap"
    result = run(repo, "full", "HEAD", str(out), str(snap), "--", "a.txt")
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"wrote {out}: 1 files, +2 -1"
    diff = out.read_text(encoding="utf-8")
    assert "+TWO" in diff
    assert "new.txt" not in diff


def test_full_with_paths_still_leaves_out_openspec_changes(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    edit(repo)
    out, snap = tmp_path / "d.diff", tmp_path / "snap"
    result = run(repo, "full", "HEAD", str(out), str(snap), "--", "a.txt", "openspec")
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"wrote {out}: 1 files, +2 -1"
    diff = out.read_text(encoding="utf-8")
    assert "a.txt" in diff
    assert "openspec/changes" not in diff


def test_full_with_paths_snapshots_the_whole_tree(run: Runner, repo: Path, tmp_path: Path) -> None:
    edit(repo)
    out, snap = tmp_path / "d.diff", tmp_path / "snap"
    result = run(repo, "full", "HEAD", str(out), str(snap), "--", "a.txt")
    assert result.returncode == 0, result.stderr
    tree = snap.read_text(encoding="utf-8").strip()
    assert "new.txt" in git(repo, "ls-tree", "-r", "--name-only", tree).split()
    assert "new.txt" not in out.read_text(encoding="utf-8")  # the diff is limited, the tree is not


def test_since_with_paths_limits_the_diff_and_the_counts_to_them(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    snap = tmp_path / "snap"
    run(repo, "full", "HEAD", str(tmp_path / "first.diff"), str(snap), "--", "a.txt")
    put(repo, "a.txt", "one\ntwo\nthree\n")
    put(repo, "later.txt", "late\n")
    put(repo, "openspec/changes/c/tasks.md", "- [x] later\n")
    out = tmp_path / "fix.diff"
    result = run(repo, "since", str(snap), str(out), "--", "later.txt", "openspec")
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"wrote {out}: 1 files, +1 -0"
    diff = out.read_text(encoding="utf-8")
    assert "+late" in diff
    assert "three" not in diff
    assert "openspec/changes" not in diff


def test_since_may_use_other_paths_than_full_did(run: Runner, repo: Path, tmp_path: Path) -> None:
    edit(repo)
    snap = tmp_path / "snap"
    run(repo, "full", "HEAD", str(tmp_path / "first.diff"), str(snap), "--", "a.txt")
    put(repo, "new.txt", "x\ny\nz\n")
    out = tmp_path / "fix.diff"
    result = run(repo, "since", str(snap), str(out), "--", "new.txt")
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"wrote {out}: 1 files, +1 -0"
    assert "+z" in out.read_text(encoding="utf-8")


@pytest.mark.parametrize("mode", ["full", "since"])
def test_a_path_matching_nothing_gives_an_empty_diff(
    run: Runner, repo: Path, tmp_path: Path, mode: str
) -> None:
    edit(repo)
    out, snap = tmp_path / "d.diff", tmp_path / "snap"
    if mode == "full":
        args = ["full", "HEAD", str(out), str(snap), "--", "no/such/path"]
    else:
        run(repo, "full", "HEAD", str(tmp_path / "first.diff"), str(snap))
        put(repo, "b.txt", "b\n")
        args = ["since", str(snap), str(out), "--", "no/such/path"]
    result = run(repo, *args)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"wrote {out}: 0 files, +0 -0"
    assert out.read_text(encoding="utf-8") == ""


def test_pathspec_without_paths_is_the_whole_tree_less_openspec_changes() -> None:
    assert review_diff.pathspec(()) == ("--", ".", ":!openspec/changes")


def test_pathspec_with_paths_names_them_and_still_excludes_openspec_changes() -> None:
    assert review_diff.pathspec(["a.txt", "src"]) == ("--", "a.txt", "src", ":!openspec/changes")


def test_write_diff_with_paths_counts_only_those_paths(repo: Path, tmp_path: Path) -> None:
    old = review_diff.snapshot_tree(repo)
    put(repo, "a.txt", "one\nTWO\nthree\n")
    put(repo, "new.txt", "x\ny\n")
    out = tmp_path / "d.diff"
    counts = review_diff.write_diff(repo, old, review_diff.snapshot_tree(repo), out, ["new.txt"])
    assert counts == (1, 2, 0)


# --- exit status 2 ----------------------------------------------------------------------


def test_an_unknown_base_exits_with_2(run: Runner, repo: Path, tmp_path: Path) -> None:
    out = tmp_path / "d.diff"
    result = run(repo, "full", "no-such-ref", str(out), str(tmp_path / "snap"))
    assert result.returncode == 2
    assert result.stderr + result.stdout != ""
    assert not (tmp_path / "snap").exists()


def test_a_missing_snapshot_exits_with_2(run: Runner, repo: Path, tmp_path: Path) -> None:
    result = run(repo, "since", str(tmp_path / "none"), str(tmp_path / "fix.diff"))
    assert result.returncode == 2


@pytest.mark.parametrize("content", ["", "garbage\n", "not a tree id at all"])
def test_a_malformed_snapshot_exits_with_2_and_says_so(
    run: Runner, repo: Path, tmp_path: Path, content: str
) -> None:
    snap = tmp_path / "snap"
    snap.write_text(content, encoding="utf-8")
    result = run(repo, "since", str(snap), str(tmp_path / "fix.diff"))
    assert result.returncode == 2
    assert f"{snap} holds no tree id" in result.stderr + result.stdout


@pytest.mark.parametrize("argv", [[], ["full", "HEAD"], ["since", "x"], ["other", "a", "b"]])
def test_a_usage_error_exits_with_2(run: Runner, repo: Path, argv: list[str]) -> None:
    assert run(repo, *argv).returncode == 2


# --- the functions ----------------------------------------------------------------------


def test_snapshot_tree_names_the_working_tree_without_touching_the_index(repo: Path) -> None:
    put(repo, "new.txt", "x\n")
    tree = review_diff.snapshot_tree(repo)
    assert "new.txt" in git(repo, "ls-tree", "-r", "--name-only", tree).split()
    assert git(repo, "diff", "--cached", "--name-only") == ""


def test_write_diff_returns_the_files_added_and_deleted_lines(repo: Path, tmp_path: Path) -> None:
    old = review_diff.snapshot_tree(repo)
    put(repo, "a.txt", "one\nTWO\nthree\n")
    put(repo, "new.txt", "x\ny\n")
    out = tmp_path / "d.diff"
    counts = review_diff.write_diff(repo, old, review_diff.snapshot_tree(repo), out)
    assert counts == (2, 4, 1)
    assert "+++ b/new.txt" in out.read_text(encoding="utf-8")


# --- --with-changes ---------------------------------------------------------------------


def test_pathspec_with_changes_keeps_openspec_changes() -> None:
    assert review_diff.pathspec((), with_changes=True) == ("--", ".")
    assert review_diff.pathspec(["a.txt", "src"], with_changes=True) == ("--", "a.txt", "src")


def test_write_diff_with_changes_counts_the_change_folder_files(repo: Path, tmp_path: Path) -> None:
    old = review_diff.snapshot_tree(repo)
    edit(repo)
    new = review_diff.snapshot_tree(repo)
    plain = review_diff.write_diff(repo, old, new, tmp_path / "p.diff")
    kept = review_diff.write_diff(repo, old, new, tmp_path / "k.diff", with_changes=True)
    assert plain == (2, 4, 1)
    assert kept == (4, 6, 2)
    assert "openspec/changes/c/new.md" in (tmp_path / "k.diff").read_text(encoding="utf-8")


def test_write_diff_with_changes_and_paths(repo: Path, tmp_path: Path) -> None:
    old = review_diff.snapshot_tree(repo)
    edit(repo)
    new = review_diff.snapshot_tree(repo)
    counts = review_diff.write_diff(
        repo, old, new, tmp_path / "d.diff", ["openspec"], with_changes=True
    )
    assert counts == (2, 2, 1)


def test_full_with_changes_keeps_new_and_edited_change_files(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    edit(repo)
    out, snap = tmp_path / "d.diff", tmp_path / "snap"
    result = run(repo, "full", "HEAD", str(out), str(snap), "--with-changes")
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"wrote {out}: 4 files, +6 -2"
    diff = out.read_text(encoding="utf-8")
    assert "+++ b/openspec/changes/c/new.md" in diff
    assert "+- [x] 1" in diff
    assert "ignored.txt" not in diff


def test_full_with_changes_and_paths_limits_the_diff(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    edit(repo)
    out, snap = tmp_path / "d.diff", tmp_path / "snap"
    result = run(repo, "full", "HEAD", str(out), str(snap), "--with-changes", "--", "openspec")
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"wrote {out}: 2 files, +2 -1"
    assert "a.txt" not in out.read_text(encoding="utf-8")


def test_the_snapshot_is_the_same_with_or_without_changes(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    edit(repo)
    run(repo, "full", "HEAD", str(tmp_path / "a.diff"), str(tmp_path / "a.snap"))
    run(repo, "full", "HEAD", str(tmp_path / "b.diff"), str(tmp_path / "b.snap"), "--with-changes")
    assert (tmp_path / "a.snap").read_text(encoding="utf-8") == (tmp_path / "b.snap").read_text(
        encoding="utf-8"
    )


def test_since_with_changes_keeps_the_change_folder_edits(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    snap = tmp_path / "snap"
    run(repo, "full", "HEAD", str(tmp_path / "first.diff"), str(snap), "--with-changes")
    put(repo, "openspec/changes/c/tasks.md", "- [x] later\n")
    put(repo, "openspec/changes/c/design.md", "d\n")
    out = tmp_path / "fix.diff"
    result = run(repo, "since", str(snap), str(out), "--with-changes")
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"wrote {out}: 2 files, +2 -1"
    diff = out.read_text(encoding="utf-8")
    assert "+- [x] later" in diff
    assert "openspec/changes/c/design.md" in diff


def test_since_with_changes_and_paths(run: Runner, repo: Path, tmp_path: Path) -> None:
    snap = tmp_path / "snap"
    run(repo, "full", "HEAD", str(tmp_path / "first.diff"), str(snap))
    put(repo, "openspec/changes/c/tasks.md", "- [x] later\n")
    put(repo, "b.txt", "b\n")
    out = tmp_path / "fix.diff"
    result = run(repo, "since", str(snap), str(out), "--with-changes", "--", "openspec")
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"wrote {out}: 1 files, +1 -1"
    assert "b.txt" not in out.read_text(encoding="utf-8")


# --- notebooks are diffed as stripped text (B-127) ---------------------------------------

MARK = "[output] display_data image/png omitted (5000 bytes)"


def notebook(source: str = "x = 1") -> str:
    """A notebook with one code cell whose output is an image/png of 5000 'A' characters."""
    cell = {
        "cell_type": "code",
        "execution_count": 3,
        "metadata": {},
        "source": [source],
        "outputs": [
            {
                "output_type": "display_data",
                "data": {"image/png": "A" * 5000, "text/plain": ["<Figure>"]},
                "metadata": {},
            }
        ],
    }
    return json.dumps({"cells": [cell], "metadata": {}, "nbformat": 4, "nbformat_minor": 5})


def commit_all(repo: Path) -> None:
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "more")


def test_full_diffs_a_changed_notebook_as_stripped_text(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    put(repo, "nb.ipynb", notebook("x = 1"))
    commit_all(repo)
    put(repo, "nb.ipynb", notebook("x = 22"))  # another size: no racy-git miss
    out = tmp_path / "d.diff"
    result = run(repo, "full", "HEAD", str(out), str(tmp_path / "snap"))
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"wrote {out}: 1 files, +1 -1"
    diff = out.read_text(encoding="utf-8")
    assert diff.startswith("diff --git a/nb.ipynb b/nb.ipynb\n")
    assert "--- a/nb.ipynb" in diff
    assert "+++ b/nb.ipynb" in diff
    assert "-x = 1" in diff
    assert "+x = 22" in diff
    assert MARK in diff
    assert "AAAA" not in diff


def test_since_strips_a_changed_notebook_too(run: Runner, repo: Path, tmp_path: Path) -> None:
    put(repo, "nb.ipynb", notebook("x = 1"))
    snap = tmp_path / "snap"
    run(repo, "full", "HEAD", str(tmp_path / "first.diff"), str(snap))
    put(repo, "nb.ipynb", notebook("x = 2"))
    out = tmp_path / "fix.diff"
    result = run(repo, "since", str(snap), str(out))
    assert result.stdout.strip() == f"wrote {out}: 1 files, +1 -1"
    diff = out.read_text(encoding="utf-8")
    assert "+x = 2" in diff
    assert MARK in diff
    assert "AAAA" not in diff


def test_an_added_notebook_diffs_against_empty_text(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    put(repo, "nb.ipynb", notebook("x = 1"))
    out = tmp_path / "d.diff"
    result = run(repo, "full", "HEAD", str(out), str(tmp_path / "snap"))
    assert result.stdout.strip() == f"wrote {out}: 1 files, +3 -0"
    diff = out.read_text(encoding="utf-8")
    assert diff.startswith("diff --git a/nb.ipynb b/nb.ipynb\n")
    assert "+=== cell 1 code ===" in diff
    assert f"+{MARK}" in diff
    assert "AAAA" not in diff


def test_a_deleted_notebook_diffs_against_empty_text(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    put(repo, "nb.ipynb", notebook("x = 1"))
    commit_all(repo)
    (repo / "nb.ipynb").unlink()
    out = tmp_path / "d.diff"
    result = run(repo, "full", "HEAD", str(out), str(tmp_path / "snap"))
    assert result.stdout.strip() == f"wrote {out}: 1 files, +0 -3"
    diff = out.read_text(encoding="utf-8")
    assert "diff --git a/nb.ipynb b/nb.ipynb" in diff
    assert "-=== cell 1 code ===" in diff
    assert f"-{MARK}" in diff
    assert "AAAA" not in diff


def test_a_malformed_notebook_is_diffed_as_it_is(run: Runner, repo: Path, tmp_path: Path) -> None:
    put(repo, "nb.ipynb", "not json\n")
    out = tmp_path / "d.diff"
    result = run(repo, "full", "HEAD", str(out), str(tmp_path / "snap"))
    assert result.stdout.strip() == f"wrote {out}: 1 files, +1 -0"
    diff = out.read_text(encoding="utf-8")
    assert "+not json" in diff
    assert "+++ b/nb.ipynb" in diff


def test_a_text_file_beside_a_notebook_keeps_gits_form(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    edit(repo)
    put(repo, "nb.ipynb", notebook("x = 1"))
    out = tmp_path / "d.diff"
    result = run(repo, "full", "HEAD", str(out), str(tmp_path / "snap"))
    assert result.stdout.strip() == f"wrote {out}: 3 files, +7 -1"
    diff = out.read_text(encoding="utf-8")
    assert "diff --git a/a.txt b/a.txt\nindex " in diff
    assert "+TWO" in diff
    assert MARK in diff
    assert "AAAA" not in diff


def test_a_path_limit_still_applies_to_notebooks(run: Runner, repo: Path, tmp_path: Path) -> None:
    put(repo, "nb.ipynb", notebook("x = 1"))
    put(repo, "other.ipynb", notebook("y = 1"))
    out = tmp_path / "d.diff"
    result = run(repo, "full", "HEAD", str(out), str(tmp_path / "snap"), "--", "nb.ipynb")
    assert result.stdout.strip() == f"wrote {out}: 1 files, +3 -0"
    diff = out.read_text(encoding="utf-8")
    assert "nb.ipynb" in diff
    assert "other.ipynb" not in diff


def test_strip_notebook_keeps_source_and_marks_an_image() -> None:
    lines = review_notebook.strip_notebook(notebook("a\nb")).splitlines()
    assert lines == ["=== cell 1 code ===", "a", "b", MARK]


def test_strip_notebook_numbers_cells_and_handles_markdown_and_no_outputs() -> None:
    cells = [
        {"cell_type": "markdown", "metadata": {}, "source": ["# Title"]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "source": ["pass"]},
    ]
    text = json.dumps({"cells": cells, "metadata": {}, "nbformat": 4})
    assert review_notebook.strip_notebook(text).splitlines() == [
        "=== cell 1 markdown ===",
        "# Title",
        "=== cell 2 code ===",
        "pass",
    ]


def test_strip_notebook_summarizes_stream_error_and_text_outputs() -> None:
    outputs = [
        {"output_type": "stream", "name": "stdout", "text": ["a\n", "bc"]},
        {"output_type": "error", "ename": "ValueError", "evalue": "bad", "traceback": ["t"]},
        {"output_type": "execute_result", "data": {"text/plain": ["12", "34"]}, "metadata": {}},
        {"output_type": "display_data", "data": {"text/plain": ["abc"]}, "metadata": {}},
    ]
    cell = {"cell_type": "code", "metadata": {}, "source": ["go()"], "outputs": outputs}
    text = json.dumps({"cells": [cell], "metadata": {}, "nbformat": 4})
    assert review_notebook.strip_notebook(text).splitlines() == [
        "=== cell 1 code ===",
        "go()",
        "[output] stream stdout (4 chars)",
        "[output] error ValueError",
        "[output] execute_result text/plain (4 chars)",
        "[output] display_data text/plain (3 chars)",
    ]


def test_strip_notebook_returns_text_that_is_not_json_unchanged() -> None:
    assert review_notebook.strip_notebook("not json\n") == "not json\n"


def test_a_notebook_whose_stripped_text_is_unchanged_is_left_out_of_the_diff(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    put(repo, "nb.ipynb", notebook("x = 1"))
    commit_all(repo)
    changed = json.loads(notebook("x = 1"))
    changed["cells"][0]["execution_count"] = 9
    changed["metadata"] = {"kernel": "other"}
    put(repo, "nb.ipynb", json.dumps(changed))
    out = tmp_path / "d.diff"
    result = run(repo, "full", "HEAD", str(out), str(tmp_path / "snap"))
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"wrote {out}: 0 files, +0 -0"
    assert "nb.ipynb" not in out.read_text(encoding="utf-8")


def test_a_source_line_starting_with_plus_signs_is_counted_as_added(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    put(repo, "nb.ipynb", notebook("x = 1"))
    commit_all(repo)
    put(repo, "nb.ipynb", notebook("++x"))
    out = tmp_path / "d.diff"
    result = run(repo, "full", "HEAD", str(out), str(tmp_path / "snap"))
    assert result.stdout.strip() == f"wrote {out}: 1 files, +1 -1"


def test_a_notebook_whose_path_git_quotes_is_in_the_diff(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    git(repo, "config", "core.quotePath", "true")
    put(repo, "café.ipynb", notebook("x = 1"))
    out = tmp_path / "d.diff"
    result = run(repo, "full", "HEAD", str(out), str(tmp_path / "snap"))
    assert result.stdout.strip() == f"wrote {out}: 1 files, +3 -0"
    assert "diff --git a/café.ipynb b/café.ipynb" in out.read_text(encoding="utf-8")


def test_text_plain_is_preferred_over_other_mime_types() -> None:
    output = {
        "output_type": "execute_result",
        "data": {"text/html": ["<table/>"], "text/plain": ["df"]},
        "metadata": {},
        "execution_count": 1,
    }
    cell = {"cell_type": "code", "metadata": {}, "source": ["df"], "outputs": [output]}
    text = json.dumps({"cells": [cell], "metadata": {}, "nbformat": 4})
    assert review_notebook.strip_notebook(text).splitlines()[2:] == [
        "[output] execute_result text/plain (2 chars)"
    ]


def test_a_changed_text_notebook_without_a_final_newline_is_counted(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    put(repo, "nb.ipynb", "abc")
    commit_all(repo)
    put(repo, "nb.ipynb", "abcd")  # another size, so git's stat check sees it at once
    out = tmp_path / "d.diff"
    result = run(repo, "full", "HEAD", str(out), str(tmp_path / "snap"))
    assert result.stdout.strip() == f"wrote {out}: 1 files, +1 -1"


def test_added_notebooks_without_final_newlines_keep_each_header_on_its_own_line(
    run: Runner, repo: Path, tmp_path: Path
) -> None:
    put(repo, "a.ipynb", "abc")
    put(repo, "b.ipynb", "def")
    out = tmp_path / "d.diff"
    run(repo, "full", "HEAD", str(out), str(tmp_path / "snap"))
    lines = out.read_text(encoding="utf-8").splitlines()
    headers = [line for line in lines if line.startswith("diff --git ")]
    assert headers == ["diff --git a/a.ipynb b/a.ipynb", "diff --git a/b.ipynb b/b.ipynb"]


def test_a_renamed_notebook_shows_both_sides(run: Runner, repo: Path, tmp_path: Path) -> None:
    """Guards the --no-renames option."""
    put(repo, "nb.ipynb", notebook("x = 1"))
    commit_all(repo)
    (repo / "nb.ipynb").rename(repo / "nb2.ipynb")
    out = tmp_path / "d.diff"
    result = run(repo, "full", "HEAD", str(out), str(tmp_path / "snap"))
    assert result.stdout.strip() == f"wrote {out}: 2 files, +3 -3"
    diff = out.read_text(encoding="utf-8")
    assert "diff --git a/nb.ipynb" in diff
    assert "diff --git a/nb2.ipynb" in diff


@pytest.mark.parametrize("text", ['{"cells": [1]}\n', '{"cells": null}\n'])
def test_strip_notebook_returns_json_that_is_not_a_notebook_unchanged(text: str) -> None:
    assert review_notebook.strip_notebook(text) == text


def test_strip_notebook_sizes_an_image_stored_as_a_list_by_its_joined_text() -> None:
    output = {"output_type": "display_data", "data": {"image/svg+xml": ["<svg>\n", "</svg>"]}}
    cell = {"cell_type": "code", "metadata": {}, "source": ["p"], "outputs": [output]}
    text = json.dumps({"cells": [cell], "metadata": {}, "nbformat": 4})
    assert review_notebook.strip_notebook(text).splitlines()[-1] == (
        "[output] display_data image/svg+xml omitted (12 bytes)"
    )


def test_strip_notebook_gives_an_output_with_other_data_or_none_one_line() -> None:
    outputs = [
        {"output_type": "display_data", "data": {"text/html": ["<b>", "x</b>"]}, "metadata": {}},
        {"output_type": "display_data", "data": {}, "metadata": {}},
        {"output_type": "execute_result", "metadata": {}},
    ]
    cell = {"cell_type": "code", "metadata": {}, "source": ["p"], "outputs": outputs}
    text = json.dumps({"cells": [cell], "metadata": {}, "nbformat": 4})
    assert review_notebook.strip_notebook(text).splitlines()[2:] == [
        "[output] display_data text/html (8 chars)",
        "[output] display_data",
        "[output] execute_result",
    ]
