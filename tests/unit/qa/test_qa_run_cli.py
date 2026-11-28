"""Tests of the QA runner's command line, against a fake tq and a temporary qa/ folder."""

import json
import stat
import subprocess
import sys
from pathlib import Path

import pytest

import qa_run
from qa_lib.selection import git_changed_paths

REPO = Path(__file__).resolve().parents[3]
SCRIPT = REPO / "scripts" / "qa_run.py"
FAKE = "#!{python}\nimport sys\nprint(' '.join(sys.argv[1:]))\n"
SCENARIOS = """\
## QA-001 Echo [smoke, add]
$ tq echo one
echo one

## QA-002 Another [list]
$ tq echo two
echo two

## QA-003 A known defect [add]
@known D-01
$ tq echo three
nope
"""
AREAS = {
    "paths": {"src/tq/cli/**": ["add"], "docs/**": []},
    "capabilities": {},
    "always": ["smoke"],
    "widen": {},
}
DEFECTS = """\
# Defects

### D-01 Something
- severity: crash
- status: open
- found: pre-existing
- repro: tq echo three
- expected: nope
- actual: three
- scenario: QA-003
"""


@pytest.fixture
def qa(tmp_path: Path) -> Path:
    folder = tmp_path / "qa"
    (folder / "scenarios").mkdir(parents=True)
    (folder / "scenarios" / "a.md").write_text(SCENARIOS)
    (folder / "areas.json").write_text(json.dumps(AREAS))
    (folder / "DEFECTS.md").write_text(DEFECTS)
    return folder


@pytest.fixture
def fake_tq(tmp_path: Path) -> Path:
    path = tmp_path / "fake-tq"
    path.write_text(FAKE.format(python=sys.executable))
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
    return path


def run(qa: Path, fake: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--qa-dir", str(qa), "--tq", str(fake), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def test_all_runs_every_scenario_and_known_failures_do_not_fail_the_run(qa, fake_tq) -> None:
    result = run(qa, fake_tq, "--all")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "3 scenarios: 2 passed, 1 known, 0 failed" in result.stdout


def test_ids_runs_only_the_named_scenarios(qa, fake_tq) -> None:
    result = run(qa, fake_tq, "--ids", "QA-002")
    assert "1 scenarios: 1 passed" in result.stdout


def test_an_unknown_id_is_a_usage_error(qa, fake_tq) -> None:
    result = run(qa, fake_tq, "--ids", "QA-999")
    assert result.returncode == 2
    assert "QA-999" in result.stderr


def test_a_failing_scenario_makes_the_run_fail_and_names_it(qa, fake_tq) -> None:
    (qa / "scenarios" / "b.md").write_text("## QA-004 Broken [smoke]\n$ tq echo x\ny\n")
    result = run(qa, fake_tq, "--all")
    assert result.returncode == 1
    assert "QA-004 Broken" in result.stdout


def test_a_duplicate_id_across_files_is_a_usage_error(qa, fake_tq) -> None:
    (qa / "scenarios" / "b.md").write_text("## QA-001 Again [smoke]\n$ tq echo x\necho x\n")
    result = run(qa, fake_tq, "--all")
    assert result.returncode == 2
    assert "QA-001" in result.stderr


def test_since_selects_by_the_files_changed_in_git(qa, fake_tq, tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    (repo / "docs").mkdir(parents=True)
    (repo / "docs" / "x.md").write_text("one")
    for command in (
        ["git", "init", "-q"],
        ["git", "-c", "user.email=a@b", "-c", "user.name=n", "add", "-A"],
        ["git", "-c", "user.email=a@b", "-c", "user.name=n", "commit", "-qm", "first"],
    ):
        subprocess.run(command, cwd=repo, check=True, capture_output=True)
    (repo / "docs" / "x.md").write_text("two")
    result = run(qa, fake_tq, "--since", "HEAD", "--repo", str(repo))
    assert "1 scenarios: 1 passed" in result.stdout  # docs only: the smoke scenario
    assert "docs/x.md" in result.stdout  # the reason is shown


def test_git_changed_paths_lists_changed_and_untracked_files(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "a.txt").write_text("1")
    for command in (
        ["git", "init", "-q"],
        ["git", "-c", "user.email=a@b", "-c", "user.name=n", "add", "-A"],
        ["git", "-c", "user.email=a@b", "-c", "user.name=n", "commit", "-qm", "first"],
    ):
        subprocess.run(command, cwd=repo, check=True, capture_output=True)
    (repo / "a.txt").write_text("2")
    (repo / "b.txt").write_text("new")
    assert git_changed_paths(repo, "HEAD") == ["a.txt", "b.txt"]


def test_check_defects_fails_while_a_crash_defect_is_open_and_not_deferred(qa, fake_tq) -> None:
    result = run(qa, fake_tq, "--check-defects")
    assert result.returncode == 1
    assert "D-01" in result.stdout


def test_a_deferred_crash_defect_does_not_block_but_is_still_listed(qa, fake_tq) -> None:
    (qa / "DEFECTS.md").write_text(DEFECTS + "- deferred: B-18\n")
    result = run(qa, fake_tq, "--check-defects")
    assert result.returncode == 0
    assert "D-01" in result.stdout
    assert "deferred" in result.stdout


def test_list_prints_one_line_per_scenario_and_a_count_without_installing_anything(
    qa, tmp_path: Path
) -> None:
    (qa / "scenarios" / "b.md").write_text("## QA-004 More [list, upgrade]\n$ tq echo x\nx\n")
    empty_repo = tmp_path / "empty-repo"  # installing from here would fail
    empty_repo.mkdir()
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--qa-dir", str(qa), "--repo", str(empty_repo), "--list"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.splitlines() == [
        "a.md: QA-001 Echo [smoke, add]",
        "a.md: QA-002 Another [list]",
        "a.md: QA-003 A known defect [add]",
        "b.md: QA-004 More [list, upgrade]",
        "4 scenarios in 2 files",
    ]
    assert result.stderr == ""


def test_list_cannot_be_combined_with_another_mode(qa, fake_tq) -> None:
    result = run(qa, fake_tq, "--list", "--all")
    assert result.returncode == 2
    assert "not allowed with argument --list" in result.stderr


def test_the_help_describes_the_list_mode(qa, fake_tq) -> None:
    result = run(qa, fake_tq, "--help")
    assert "list every scenario and its file" in " ".join(result.stdout.split())


def test_the_usage_in_the_module_docstring_lists_the_list_mode() -> None:
    assert "--list" in (qa_run.__doc__ or "")


def test_explore_on_a_file_without_a_scenario_says_what_a_scenario_starts_with(
    qa, fake_tq, tmp_path: Path
) -> None:
    trial = tmp_path / "empty-try.md"
    trial.write_text("# Notes\n\nNothing to run here.\n")
    result = run(qa, fake_tq, "--explore", str(trial))
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr == (
        f"qa_run: no scenarios found in {trial}; "
        'a scenario starts with a heading such as "## QA-900 Title [tag]"\n'
    )


def test_explore_on_a_file_without_a_scenario_installs_nothing(qa, tmp_path: Path) -> None:
    trial = tmp_path / "empty-try.md"
    trial.write_text("# Notes\n\nNothing to run here.\n")
    empty_repo = tmp_path / "empty-repo"  # installing from here would fail
    empty_repo.mkdir()
    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--qa-dir",
            str(qa),
            "--repo",
            str(empty_repo),
            "--explore",
            str(trial),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 2, result.stdout + result.stderr
    assert result.stdout == ""
    assert result.stderr == (
        f"qa_run: no scenarios found in {trial}; "
        'a scenario starts with a heading such as "## QA-900 Title [tag]"\n'
    )


def test_explore_prints_what_happened_without_judging_it(qa, fake_tq, tmp_path: Path) -> None:
    trial = tmp_path / "try.md"
    trial.write_text("## QA-900 Try [x]\n$ tq echo hi there\n")
    result = run(qa, fake_tq, "--explore", str(trial))
    assert result.returncode == 0
    assert "$ tq echo hi there" in result.stdout
    assert "echo hi there" in result.stdout
    assert "[exit 0]" in result.stdout
