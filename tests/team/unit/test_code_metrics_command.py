"""``code_metrics.py record`` (ADR-44, design D4 to D6): the rows, the printout and the refusals.

Each test runs ``main(argv)`` on a copy of the small tree of
``tests/team/fixtures/metrics-tree/`` in a temporary git repository, with the real radon and the
real ``coverage json`` reading a ``.coverage`` written with coverage.py's data API.
"""

import importlib.metadata
import platform
import re
import shutil
import subprocess
import sys
import tomllib
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import pytest

import code_metrics
from team_lib import code_metrics as measuring
from team_lib import metrics_coverage, metrics_record
from team_support import metrics_tree
from team_support.git_repo import git
from team_support.metrics_tree import (
    ARCS,
    AREAS,
    EXPECTED_COVERAGE,
    EXPECTED_FIGURES,
    fake_interpreter,
)

AreaFigures = measuring.AreaFigures
CoverageCounts = metrics_coverage.CoverageCounts
MetricsRow = metrics_record.MetricsRow
RunStamp = metrics_record.RunStamp
make_row = metrics_record.make_row
read_rows = metrics_record.read_rows
write_rows = metrics_record.write_rows

NOW = "2026-12-10T16:05:00Z"
NO_DATA = (
    "code_metrics: no coverage data (.coverage); "
    "run the gate command first, or give --no-coverage\n"
)
ADVICE = "run the gate command first, or give --no-coverage"
PARTIAL_ADVICE = "run the full gate command (without --changed) first, or give --no-coverage"


@dataclass(frozen=True)
class Tree:
    root: Path
    record: Path
    head: str
    coverage: Path


@pytest.fixture
def tree(tmp_path: Path) -> Tree:
    root = metrics_tree.copy_tree(tmp_path)
    head = metrics_tree.commit_tree(root)
    coverage_file = metrics_tree.write_coverage(root)
    folder = tmp_path / "out"
    folder.mkdir()
    return Tree(root, folder / "code-metrics.csv", head, coverage_file)


Runner = Callable[..., tuple[int, str, str]]


@pytest.fixture
def run(tree: Tree, capsys: pytest.CaptureFixture[str]) -> Runner:
    """Run ``main(["record", ...])`` on the tree with the options that pin its inputs."""

    def call(*extra: str) -> tuple[int, str, str]:
        argv = ["record", "--repo", str(tree.root), "--record", str(tree.record), "--now", NOW]
        code = code_metrics.main([*argv, *extra])
        captured = capsys.readouterr()
        return code, captured.out, captured.err

    return call


def earlier_row(
    time: str,
    change: str,
    area: str,
    source: str = "record",
    code: int = 11,
    counts: CoverageCounts | None = None,
) -> MetricsRow:
    stamp = RunStamp(time, change, source, "c" * 40, "no", "3.13.1", "6.0.1", "")
    figures = AreaFigures(1, 1, code, code, 1, 0, 0, 0, 1.0, 1, 90.0, 90.0)
    return make_row(stamp, area, figures, counts)


# --- the rows ------------------------------------------------------------------------------


def test_record_writes_one_row_per_area_in_the_order_of_the_map(tree: Tree, run: Runner) -> None:
    code, _, err = run()

    rows = read_rows(tree.record)
    assert (code, err) == (0, "")
    assert [row.area for row in rows] == list(AREAS)
    assert {row.time for row in rows} == {NOW}
    assert {row.source for row in rows} == {"record"}
    assert {row.change for row in rows} == {"adhoc"}
    assert {row.commit for row in rows} == {tree.head}
    assert len(tree.head) == 40
    assert {row.tree_changes for row in rows} == {"no"}


def test_the_figures_of_each_row_are_the_hand_counted_ones(tree: Tree, run: Runner) -> None:
    run()

    by_area = {row.area: row for row in read_rows(tree.record)}
    for area in ("src", "scripts"):
        expected = EXPECTED_FIGURES[area]
        assert {name: getattr(by_area[area], name) for name in expected} == expected
    assert by_area["tests"].cc_mean is None
    assert by_area["tests"].cc_max is None


def test_the_coverage_cells_hold_the_counts_and_the_tests_area_has_none(
    tree: Tree, run: Runner
) -> None:
    run()

    by_area = {row.area: row for row in read_rows(tree.record)}
    src = by_area["src"]
    assert (
        src.statements,
        src.statements_covered,
        src.branches,
        src.branches_covered,
        src.branch_percent,
    ) == (*EXPECTED_COVERAGE["src"], 66.7)
    assert by_area["scripts"].branch_percent == 50.0
    tests = by_area["tests"]
    assert (tests.statements, tests.branches, tests.branch_percent, tests.coverage) == (
        None,
        None,
        None,
        "",
    )


def test_the_versions_are_those_of_the_environment(tree: Tree, run: Runner) -> None:
    run()

    rows = {row.area: row for row in read_rows(tree.record)}
    assert rows["src"].python == platform.python_version()
    assert rows["src"].radon == importlib.metadata.version("radon")
    assert rows["src"].coverage == importlib.metadata.version("coverage")


def test_a_change_name_is_recorded(tree: Tree, run: Runner) -> None:
    code, out, _ = run("--change", "my-change")

    assert code == 0
    assert {row.change for row in read_rows(tree.record)} == {"my-change"}
    assert out.splitlines()[0].startswith(f"Code metrics of my-change at {tree.head[:7]}")


def test_no_coverage_leaves_the_coverage_cells_empty_and_needs_no_data(
    tree: Tree, run: Runner
) -> None:
    tree.coverage.unlink()

    code, _, err = run("--no-coverage")

    rows = read_rows(tree.record)
    assert (code, err) == (0, "")
    assert len(rows) == 3
    assert [(r.statements, r.branches, r.branch_percent, r.coverage) for r in rows] == [
        (None, None, None, "")
    ] * 3
    assert all(row.python for row in rows)


def test_no_coverage_is_not_refused_for_stale_data_either(tree: Tree, run: Runner) -> None:
    metrics_tree.touch_after(tree.root / "src" / "alpha.py", tree.coverage)

    code, _, err = run("--no-coverage")

    assert (code, err) == (0, "")


def test_a_run_without_a_now_option_takes_the_current_utc_time(
    tree: Tree, capsys: pytest.CaptureFixture[str]
) -> None:
    argv = ["record", "--repo", str(tree.root), "--record", str(tree.record), "--no-coverage"]

    assert code_metrics.main(argv) == 0

    capsys.readouterr()
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", read_rows(tree.record)[0].time)


def test_the_record_defaults_to_the_records_folder_of_the_environment(
    tree: Tree, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    folder = tmp_path / "team-records"
    folder.mkdir()
    monkeypatch.setenv("TEAM_RECORDS", str(folder))
    argv = ["record", "--repo", str(tree.root), "--now", NOW, "--no-coverage"]

    assert code_metrics.main(argv) == 0

    capsys.readouterr()
    assert len(read_rows(folder / "code-metrics.csv")) == 3


# --- the working tree ----------------------------------------------------------------------


def test_an_edit_of_a_tracked_file_under_an_area_is_a_tree_change(tree: Tree, run: Runner) -> None:
    (tree.root / "src" / "alpha.py").write_text("# edited\n", encoding="utf-8")

    code, out, _ = run("--no-coverage")

    assert code == 0
    assert {row.tree_changes for row in read_rows(tree.record)} == {"yes"}
    assert f"at {tree.head[:7]} with uncommitted changes, the first rows of the record:" in out


def test_an_untracked_file_under_an_area_is_a_tree_change(tree: Tree, run: Runner) -> None:
    (tree.root / "scripts" / "new_tool.py").write_text("VALUE = 1\n", encoding="utf-8")

    run("--no-coverage")

    assert {row.tree_changes for row in read_rows(tree.record)} == {"yes"}


def test_an_untracked_file_outside_the_areas_is_no_tree_change(tree: Tree, run: Runner) -> None:
    # The coverage data itself is such a file: untracked, at the root.
    (tree.root / "notes.txt").write_text("loose\n", encoding="utf-8")
    assert git(tree.root, "status", "--porcelain").strip() != ""

    run()

    assert {row.tree_changes for row in read_rows(tree.record)} == {"no"}


# --- the printout --------------------------------------------------------------------------


def test_the_first_run_prints_the_first_rows_and_the_count(tree: Tree, run: Runner) -> None:
    code, out, _ = run("--change", "first")

    lines = out.splitlines()
    assert code == 0
    assert lines[0] == f"Code metrics of first at {tree.head[:7]}, the first rows of the record:"
    assert [line.split()[0] for line in lines[1:5]] == ["area", "src", "tests", "scripts"]
    assert lines[5] == f"Wrote 3 rows to {tree.record}."
    assert len(lines) == 6


def test_a_record_inside_the_repository_is_named_from_its_root(tree: Tree, run: Runner) -> None:
    inside = tree.root / "records"
    inside.mkdir()

    code, out, _ = run("--record", str(inside / "code-metrics.csv"), "--no-coverage")

    assert code == 0
    assert out.splitlines()[-1] == "Wrote 3 rows to records/code-metrics.csv."


def test_the_comparison_is_against_the_last_run_before_this_time(tree: Tree, run: Runner) -> None:
    write_rows(
        tree.record,
        [
            earlier_row("2026-12-01T09:00:00Z", "one", "src", code=500),
            earlier_row("2026-12-05T12:00:00Z", "two", "src", code=11),
            earlier_row("2026-12-05T12:00:00Z", "two", "scripts", source="backfill", code=11),
            earlier_row("2026-12-20T09:00:00Z", "future", "src", code=900),
        ],
    )

    code, out, _ = run()

    lines = out.splitlines()
    assert code == 0
    assert lines[0] == f"Code metrics of adhoc at {tree.head[:7]}, against two at ccccccc:"
    assert "14 (+3)" in lines[2]
    assert "(" not in lines[3]
    assert "8 (-3)" in lines[4]
    assert lines[5] == f"Wrote 3 rows to {tree.record}."


def test_the_record_is_kept_sorted_by_time_with_the_new_rows_in_place(
    tree: Tree, run: Runner
) -> None:
    write_rows(
        tree.record,
        [
            earlier_row("2026-12-20T09:00:00Z", "future", "src"),
            earlier_row("2026-12-01T09:00:00Z", "one", "src"),
            earlier_row("2026-12-05T12:00:00Z", "two", "src"),
        ],
    )

    run()

    rows = read_rows(tree.record)
    assert [row.change for row in rows] == ["one", "two", "adhoc", "adhoc", "adhoc", "future"]
    assert [row.area for row in rows[2:5]] == list(AREAS)


# --- the areas -----------------------------------------------------------------------------


def test_an_area_whose_folder_does_not_exist_gets_no_row(tree: Tree, run: Runner) -> None:
    for path in sorted((tree.root / "tests").iterdir()):
        path.unlink()
    (tree.root / "tests").rmdir()

    code, out, _ = run("--no-coverage")

    assert code == 0
    assert [row.area for row in read_rows(tree.record)] == ["src", "scripts"]
    assert out.splitlines()[-1] == f"Wrote 2 rows to {tree.record}."


def test_with_no_area_existing_nothing_is_written_and_the_run_is_refused(
    tree: Tree, run: Runner
) -> None:
    for area in AREAS:
        for path in sorted((tree.root / area).iterdir()):
            path.unlink()
        (tree.root / area).rmdir()

    code, out, err = run("--no-coverage")

    assert (code, out) == (1, "")
    assert err == "code_metrics: none of the metric areas exists (key: metric areas)\n"
    assert not tree.record.exists()


def test_a_map_without_metric_areas_is_refused(tree: Tree, run: Runner) -> None:
    map_file = tree.root / "STRUCTURE.md"
    map_file.write_text(map_file.read_text().replace("key: metric areas", "key: other"))

    code, out, err = run("--no-coverage")

    assert (code, out) == (1, "")
    assert err == "code_metrics: the map names no metric areas (key: metric areas)\n"
    assert not tree.record.exists()


# --- the refusals --------------------------------------------------------------------------


def start_record(tree: Tree) -> str:
    """Give the record one row and return its text, to show a refusal leaves it as it was."""
    write_rows(tree.record, [earlier_row("2026-12-01T09:00:00Z", "one", "src")])
    return tree.record.read_text(encoding="utf-8")


def test_no_coverage_data_is_refused_and_the_record_stays(tree: Tree, run: Runner) -> None:
    tree.coverage.unlink()
    before = start_record(tree)

    code, out, err = run()

    assert (code, out, err) == (1, "", NO_DATA)
    assert tree.record.read_text(encoding="utf-8") == before


def test_data_older_than_a_file_is_refused_and_the_record_stays(tree: Tree, run: Runner) -> None:
    metrics_tree.touch_after(tree.root / "scripts" / "tool.py", tree.coverage)
    before = start_record(tree)

    code, out, err = run()

    assert (code, out) == (1, "")
    assert err == (
        "code_metrics: the coverage data (.coverage) is older than scripts/tool.py; "
        "run the gate command first, or give --no-coverage\n"
    )
    assert tree.record.read_text(encoding="utf-8") == before


def test_fresh_data_is_not_refused(tree: Tree, run: Runner) -> None:
    # The twin of the two refusals above.
    code, _, err = run()

    assert (code, err) == (0, "")


def test_coverage_that_fails_is_refused_with_its_first_message(tree: Tree, run: Runner) -> None:
    tree.coverage.write_text("this is not a coverage database\n", encoding="utf-8")
    before = start_record(tree)

    code, out, err = run()

    assert (code, out) == (1, "")
    # coverage.py prints its own error on standard output, not on standard error.
    assert re.fullmatch(r"code_metrics: coverage failed: Couldn't use data file .*\n", err)
    assert tree.record.read_text(encoding="utf-8") == before


def test_radon_that_fails_is_refused_with_its_first_message(
    tree: Tree, run: Runner, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sys, "executable", fake_interpreter(tmp_path, "echo boom >&2\nexit 1"))
    before = start_record(tree)

    code, out, err = run("--no-coverage")

    assert (code, out) == (1, "")
    assert err == "code_metrics: radon failed: boom\n"
    assert tree.record.read_text(encoding="utf-8") == before


def test_a_file_radon_cannot_parse_is_refused_naming_it(tree: Tree, run: Runner) -> None:
    (tree.root / "src" / "bad.py").write_text("def broken(:\n", encoding="utf-8")

    code, out, err = run("--no-coverage")

    assert (code, out) == (1, "")
    assert re.fullmatch(r"code_metrics: radon failed: src/bad\.py: \S.*\n", err)
    assert not tree.record.exists()


def test_a_folder_that_is_not_a_git_work_tree_is_refused_with_gits_message(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = metrics_tree.copy_tree(tmp_path)
    record = tmp_path / "code-metrics.csv"
    argv = ["record", "--repo", str(root), "--record", str(record), "--now", NOW, "--no-coverage"]

    code = code_metrics.main(argv)

    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    assert re.fullmatch(r"code_metrics: git failed: \S.*\n", captured.err)
    assert not record.exists()


def test_a_record_with_a_wrong_header_is_refused_with_the_reason(tree: Tree, run: Runner) -> None:
    tree.record.write_text("a,b\n1,2\n", encoding="utf-8")

    code, out, err = run("--no-coverage")

    assert (code, out) == (1, "")
    assert re.fullmatch(
        r"code_metrics: .*code-metrics\.csv: the header is not the expected one \(.*\)\n", err
    )
    assert tree.record.read_text(encoding="utf-8") == "a,b\n1,2\n"


# --- the usage -----------------------------------------------------------------------------


@pytest.mark.parametrize(
    "option",
    [pytest.param(["--change", "x"], id="change"), pytest.param(["--no-coverage"], id="coverage")],
)
def test_an_option_of_record_is_a_usage_error_with_backfill(
    tree: Tree, option: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as exited:
        code_metrics.main(["backfill", "--repo", str(tree.root), *option])

    assert exited.value.code == 2
    assert option[0] in capsys.readouterr().err


def test_a_missing_map_under_repo_is_a_usage_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Passes by design: covers the `except ValueError` of main in scripts/team/code_metrics.py.
    with pytest.raises(SystemExit) as exited:
        code_metrics.main(["record", "--repo", str(tmp_path), "--record", str(tmp_path / "r.csv")])

    assert exited.value.code == 2
    assert "STRUCTURE.md" in capsys.readouterr().err


def test_help_says_what_each_action_does_and_the_default_change(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("COLUMNS", "200")  # argparse wraps at the terminal's width

    with pytest.raises(SystemExit) as exited:
        code_metrics.main(["--help"])

    text = " ".join(capsys.readouterr().out.split())
    assert exited.value.code == 0
    assert (
        "record: measure the working tree and print the comparison; "
        "backfill: one row per archived change from git history (takes minutes)"
    ) in text
    assert "default: adhoc" in text


def test_the_module_docstring_names_both_actions_in_its_usage() -> None:
    usage = (code_metrics.__doc__ or "").split("Usage:")[1].split("\n\n")[0]

    assert "record" in usage
    assert "backfill" in usage


# --- plurals, replaced rows, the script as a command ---------------------------------------


def test_one_area_gives_one_row_and_the_singular_in_the_last_line(tree: Tree, run: Runner) -> None:
    shutil.rmtree(tree.root / "scripts")
    shutil.rmtree(tree.root / "tests")

    code, out, _ = run("--no-coverage")

    assert code == 0
    assert out.splitlines()[-1] == f"Wrote 1 row to {tree.record}."


def test_a_second_record_of_a_change_replaces_the_rows_of_the_first(
    tree: Tree, run: Runner
) -> None:
    write_rows(tree.record, [earlier_row("2026-12-01T09:00:00Z", "other", "src")])
    _, first, _ = run("--change", "X", "--now", "2026-12-05T10:00:00Z")

    code, out, _ = run("--change", "X", "--now", "2026-12-06T10:00:00Z")

    rows = read_rows(tree.record)
    lines = out.splitlines()
    assert first.splitlines()[-1] == f"Wrote 3 rows to {tree.record}."
    assert code == 0
    assert [(row.change, row.time) for row in rows] == [
        ("other", "2026-12-01T09:00:00Z"),
        *[("X", "2026-12-06T10:00:00Z")] * 3,
    ]
    assert lines[0] == f"Code metrics of X at {tree.head[:7]}, against other at ccccccc:"
    assert lines[-1] == f"Replaced 3 rows of X with 3 rows in {tree.record}."


def test_two_adhoc_runs_both_stay(tree: Tree, run: Runner) -> None:
    # Passes by design: the `adhoc` name is never replaced (D4); guards the replacement rule.
    run("--now", "2026-12-05T10:00:00Z")

    code, out, _ = run("--now", "2026-12-06T10:00:00Z")

    assert code == 0
    assert len(read_rows(tree.record)) == 6
    assert out.splitlines()[-1] == f"Wrote 3 rows to {tree.record}."


def test_the_script_runs_as_a_command(tree: Tree, tmp_path: Path) -> None:
    # Passes by design: the one test that proves the file runs as a command (not in-process).
    script = Path(code_metrics.__file__)
    argv = [sys.executable, str(script), "record", "--repo", str(tree.root)]
    argv += ["--record", str(tree.record), "--no-coverage", "--now", NOW]

    result = subprocess.run(argv, capture_output=True, text=True, cwd=tmp_path, check=False)

    assert result.returncode == 0, result.stderr
    assert re.search(r"^Wrote 3 rows to ", result.stdout, re.MULTILINE)


# --- the coverage data file and partial data -----------------------------------------------


def set_data_file(tree: Tree, name: str) -> None:
    pyproject = tree.root / "pyproject.toml"
    pyproject.write_text(f'[tool.coverage.run]\ndata_file = "{name}"\n', encoding="utf-8")


def test_the_data_file_of_the_pyproject_is_the_one_read(tree: Tree, run: Runner) -> None:
    set_data_file(tree, ".cov-data")
    tree.coverage.rename(tree.root / ".cov-data")

    code, _, err = run()

    assert (code, err) == (0, "")
    assert read_rows(tree.record)[0].statements == EXPECTED_COVERAGE["src"][0]


def test_the_refusal_for_no_data_names_the_data_file_of_the_pyproject(
    tree: Tree, run: Runner
) -> None:
    set_data_file(tree, ".cov-data")

    code, out, err = run()

    assert (code, out) == (1, "")
    assert err == f"code_metrics: no coverage data (.cov-data); {ADVICE}\n"


def test_a_pyproject_without_a_data_file_setting_leaves_the_default_name(
    tree: Tree, run: Runner
) -> None:
    # Passes by design: the default `.coverage` stays when the setting is absent.
    (tree.root / "pyproject.toml").write_text(
        "[tool.coverage.run]\nbranch = true\n", encoding="utf-8"
    )
    tree.coverage.unlink()

    code, out, err = run()

    assert (code, out, err) == (1, "", NO_DATA)


def test_data_that_misses_a_file_of_a_measured_area_is_refused_as_partial(
    tree: Tree, run: Runner
) -> None:
    metrics_tree.write_coverage(tree.root, measured=[f for f in ARCS if f != "src/beta.py"])
    before = start_record(tree)

    code, out, err = run()

    assert (code, out) == (1, "")
    assert err == (
        "code_metrics: the coverage data (.coverage) is partial: "
        f"it does not measure src/beta.py; {PARTIAL_ADVICE}\n"
    )
    assert tree.record.read_text(encoding="utf-8") == before


def test_the_first_missing_file_in_sorted_order_is_the_one_named(tree: Tree, run: Runner) -> None:
    missing = {"src/beta.py", "scripts/helper.py"}
    metrics_tree.write_coverage(tree.root, measured=[f for f in ARCS if f not in missing])

    code, _, err = run()

    assert code == 1
    assert "it does not measure scripts/helper.py;" in err


def test_data_without_an_area_that_the_record_measured_is_refused_as_partial(
    tree: Tree, run: Runner
) -> None:
    metrics_tree.write_coverage(tree.root, measured=["src/alpha.py", "src/beta.py"])
    counts = CoverageCounts(8, 5, 2, 1)
    write_rows(tree.record, [earlier_row("2026-12-01T09:00:00Z", "one", "scripts", counts=counts)])

    code, out, err = run()

    assert (code, out) == (1, "")
    assert err == (
        "code_metrics: the coverage data (.coverage) is partial: "
        f"it does not measure the area scripts; {PARTIAL_ADVICE}\n"
    )


def test_an_area_the_record_never_measured_may_be_missing_from_the_data(
    tree: Tree, run: Runner
) -> None:
    # Passes by design: the area check needs coverage counts in the previous row.
    metrics_tree.write_coverage(tree.root, measured=["src/alpha.py", "src/beta.py"])
    write_rows(tree.record, [earlier_row("2026-12-01T09:00:00Z", "one", "scripts")])

    code, _, err = run()

    assert (code, err) == (0, "")


# --- round 2: the data file, a vanished area, replaced rows, a bad cell -------------------------


def test_a_pyproject_that_tomllib_refuses_is_refused_with_its_message_and_the_record_stays(
    tree: Tree, run: Runner
) -> None:
    text = "[tool.coverage\n"
    (tree.root / "pyproject.toml").write_text(text, encoding="utf-8")
    before = start_record(tree)
    with pytest.raises(tomllib.TOMLDecodeError) as reason:
        tomllib.loads(text)

    code, out, err = run()

    assert (code, out) == (1, "")
    assert err == f"code_metrics: pyproject.toml: {reason.value}\n"
    assert tree.record.read_text(encoding="utf-8") == before


def test_the_environments_coverage_file_does_not_change_the_data_file_that_is_read(
    tree: Tree, run: Runner, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    other = tmp_path / "other.cov"
    other.write_text("this is not a coverage database\n", encoding="utf-8")
    monkeypatch.setenv("COVERAGE_FILE", str(other))

    code, _, err = run()

    assert (code, err) == (0, "")
    assert read_rows(tree.record)[0].statements == EXPECTED_COVERAGE["src"][0]


def test_an_area_measured_before_whose_folder_is_gone_is_no_partial_data(
    tree: Tree, run: Runner
) -> None:
    # Passes by design (code review F-03): covers `area in areas and` in missing_areas.
    shutil.rmtree(tree.root / "scripts")
    metrics_tree.write_coverage(tree.root, measured=[f for f in ARCS if f.startswith("src/")])
    counts = CoverageCounts(8, 5, 2, 1)
    write_rows(tree.record, [earlier_row("2026-12-01T09:00:00Z", "one", "scripts", counts=counts)])

    code, _, err = run()

    assert (code, err) == (0, "")


def test_a_backfill_row_of_a_change_stays_when_the_change_is_recorded(
    tree: Tree, run: Runner
) -> None:
    # Passes by design (code review F-04): guards `(row.source, row.change)` of the replacement.
    write_rows(tree.record, [earlier_row("2026-12-01T09:00:00Z", "X", "src", source="backfill")])

    code, out, _ = run("--change", "X")

    rows = read_rows(tree.record)
    assert code == 0
    assert [(row.source, row.change) for row in rows] == [("backfill", "X")] + [("record", "X")] * 3
    assert out.splitlines()[-1] == f"Wrote 3 rows to {tree.record}."


def corrupt_first_cell(record: Path) -> None:
    write_rows(record, [earlier_row("2026-12-01T09:00:00Z", "one", "src")])
    lines = record.read_text(encoding="utf-8").splitlines()
    cells = lines[1].split(",")
    cells[metrics_record.COLUMNS.index("files")] = "many"
    lines[1] = ",".join(cells)
    record.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_a_cell_that_is_not_a_number_names_the_record_from_the_repository_root(
    tree: Tree, run: Runner
) -> None:
    inside = tree.root / "records"
    inside.mkdir()
    corrupt_first_cell(inside / "code-metrics.csv")

    code, out, err = run("--record", str(inside / "code-metrics.csv"), "--no-coverage")

    assert (code, out) == (1, "")
    assert err == (
        "code_metrics: records/code-metrics.csv: data row 1, column files: 'many' is not a number\n"
    )


def test_a_cell_that_is_not_a_number_names_a_record_outside_the_repository_as_given(
    tree: Tree, run: Runner
) -> None:
    corrupt_first_cell(tree.record)

    code, out, err = run("--no-coverage")

    assert (code, out) == (1, "")
    assert err == (
        f"code_metrics: {tree.record}: data row 1, column files: 'many' is not a number\n"
    )
