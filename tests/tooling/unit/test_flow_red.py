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
    assert RED_ARGV == ("uv", "run", "pytest", "-q", "-rA", "--continue-on-collection-errors")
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


def test_a_run_of_passing_ids_only_is_as_expected_when_they_pass() -> None:
    step = red_step([], [Y])
    assert step.argv == (*RED_ARGV, Y)
    verdict = step.judge(0, f"{SUMMARY}PASSED {Y}\n")
    assert verdict.ok
    assert verdict.summary == "1 of 1 tests as expected"


def test_a_failure_of_the_only_listed_pass_is_unexpected() -> None:
    verdict = red_judge([], [Y])(1, f"{SUMMARY}FAILED {Y} - boom\n")
    assert not verdict.ok
    assert verdict.summary == "0 of 1 tests as expected"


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


MODULE = "tests/a.py"
IMPORT_ERROR = "ModuleNotFoundError: No module named 'x'"
COLLECTION_ERROR = f"ERROR {MODULE} - {IMPORT_ERROR}\n"


def test_a_collection_error_of_the_module_holding_a_given_id_is_red_and_not_missing() -> None:
    verdict = red_judge([X], [])(2, f"{SUMMARY}{COLLECTION_ERROR}")
    assert verdict.ok
    assert verdict.summary == "1 of 1 tests as expected"
    assert norm(verdict.details) == [f"ERROR {MODULE} {IMPORT_ERROR}"]
    assert verdict.details[0] == f"ERROR   {MODULE}  {IMPORT_ERROR}"


def test_a_passing_id_inside_a_module_with_a_collection_error_is_not_missing() -> None:
    other = "tests/b.py::test_q"
    verdict = red_judge([other], [X])(2, f"{SUMMARY}{COLLECTION_ERROR}FAILED {other} - a\n")
    assert "MISSING" not in " ".join(verdict.details)


def test_a_collection_error_beside_a_failing_test_of_another_module_counts_as_one() -> None:
    other = "tests/b.py::test_q"
    verdict = red_judge([X, other], [])(2, f"{SUMMARY}{COLLECTION_ERROR}FAILED {other} - a\n")
    assert verdict.ok
    assert verdict.summary == "2 of 2 tests as expected"


def test_a_given_id_that_is_the_module_path_matches_its_collection_error() -> None:
    verdict = red_judge([MODULE], [])(2, f"{SUMMARY}{COLLECTION_ERROR}")
    assert verdict.ok
    assert verdict.summary == "1 of 1 tests as expected"


def test_a_collection_error_of_a_module_a_passing_id_covers_is_unexpected() -> None:
    verdict = red_judge([], [MODULE])(2, f"{SUMMARY}{COLLECTION_ERROR}")
    assert not verdict.ok
    assert verdict.summary == "0 of 1 tests as expected"
    assert norm(verdict.details) == [
        f"ERROR {MODULE} {IMPORT_ERROR} (unexpected: expected to pass)"
    ]


def test_a_collection_error_of_a_folder_a_passing_id_covers_is_unexpected() -> None:
    verdict = red_judge([], ["tests"])(2, f"{SUMMARY}{COLLECTION_ERROR}")
    assert not verdict.ok
    assert verdict.summary == "0 of 1 tests as expected"


def test_a_collection_error_of_a_module_holding_a_passing_id_is_unexpected() -> None:
    verdict = red_judge([], [X])(2, f"{SUMMARY}{COLLECTION_ERROR}")
    assert not verdict.ok
    assert norm(verdict.details) == [
        f"ERROR {MODULE} {IMPORT_ERROR} (unexpected: expected to pass)"
    ]


def test_the_real_run_goes_on_after_a_module_that_fails_at_import(tmp_path: Path) -> None:
    broken = tmp_path / "test_broken_import_sample.py"
    broken.write_text("import no_such_module_xyz\n\n\ndef test_never():\n    pass\n", "utf-8")
    failing = tmp_path / "test_failing_sample.py"
    failing.write_text("def test_fails():\n    assert 1 == 2\n", encoding="utf-8")
    logs = tmp_path / "logs"
    logs.mkdir()
    ids = [str(broken), f"{failing}::test_fails"]
    (result,) = run_steps([red_step(ids, [])], ROOT, logs)
    assert result.status == "ok", result.verdict
    assert result.verdict.summary == "2 of 2 tests as expected"
    (error_line,) = [line for line in result.verdict.details if line.startswith("ERROR")]
    assert error_line.endswith("ModuleNotFoundError: No module named 'no_such_module_xyz'")


def section(path: str, *body: str) -> str:
    """The ERRORS section pytest prints for a module that fails at import."""
    return f"____ ERROR collecting {path} ____\ntraceback line\n" + "".join(f"{b}\n" for b in body)


def test_a_syntax_error_message_is_the_first_e_line_that_does_not_start_with_whitespace() -> None:
    errors = section(
        MODULE,
        'E     File "t/test_bad.py", line 1',
        "E       def test_x(:",
        "E                  ^",
        "E   SyntaxError: invalid syntax",
    )
    verdict = red_judge([], [MODULE])(2, f"{errors}{SUMMARY}ERROR {MODULE}\n")
    assert "SyntaxError: invalid syntax" in verdict.details[0]
    assert "File" not in verdict.details[0]


def test_a_rule_line_closes_a_section_so_a_later_e_line_is_not_its_message() -> None:
    errors = f"____ ERROR collecting {MODULE} ____\n=== FAILURES ===\nE   assert 1 == 2\n"
    verdict = red_judge([], [MODULE])(2, f"{errors}{SUMMARY}ERROR {MODULE}\n")
    assert "assert 1 == 2" not in verdict.details[0]


def test_a_bare_error_line_takes_the_first_e_line_of_its_section() -> None:
    errors = section(MODULE, f"E   {IMPORT_ERROR}", "E   second line")
    verdict = red_judge([], [MODULE])(2, f"{errors}{SUMMARY}ERROR {MODULE}\n")
    assert verdict.details == (
        f"{'ERROR':<7} {MODULE}  {IMPORT_ERROR}  (unexpected: expected to pass)",
    )


def test_a_message_in_the_summary_line_wins_over_the_section() -> None:
    errors = section(MODULE, "E   ImportError: from section")
    verdict = red_judge([MODULE], [])(2, f"{errors}{SUMMARY}ERROR {MODULE} - from summary\n")
    assert norm(verdict.details) == [f"ERROR {MODULE} from summary"]


def test_two_modules_each_take_their_own_section_message() -> None:
    other = "tests/b.py"
    errors = section(MODULE, "E   ImportError: first") + section(other, "E   KeyError: second")
    output = f"{errors}{SUMMARY}ERROR {MODULE}\nERROR {other}\n"
    verdict = red_judge([MODULE, other], [])(2, output)
    assert norm(verdict.details) == [
        f"ERROR {MODULE} ImportError: first",
        f"ERROR {other} KeyError: second",
    ]


def test_a_section_without_an_e_line_leaves_the_detail_line_bare() -> None:
    verdict = red_judge([MODULE], [])(2, f"{section(MODULE)}{SUMMARY}ERROR {MODULE}\n")
    assert verdict.details == (f"{'ERROR':<7} {MODULE}",)


def test_a_section_without_an_e_line_does_not_take_one_from_a_later_section() -> None:
    errors = section(MODULE) + "____ test_q ____\nE   assert 1 == 2\n"
    verdict = red_judge([MODULE], [])(2, f"{errors}{SUMMARY}ERROR {MODULE}\n")
    assert verdict.details == (f"{'ERROR':<7} {MODULE}",)


def test_an_exact_header_match_wins_over_a_suffix_match() -> None:
    errors = section("a.py", "E   KeyError: outside") + section(MODULE, "E   KeyError: inside")
    verdict = red_judge([MODULE], [])(2, f"{errors}{SUMMARY}ERROR {MODULE}\n")
    assert norm(verdict.details) == [f"ERROR {MODULE} KeyError: inside"]


def test_an_absolute_id_takes_the_section_whose_header_is_its_suffix() -> None:
    errors = section("test_s.py", "E   KeyError: k")
    verdict = red_judge(["/tmp/x/test_s.py"], [])(2, f"{errors}{SUMMARY}ERROR /tmp/x/test_s.py\n")
    assert norm(verdict.details) == ["ERROR /tmp/x/test_s.py KeyError: k"]


def test_a_header_that_ends_the_id_only_past_a_slash_boundary_is_not_a_suffix() -> None:
    errors = section("a.py", "E   KeyError: k")
    verdict = red_judge(["tests/ba.py"], [])(2, f"{errors}{SUMMARY}ERROR tests/ba.py\n")
    assert verdict.details == (f"{'ERROR':<7} tests/ba.py",)


def test_a_hint_follows_the_missing_line_for_a_node_id_inside_a_module_that_fails_at_import() -> (
    None
):
    other = "tests/b.py::test_q"
    verdict = red_judge([X, other], [])(4, f"{SUMMARY}{COLLECTION_ERROR}")
    assert not verdict.ok
    assert verdict.details[-2].startswith(f"MISSING {other}")
    assert verdict.details[-1] == (
        f"HINT    {MODULE} fails at import: give it by its path, not its node ids,"
        " so the other ids run"
    )


def test_a_passing_node_id_inside_a_module_that_fails_at_import_also_gets_the_hint() -> None:
    other = "tests/b.py::test_q"
    verdict = red_judge([other], [X])(4, f"{SUMMARY}{COLLECTION_ERROR}")
    assert not verdict.ok
    assert verdict.details[-1].startswith(f"HINT    {MODULE} fails at import")


def test_no_hint_appears_for_a_module_given_by_its_path_even_when_another_id_is_missing() -> None:
    other = "tests/b.py::test_q"
    verdict = red_judge([MODULE, other], [])(4, f"{SUMMARY}{COLLECTION_ERROR}")
    assert not verdict.ok
    assert f"MISSING {other}" in [" ".join(line.split()[:2]) for line in verdict.details]
    assert not any(line.startswith("HINT") for line in verdict.details)


def test_no_hint_appears_when_nothing_is_missing() -> None:
    verdict = red_judge([X], [])(2, f"{SUMMARY}{COLLECTION_ERROR}")
    assert not any(line.startswith("HINT") for line in verdict.details)


def test_the_real_run_hints_at_a_node_id_inside_a_module_that_fails_at_import(
    tmp_path: Path,
) -> None:
    broken = tmp_path / "test_broken_hint_sample.py"
    broken.write_text("import no_such_module_xyz\n\n\ndef test_never():\n    pass\n", "utf-8")
    failing = tmp_path / "test_failing_hint_sample.py"
    failing.write_text("def test_fails():\n    assert 1 == 2\n", encoding="utf-8")
    logs = tmp_path / "logs"
    logs.mkdir()
    ids = [f"{broken}::test_never", f"{failing}::test_fails"]
    (result,) = run_steps([red_step(ids, [])], ROOT, logs)
    assert result.status != "ok"
    hints = [line for line in result.verdict.details if line.startswith("HINT    ")]
    assert len(hints) == 1
    assert str(broken) in hints[0]
