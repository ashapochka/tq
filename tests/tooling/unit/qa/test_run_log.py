"""Tests of the QA run log's heading: numbering, appending and the commit field."""

import subprocess
from pathlib import Path

import pytest

from qa_lib.run_log import RunLogError, append_heading, check_log, log_commit, next_heading
from team_support.git_repo import git

DAY = "2026-12-09"


def heading(n: str, trigger: str = "t", commit: str = "abc1234") -> str:
    return f"## R-{n} 2026-01-01 | trigger: {trigger} | commit: {commit}"


def test_the_first_heading_is_r_01() -> None:
    assert next_heading("# Log\n", DAY, "a change", "working-tree") == (
        "## R-01 2026-12-09 | trigger: a change | commit: working-tree"
    )


def test_the_number_is_one_more_than_the_highest_heading() -> None:
    text = f"# Log\n\n{heading('02')}\n\n{heading('63')}\n"
    assert next_heading(text, DAY, "x", "abc").startswith("## R-64 2026-12-09 |")


def test_the_number_is_padded_to_two_digits() -> None:
    assert next_heading(heading("08"), DAY, "x", "abc").startswith("## R-09 ")


def test_r_99_is_followed_by_r_100() -> None:
    assert next_heading(heading("99"), DAY, "x", "abc").startswith("## R-100 ")


def test_lines_that_are_not_headings_are_ignored() -> None:
    text = f"{heading('03')}\n## R-50 free text\nR-77 2026-01-01 | trigger: x | commit: y\n"
    assert next_heading(text, DAY, "x", "abc").startswith("## R-04 ")


def test_the_trigger_is_used_stripped() -> None:
    assert "| trigger: fix it | commit:" in next_heading("", DAY, "  fix it \n", "abc")


@pytest.mark.parametrize("trigger", ["", "   ", "a\nb", "a\rb"])
def test_an_empty_or_multi_line_trigger_is_refused(trigger: str) -> None:
    with pytest.raises(RunLogError, match="one non-empty line"):
        next_heading("", DAY, trigger, "abc")


def test_append_heading_leaves_one_blank_line_and_returns_the_heading(tmp_path: Path) -> None:
    log = tmp_path / "LOG.md"
    log.write_text(f"# Log\n\n{heading('01')}\n- scope: a\n\nbody\n", encoding="utf-8")
    returned = append_heading(log, DAY, "next", "abc1234")
    assert returned == "## R-02 2026-12-09 | trigger: next | commit: abc1234"
    expected = f"# Log\n\n{heading('01')}\n- scope: a\n\nbody\n\n{returned}\n"
    assert log.read_text(encoding="utf-8") == expected
    assert check_log(expected) == ["R-02: no '- scope:' line under the heading"]


def test_a_freshly_appended_heading_is_ok_once_it_has_a_scope_line(tmp_path: Path) -> None:
    log = tmp_path / "LOG.md"
    log.write_text("# Log\n", encoding="utf-8")
    append_heading(log, DAY, "next", "abc1234")
    with log.open("a", encoding="utf-8") as handle:
        handle.write("- scope: x\n")
    assert check_log(log.read_text(encoding="utf-8")) == []


def test_append_heading_does_not_double_trailing_blank_lines(tmp_path: Path) -> None:
    log = tmp_path / "LOG.md"
    log.write_text("# Log\n\nbody\n\n\n", encoding="utf-8")
    returned = append_heading(log, DAY, "next", "abc")
    assert log.read_text(encoding="utf-8") == f"# Log\n\nbody\n\n{returned}\n"


def make_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    (repo / "qa").mkdir(parents=True)
    (repo / "qa" / "LOG.md").write_text("one")
    (repo / "a.txt").write_text("one")
    git(repo, "init", "-q")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "first")
    return repo


def short_sha(repo: Path) -> str:
    return git(repo, "rev-parse", "--short", "HEAD").strip()


def test_log_commit_of_a_clean_repository_is_the_short_sha(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    assert log_commit(repo) == short_sha(repo)


def test_log_commit_is_working_tree_after_a_change_outside_qa(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    (repo / "a.txt").write_text("two")
    assert log_commit(repo) == "working-tree"


def test_log_commit_is_working_tree_for_an_untracked_file_outside_qa(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    (repo / "new.txt").write_text("x")
    assert log_commit(repo) == "working-tree"


def test_log_commit_when_git_times_out_raises_a_run_log_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def time_out(cmd: list[str], **kwargs: object) -> None:
        raise subprocess.TimeoutExpired(cmd, 30.0)

    monkeypatch.setattr("qa_lib.run_log.subprocess.run", time_out)
    with pytest.raises(RunLogError, match=r"^git status .*timed out after 30s$"):
        log_commit(tmp_path)


@pytest.mark.parametrize(
    ("stderr", "tail"),
    [("fatal: one\nhint: two\n", "fatal: one"), ("", "exit 128")],
)
def test_a_git_failure_message_is_the_first_stderr_line_or_the_exit_status(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stderr: str, tail: str
) -> None:
    def fail(cmd: list[str], **kwargs: object) -> None:
        raise subprocess.CalledProcessError(128, cmd, output="", stderr=stderr)

    monkeypatch.setattr("qa_lib.run_log.subprocess.run", fail)
    with pytest.raises(RunLogError) as raised:
        log_commit(tmp_path)
    assert str(raised.value) == f"git status --porcelain -- . :!qa: {tail}"


def test_log_commit_in_a_folder_that_is_not_a_repository_raises_a_git_error(
    tmp_path: Path,
) -> None:
    with pytest.raises(RunLogError, match=r"^git "):
        log_commit(tmp_path)


def test_log_commit_ignores_a_change_inside_qa(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    (repo / "qa" / "LOG.md").write_text("two")
    (repo / "qa" / "new.md").write_text("x")
    assert log_commit(repo) == short_sha(repo)
