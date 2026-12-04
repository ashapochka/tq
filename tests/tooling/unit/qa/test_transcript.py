"""Tests of the QA scenario format: parsing transcripts and matching their expected output."""

import pytest

from qa_lib import transcript
from qa_lib.directives import unescape_stdin
from qa_lib.expand import expand_ranges
from qa_lib.matching import match_lines
from qa_lib.model import Scenario, ScenarioError
from qa_lib.transcript import parse_scenarios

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


# --- the directives of the sandbox: starting states, lock, kept log, signal, /mnt ---------------


def parse_one(body: str) -> Scenario:
    """Parse the one scenario ``QA-100`` whose lines after the heading are ``body``."""
    (scenario,) = parse_scenarios(f"## QA-100 T [x]\n{body}", "x.md")
    return scenario


@pytest.mark.parametrize("kind", ["v1", "v2", "new", "corrupt", "empty", "newer", "directory"])
def test_every_database_kind_is_accepted(kind: str) -> None:
    assert parse_one(f"@db {kind}\n$ tq list\n").db == kind


def test_an_unknown_database_kind_is_refused() -> None:
    with pytest.raises(ScenarioError, match=r"x\.md:2: unknown directive or bad value"):
        parse_one("@db sideways\n$ tq list\n")


def test_lock_keep_wal_and_signal_fill_the_fields_of_the_next_command_only() -> None:
    scenario = parse_one("@lock 6\n@keep-wal\n@signal TERM 0.5\n$ tq add a\n$ tq add b\n")
    first, second = scenario.commands
    assert (first.lock_seconds, first.keep_wal, first.signal, first.signal_after) == (
        6.0,
        True,
        "TERM",
        0.5,
    )
    assert (second.lock_seconds, second.keep_wal, second.signal, second.signal_after) == (
        None,
        False,
        None,
        0.0,
    )


def test_a_command_without_the_new_directives_has_their_defaults() -> None:
    (command,) = parse_one("$ tq list\n").commands
    assert (command.lock_seconds, command.keep_wal, command.signal, command.signal_after) == (
        None,
        False,
        None,
        0.0,
    )
    assert command.env == {}


@pytest.mark.parametrize(("value", "seconds"), [("6", 6.0), ("0.5", 0.5), ("12.25", 12.25)])
def test_lock_takes_a_number_of_seconds(value: str, seconds: float) -> None:
    (command,) = parse_one(f"@lock {value}\n$ tq add a\n").commands
    assert command.lock_seconds == seconds


@pytest.mark.parametrize("value", ["0", "0.0", "-1", "abc", "1.", ".5", "1e3", "1 2", ""])
def test_lock_refuses_a_value_that_is_not_a_number_above_zero(value: str) -> None:
    with pytest.raises(ScenarioError, match=r"x\.md:2: unknown directive or bad value"):
        parse_one(f"@lock {value}\n$ tq add a\n")


@pytest.mark.parametrize("name", ["INT", "TERM", "HUP", "KILL"])
def test_signal_takes_one_of_the_four_names_and_a_delay(name: str) -> None:
    (command,) = parse_one(f"@signal {name} 2\n$ tq add a\n").commands
    assert (command.signal, command.signal_after) == (name, 2.0)


def test_signal_accepts_a_delay_of_zero() -> None:
    (command,) = parse_one("@signal INT 0\n$ tq add a\n").commands
    assert (command.signal, command.signal_after) == ("INT", 0.0)


@pytest.mark.parametrize(
    "value", ["USR1 1", "int 1", "INT", "INT -1", "INT x", "INT 1.", "1 INT", "", "INT 1 2"]
)
def test_signal_refuses_an_unknown_name_or_a_bad_delay(value: str) -> None:
    with pytest.raises(ScenarioError, match=r"x\.md:2: unknown directive or bad value"):
        parse_one(f"@signal {value}\n$ tq add a\n")


@pytest.mark.parametrize("line", ["@keep-wal yes", "@data-under-mnt yes"])
def test_keep_wal_and_data_under_mnt_take_no_value(line: str) -> None:
    with pytest.raises(ScenarioError, match=r"x\.md:2: unknown directive or bad value"):
        parse_one(f"{line}\n$ tq add a\n")


def test_data_under_mnt_marks_the_scenario() -> None:
    assert parse_one("@data-under-mnt\n$ tq list\n").data_under_mnt is True
    assert parse_one("$ tq list\n").data_under_mnt is False


@pytest.mark.parametrize("directive", ["@lock 1", "@keep-wal", "@signal INT 1"])
def test_a_directive_of_the_run_cannot_apply_to_a_parallel_command(directive: str) -> None:
    text = f"@parallel 2\n{directive}\n$ tq add a\n$ tq add b\n"
    with pytest.raises(
        ScenarioError,
        match=r"x\.md:4: @lock, @keep-wal and @signal cannot apply to a command run with @parallel",
    ):
        parse_one(text)


def test_the_parallel_rule_names_the_line_of_a_later_command_of_the_group() -> None:
    text = "@parallel 2\n$ tq add a\n@lock 1\n$ tq add b\n"
    with pytest.raises(ScenarioError, match=r"x\.md:5: @lock, @keep-wal and @signal cannot apply"):
        parse_one(text)


def test_a_directive_of_the_run_is_fine_on_a_command_after_the_parallel_group() -> None:
    scenario = parse_one("@parallel 2\n$ tq add a\n$ tq add b\n@lock 1\n$ tq list\n")
    assert [c.parallel for c in scenario.commands] == [True, True, False]
    assert scenario.commands[2].lock_seconds == 1.0


# --- @env: settings in force for each command ------------------------------------------------


def test_env_before_the_first_command_applies_to_the_scenario_and_every_command() -> None:
    scenario = parse_one("@env TZ=Asia/Tokyo\n$ tq list\n$ tq list\n")
    assert scenario.env == {"TZ": "Asia/Tokyo"}
    assert [c.env for c in scenario.commands] == [{"TZ": "Asia/Tokyo"}] * 2


def test_env_after_a_command_applies_to_the_later_commands_only() -> None:
    scenario = parse_one("$ tq list\n@env TZ=Asia/Tokyo\n$ tq list\n$ tq list\n")
    assert scenario.env == {}
    assert [c.env for c in scenario.commands] == [{}, {"TZ": "Asia/Tokyo"}, {"TZ": "Asia/Tokyo"}]


def test_a_later_env_line_replaces_an_earlier_one_from_that_point_on() -> None:
    text = (
        "@env TZ=UTC\n@env LANG=C\n$ tq list\n@env TZ=Asia/Tokyo\n$ tq list\n"
        "@env TZ=Europe/Berlin\n$ tq list\n"
    )
    scenario = parse_one(text)
    assert scenario.env == {"TZ": "UTC", "LANG": "C"}
    assert [c.env for c in scenario.commands] == [
        {"TZ": "UTC", "LANG": "C"},
        {"TZ": "Asia/Tokyo", "LANG": "C"},
        {"TZ": "Europe/Berlin", "LANG": "C"},
    ]


def test_a_later_env_line_leaves_the_scenario_and_earlier_commands_alone() -> None:
    scenario = parse_one("@env TZ=UTC\n$ tq list\n@env TZ=Asia/Tokyo\n$ tq list\n")
    assert scenario.env == {"TZ": "UTC"}
    assert scenario.commands[0].env == {"TZ": "UTC"}


def test_an_env_line_without_an_equals_sign_is_still_refused() -> None:
    with pytest.raises(ScenarioError, match=r"x\.md:3: unknown directive or bad value"):
        parse_one("$ tq list\n@env TZ\n$ tq list\n")


# --- @stdin escapes -----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "text"),
    [
        (r"a\nb", "a\nb"),
        (r"a\tb", "a\tb"),
        (r"a\\b", "a\\b"),
        (r"a\\nb", "a\\nb"),  # an escaped backslash, then a plain n
        (r"\x07", "\x07"),
        (r"\x20\x20", "  "),
        (r"\x41\x4a", "AJ"),
        ("plain text", "plain text"),
        ("", ""),
    ],
)
def test_unescape_stdin_turns_escapes_into_their_characters(value: str, text: str) -> None:
    assert unescape_stdin(value, "x.md:2") == text


@pytest.mark.parametrize("value", [r"a\qb", r"a\xZZ", r"a\x4", "a\\", r"a\x"])
def test_unescape_stdin_refuses_any_other_backslash_sequence_naming_the_place(value: str) -> None:
    with pytest.raises(ScenarioError, match=r"^x\.md:7: unknown escape .+ in @stdin; write "):
        unescape_stdin(value, "x.md:7")


def test_the_refusal_of_an_escape_ends_with_the_forms_to_write() -> None:
    with pytest.raises(ScenarioError) as caught:
        unescape_stdin(r"\q", "x.md:7")
    assert str(caught.value).endswith(r"in @stdin; write \n, \t, \\ or \xHH")


def test_the_refusal_of_an_escape_has_the_exact_message_of_design_d3() -> None:
    with pytest.raises(ScenarioError) as caught:
        unescape_stdin(r"a\qb", "x.md:7")
    assert str(caught.value) == (
        r"x.md:7: unknown escape '\\q' in @stdin; write \n, \t, \\ or \xHH"
    )


def test_stdin_is_unescaped_and_gets_its_final_new_line() -> None:
    (command,) = parse_one("@stdin a\\tb\\\\c\\nd\n$ tq add\n").commands
    assert command.stdin == "a\tb\\c\nd\n"


def test_a_whitespace_only_stdin_line_is_written_with_escapes() -> None:
    (command,) = parse_one("@stdin \\x20\\x20\n$ tq add\n").commands
    assert command.stdin == "  \n"


def test_an_unknown_escape_in_stdin_is_refused_with_the_line_of_the_directive() -> None:
    with pytest.raises(ScenarioError, match=r"^x\.md:3: unknown escape .+ in @stdin; write "):
        parse_one("$ tq list\n@stdin a\\qb\n$ tq add\n")


# --- empty standard-error lines -------------------------------------------------------------------


@pytest.mark.parametrize("line", ["!", "! ", "! <BLANK>"])
def test_an_empty_standard_error_line_can_be_written_three_ways(line: str) -> None:
    (command,) = parse_one(f"$ tq add\n{line}\n! tq: A title is required.\n[exit 1]\n").commands
    assert command.expected_err == ["", "tq: A title is required."]


def test_a_standard_error_line_with_text_keeps_the_text() -> None:
    (command,) = parse_one("$ tq add\n! <ANY> text\n").commands
    assert command.expected_err == ["<ANY> text"]


# --- toast lines (design D5) --------------------------------------------------------------------


def test_tilde_lines_are_the_expected_toast_of_the_command() -> None:
    (command,) = parse_one("@fake-powershell\n$ tq list\nout\n~ Title\n~ a line\n~\n").commands
    assert command.expected_toast == ["Title", "a line", ""]
    assert command.expected_out == ["out"]


def test_a_command_without_tilde_lines_expects_no_toast() -> None:
    (command,) = parse_one("$ tq list\n").commands
    assert command.expected_toast == []


def test_a_tilde_line_without_fake_powershell_is_refused_with_its_line() -> None:
    text = "## QA-001 T [x]\n$ tq list\nout\n~ Title\n~ more\n"
    with pytest.raises(ScenarioError, match=r"t\.md:4: a '~' line needs @fake-powershell"):
        parse_scenarios(text, "t.md")


@pytest.mark.parametrize(
    "line", ["#<DIGITS:0>", "! <DIGITS:0>", "~ <DIGITS:0>"], ids=["stdout", "stderr", "toast"]
)
def test_a_digits_token_of_zero_is_refused_when_the_file_is_read(line: str) -> None:
    text = f"## QA-001 T [x]\n@fake-powershell\n$ tq list\n{line}\n"
    with pytest.raises(ScenarioError) as raised:
        parse_scenarios(text, "t.md")
    assert str(raised.value) == "t.md:4: digits <DIGITS:0> needs at least one digit"


def test_a_bad_digits_token_after_a_valid_one_names_its_line() -> None:
    text = "## QA-001 T [x]\n$ tq list\n#<DIGITS:4> and #<DIGITS:0>\n"
    with pytest.raises(ScenarioError) as raised:
        parse_scenarios(text, "t.md")
    assert str(raised.value) == "t.md:3: digits <DIGITS:0> needs at least one digit"


def test_a_tilde_line_after_a_parallel_command_is_refused() -> None:
    text = "## QA-001 T [x]\n@fake-powershell\n@parallel 2\n$ tq a\n$ tq b\n~ Title\n"
    with pytest.raises(ScenarioError) as raised:
        parse_scenarios(text, "t.md")
    assert str(raised.value) == "t.md:6: a '~' line cannot follow a command run with @parallel"


def test_the_module_docstring_lists_every_directive() -> None:
    for word in (
        "@db",
        "empty",
        "newer",
        "directory",
        "@lock",
        "@keep-wal",
        "@signal",
        "@data-under-mnt",
        "@env",
        "@stdin",
    ):
        assert word in (transcript.__doc__ or ""), word
