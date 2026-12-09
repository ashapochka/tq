"""Tests of the QA runner's command line, against a fake tq and a temporary qa/ folder."""

import json
import re
import stat
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

import pytest

import qa_run
from qa_lib.selection import git_changed_paths
from team_support.git_repo import git

REPO = Path(__file__).resolve().parents[4]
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


def test_the_summary_line_of_a_run_ends_with_its_time_in_seconds(qa, fake_tq) -> None:
    result = run(qa, fake_tq, "--all")
    last = result.stdout.strip().splitlines()[-1]
    assert re.fullmatch(r"3 scenarios: 2 passed, 1 known, 0 failed, 0 fixed\? in \d+ s", last), last


def test_the_time_of_a_run_is_the_seconds_the_scenarios_took(
    qa, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    slow = tmp_path / "slow-tq"
    slow.write_text(f"#!{sys.executable}\nimport time\ntime.sleep(1.2)\n")
    slow.chmod(slow.stat().st_mode | stat.S_IEXEC)
    qa_run.main(["--qa-dir", str(qa), "--tq", str(slow), "--ids", "QA-002"])
    last = capsys.readouterr().out.strip().splitlines()[-1]
    assert re.search(r" in [12] s$", last), last


def test_the_time_of_a_run_does_not_count_the_install(
    qa, fake_tq, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def slow_install(repo: Path, root: Path) -> Path:
        time.sleep(2.0)
        return fake_tq

    monkeypatch.setattr(qa_run, "install_tq", slow_install)
    qa_run.main(["--qa-dir", str(qa), "--repo", str(tmp_path), "--ids", "QA-002"])
    last = capsys.readouterr().out.strip().splitlines()[-1]
    assert re.search(r" in [01] s$", last), last


def test_a_slow_section_that_is_not_a_list_exits_2_without_a_traceback(
    qa, fake_tq, capsys: pytest.CaptureFixture[str]
) -> None:
    (qa / "areas.json").write_text(json.dumps({**AREAS, "slow": "x"}))
    status = qa_run.main(["--qa-dir", str(qa), "--tq", str(fake_tq), "--all"])
    assert status == 2
    assert capsys.readouterr().err == f"qa_run: {qa / 'areas.json'}: 'slow' must be a list\n"


def test_an_areas_file_that_is_not_json_exits_2_without_a_traceback(
    qa, fake_tq, capsys: pytest.CaptureFixture[str]
) -> None:
    (qa / "areas.json").write_text('{"paths": {},}')
    status = qa_run.main(["--qa-dir", str(qa), "--tq", str(fake_tq), "--all"])
    assert status == 2
    assert capsys.readouterr().err.startswith(f"qa_run: {qa / 'areas.json'}: not valid JSON: ")


@pytest.mark.parametrize("mode", ["--since", "--pack"])
def test_an_unknown_revision_exits_2_before_installing(
    qa, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys, mode: str
) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "a.txt").write_text("1")
    git(repo, "init", "-q")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "first")

    def fail_install(repo: Path, root: Path) -> Path:
        pytest.fail("install_tq was called")

    monkeypatch.setattr(qa_run, "install_tq", fail_install)
    status = qa_run.main(["--qa-dir", str(qa), "--repo", str(repo), mode, "no-such-revision"])
    assert status == 2
    assert capsys.readouterr().err.startswith("qa_run: git diff --name-only no-such-revision --: ")


def test_a_revision_that_names_a_file_exits_2_before_installing(
    qa, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "a.txt").write_text("1")
    git(repo, "init", "-q")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "first")

    def fail_install(repo: Path, root: Path) -> Path:
        pytest.fail("install_tq was called")

    monkeypatch.setattr(qa_run, "install_tq", fail_install)
    status = qa_run.main(["--qa-dir", str(qa), "--repo", str(repo), "--since", "a.txt"])
    assert status == 2
    assert capsys.readouterr().err.startswith("qa_run: git diff --name-only a.txt --: ")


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
    git(repo, "init", "-q")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "first")
    (repo / "docs" / "x.md").write_text("two")
    result = run(qa, fake_tq, "--since", "HEAD", "--repo", str(repo))
    assert "1 scenarios: 1 passed" in result.stdout  # docs only: the smoke scenario
    assert "docs/x.md" in result.stdout  # the reason is shown


def test_git_changed_paths_lists_changed_and_untracked_files(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "a.txt").write_text("1")
    git(repo, "init", "-q")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "first")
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


GOOD_LOG = "# Log\n\n## R-01 2026-01-01 | trigger: first | commit: abc1234\n- scope: x\n\nbody\n"


class FixedDate:
    @staticmethod
    def today() -> date:
        return date(2026, 3, 4)


def test_log_heading_appends_the_next_heading_and_prints_it(
    qa, fake_tq, tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(qa_run, "date", FixedDate)
    (qa / "LOG.md").write_text(GOOD_LOG)
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "a.txt").write_text("1")
    git(repo, "init", "-q")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "first")
    sha = git(repo, "rev-parse", "--short", "HEAD").strip()
    args = ["--qa-dir", str(qa), "--repo", str(repo), "--log-heading", "  my change "]
    assert qa_run.main(args) == 0
    printed = capsys.readouterr().out.strip()
    assert printed == f"## R-02 2026-03-04 | trigger: my change | commit: {sha}"
    assert (qa / "LOG.md").read_text() == f"{GOOD_LOG}\n{printed}\n"


def test_log_heading_in_a_folder_that_is_not_a_repository_exits_2_and_leaves_the_log(
    qa, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (qa / "LOG.md").write_text(GOOD_LOG)
    args = ["--qa-dir", str(qa), "--repo", str(tmp_path), "--log-heading", "ok"]
    assert qa_run.main(args) == 2
    assert capsys.readouterr().err.startswith("qa_run: git ")
    assert (qa / "LOG.md").read_text() == GOOD_LOG


@pytest.mark.parametrize("flag", ["--log-heading", "--check-log"])
def test_a_missing_log_file_exits_2_with_one_line_naming_it(
    qa, tmp_path: Path, capsys: pytest.CaptureFixture[str], flag: str
) -> None:
    (qa / "LOG.md").unlink(missing_ok=True)
    args = ["--qa-dir", str(qa), "--repo", str(tmp_path), flag]
    if flag == "--log-heading":
        args.append("ok")
    assert qa_run.main(args) == 2
    err = capsys.readouterr().err
    assert err.startswith("qa_run: ")
    assert err.count("\n") == 1
    assert "LOG.md" in err
    assert "Traceback" not in err


@pytest.mark.parametrize("trigger", ["", "a\nb"])
def test_log_heading_refuses_a_bad_trigger_and_leaves_the_log(
    qa, tmp_path: Path, capsys: pytest.CaptureFixture[str], trigger: str
) -> None:
    (qa / "LOG.md").write_text(GOOD_LOG)
    status = qa_run.main(["--qa-dir", str(qa), "--repo", str(tmp_path), "--log-heading", trigger])
    assert status == 2
    err = capsys.readouterr().err
    assert err.startswith("qa_run: ")
    assert "one non-empty line" in err
    assert (qa / "LOG.md").read_text() == GOOD_LOG


def test_check_log_exits_1_and_names_a_bad_heading(qa, capsys: pytest.CaptureFixture[str]) -> None:
    (qa / "LOG.md").write_text("## R-01 2026-01-01 | trigger: x | commit: abc and more\n")
    assert qa_run.main(["--qa-dir", str(qa), "--check-log"]) == 1
    assert "bad run heading" in capsys.readouterr().out


def test_check_log_exits_0_with_a_good_log(qa, capsys: pytest.CaptureFixture[str]) -> None:
    (qa / "LOG.md").write_text(GOOD_LOG)
    assert qa_run.main(["--qa-dir", str(qa), "--check-log"]) == 0
    assert capsys.readouterr().out == "run log: ok\n"


def test_the_usage_in_the_module_docstring_lists_the_run_log_modes() -> None:
    doc = qa_run.__doc__ or ""
    assert "--log-heading" in doc
    assert "--check-log" in doc


# --- the slow set and the pack ----------------------------------------------------------------

SLOW_AREAS = {
    **AREAS,
    "paths": {**AREAS["paths"], "src/tq/clock/**": ["real-clock"]},
    "slow": ["real-clock"],
}
SLOW_SCENARIO = "## QA-004 Waits [real-clock]\n$ tq echo slow\necho slow\n"
PROBLEM_PREFIX = "qa_run: "


@pytest.fixture
def slow_qa(qa: Path) -> Path:
    """The ``qa`` folder with a slow scenario (QA-004) and ``real-clock`` as the slow area."""
    (qa / "scenarios" / "b.md").write_text(SLOW_SCENARIO)
    (qa / "areas.json").write_text(json.dumps(SLOW_AREAS))
    return qa


def changed_repo(tmp_path: Path, changed: str) -> Path:
    """A git repository with one commit, then ``changed`` edited."""
    repo = tmp_path / "repo"
    (repo / Path(changed).parent).mkdir(parents=True)
    (repo / changed).write_text("one")
    git(repo, "init", "-q")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "first")
    (repo / changed).write_text("two")
    return repo


def test_pack_runs_every_scenario_outside_the_slow_set(slow_qa, fake_tq, tmp_path: Path) -> None:
    repo = changed_repo(tmp_path, "docs/x.md")
    result = run(slow_qa, fake_tq, "--pack", "HEAD", "--repo", str(repo))
    assert result.returncode == 0, result.stdout + result.stderr
    lines = result.stdout.splitlines()
    assert lines[0] == "selected 3 of 4 scenarios for the pack since HEAD:"
    assert lines[1:3] == [
        "  every scenario outside the slow set",
        "  slow set left out: QA-004 (no change selects real-clock)",
    ]
    assert "3 scenarios: 2 passed, 1 known" in result.stdout


def test_pack_runs_the_slow_set_when_a_changed_file_selects_it(slow_qa, fake_tq, tmp_path) -> None:
    repo = changed_repo(tmp_path, "src/tq/clock/x.py")
    result = run(slow_qa, fake_tq, "--pack", "HEAD", "--repo", str(repo))
    assert result.returncode == 0, result.stdout + result.stderr
    lines = result.stdout.splitlines()
    assert lines[0] == "selected 4 of 4 scenarios for the pack since HEAD:"
    assert lines[1:3] == [
        "  every scenario outside the slow set",
        "  slow set run: QA-004 (a change selects real-clock)",
    ]
    assert "4 scenarios: 3 passed, 1 known" in result.stdout


def test_pack_without_a_revision_means_head(slow_qa, fake_tq, tmp_path: Path) -> None:
    repo = changed_repo(tmp_path, "docs/x.md")
    result = run(slow_qa, fake_tq, "--pack", "--repo", str(repo))
    assert result.returncode == 0, result.stdout + result.stderr
    assert "selected 3 of 4 scenarios for the pack since HEAD:" in result.stdout


def test_pack_uses_the_revision_it_is_given(slow_qa, fake_tq, tmp_path: Path) -> None:
    repo = changed_repo(tmp_path, "docs/x.md")
    git(repo, "tag", "base")
    (repo / "src" / "tq" / "clock").mkdir(parents=True)
    (repo / "src" / "tq" / "clock" / "x.py").write_text("x")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "second")
    result = run(slow_qa, fake_tq, "--pack", "base", "--repo", str(repo))
    assert "selected 4 of 4 scenarios for the pack since base:" in result.stdout
    head = run(slow_qa, fake_tq, "--pack", "HEAD", "--repo", str(repo))
    assert "selected 3 of 4 scenarios for the pack since HEAD:" in head.stdout


def test_slow_runs_only_the_slow_set(slow_qa, fake_tq) -> None:
    result = run(slow_qa, fake_tq, "--slow")
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.splitlines()[0] == "selected 1 of 4 scenarios: the slow set (real-clock)"
    assert "1 scenarios: 1 passed" in result.stdout


def test_since_names_the_slow_scenarios_it_leaves_out(slow_qa, fake_tq, tmp_path: Path) -> None:
    repo = changed_repo(tmp_path, "docs/x.md")
    result = run(slow_qa, fake_tq, "--since", "HEAD", "--repo", str(repo))
    assert "selected 1 of 4 scenarios since HEAD:" in result.stdout
    assert "  slow set left out: QA-004 (no change selects real-clock)" in result.stdout


def test_all_and_ids_run_a_slow_scenario_like_any_other(slow_qa, fake_tq) -> None:
    assert "4 scenarios: 3 passed, 1 known" in run(slow_qa, fake_tq, "--all").stdout
    assert "1 scenarios: 1 passed" in run(slow_qa, fake_tq, "--ids", "QA-004").stdout


@pytest.mark.parametrize("other", ["--all", "--slow", "--list"])
def test_pack_cannot_be_combined_with_another_mode(qa, fake_tq, other: str) -> None:
    result = run(qa, fake_tq, "--pack", other)
    assert result.returncode == 2
    assert "not allowed with argument" in result.stderr


def test_the_help_describes_the_pack_and_slow_modes(qa, fake_tq) -> None:
    text = " ".join(run(qa, fake_tq, "--help").stdout.split())
    assert (
        "run every scenario but the slow set, and the slow set if the files changed since "
        "REV select it"
    ) in text
    assert "run only the slow set: the scenarios that wait on the real clock" in text


def test_the_usage_in_the_module_docstring_lists_the_pack_and_slow_modes() -> None:
    doc = qa_run.__doc__ or ""
    assert "--pack" in doc
    assert "--slow" in doc


PROBLEM_SCENARIOS = (
    "## QA-010 Slow with a jump [real-clock]\n$ tq echo a\necho a\n"
    "@advance 62\n$ tq echo b\necho b\n"
    "## QA-011 Fast with a long lock [list]\n@lock 62\n$ tq echo c\necho c\n"
)
PROBLEMS = [
    "qa_run: QA-010: @advance in a slow scenario (line 5); the slow set runs on the real clock",
    "qa_run: QA-011: @lock 62 outside the slow set (line 9); use @advance, or a lock of 10 seconds "
    "or less",
]


def refusal(slow_qa: Path, tmp_path: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run qa_run with no ``--tq`` and a repository that cannot be installed.

    Installing would fail, so a clean exit status of 2 shows the refusal came first.
    """
    (slow_qa / "scenarios" / "c.md").write_text(PROBLEM_SCENARIOS)
    nowhere = tmp_path / "nowhere"
    nowhere.mkdir()
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--qa-dir", str(slow_qa), "--repo", str(nowhere), *args],
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize(
    "mode", [["--all"], ["--pack"], ["--slow"], ["--since", "HEAD"], ["--ids", "QA-001"]]
)
def test_every_run_mode_refuses_the_problems_of_the_slow_set_before_installing(
    slow_qa, tmp_path: Path, mode: list[str]
) -> None:
    done = refusal(slow_qa, tmp_path, *mode)
    assert done.returncode == 2, done.stdout + done.stderr
    assert done.stderr.splitlines() == PROBLEMS
    assert done.stdout == ""


@pytest.mark.parametrize("mode", [["--list"], ["--check-defects"]])
def test_list_and_check_defects_do_not_refuse_the_problems(
    slow_qa, tmp_path: Path, mode: list[str]
) -> None:
    done = refusal(slow_qa, tmp_path, *mode)
    assert done.returncode != 2, done.stdout + done.stderr
    assert "outside the slow set" not in done.stderr
    assert "in a slow scenario" not in done.stderr


def test_a_run_without_problems_prints_none(slow_qa, fake_tq) -> None:
    result = run(slow_qa, fake_tq, "--all")
    assert PROBLEM_PREFIX + "QA-" not in result.stderr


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
