"""Tests of the QA runner: sandboxing, running scenarios, known defects, and the summary."""

import os
import sqlite3
import stat
from pathlib import Path

import pytest

from qa_lib.explore import explore
from qa_lib.locations import SandboxError
from qa_lib.runner import Result, run_scenarios, summarize
from qa_lib.sandbox import check_location, make_writable, prepare
from qa_lib.transcript import parse_scenarios
from support.qa_fakes import fake_command, run_one, scenario

FAKE_TQ = """\
#!{python}
import os, sys, time
from pathlib import Path

args = sys.argv[1:]
data = Path(os.environ["XDG_DATA_HOME"])
if args[:1] == ["env"]:
    print(data)
    print(os.environ["HOME"])
    print(os.environ.get("TZ"))
    print(os.environ.get("PATH"))
elif args[:1] == ["echo"]:
    print(" ".join(args[1:]))
elif args[:1] == ["fail"]:
    print("tq: nope", file=sys.stderr)
    sys.exit(1)
elif args[:1] == ["noisy"]:
    print("fine")
    print("but stderr is not empty", file=sys.stderr)
elif args[:1] == ["stdin"]:
    print(sys.stdin.read().strip())
elif args[:1] == ["touch"]:
    (data / "marker").write_text("x")
    print("touched")
elif args[:1] == ["seen"]:
    print((data / "marker").exists())
elif args[:1] == ["list"]:
    (data / "listed").write_text("x")
elif args[:1] == ["slow"]:
    time.sleep(0.2)
    print("slow done")
elif args[:1] == ["meet"]:
    (data / ("met-" + str(os.getpid()))).write_text("x")
    deadline = time.monotonic() + 5
    while len(list(data.glob("met-*"))) < 4:
        if time.monotonic() > deadline:
            print("nobody else came", file=sys.stderr)
            sys.exit(5)
        time.sleep(0.01)
    print("met")
elif args[:1] == ["hang"]:
    time.sleep(30)
elif args[:1] == ["slowfail"]:
    time.sleep(0.2)
    sys.exit(3)
elif args[:1] == ["flood"]:
    for _ in range(200000):
        print("line")
elif args[:1] == ["polite-flood"]:
    try:
        for _ in range(200000):
            print("line")
        sys.stdout.flush()
    except BrokenPipeError:
        sys.stderr.close()
        sys.exit(141)
"""


@pytest.fixture
def tq(tmp_path: Path) -> Path:
    return fake_command(tmp_path / "fake-tq", FAKE_TQ)


def allow_cleanup(folder: Path) -> None:
    """Give the owner write permission back on every folder and file under ``folder``."""
    for place, _folders, files in os.walk(folder):
        os.chmod(place, 0o700)
        for name in files:
            path = Path(place) / name
            if not path.is_symlink():
                path.chmod(path.stat().st_mode | stat.S_IWUSR)


# --- passing and failing ----------------------------------------------------------------


def test_a_scenario_whose_output_matches_passes(tq: Path, tmp_path: Path) -> None:
    result = run_one("$ tq echo hello world\nhello world\n", tq, tmp_path)
    assert result.status == "PASS", result.message


def test_wrong_output_fails_and_says_where(tq: Path, tmp_path: Path) -> None:
    result = run_one("$ tq echo hello\ngoodbye\n", tq, tmp_path)
    assert result.status == "FAIL"
    assert "QA-001" in result.message
    assert "'goodbye'" in result.message
    assert "'hello'" in result.message


def test_the_exit_status_is_checked(tq: Path, tmp_path: Path) -> None:
    assert run_one("$ tq fail\n! tq: nope\n", tq, tmp_path).status == "FAIL"
    assert run_one("$ tq fail\n! tq: nope\n[exit 1]\n", tq, tmp_path).status == "PASS"
    assert run_one("$ tq echo x\nx\n[exit 1]\n", tq, tmp_path).status == "FAIL"


def test_standard_error_is_checked_and_unexpected_error_output_fails(
    tq: Path, tmp_path: Path
) -> None:
    result = run_one("$ tq noisy\nfine\n", tq, tmp_path)
    assert result.status == "FAIL"
    assert "stderr" in result.message


def test_stdin_reaches_the_command(tq: Path, tmp_path: Path) -> None:
    assert run_one("@stdin buy milk\n$ tq stdin\nbuy milk\n", tq, tmp_path).status == "PASS"


def test_a_command_that_hangs_fails_with_a_timeout(tq: Path, tmp_path: Path) -> None:
    result = run_one("$ tq hang\n", tq, tmp_path, timeout=0.5)
    assert result.status == "FAIL"
    assert "timed out" in result.message


# --- the sandbox --------------------------------------------------------------------------


def test_the_command_runs_with_a_private_data_directory_home_and_zone(
    tq: Path, tmp_path: Path
) -> None:
    result = run_one("$ tq env\n<ANY>\n<ANY>\n<ANY>\n<ANY>\n", tq, tmp_path)
    assert result.status == "PASS", result.message
    assert result.outputs[0][0].startswith(str(tmp_path))
    assert result.outputs[0][1].startswith(str(tmp_path))
    assert result.outputs[0][2] == "UTC"
    assert str(Path.home()) not in result.outputs[0][3]


def test_a_scenario_cannot_replace_the_isolating_variables(tq: Path, tmp_path: Path) -> None:
    result = run_one("@env XDG_DATA_HOME=/x\n$ tq echo x\nx\n", tq, tmp_path)
    assert result.status == "FAIL"
    assert "may not set" in result.message


def test_every_scenario_gets_a_fresh_data_directory(tq: Path, tmp_path: Path) -> None:
    first = scenario("$ tq touch\ntouched\n")
    second = parse_scenarios("## QA-002 U [x]\n$ tq seen\nFalse\n", "t.md")[0]
    results = run_scenarios([first, second], tq, tmp_path / "work", 20)
    assert [r.status for r in results] == ["PASS", "PASS"]


def test_commands_of_one_scenario_share_the_data_directory(tq: Path, tmp_path: Path) -> None:
    assert run_one("$ tq touch\ntouched\n$ tq seen\nTrue\n", tq, tmp_path).status == "PASS"


def test_a_location_under_the_real_home_is_refused() -> None:
    with pytest.raises(SandboxError, match="home"):
        check_location(Path.home() / "work")
    with pytest.raises(SandboxError, match="home"):
        check_location(Path.home())
    check_location(Path("/tmp/qa-work"))


def test_run_scenarios_refuses_a_work_directory_under_the_real_home(tq: Path) -> None:
    with pytest.raises(SandboxError):
        run_scenarios([scenario("$ tq echo x\nx\n")], tq, Path.home() / "qa-work", 20)


# --- starting databases ----------------------------------------------------------------------


def user_version(path: Path) -> int:
    connection = sqlite3.connect(path)
    try:
        return int(connection.execute("PRAGMA user_version").fetchone()[0])
    finally:
        connection.close()


@pytest.mark.parametrize(("kind", "version"), [("v1", 1), ("v2", 2)])
def test_old_databases_are_built_at_the_requested_version(
    tq: Path, tmp_path: Path, kind: str, version: int
) -> None:
    data = tmp_path / "data"
    prepare(scenario(f"@db {kind}\n$ tq list\n"), data, tq, {})
    assert user_version(data / "tq" / "tq.db") == version


def test_a_corrupt_database_is_not_a_database(tq: Path, tmp_path: Path) -> None:
    data = tmp_path / "data"
    prepare(scenario("@db corrupt\n$ tq list\n"), data, tq, {})
    with pytest.raises(sqlite3.DatabaseError):
        user_version(data / "tq" / "tq.db")


def test_a_new_database_is_made_by_running_the_command_once(tq: Path, tmp_path: Path) -> None:
    data = tmp_path / "data"
    env = {"XDG_DATA_HOME": str(data), "HOME": str(tmp_path), "TZ": "UTC", "PATH": "/usr/bin:/bin"}
    prepare(scenario("@db new\n$ tq list\n"), data, tq, env)
    assert (data / "listed").exists()


@pytest.mark.skipif(os.geteuid() == 0, reason="root ignores file permissions")
def test_readonly_removes_write_permission_from_the_data_directory(
    tq: Path, tmp_path: Path
) -> None:
    data = tmp_path / "data"
    prepare(scenario("@db v2\n@readonly\n$ tq list\n"), data, tq, {})
    try:
        assert not os.access(data / "tq", os.W_OK)
        assert not os.access(data / "tq" / "tq.db", os.W_OK)
    finally:
        allow_cleanup(data)  # let the temporary directory be cleaned up


# --- parallel commands ------------------------------------------------------------------------


def test_parallel_commands_run_at_the_same_time(tq: Path, tmp_path: Path) -> None:
    # each command waits until all four have started: one after another, none could finish
    text = "@parallel 4\n" + "$ tq meet\nmet\n" * 4 + "$ tq echo after\nafter\n"
    result = run_one(text, tq, tmp_path)
    assert result.status == "PASS", result.message


def test_a_parallel_command_that_fails_fails_the_scenario(tq: Path, tmp_path: Path) -> None:
    result = run_one("@parallel 2\n$ tq slow\n$ tq slowfail\n$ tq echo x\nx\n", tq, tmp_path)
    assert result.status == "FAIL"
    assert "exit status 3" in result.message


# --- closed output and any exit status ------------------------------------------------------


def test_a_command_that_cannot_cope_with_a_closed_pipe_leaves_noise_on_stderr(
    tq: Path, tmp_path: Path
) -> None:
    result = run_one("@stdout-closed\n$ tq flood\n[exit any]\n", tq, tmp_path)
    assert result.status == "FAIL"
    assert "stderr" in result.message


def test_a_command_that_copes_with_a_closed_pipe_passes_with_any_exit_status(
    tq: Path, tmp_path: Path
) -> None:
    result = run_one("@stdout-closed\n$ tq polite-flood\n[exit any]\n", tq, tmp_path)
    assert result.status == "PASS", result.message


def test_exit_any_does_not_hide_wrong_output(tq: Path, tmp_path: Path) -> None:
    assert run_one("$ tq echo x\ny\n[exit any]\n", tq, tmp_path).status == "FAIL"
    assert run_one("$ tq fail\n! tq: nope\n[exit any]\n", tq, tmp_path).status == "PASS"


def test_a_range_is_expanded_before_the_command_runs(tq: Path, tmp_path: Path) -> None:
    assert run_one("$ tq echo <RANGE:1-5>\n1 2 3 4 5\n", tq, tmp_path).status == "PASS"


# --- known defects ---------------------------------------------------------------------------


def test_a_failing_known_scenario_is_known_not_failed(tq: Path, tmp_path: Path) -> None:
    result = run_one("@known D-01\n$ tq echo hello\ngoodbye\n", tq, tmp_path)
    assert result.status == "KNOWN"
    assert "D-01" in result.message


def test_a_passing_known_scenario_asks_for_the_tag_to_be_removed(tq: Path, tmp_path: Path) -> None:
    result = run_one("@known D-01\n$ tq echo hello\nhello\n", tq, tmp_path)
    assert result.status == "FIXED?"
    assert "D-01" in result.message


# --- the summary ----------------------------------------------------------------------------


def results(*statuses: str) -> list[Result]:
    return [Result(f"QA-{i:03}", "t", status, "", []) for i, status in enumerate(statuses, 1)]


def test_the_summary_counts_each_status_and_lists_the_problems() -> None:
    text, code = summarize(results("PASS", "PASS", "KNOWN", "FAIL"), 3.0)
    assert "2 passed" in text
    assert "1 known" in text
    assert "1 failed" in text
    assert code == 1


@pytest.mark.parametrize(("seconds", "shown"), [(142.0, "142"), (141.6, "142"), (0.2, "0")])
def test_the_summary_line_ends_with_the_time_in_whole_seconds(seconds: float, shown: str) -> None:
    text, _ = summarize(results("PASS", "KNOWN"), seconds)
    assert (
        text.splitlines()[-1] == f"2 scenarios: 1 passed, 1 known, 0 failed, 0 fixed? in {shown} s"
    )


@pytest.mark.parametrize(
    ("statuses", "code"),
    [
        (("PASS", "KNOWN"), 0),
        (("PASS", "FAIL"), 1),
        (("PASS", "FIXED?"), 1),
        ((), 0),
    ],
)
def test_only_failures_and_unexpected_fixes_make_the_run_fail(
    statuses: tuple[str, ...], code: int
) -> None:
    assert summarize(results(*statuses), 1.0)[1] == code


def test_a_parallel_group_that_times_out_fails_the_scenario(tq: Path, tmp_path: Path) -> None:
    result = run_one("@parallel 2\n$ tq hang\n$ tq hang\n$ tq echo x\nx\n", tq, tmp_path, 0.5)
    assert result.status == "FAIL"
    assert "a parallel command timed out after 0.5s" in result.message


def lines_after_the_fail(text: str) -> list[str]:
    """The summary lines between the QA-001 line and the summary line."""
    lines = text.splitlines()
    first = next(i for i, line in enumerate(lines) if "QA-001" in line)
    return lines[first + 1 : -1]


@pytest.mark.parametrize(
    ("scenario_text", "block"),
    [
        pytest.param(
            "$ tq echo hello\ngoodbye\n",
            [
                "  expected stdout:",
                "    goodbye",
                "  got stdout:",
                "    hello",
                "  exit status: 0",
            ],
            id="one_line_against_another",
        ),
        pytest.param(
            "$ tq echo hello\nhello\nmore\n",
            [
                "  expected stdout:",
                "    hello",
                "    more",
                "  got stdout:",
                "    hello",
                "  exit status: 0",
            ],
            id="expected_side_longer",
        ),
        pytest.param(
            "$ tq noisy\nfine\n",
            [
                "  expected stderr:",
                "    (none)",
                "  got stderr:",
                "    but stderr is not empty",
                "  exit status: 0",
            ],
            id="stderr_where_none_was_expected",
        ),
        pytest.param(
            "$ tq fail\nwanted\n! tq: nope\n",
            [
                "  expected stdout:",
                "    wanted",
                "  got stdout:",
                "    (none)",
                "  exit status: 1",
            ],
            id="stdout_with_no_lines_and_an_unexpected_exit",
        ),
    ],
)
def test_a_failed_output_check_prints_both_sides_and_the_exit_status(
    tq: Path, tmp_path: Path, scenario_text: str, block: list[str]
) -> None:
    result = run_one(scenario_text, tq, tmp_path)
    assert result.status == "FAIL"
    text, _ = summarize([result], 0.0)
    assert lines_after_the_fail(text) == block


def test_each_failure_block_sits_right_under_its_own_fail_line(tq: Path, tmp_path: Path) -> None:
    first = run_one("$ tq echo hello\ngoodbye\n", tq, tmp_path / "a")
    known = run_one("@known D-01\n$ tq echo hello\ngoodbye\n", tq, tmp_path / "b")
    second = run_one("$ tq noisy\nfine\n", tq, tmp_path / "c")
    text, _ = summarize([first, known, second], 0.0)
    assert text.splitlines()[:-1] == [
        first.message,
        "  expected stdout:",
        "    goodbye",
        "  got stdout:",
        "    hello",
        "  exit status: 0",
        known.message,
        second.message,
        "  expected stderr:",
        "    (none)",
        "  got stderr:",
        "    but stderr is not empty",
        "  exit status: 0",
    ]


def test_a_fail_from_the_exit_status_alone_prints_no_block(tq: Path, tmp_path: Path) -> None:
    result = run_one("$ tq echo x\nx\n[exit 1]\n", tq, tmp_path)
    assert result.status == "FAIL"
    text, _ = summarize([result], 0.0)
    assert lines_after_the_fail(text) == []


def test_a_known_scenario_whose_output_differs_prints_no_block(tq: Path, tmp_path: Path) -> None:
    result = run_one("@known D-01\n$ tq echo hello\ngoodbye\n", tq, tmp_path)
    assert result.status == "KNOWN"
    text, _ = summarize([result], 0.0)
    assert "expected stdout" not in text


def test_make_writable_leaves_symlinks_alone(tmp_path: Path) -> None:
    outside = tmp_path / "outside.txt"
    outside.write_text("x")
    outside.chmod(0o400)
    root = tmp_path / "root"
    root.mkdir()
    (root / "link").symlink_to(outside)
    (root / "dangling").symlink_to(tmp_path / "missing")
    (root / "file").write_text("y")
    (root / "file").chmod(0o400)
    make_writable(root)
    assert stat.S_IMODE(outside.stat().st_mode) == 0o400  # the link's target is untouched
    assert stat.S_IMODE((root / "file").stat().st_mode) & 0o200  # a real file is writable again
    outside.chmod(0o600)


def test_explore_reports_a_command_that_times_out_and_goes_on(tq: Path, tmp_path: Path) -> None:
    scenario_ = scenario("$ tq hang\n$ tq echo after\n")
    lines = explore(scenario_, tq, tmp_path / "work", 1)
    assert lines == [
        "## QA-001 T",
        "$ tq hang",
        "[timed out after 1s]",
        "$ tq echo after",
        "after",
        "[exit 0]",
    ]
