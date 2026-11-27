"""Tests of the QA scenario format: parsing transcripts and matching their expected output."""

import pytest

from qa_lib.expand import expand_ranges
from qa_lib.matching import match_lines
from qa_lib.transcript import ScenarioError, parse_scenarios

SAMPLE = """\
# Some file title

Free text is ignored.

## QA-001 Add and list [add, list, smoke]
- origin: add-task-command
$ tq add buy milk
added #1  buy milk
$ tq list
#1  -  -  buy milk

## QA-002 A bad ID [done, errors]
@env TZ=Asia/Tokyo
$ tq done 99999
! tq: There is no task #99999.
[exit 1]
"""


def test_scenarios_have_an_id_title_and_tags() -> None:
    first, second = parse_scenarios(SAMPLE, "x.md")
    assert (first.id, first.title, first.tags) == (
        "QA-001",
        "Add and list",
        ["add", "list", "smoke"],
    )
    assert (second.id, second.title, second.tags) == ("QA-002", "A bad ID", ["done", "errors"])


def test_metadata_lines_before_the_first_command_are_kept() -> None:
    first, _ = parse_scenarios(SAMPLE, "x.md")
    assert first.meta == {"origin": "add-task-command"}


def test_commands_collect_their_expected_output_error_and_exit_status() -> None:
    first, second = parse_scenarios(SAMPLE, "x.md")
    assert [c.text for c in first.commands] == ["tq add buy milk", "tq list"]
    assert first.commands[0].expected_out == ["added #1  buy milk"]
    assert first.commands[0].exit_code == 0
    assert second.commands[0].expected_err == ["tq: There is no task #99999."]
    assert second.commands[0].exit_code == 1
    assert second.commands[0].expected_out == []


def test_blank_marker_stands_for_an_empty_output_line_and_real_blank_lines_are_ignored() -> None:
    text = "## QA-020 Blanks [x]\n$ tq a\nfirst\n<BLANK>\nsecond\n\n$ tq b\n"
    (scenario,) = parse_scenarios(text, "x.md")
    assert scenario.commands[0].expected_out == ["first", "", "second"]
    assert scenario.commands[1].expected_out == []


def test_directives_apply_to_the_scenario() -> None:
    _, second = parse_scenarios(SAMPLE, "x.md")
    assert second.env == {"TZ": "Asia/Tokyo"}
    assert second.db is None
    assert second.readonly is False
    assert second.known is None


def test_db_readonly_and_known_directives() -> None:
    text = "## QA-003 Old [upgrade]\n@db v2\n@readonly\n@known D-07\n$ tq list\n"
    (scenario,) = parse_scenarios(text, "x.md")
    assert (scenario.db, scenario.readonly, scenario.known) == ("v2", True, "D-07")


def test_stdin_applies_to_the_next_command_and_understands_newlines() -> None:
    text = (
        "## QA-004 Prompt [add]\n@stdin buy milk\\nignored\n"
        "$ tq add\nTitle: added #1  buy milk\n$ tq list\n"
    )
    (scenario,) = parse_scenarios(text, "x.md")
    assert scenario.commands[0].stdin == "buy milk\nignored\n"
    assert scenario.commands[1].stdin is None


def test_parallel_marks_the_following_command_lines() -> None:
    text = (
        "## QA-005 Many at once [concurrency]\n@parallel 2\n$ tq done 1\n$ tq done 2\n$ tq list\n"
    )
    (scenario,) = parse_scenarios(text, "x.md")
    assert [c.parallel for c in scenario.commands] == [True, True, False]


def test_a_scenario_may_only_run_tq() -> None:
    with pytest.raises(ScenarioError, match=r"x\.md:2.*only run tq"):
        parse_scenarios("## QA-006 Bad [x]\n$ rm -rf /\n", "x.md")


def test_unknown_directives_and_bad_exit_lines_are_errors() -> None:
    with pytest.raises(ScenarioError, match="unknown directive"):
        parse_scenarios("## QA-007 Bad [x]\n@frobnicate\n$ tq list\n", "x.md")
    with pytest.raises(ScenarioError, match="exit"):
        parse_scenarios("## QA-008 Bad [x]\n$ tq list\n[exit abc]\n", "x.md")


def test_a_scenario_without_a_command_is_an_error() -> None:
    with pytest.raises(ScenarioError, match="no command"):
        parse_scenarios("## QA-009 Empty [x]\n- origin: nothing\n", "x.md")


def test_duplicate_ids_in_one_text_are_errors() -> None:
    text = "## QA-010 A [x]\n$ tq list\n## QA-010 B [x]\n$ tq list\n"
    with pytest.raises(ScenarioError, match="duplicate"):
        parse_scenarios(text, "x.md")


def test_a_heading_that_is_not_a_scenario_is_not_confused_with_one() -> None:
    assert parse_scenarios("## Notes\nsome text\n", "x.md") == []


# --- matching ---------------------------------------------------------------------


def test_identical_lines_match() -> None:
    assert match_lines(["a", "b"], ["a", "b"]) is None


def test_a_different_line_is_reported_with_both_texts() -> None:
    problem = match_lines(["a", "b"], ["a", "c"])
    assert problem is not None
    assert "'b'" in problem
    assert "'c'" in problem


def test_missing_and_extra_lines_are_reported() -> None:
    assert match_lines(["a", "b"], ["a"]) is not None
    assert match_lines(["a"], ["a", "b"]) is not None


def test_trailing_spaces_are_a_difference() -> None:
    assert match_lines(["a"], ["a "]) is not None


def test_time_matches_a_displayed_date_and_time_only() -> None:
    assert match_lines(["due <TIME>"], ["due Wed 25 Nov 09:00"]) is None
    assert match_lines(["due <TIME>"], ["due Wed 25 Nov 2027 09:00"]) is None
    assert match_lines(["due <TIME>"], ["due tomorrow"]) is not None
    assert match_lines(["due <TIME>"], ["due Wed 25 Nov 9:00"]) is not None


def test_any_matches_the_rest_of_a_line_but_not_a_missing_line() -> None:
    assert match_lines(["#1  <ANY>  call"], ["#1  high  call"]) is None
    assert match_lines(["<ANY>"], []) is not None


def test_regex_characters_in_expected_text_are_literal() -> None:
    assert match_lines(["a.b (c) [d]"], ["a.b (c) [d]"]) is None
    assert match_lines(["a.b"], ["axb"]) is not None


def test_dots_line_matches_any_number_of_lines() -> None:
    assert match_lines(["start", "...", "end"], ["start", "x", "y", "end"]) is None
    assert match_lines(["start", "...", "end"], ["start", "end"]) is None
    assert match_lines(["start", "...", "end"], ["start", "x"]) is not None
    assert match_lines(["..."], []) is None
    assert match_lines(["a", "..."], ["a", "b", "c"]) is None


# --- ranges, closed output and any exit status ---------------------------------------


def test_a_range_expands_to_space_separated_numbers() -> None:
    assert expand_ranges("tq done <RANGE:1-4>") == "tq done 1 2 3 4"
    assert expand_ranges("tq done <RANGE:5-5> x <RANGE:1-2>") == "tq done 5 x 1 2"
    assert expand_ranges("tq list") == "tq list"


def test_a_backwards_range_is_an_error() -> None:
    with pytest.raises(ScenarioError, match="range"):
        expand_ranges("tq done <RANGE:4-1>")


def test_stdout_closed_applies_to_the_next_command_only() -> None:
    text = "## QA-030 Pipe [errors]\n@stdout-closed\n$ tq list\n[exit any]\n$ tq list\n"
    (scenario,) = parse_scenarios(text, "x.md")
    assert [c.stdout_closed for c in scenario.commands] == [True, False]


def test_exit_any_accepts_every_status() -> None:
    (scenario,) = parse_scenarios("## QA-031 Any [x]\n$ tq list\n[exit any]\n", "x.md")
    assert scenario.commands[0].exit_code is None


def test_a_stray_line_before_the_first_command_is_ignored() -> None:
    text = (
        "## QA-001 T [x]\n- origin: somewhere\nnot metadata and not a command\n$ tq echo hi\nhi\n"
    )
    (scenario,) = parse_scenarios(text, "x.md")
    assert scenario.meta == {"origin": "somewhere"}
    assert [command.text for command in scenario.commands] == ["tq echo hi"]
    assert scenario.commands[0].expected_out == ["hi"]


def test_a_command_that_shlex_cannot_split_is_refused_with_its_place() -> None:
    with pytest.raises(ScenarioError, match=r"x\.md:2: cannot read the command"):
        parse_scenarios("## QA-001 T [x]\n$ tq add 'unclosed\n", "x.md")
