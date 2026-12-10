"""The measuring of the code metrics (ADR-44, design D1, D2, D6): radon's figures and coverage's.

The tests run the real radon and the real ``coverage json`` on a copy of the small tree in
``tests/team/fixtures/metrics-tree/``; the expected figures are counted by hand in
``team_support/metrics_tree.py``. The coverage data is written with coverage.py's data API.
"""

import importlib.metadata
import platform
import re
import sys
from dataclasses import asdict
from pathlib import Path

import pytest

from team_lib import code_metrics, metrics_coverage, metrics_tools
from team_support import metrics_tree
from team_support.metrics_tree import (
    AREAS,
    EXPECTED_COVERAGE,
    EXPECTED_FIGURES,
    fake_interpreter,
)

ADVICE = "run the gate command first, or give --no-coverage"
PARTIAL_ADVICE = "run the full gate command (without --changed) first, or give --no-coverage"
NO_DATA = f"no coverage data (.coverage); {ADVICE}"


@pytest.fixture
def root(tmp_path: Path) -> Path:
    return metrics_tree.copy_tree(tmp_path)


# --- radon's figures ---------------------------------------------------------------------


@pytest.mark.parametrize("area", ["src", "scripts", "tests"])
def test_measure_areas_gives_the_hand_counted_figures_of_each_area(root: Path, area: str) -> None:
    figures = code_metrics.measure_areas(root, list(AREAS))

    expected = EXPECTED_FIGURES[area]
    assert {name: getattr(figures[area], name) for name in expected} == expected


def test_measure_areas_returns_one_entry_per_area_asked_for(root: Path) -> None:
    figures = code_metrics.measure_areas(root, ["scripts", "src"])

    assert sorted(figures) == ["scripts", "src"]
    assert isinstance(figures["src"], code_metrics.AreaFigures)


@pytest.mark.parametrize("area", ["src", "scripts", "tests"])
def test_the_maintainability_index_lies_between_0_and_100_and_the_minimum_is_not_above_the_mean(
    root: Path, area: str
) -> None:
    found = code_metrics.measure_areas(root, list(AREAS))[area]

    assert found.mi_mean is not None
    assert found.mi_min is not None
    assert 0 <= found.mi_min <= found.mi_mean <= 100


def test_an_area_without_a_file_has_no_index_and_no_complexity(root: Path) -> None:
    (root / "data").mkdir()
    (root / "data" / "notes.txt").write_text("not python\n", encoding="utf-8")

    found = code_metrics.measure_areas(root, ["data"])["data"]

    assert (found.files, found.functions, found.lines, found.code, found.blank) == (0, 0, 0, 0, 0)
    assert (found.mi_mean, found.mi_min) == (None, None)
    assert (found.cc_mean, found.cc_max) == (None, None)


def test_a_file_that_radon_cannot_parse_is_a_radon_failure_naming_the_file(root: Path) -> None:
    (root / "src" / "bad.py").write_text("def broken(:\n", encoding="utf-8")

    with pytest.raises(metrics_tools.MetricsError) as refused:
        code_metrics.measure_areas(root, ["src"])

    assert re.fullmatch(r"radon failed: src/bad\.py: \S.*", str(refused.value))


def test_radon_runs_as_a_module_of_the_interpreter_and_its_first_message_is_reported(
    root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    fake = fake_interpreter(tmp_path, "printf '\\n  \\nboom here\\nsecond line\\n' >&2\nexit 1")
    monkeypatch.setattr(sys, "executable", fake)

    with pytest.raises(metrics_tools.MetricsError) as refused:
        code_metrics.measure_areas(root, ["src"])

    assert str(refused.value) == "radon failed: boom here"


def test_radon_that_says_nothing_and_exits_2_is_reported_by_its_status(
    root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sys, "executable", fake_interpreter(tmp_path, "exit 2"))

    with pytest.raises(metrics_tools.MetricsError) as refused:
        code_metrics.measure_areas(root, ["src"])

    assert str(refused.value) == "radon failed: exit status 2"


def test_a_tool_that_does_not_answer_in_time_is_a_failure_naming_the_wait(
    root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Passes by design: covers the `except subprocess.TimeoutExpired` branch of run_tool.
    monkeypatch.setattr(sys, "executable", fake_interpreter(tmp_path, "exec sleep 30"))
    monkeypatch.setattr(metrics_tools, "TOOL_TIMEOUT", 0.2)

    with pytest.raises(metrics_tools.MetricsError) as refused:
        code_metrics.measure_areas(root, ["src"])

    assert str(refused.value) == "radon failed: no answer after 0.2 s"


# --- coverage's counts -------------------------------------------------------------------


@pytest.mark.parametrize("area", ["src", "scripts"])
def test_read_coverage_sums_each_count_over_the_files_of_the_area(root: Path, area: str) -> None:
    metrics_tree.write_coverage(root)

    counts = metrics_coverage.read_coverage(root, list(AREAS))[area]

    expected = EXPECTED_COVERAGE[area]
    assert (
        counts.statements,
        counts.statements_covered,
        counts.branches,
        counts.branches_covered,
    ) == expected


def test_read_coverage_leaves_out_an_area_the_report_does_not_measure(root: Path) -> None:
    metrics_tree.write_coverage(root)

    counts = metrics_coverage.read_coverage(root, list(AREAS))

    assert sorted(counts) == ["scripts", "src"]
    assert isinstance(counts["src"], metrics_coverage.CoverageCounts)


def test_read_coverage_without_the_data_file_is_refused(root: Path) -> None:
    with pytest.raises(metrics_tools.MetricsError) as refused:
        metrics_coverage.read_coverage(root, list(AREAS))

    assert str(refused.value) == NO_DATA


def test_read_coverage_with_data_older_than_a_measured_file_names_that_file(root: Path) -> None:
    data = metrics_tree.write_coverage(root)
    metrics_tree.touch_after(root / "src" / "beta.py", data)

    with pytest.raises(metrics_tools.MetricsError) as refused:
        metrics_coverage.read_coverage(root, list(AREAS))

    assert str(refused.value) == (
        "the coverage data (.coverage) is older than src/beta.py; "
        "run the gate command first, or give --no-coverage"
    )


def test_the_newest_file_is_the_one_named(root: Path) -> None:
    data = metrics_tree.write_coverage(root)
    metrics_tree.touch_after(root / "src" / "beta.py", data, 50)
    metrics_tree.touch_after(root / "scripts" / "helper.py", data, 90)

    with pytest.raises(metrics_tools.MetricsError) as refused:
        metrics_coverage.read_coverage(root, list(AREAS))

    assert "older than scripts/helper.py;" in str(refused.value)


def test_read_coverage_with_fresh_data_is_not_refused(root: Path) -> None:
    # The twin of the two refusals above: the same tree with the data newer than every file.
    metrics_tree.write_coverage(root)

    assert metrics_coverage.read_coverage(root, list(AREAS))


def test_a_newer_file_under_tests_does_not_make_the_data_stale(root: Path) -> None:
    data = metrics_tree.write_coverage(root)
    metrics_tree.touch_after(root / "tests" / "notes.py", data, 500)

    assert sorted(metrics_coverage.read_coverage(root, list(AREAS))) == ["scripts", "src"]


def test_coverage_that_fails_is_reported_with_its_first_message(root: Path) -> None:
    (root / ".coverage").write_text("this is not a coverage database\n", encoding="utf-8")

    with pytest.raises(metrics_tools.MetricsError) as refused:
        metrics_coverage.read_coverage(root, list(AREAS))

    # coverage.py prints its own error on standard output, not on standard error.
    assert re.fullmatch(r"coverage failed: Couldn't use data file .*", str(refused.value))


def test_a_tool_that_prints_only_on_standard_output_is_reported_by_that_line(
    root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    body = 'echo\necho "  "\necho "Couldn\'t use data file: boom"\necho second\nexit 1'
    monkeypatch.setattr(sys, "executable", fake_interpreter(tmp_path, body))

    with pytest.raises(metrics_tools.MetricsError) as refused:
        metrics_tools.run_tool("coverage", [sys.executable, "-m", "coverage"], root)

    assert str(refused.value) == "coverage failed: Couldn't use data file: boom"


def test_standard_error_comes_before_standard_output_in_the_report(
    root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Passes by design: guards the order of D6 (standard error first, then standard output).
    body = "echo out line\necho err line >&2\nexit 1"
    monkeypatch.setattr(sys, "executable", fake_interpreter(tmp_path, body))

    with pytest.raises(metrics_tools.MetricsError) as refused:
        metrics_tools.run_tool("coverage", [sys.executable, "-m", "coverage"], root)

    assert str(refused.value) == "coverage failed: err line"


# --- the coverage data file --------------------------------------------------------------


def test_read_coverage_reads_the_data_file_named_in_the_pyproject(root: Path) -> None:
    (root / "pyproject.toml").write_text(
        '[tool.coverage.run]\ndata_file = ".cov-data"\n', encoding="utf-8"
    )
    metrics_tree.write_coverage(root, ".cov-data")

    counts = metrics_coverage.read_coverage(root, list(AREAS))

    assert counts["src"].statements == EXPECTED_COVERAGE["src"][0]


def test_read_coverage_names_the_data_file_of_the_pyproject_when_it_is_missing(root: Path) -> None:
    (root / "pyproject.toml").write_text(
        '[tool.coverage.run]\ndata_file = ".cov-data"\n', encoding="utf-8"
    )
    metrics_tree.write_coverage(root)  # a `.coverage` that must not be read

    with pytest.raises(metrics_tools.MetricsError) as refused:
        metrics_coverage.read_coverage(root, list(AREAS))

    assert str(refused.value) == f"no coverage data (.cov-data); {ADVICE}"


# --- partial data ------------------------------------------------------------------------


def test_data_missing_a_file_of_a_measured_area_is_partial(root: Path) -> None:
    metrics_tree.write_coverage(
        root, measured=["src/alpha.py", "scripts/tool.py", "scripts/helper.py"]
    )

    with pytest.raises(metrics_tools.MetricsError) as refused:
        metrics_coverage.read_coverage(root, list(AREAS))

    assert str(refused.value) == (
        "the coverage data (.coverage) is partial: it does not measure src/beta.py; "
        f"{PARTIAL_ADVICE}"
    )


@pytest.mark.parametrize(
    ("module", "name"),
    [
        pytest.param(code_metrics, "MetricsError", id="code_metrics-MetricsError"),
        pytest.param(code_metrics, "run_tool", id="code_metrics-run_tool"),
        pytest.param(code_metrics, "TOOL_TIMEOUT", id="code_metrics-TOOL_TIMEOUT"),
        pytest.param(code_metrics, "tool_versions", id="code_metrics-tool_versions"),
        pytest.param(code_metrics, "read_coverage", id="code_metrics-read_coverage"),
        pytest.param(code_metrics, "CoverageCounts", id="code_metrics-CoverageCounts"),
        pytest.param(metrics_coverage, "MetricsError", id="metrics_coverage-MetricsError"),
        pytest.param(metrics_coverage, "run_tool", id="metrics_coverage-run_tool"),
        pytest.param(metrics_coverage, "TOOL_TIMEOUT", id="metrics_coverage-TOOL_TIMEOUT"),
        pytest.param(metrics_coverage, "tool_versions", id="metrics_coverage-tool_versions"),
    ],
)
def test_the_measuring_modules_re_export_no_name_of_another_module(
    module: object, name: str
) -> None:
    assert not hasattr(module, name)


# --- the versions ------------------------------------------------------------------------


def test_tool_versions_are_python_radon_and_coverage_of_this_environment() -> None:
    assert metrics_tools.tool_versions() == (
        platform.python_version(),
        importlib.metadata.version("radon"),
        importlib.metadata.version("coverage"),
    )


def test_area_figures_are_a_frozen_record_of_twelve_values() -> None:
    figures = code_metrics.AreaFigures(1, 2, 3, 4, 5, 6, 7, 8, None, None, None, None)

    assert list(asdict(figures)) == [
        "files",
        "functions",
        "lines",
        "code",
        "logical",
        "comments",
        "multiline_strings",
        "blank",
        "cc_mean",
        "cc_max",
        "mi_mean",
        "mi_min",
    ]
    with pytest.raises(AttributeError):
        figures.files = 9  # type: ignore[misc]  # frozen on purpose: the assignment must fail
