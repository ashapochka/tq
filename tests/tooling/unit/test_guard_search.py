"""Tests of the makers' read-only search (design D10): one search command that cannot act."""

import pytest

from guard_search import SEARCH_COMMANDS, SEARCH_REASON, is_read_only_search


def test_the_search_commands_and_reason_are_the_designed_text() -> None:
    assert SEARCH_COMMANDS == ("grep", "find", "ls", "cat", "head", "tail", "wc")
    assert SEARCH_REASON.startswith("one read-only search (grep, find without -exec")
    assert SEARCH_REASON.endswith("with shell characters only inside single quotes")


@pytest.mark.parametrize(
    "command",
    [
        "grep -rn 'a|b' src",
        "grep -n 'def \\|class' scripts/flow.py",
        "find tests -name '*.py'",
        "find . -name 'a(b)'",
        "ls scripts",
        "ls -la",
        "cat x",
        "head -n 5 x",
        "tail -n 5 x",
        "tail --lines=5 x",
        "wc -l x",
        "grep -x foo tests",
    ],
)
def test_a_read_only_search_is_allowed(command: str) -> None:
    assert is_read_only_search(command), command


@pytest.mark.parametrize(
    "command",
    [
        # 1: shell characters outside single quotes, unbalanced quotes
        "grep a | head",
        "grep a > f",
        "grep a < f",
        "grep a; ls",
        "grep a && ls",
        "grep `x` f",
        "ls\nrm x",
        "grep 'a",
        "grep \"x'$(touch y)'z\" f",
        "grep \\'$(touch y)\\' f",
        'grep "a b" f',
        "grep a 'b' 'c",
        'grep "abc f',
        # 2: first word
        "/usr/bin/grep a f",
        "sed -n 1p f",
        "rg a",
        "git status",
        "",
        "   ",
        # 3: find actions
        "find . -delete",
        "find . -exec rm {} ;",
        "find . -exec rm x +",
        "find . -execdir x +",
        "find . -ok rm x +",
        "find . -okdir rm x +",
        "find . -fprint f",
        "find . -fprint0 f",
        "find . -fprintf f x",
        "find . -fls f",
        # 3b: options that run a program (ripgrep, fd)
        "grep -rn x qa --pre=rm",
        "grep --pre sh x tests",
        "grep x tests --hostname-bin=sh",
        "grep x --pre-glob=a tests",
        "find tests -x rm",
        "find tests -X rm",
        "find tests --exec rm",
        "find tests --exec-batch rm",
        # 4: tail that waits
        "tail -f x",
        "tail -F x",
        "tail -nf 5 x",
        "tail -fn 5 x",
        "tail --follow x",
        "tail --f x",
        "tail --fo=name x",
    ],
)
def test_a_command_that_could_act_write_or_wait_is_denied(command: str) -> None:
    assert not is_read_only_search(command), command


@pytest.mark.parametrize("command", [None, ["grep", "a"]])
def test_a_non_string_is_denied(command: object) -> None:
    assert not is_read_only_search(command)


def test_a_find_action_name_inside_a_longer_word_is_not_an_action() -> None:
    # Boundary guard: only a whole word is an action; -name -deleted is a pattern.
    assert is_read_only_search("find . -name -deleted")
    assert is_read_only_search("tail -n 5 --lines=5 x")
