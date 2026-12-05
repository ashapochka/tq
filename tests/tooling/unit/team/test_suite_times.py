"""Tests of the suite times (D4): the durations parser, the row builders and ``main``."""

import csv
import dataclasses
import re
import subprocess
import time
from pathlib import Path
from typing import Any

import pytest

import qa_lib.files
import qa_lib.runner
import suite_times
from qa_lib.locations import SandboxError
from qa_lib.model import ScenarioError
from qa_lib.runner import Result
from support.qa_fakes import scenario
from team_lib import records

DURATIONS = """\
============================= slowest durations =============================
0.50s call     tests/shared/unit/test_a.py::test_one
0.01s setup    tests/shared/unit/test_a.py::test_one
0.005s teardown tests/shared/unit/test_a.py::test_one
2.50s call     tests/product/e2e/test_cli.py::test_add
0.12s call     tests/tooling/unit/team/test_b.py::test_param[1-2]

(3 durations < 0.005s hidden.)
== 3 passed in 3.20s ==
"""


def test_the_durations_of_setup_call_and_teardown_are_summed_per_test() -> None:
    durations = suite_times.parse_durations(DURATIONS)
    assert durations == {
        "tests/shared/unit/test_a.py::test_one": pytest.approx(0.515),
        "tests/product/e2e/test_cli.py::test_add": pytest.approx(2.5),
        "tests/tooling/unit/team/test_b.py::test_param[1-2]": pytest.approx(0.12),
    }


def test_text_without_duration_lines_gives_no_tests() -> None:
    assert suite_times.parse_durations("== 1 passed in 0.1s ==\n") == {}


@pytest.mark.parametrize("layer", ["unit", "features", "e2e"])
def test_the_layer_is_the_third_part_of_the_path(layer: str) -> None:
    assert suite_times.layer_of(f"tests/product/{layer}/test_x.py::test_y") == layer


def test_a_test_in_a_folder_under_unit_has_area_layer_and_that_folder_as_area() -> None:
    assert suite_times.area_of("tests/tooling/unit/team/test_x.py::test_y") == "tooling/unit/team"


def test_a_feature_test_has_its_feature_name_as_area() -> None:
    assert (
        suite_times.area_of("tests/product/features/test_add.py::test_y") == "product/features/add"
    )


def test_any_other_test_has_its_first_three_path_parts_and_file_as_area() -> None:
    assert suite_times.area_of("tests/product/e2e/test_cli.py::test_y") == "product/e2e/test_cli"
    assert suite_times.area_of("tests/shared/unit/test_two.py::test_y[a]") == "shared/unit/test_two"


def test_the_rows_are_the_slowest_first_with_three_decimals() -> None:
    rows = suite_times.test_rows(
        {
            "tests/shared/unit/test_two.py::test_b": 0.12,
            "tests/product/e2e/test_cli.py::test_add": 2.5,
            "tests/tooling/unit/team/test_one.py::test_a": 1.25,
        }
    )
    assert rows == [
        {
            "test": "tests/product/e2e/test_cli.py::test_add",
            "layer": "e2e",
            "area": "product/e2e/test_cli",
            "seconds": "2.500",
        },
        {
            "test": "tests/tooling/unit/team/test_one.py::test_a",
            "layer": "unit",
            "area": "tooling/unit/team",
            "seconds": "1.250",
        },
        {
            "test": "tests/shared/unit/test_two.py::test_b",
            "layer": "unit",
            "area": "shared/unit/test_two",
            "seconds": "0.120",
        },
    ]


# --- main tests ----------------------------------------------------------------


def fake_pytest(monkeypatch: pytest.MonkeyPatch, stdout: str, code: int = 0) -> list[list[str]]:
    """Replace the pytest subprocess; return the commands it was asked to run."""
    commands: list[list[str]] = []

    def run(command: list[str], *args: Any, **kwargs: Any) -> subprocess.CompletedProcess[str]:
        commands.append(list(command))
        return subprocess.CompletedProcess(command, code, stdout=stdout, stderr="")

    monkeypatch.setattr(subprocess, "run", run)
    return commands


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_a_broken_map_ends_in_a_parser_error_not_a_traceback(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    message = 'STRUCTURE.md: the key "run records" names no path'

    def broken(*args: object, **kwargs: object) -> Path:
        raise ValueError(message)

    monkeypatch.setattr(records, "map_folder", broken)
    monkeypatch.setattr("sys.argv", ["scripts/suite_times.py"])
    with pytest.raises(SystemExit) as exited:
        suite_times.main(["tests"])
    assert exited.value.code == 2
    err = capsys.readouterr().err
    assert err.splitlines()[-1] == f"suite_times.py: error: {message}"
    assert "Traceback" not in err


def test_main_with_out_reads_the_map_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fake_pytest(monkeypatch, DURATIONS)
    real = records.map_folder
    calls: list[str] = []

    def counted(key: str, *args: Any, **kwargs: Any) -> Path:
        calls.append(key)
        return real(key, *args, **kwargs)

    monkeypatch.setattr(records, "map_folder", counted)
    assert suite_times.main(["tests", "--out", str(tmp_path / "t.csv")]) == 0
    assert len(calls) == 1


def test_main_tests_writes_the_times_and_reports_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    commands = fake_pytest(monkeypatch, DURATIONS)
    out = tmp_path / "test-times.csv"
    assert suite_times.main(["tests", "--out", str(out)]) == 0
    assert out.read_text(encoding="utf-8").splitlines()[0] == "test,layer,area,seconds"
    assert [row["test"] for row in read_csv(out)] == [
        "tests/product/e2e/test_cli.py::test_add",
        "tests/shared/unit/test_a.py::test_one",
        "tests/tooling/unit/team/test_b.py::test_param[1-2]",
    ]
    assert re.fullmatch(
        rf"wrote 3 rows to {re.escape(str(out))} \(\d+(\.\d+)? s in all\)\n",
        capsys.readouterr().out,
    )
    (command,) = commands
    assert command[1:3] == ["-m", "pytest"]
    for option in ("--durations=0", "--durations-min=0", "--no-cov", "-q"):
        assert option in command


def test_main_tests_runs_the_suite_serially(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    commands = fake_pytest(monkeypatch, DURATIONS)
    suite_times.main(["tests", "--out", str(tmp_path / "t.csv")])
    (run,) = commands
    assert run[run.index("-n") + 1] == "0"


def test_a_failing_test_run_writes_nothing_and_exits_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    fake_pytest(monkeypatch, DURATIONS, code=2)
    out = tmp_path / "test-times.csv"
    assert suite_times.main(["tests", "--out", str(out)]) == 1
    captured = capsys.readouterr()
    assert "the test run failed (exit 2); nothing was written" in captured.out + captured.err
    assert not out.exists()


def test_a_passing_run_without_durations_writes_nothing_and_exits_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    fake_pytest(monkeypatch, "== 3 passed ==\n")
    out = tmp_path / "test-times.csv"
    assert suite_times.main(["tests", "--out", str(out)]) == 1
    captured = capsys.readouterr()
    assert "the test run gave no durations; nothing was written" in captured.out + captured.err
    assert not out.exists()


def test_a_test_run_past_its_timeout_writes_nothing_and_exits_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    timeouts: list[Any] = []

    def run(command: list[str], *args: Any, **kwargs: Any) -> subprocess.CompletedProcess[str]:
        timeouts.append(kwargs.get("timeout"))
        raise subprocess.TimeoutExpired(command, kwargs.get("timeout", 0))

    monkeypatch.setattr(subprocess, "run", run)
    out = tmp_path / "test-times.csv"
    assert suite_times.main(["tests", "--out", str(out)]) == 1
    captured = capsys.readouterr()
    assert "the test run timed out after 1800 s; nothing was written" in captured.out + captured.err
    assert not out.exists()
    assert timeouts == [1800]


def test_a_file_that_cannot_be_written_exits_three(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    fake_pytest(monkeypatch, DURATIONS)
    assert suite_times.main(["tests", "--out", str(tmp_path)]) == 3
    captured = capsys.readouterr()
    assert f"cannot write {tmp_path}: " in captured.out + captured.err


def test_the_default_test_times_file_is_in_the_run_records_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake_pytest(monkeypatch, DURATIONS)
    monkeypatch.setattr(suite_times, "REPO", tmp_path)  # the old default then fails, not writes
    monkeypatch.setattr(records, "default_records", lambda: tmp_path)
    assert suite_times.main(["tests"]) == 0
    assert (tmp_path / "test-times.csv").is_file()


def test_the_out_help_names_both_default_files_in_the_run_records_folder(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("COLUMNS", "200")
    with pytest.raises(SystemExit):
        suite_times.main(["tests", "--help"])
    out = " ".join(capsys.readouterr().out.split())
    expected = (
        "the file to write (default: records/team/test-times.csv or records/team/qa-times.csv)"
    )
    assert expected in out
    assert "docs/team" not in out


# --- main qa -------------------------------------------------------------------


def test_the_default_qa_times_file_is_in_the_run_records_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake_qa(monkeypatch, tmp_path, ["PASS", "PASS"])
    monkeypatch.setattr(suite_times, "REPO", tmp_path)
    monkeypatch.setattr(records, "default_records", lambda: tmp_path)
    assert suite_times.main(["qa"]) == 0
    assert (tmp_path / "qa-times.csv").is_file()


def fake_qa(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, statuses: list[str]
) -> list[tuple[list[str], float]]:
    """Replace the QA runner's three functions; return each run's scenario IDs and timeout."""
    first = dataclasses.replace(
        scenario("$ tq list\n"), id="QA-001", title="First", tags=["smoke", "add"]
    )
    second = dataclasses.replace(scenario("$ tq list\n"), id="QA-002", title="Second", tags=[])
    runs: list[tuple[list[str], float]] = []

    def install(repo: Path, root: Path) -> Path:
        return tmp_path / "tq"

    def load(qa_dir: Path) -> list[Any]:
        return [first, second]

    def run(scenarios: list[Any], tq: Path, workdir: Path, timeout: float) -> list[Result]:
        runs.append(([s.id for s in scenarios], timeout))
        time.sleep(0.02)
        status = statuses[len(runs) - 1]
        return [Result(s.id, s.title, status, "") for s in scenarios]

    for module in (qa_lib.files, suite_times):
        monkeypatch.setattr(module, "install_tq", install, raising=False)
        monkeypatch.setattr(module, "load_scenarios", load, raising=False)
    for module in (qa_lib.runner, suite_times):
        monkeypatch.setattr(module, "run_scenarios", run, raising=False)
    return runs


def test_main_qa_runs_each_scenario_alone_with_a_sixty_second_timeout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    runs = fake_qa(monkeypatch, tmp_path, ["PASS", "FAIL"])
    suite_times.main(["qa", "--out", str(tmp_path / "qa-times.csv")])
    assert runs == [(["QA-001"], 60), (["QA-002"], 60)]


def test_main_qa_writes_one_row_per_scenario_in_order(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    fake_qa(monkeypatch, tmp_path, ["PASS", "FAIL"])
    out = tmp_path / "qa-times.csv"
    assert suite_times.main(["qa", "--out", str(out)]) == 0
    assert out.read_text(encoding="utf-8").splitlines()[0] == "id,title,areas,seconds,outcome"
    rows = read_csv(out)
    assert [(r["id"], r["title"], r["areas"], r["outcome"]) for r in rows] == [
        ("QA-001", "First", "add smoke", "PASS"),
        ("QA-002", "Second", "", "FAIL"),
    ]
    assert all(re.fullmatch(r"\d+\.\d\d", r["seconds"]) for r in rows)
    assert all(float(r["seconds"]) >= 0.02 for r in rows)
    assert re.fullmatch(
        rf"wrote 2 rows to {re.escape(str(out))} \(\d+(\.\d+)? s in all\)\n",
        capsys.readouterr().out,
    )


def test_main_qa_names_a_scenario_file_that_cannot_be_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    fake_qa(monkeypatch, tmp_path, [])

    def broken(qa_dir: Path) -> list[Any]:
        raise ScenarioError("t.md:1: bad scenario")

    for module in (qa_lib.files, suite_times):
        monkeypatch.setattr(module, "load_scenarios", broken, raising=False)
    assert suite_times.main(["qa", "--out", str(tmp_path / "q.csv")]) == 3
    captured = capsys.readouterr()
    assert "cannot read the QA scenarios: t.md:1: bad scenario" in captured.out + captured.err


def failing_install(error: Exception) -> Any:
    def install(repo: Path, root: Path) -> Path:
        raise error

    return install


@pytest.mark.parametrize(
    "error",
    [
        subprocess.CalledProcessError(2, ["uv", "build"]),
        SandboxError("no sandbox"),
    ],
    ids=["called-process-error", "sandbox-error"],
)
def test_main_qa_names_an_install_of_tq_that_fails(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    error: Exception,
) -> None:
    fake_qa(monkeypatch, tmp_path, [])
    for module in (qa_lib.files, suite_times):
        monkeypatch.setattr(module, "install_tq", failing_install(error), raising=False)
    out = tmp_path / "q.csv"
    assert suite_times.main(["qa", "--out", str(out)]) == 3
    captured = capsys.readouterr()
    assert f"cannot install tq: {error}" in captured.out + captured.err
    assert not out.exists()
