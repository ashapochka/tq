"""Tests of the red-run judge (ADR-23, RK-07): it reads pytest's ``-rA`` short summary.

The judge is tested with sample outputs. One test runs the real ``uv run pytest -q -rA`` on
a temporary test file, so a change of pytest's summary format fails here.
"""

from pathlib import Path

from flow_red import RED_ARGV, RED_ENV, covers, red_judge, red_step
from flow_steps import run_steps
from support.team_files import ROOT

X = "tests/a.py::test_x"
Y = "tests/a.py::test_y"
SUMMARY = "==== short test summary info ====\n"


def norm(lines: tuple[str, ...]) -> list[str]:
    """Detail lines with runs of spaces collapsed (the padding is checked once, below)."""
    return [" ".join(line.split()) for line in lines]


def test_the_red_command_and_environment() -> None:
    assert RED_ARGV == ("uv", "run", "pytest", "-q", "-rA")
    assert RED_ENV == (("COLUMNS", "250"),)


def test_red_step_runs_the_ids_then_the_passing_ids_with_the_wide_terminal() -> None:
    step = red_step([X], [Y])
    assert step.name == "red run"
    assert step.argv == (*RED_ARGV, X, Y)
    assert step.env == RED_ENV
    assert step.judge(1, f"{SUMMARY}FAILED {X} - boom\nPASSED {Y}\n").ok
    assert not step.judge(1, f"{SUMMARY}PASSED {X}\nPASSED {Y}\n").ok


def test_the_judge_accepts_a_failure_and_a_listed_pass() -> None:
    verdict = red_judge([X], [Y])(1, f"{SUMMARY}FAILED {X} - assert 1 == 2\nPASSED {Y}\n")
    assert verdict.ok
    assert verdict.summary == "2 of 2 tests as expected"
    assert verdict.details[0] == f"FAILED  {X}  assert 1 == 2"
    assert norm(verdict.details)[1] == f"PASSED {Y}"


def test_the_detail_lines_follow_the_order_pytest_printed() -> None:
    verdict = red_judge([X, Y], [])(1, f"{SUMMARY}FAILED {Y} - b\nFAILED {X} - a\n")
    assert norm(verdict.details) == [f"FAILED {Y} b", f"FAILED {X} a"]


def test_a_pass_that_is_not_listed_is_unexpected() -> None:
    verdict = red_judge([X], [])(0, f"{SUMMARY}PASSED {X}\n")
    assert not verdict.ok
    assert verdict.summary == "0 of 1 tests as expected"
    assert norm(verdict.details) == [f"PASSED {X} (unexpected: expected to fail)"]


def test_a_failure_of_a_listed_pass_is_unexpected() -> None:
    verdict = red_judge([X], [Y])(1, f"{SUMMARY}FAILED {X} - a\nFAILED {Y} - boom\n")
    assert not verdict.ok
    assert verdict.summary == "1 of 2 tests as expected"
    assert norm(verdict.details)[1] == f"FAILED {Y} boom (unexpected: expected to pass)"


def test_an_error_is_unexpected() -> None:
    verdict = red_judge([X], [])(2, f"{SUMMARY}ERROR {X} - ImportError: no module\n")
    assert not verdict.ok
    assert norm(verdict.details) == [
        f"ERROR {X} ImportError: no module (unexpected: expected to fail)"
    ]


def test_skipped_xfail_and_xpass_are_unexpected() -> None:
    output = f"{SUMMARY}SKIPPED {X} - later\nXFAIL {Y} - known\nXPASS tests/a.py::test_z - odd\n"
    verdict = red_judge([X, Y, "tests/a.py::test_z"], [])(0, output)
    assert not verdict.ok
    assert verdict.summary == "0 of 3 tests as expected"
    assert all("(unexpected: expected to fail)" in line for line in verdict.details)


def test_an_id_that_covers_no_test_is_missing() -> None:
    verdict = red_judge([X, "tests/zz.py::test_none"], [])(1, f"{SUMMARY}FAILED {X} - a\n")
    assert not verdict.ok
    assert "MISSING tests/zz.py::test_none (no test ran)" in norm(verdict.details)


def test_a_passing_id_covers_the_tests_inside_it() -> None:
    output = f"{SUMMARY}FAILED {X} - a\nPASSED tests/b.py::test_1\nPASSED tests/b.py::test_2[p]\n"
    verdict = red_judge([X], ["tests/b.py"])(1, output)
    assert verdict.ok
    assert verdict.summary == "3 of 3 tests as expected"


def test_no_test_ran_shows_the_last_30_lines_and_the_exit_code() -> None:
    lines = [f"line {number}" for number in range(40)]
    verdict = red_judge([X], [])(5, "\n".join(lines) + "\n")
    assert not verdict.ok
    assert verdict.summary == "no test ran (pytest exit 5)"
    assert verdict.details == tuple(lines[-30:])


def test_covers_matches_the_id_a_test_inside_it_and_its_parameters() -> None:
    assert covers(X, X)
    assert covers("tests/a.py", X)
    assert covers("tests/a.py::", X)
    assert covers(X, f"{X}[1-a]")
    assert not covers(X, Y)
    assert not covers("tests/a.py::test", X)
    assert not covers("tests/a", X)
    assert not covers(f"{X}[1]", X)


def test_covers_takes_a_folder_id_with_or_without_the_slash() -> None:
    assert covers("tests/unit", "tests/unit/test_a.py::t")
    assert covers("tests/unit/", "tests/unit/test_a.py::t")
    assert not covers("tests/unit", "tests/unitx/test_a.py::t")


def test_a_passed_line_with_a_spaced_parameter_id_is_read_whole() -> None:
    spaced = f"{Y}[no heading]"
    verdict = red_judge([X], [spaced])(1, f"{SUMMARY}FAILED {X} - a\nPASSED {spaced}\n")
    assert verdict.ok
    assert verdict.summary == "2 of 2 tests as expected"
    assert norm(verdict.details)[1] == f"PASSED {spaced}"


def test_a_failed_line_with_a_spaced_parameter_id_keeps_its_message() -> None:
    spaced = f"{X}[a b]"
    verdict = red_judge([spaced], [])(1, f"{SUMMARY}FAILED {spaced} - assert 1 == 2\n")
    assert verdict.ok
    assert norm(verdict.details) == [f"FAILED {spaced} assert 1 == 2"]


def test_a_spaced_id_and_a_message_with_brackets_split_at_the_first_bracket_and_dash() -> None:
    spaced = f"{X}[a b]"
    verdict = red_judge([spaced], [])(1, f"{SUMMARY}FAILED {spaced} - assert [1] == [2]\n")
    assert verdict.ok
    assert norm(verdict.details) == [f"FAILED {spaced} assert [1] == [2]"]


def test_an_id_without_parameters_keeps_a_message_with_brackets_and_a_dash() -> None:
    verdict = red_judge([X], [])(1, f"{SUMMARY}FAILED {X} - assert [1] == [2] - extra\n")
    assert verdict.ok
    assert norm(verdict.details) == [f"FAILED {X} assert [1] == [2] - extra"]


def test_the_real_pytest_run_reads_a_parametrized_test_whose_id_has_a_space(
    tmp_path: Path,
) -> None:
    sample = tmp_path / "test_spaced.py"
    sample.write_text(
        "import pytest\n\n\n"
        "@pytest.mark.parametrize('value', ['a b'])\n"
        "def test_spaced(value):\n    assert value == 'a b'\n",
        encoding="utf-8",
    )
    passing = f"{sample}::test_spaced[a b]"
    logs = tmp_path / "logs"
    logs.mkdir()
    (result,) = run_steps([red_step([], [passing])], ROOT, logs)
    assert result.status == "ok", result.verdict
    assert result.verdict.summary == "1 of 1 tests as expected"


def test_the_real_pytest_summary_reads_as_expected(tmp_path: Path) -> None:
    sample = tmp_path / "test_sample.py"
    sample.write_text(
        "def test_fails():\n    assert 1 == 2\n\n\ndef test_passes():\n    assert True\n",
        encoding="utf-8",
    )
    failing = f"{sample}::test_fails"
    passing = f"{sample}::test_passes"
    logs = tmp_path / "logs"
    logs.mkdir()
    (result,) = run_steps([red_step([failing], [passing])], ROOT, logs)
    assert result.status == "ok", result.verdict
    assert result.verdict.summary == "2 of 2 tests as expected"
    details = result.verdict.details
    assert len(details) == 2
    assert any(line.startswith(f"FAILED  {failing}  ") and "assert" in line for line in details)
    assert any(line.startswith(f"PASSED  {passing}") for line in details)
