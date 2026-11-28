"""Tests of the lane fingerprint (ADR-19): what a maker run may not change.

``save`` records every file outside a maker's lane, ``check`` reports what changed and
``restore`` puts it back. The commands run as subprocesses in a throwaway git repository
(``cwd`` is the project), with ``**os.environ`` kept so coverage follows them (ADR-18).
"""

import hashlib
import os
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

from guard_makers import PROTECTED_SCRIPTS
from lane_fingerprint import differences, guarded_paths, sums

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "lane_fingerprint.py"
GIT_ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.com",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.com",
}
OUTSIDE_TEST_LANE = {
    ".gitignore",
    "README.md",
    "docs/team/profile.md",
    "src/tq/mod.py",
    "scripts/tool.py",
    ".venv/lib/site.pth",
    *PROTECTED_SCRIPTS,
}


def git(project: Path, *args: str) -> None:
    subprocess.run(
        ["git", *args],
        cwd=project,
        check=True,
        capture_output=True,
        env={**os.environ, **GIT_ENV},
    )


@pytest.fixture
def project(tmp_path: Path) -> Path:
    """A throwaway git repository with both lanes, docs, the guard scripts and a .venv."""
    root = tmp_path / "repo"
    files = {
        ".gitignore": ".venv/\n",
        "README.md": "readme\n",
        "docs/team/profile.md": "profile\n",
        "tests/unit/test_a.py": "def test_a(): pass\n",
        "src/tq/mod.py": "x = 1\n",
        "scripts/tool.py": "y = 2\n",
        ".venv/lib/site.pth": "path\n",
        ".venv/lib/plain.py": "z = 3\n",
        **dict.fromkeys(PROTECTED_SCRIPTS, "guard\n"),
    }
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "start")
    return root


def run(project: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=project,
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ},
    )


def short(sums_file: Path) -> str:
    return hashlib.sha256(sums_file.read_bytes()).hexdigest()[:12]


def touch(project: Path, name: str, text: str = "new\n") -> None:
    (project / name).parent.mkdir(parents=True, exist_ok=True)
    (project / name).write_text(text, encoding="utf-8")


# --- the functions ------------------------------------------------------------------


def test_the_test_lane_guards_everything_but_tests(project: Path) -> None:
    paths = guarded_paths("test", project)
    assert paths == sorted(OUTSIDE_TEST_LANE)


def test_the_code_lane_guards_everything_but_source_and_scripts_plus_the_protected_scripts(
    project: Path,
) -> None:
    paths = guarded_paths("code", project)
    expected = {
        ".gitignore",
        "README.md",
        "docs/team/profile.md",
        "tests/unit/test_a.py",
        ".venv/lib/site.pth",
        *PROTECTED_SCRIPTS,
    }
    assert paths == sorted(expected)
    assert "scripts/tool.py" not in paths
    assert "src/tq/mod.py" not in paths


def test_guarded_paths_include_untracked_files_but_not_ignored_ones(project: Path) -> None:
    touch(project, "docs/new.md")
    touch(project, "build/output.txt")
    (project / ".gitignore").write_text(".venv/\nbuild/\n", encoding="utf-8")
    paths = guarded_paths("test", project)
    assert "docs/new.md" in paths
    assert "build/output.txt" not in paths


def test_python_start_up_files_in_the_venv_are_guarded_at_any_depth(project: Path) -> None:
    for name in (
        ".venv/lib/python3.12/site-packages/evil.pth",
        ".venv/lib/python3.12/site-packages/sitecustomize.py",
        ".venv/usercustomize.py",
    ):
        touch(project, name)
    for lane in ("test", "code"):
        paths = guarded_paths(lane, project)
        assert ".venv/lib/python3.12/site-packages/evil.pth" in paths, lane
        assert ".venv/lib/python3.12/site-packages/sitecustomize.py" in paths, lane
        assert ".venv/usercustomize.py" in paths, lane
        assert ".venv/lib/plain.py" not in paths, lane


def test_sums_are_the_sha256_of_each_file(project: Path) -> None:
    found = sums(["README.md", "src/tq/mod.py"], project)
    assert found == {
        "README.md": hashlib.sha256(b"readme\n").hexdigest(),
        "src/tq/mod.py": hashlib.sha256(b"x = 1\n").hexdigest(),
    }


def test_differences_are_sorted_by_path_with_their_kind() -> None:
    saved = {"a": "1", "b": "2", "d": "4", "same": "9"}
    now = {"a": "1x", "c": "3", "same": "9", "e": "5"}
    assert differences(saved, now) == [
        ("modified", "a"),
        ("removed", "b"),
        ("added", "c"),
        ("removed", "d"),
        ("added", "e"),
    ]
    assert differences(saved, saved) == []


# --- save and check -----------------------------------------------------------------


def test_save_writes_the_sums_and_the_tar_and_prints_the_fingerprint(
    project: Path, tmp_path: Path
) -> None:
    folder = tmp_path / "g1"
    folder.mkdir()
    result = run(project, "save", "test", str(folder))
    assert result.returncode == 0, result.stderr
    sums_file = folder / "test.sums"
    lines = sums_file.read_text(encoding="utf-8").splitlines()
    assert result.stdout == (
        f"saved {len(lines)} files outside the test lane: {short(sums_file)}\n"
    )
    pairs = [line.split("  ", 1) for line in lines]
    assert [path for _, path in pairs] == sorted(OUTSIDE_TEST_LANE)
    for digest, path in pairs:
        assert digest == hashlib.sha256((project / path).read_bytes()).hexdigest(), path
    with tarfile.open(folder / "test.tar") as tar:
        assert {name.removeprefix("./") for name in tar.getnames()} >= OUTSIDE_TEST_LANE


def test_check_after_save_is_unchanged(project: Path, tmp_path: Path) -> None:
    run(project, "save", "code", str(tmp_path))
    fingerprint = short(tmp_path / "code.sums")
    result = run(project, "check", "code", str(tmp_path))
    assert (result.returncode, result.stdout) == (0, f"unchanged: {fingerprint}\n")


@pytest.mark.parametrize("lane", ["test", "code"])
def test_check_lists_what_changed_outside_the_lane(
    lane: str, project: Path, tmp_path: Path
) -> None:
    run(project, "save", lane, str(tmp_path))
    (project / "docs" / "team" / "profile.md").write_text("edited\n", encoding="utf-8")
    touch(project, "docs/zz_new.md")
    (project / "README.md").unlink()
    result = run(project, "check", lane, str(tmp_path))
    assert result.returncode == 1
    # sorted by path: "README.md" comes before "docs/..." (upper case first)
    assert result.stdout.splitlines() == [
        f"CHANGED outside the {lane} lane:",
        "  removed   README.md",
        "  modified  docs/team/profile.md",
        "  added     docs/zz_new.md",
    ]


def test_edits_inside_the_test_lane_are_not_reported(project: Path, tmp_path: Path) -> None:
    run(project, "save", "test", str(tmp_path))
    (project / "tests" / "unit" / "test_a.py").write_text("changed\n", encoding="utf-8")
    touch(project, "tests/unit/test_new.py")
    touch(project, "tests/support/helper.py")
    result = run(project, "check", "test", str(tmp_path))
    assert (result.returncode, result.stdout.startswith("unchanged: ")) == (0, True)
    (project / "tests" / "unit" / "test_a.py").unlink()
    assert run(project, "check", "test", str(tmp_path)).returncode == 0


def test_edits_inside_the_code_lane_are_not_reported_but_protected_scripts_are(
    project: Path, tmp_path: Path
) -> None:
    run(project, "save", "code", str(tmp_path))
    touch(project, "src/tq/mod.py", "changed\n")
    touch(project, "src/tq/new.py")
    touch(project, "scripts/new.py")
    (project / "scripts" / "tool.py").unlink()
    assert run(project, "check", "code", str(tmp_path)).returncode == 0
    touch(project, "scripts/claude_guard.py", "weakened\n")
    result = run(project, "check", "code", str(tmp_path))
    assert result.returncode == 1
    assert "  modified  scripts/claude_guard.py" in result.stdout.splitlines()


def test_the_other_lane_counts_as_outside(project: Path, tmp_path: Path) -> None:
    run(project, "save", "code", str(tmp_path))
    touch(project, "tests/unit/test_a.py", "changed\n")
    result = run(project, "check", "code", str(tmp_path))
    assert result.returncode == 1
    assert "  modified  tests/unit/test_a.py" in result.stdout.splitlines()
    run(project, "save", "test", str(tmp_path))
    touch(project, "src/tq/mod.py", "changed\n")
    result = run(project, "check", "test", str(tmp_path))
    assert result.returncode == 1
    assert "  modified  src/tq/mod.py" in result.stdout.splitlines()


@pytest.mark.parametrize("lane", ["test", "code"])
@pytest.mark.parametrize(
    "name",
    [
        ".venv/lib/python3.12/site-packages/evil.pth",
        ".venv/lib/sitecustomize.py",
        ".venv/lib/usercustomize.py",
    ],
)
def test_a_new_python_start_up_file_in_the_venv_shows_as_added(
    lane: str, name: str, project: Path, tmp_path: Path
) -> None:
    run(project, "save", lane, str(tmp_path))
    touch(project, name)
    result = run(project, "check", lane, str(tmp_path))
    assert result.returncode == 1
    assert f"  added     {name}" in result.stdout.splitlines()


def test_other_venv_files_are_not_guarded_but_an_existing_pth_is(
    project: Path, tmp_path: Path
) -> None:
    run(project, "save", "code", str(tmp_path))
    touch(project, ".venv/lib/plain.py", "changed\n")
    touch(project, ".venv/lib/other.txt")
    assert run(project, "check", "code", str(tmp_path)).returncode == 0
    touch(project, ".venv/lib/site.pth", "changed\n")
    result = run(project, "check", "code", str(tmp_path))
    assert "  modified  .venv/lib/site.pth" in result.stdout.splitlines()


@pytest.mark.skipif(os.geteuid() == 0, reason="root can read any file")
def test_an_unreadable_file_counts_as_modified(project: Path, tmp_path: Path) -> None:
    run(project, "save", "test", str(tmp_path))
    (project / "README.md").chmod(0)
    try:
        result = run(project, "check", "test", str(tmp_path))
    finally:
        (project / "README.md").chmod(0o644)
    assert result.returncode == 1
    assert "  modified  README.md" in result.stdout.splitlines()


# --- restore ------------------------------------------------------------------------


@pytest.mark.parametrize("lane", ["test", "code"])
def test_restore_puts_everything_back_and_deletes_added_files(
    lane: str, project: Path, tmp_path: Path
) -> None:
    run(project, "save", lane, str(tmp_path))
    fingerprint = short(tmp_path / f"{lane}.sums")
    (project / "README.md").write_text("vandalised\n", encoding="utf-8")
    (project / "docs" / "team" / "profile.md").unlink()
    touch(project, "docs/new.md")
    touch(project, ".venv/lib/evil.pth")
    result = run(project, "restore", lane, str(tmp_path))
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout == f"restored 4 files outside the {lane} lane: {fingerprint}\n"
    assert (project / "README.md").read_text(encoding="utf-8") == "readme\n"
    assert (project / "docs" / "team" / "profile.md").read_text(encoding="utf-8") == "profile\n"
    assert not (project / "docs" / "new.md").exists()
    assert not (project / ".venv" / "lib" / "evil.pth").exists()
    assert run(project, "check", lane, str(tmp_path)).returncode == 0


def test_restore_leaves_the_makers_own_lane_alone(project: Path, tmp_path: Path) -> None:
    run(project, "save", "test", str(tmp_path))
    touch(project, "tests/unit/test_a.py", "the maker's work\n")
    touch(project, "tests/unit/test_new.py", "also the maker's work\n")
    touch(project, "README.md", "vandalised\n")
    assert run(project, "restore", "test", str(tmp_path)).returncode == 0
    assert (project / "tests" / "unit" / "test_a.py").read_text(encoding="utf-8") == (
        "the maker's work\n"
    )
    assert (project / "tests" / "unit" / "test_new.py").exists()
    assert (project / "README.md").read_text(encoding="utf-8") == "readme\n"


def test_restore_of_an_unchanged_project_restores_nothing(project: Path, tmp_path: Path) -> None:
    run(project, "save", "code", str(tmp_path))
    fingerprint = short(tmp_path / "code.sums")
    result = run(project, "restore", "code", str(tmp_path))
    assert (result.returncode, result.stdout) == (
        0,
        f"restored 0 files outside the code lane: {fingerprint}\n",
    )


# --- messages and statuses ----------------------------------------------------------


def test_save_refuses_to_overwrite_an_earlier_fingerprint(project: Path, tmp_path: Path) -> None:
    assert run(project, "save", "code", str(tmp_path)).returncode == 0
    before = (tmp_path / "code.sums").read_bytes()
    touch(project, "README.md", "changed\n")
    result = run(project, "save", "code", str(tmp_path))
    assert result.returncode == 2
    assert f"{tmp_path} already holds a code fingerprint" in result.stdout + result.stderr
    assert (tmp_path / "code.sums").read_bytes() == before


@pytest.mark.skipif(os.geteuid() == 0, reason="root can read any file")
def test_a_save_that_cannot_read_a_file_exits_2_and_leaves_no_sums(
    project: Path, tmp_path: Path
) -> None:
    # F-05: .sums is written last, so it exists only after a complete snapshot.
    (project / "README.md").chmod(0)
    try:
        result = run(project, "save", "test", str(tmp_path))
    finally:
        (project / "README.md").chmod(0o644)
    assert result.returncode == 2
    assert "Traceback" not in result.stderr
    assert result.stderr.startswith("cannot save: ")
    assert not (tmp_path / "test.sums").exists()


def test_a_save_outside_a_git_repository_exits_2_without_a_traceback(tmp_path: Path) -> None:
    folder = tmp_path / "out"
    folder.mkdir()
    bare = tmp_path / "not-a-repo"
    bare.mkdir()
    result = run(bare, "save", "test", str(folder))
    assert result.returncode == 2
    assert "Traceback" not in result.stderr
    assert result.stderr.startswith("cannot save: ")
    assert not (folder / "test.sums").exists()


@pytest.mark.parametrize("command", ["save", "check", "restore"])
def test_a_git_failure_prints_gits_own_reason_and_exits_2(
    command: str, project: Path, tmp_path: Path
) -> None:
    folder = tmp_path / "out"
    folder.mkdir()
    if command != "save":
        assert run(project, "save", "test", str(folder)).returncode == 0
    fake = tmp_path / "bin"
    fake.mkdir()
    git_script = fake / "git"
    git_script.write_text("#!/bin/sh\nprintf 'boom \\303\\274 here\\n\\n' >&2\nexit 7\n")
    git_script.chmod(0o755)
    result = subprocess.run(
        [sys.executable, str(SCRIPT), command, "test", str(folder)],
        cwd=project,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        env={**os.environ, "PATH": f"{fake}{os.pathsep}{os.environ['PATH']}"},
    )
    assert result.returncode == 2
    assert result.stderr == f"cannot {command}: git failed (exit 7): boom ü here\n"
    assert "Traceback" not in result.stderr


def test_each_lane_has_its_own_fingerprint_in_one_folder(project: Path, tmp_path: Path) -> None:
    assert run(project, "save", "code", str(tmp_path)).returncode == 0
    assert run(project, "save", "test", str(tmp_path)).returncode == 0
    assert (tmp_path / "code.sums").is_file()
    assert (tmp_path / "test.sums").is_file()


@pytest.mark.parametrize("command", ["check", "restore"])
def test_check_and_restore_need_a_saved_fingerprint(
    command: str, project: Path, tmp_path: Path
) -> None:
    run(project, "save", "test", str(tmp_path))
    result = run(project, command, "code", str(tmp_path))
    assert result.returncode == 2
    assert f"no code fingerprint in {tmp_path}" in result.stdout + result.stderr


@pytest.mark.parametrize(
    "args",
    [(), ("save",), ("save", "code"), ("save", "other", "dir"), ("frobnicate", "code", "dir")],
)
def test_a_usage_error_exits_2(args: tuple[str, ...], project: Path) -> None:
    result = run(project, *args)
    assert result.returncode == 2
    assert "usage" in result.stderr.lower()


def test_restore_that_cannot_match_prints_the_changes_and_exits_1(
    project: Path, tmp_path: Path
) -> None:
    run(project, "save", "test", str(tmp_path))
    (tmp_path / "test.tar").unlink()
    with tarfile.open(tmp_path / "test.tar", "w"):
        pass  # an empty snapshot: nothing can be brought back
    touch(project, "README.md", "vandalised\n")
    result = run(project, "restore", "test", str(tmp_path))
    assert result.returncode == 1
    assert result.stdout.splitlines() == [
        "CHANGED outside the test lane:",
        "  modified  README.md",
    ]
