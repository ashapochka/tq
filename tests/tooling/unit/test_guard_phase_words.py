"""Tests of the phase guard's decision words and harness messages (settle-guard-prompt-words;
ADR-42 rules 3 and 4, B-159)."""

import pytest

from support.phase_guard import ARCHIVE, Guard, agent, build_denial, close_denial, send


def accepted(guard: Guard, text: str) -> bool:
    guard.read("close.md")
    guard.touch("openspec/changes/c/acceptance.md")
    guard.bash_record(send("G2: c"))
    guard.prompt(text)
    return guard.check(ARCHIVE) is None


def applied(guard: Guard, text: str) -> bool:
    guard.read("agents.md")
    guard.bash_record(send("G1: c"))
    guard.prompt(text)
    return guard.check(agent("[c] software-engineer: x")) is None


COUNTS = [
    "fix F-01, then accept. Why did F-02 fail?",
    "don't fix F-02, accept",
    "no, accept",
    "fix the three findings then accept",
    "ok, accept it",
    "Accept.",
    "looks good. accept",
    "ACCEPT!",
    "don't wait; accept",
    "don't wait!\naccept",
    "I want to accept",
]
NOT_COUNTS = [
    "should I accept?",
    "Accept?",
    "don't accept",
    "Don’t accept yet",  # noqa: RUF001  the curly apostrophe is the case under test
    "do not accept",
    "I do not think we should accept",
    "never accept this",
    "don't fix F-02 then accept",
    "cannot accept",
    "dont accept",
    "acceptance looks fine",
    "accepted",
    "accepting",
    "re-read accept.md first",
    "did you read accept.md?",
    "should we accept, e.g. after F-01?",
    "no need to accept yet",
    "shouldnt accept yet",
]


@pytest.mark.parametrize("text", COUNTS)
def test_accept_anywhere_counts(guard: Guard, text: str) -> None:
    assert accepted(guard, text)
    assert guard.session_file()["accepted"] == "c"


@pytest.mark.parametrize("text", NOT_COUNTS)
def test_accept_questioned_negated_or_inexact_counts_for_nothing(guard: Guard, text: str) -> None:
    assert not accepted(guard, text)
    assert guard.check(ARCHIVE) == close_denial("c")


APPLY_COUNTS = ["looks good, apply", "please apply it", "Apply!", "ok; apply"]
APPLY_NOT = [
    "don't apply yet",
    "apply?",
    "applying",
    "applied",
    "never apply",
    "wont apply",
    "didnt apply",
]


@pytest.mark.parametrize("text", APPLY_COUNTS)
def test_apply_anywhere_releases_the_makers(guard: Guard, text: str) -> None:
    assert applied(guard, text)


@pytest.mark.parametrize("text", APPLY_NOT)
def test_apply_questioned_negated_or_inexact_releases_nothing(guard: Guard, text: str) -> None:
    assert not applied(guard, text)
    assert guard.check(agent("[c] software-engineer: x")) == build_denial("c")


def test_override_counts_only_at_the_start(guard: Guard) -> None:
    guard.read("close.md")
    guard.prompt("please say phase-guard off")
    assert guard.check(ARCHIVE) is not None  # passes today: boundary guard (B-159)
    guard.prompt("phase-guard off")
    assert guard.check(ARCHIVE) is None
    guard.prompt("phase-guard on")
    assert guard.check(ARCHIVE) is not None


def test_deliver_counts_only_at_the_start(guard: Guard) -> None:
    guard.read("agents.md")
    guard.bash_record(send("G1: c"))
    guard.prompt("then /deliver c")
    assert guard.check(agent("[c] software-engineer: x")) == build_denial("c")
    guard.prompt("/deliver c")
    assert guard.check(agent("[c] software-engineer: x")) is None


HARNESS = [
    "<task-notification>\nsome output\naccept\nphase-guard off\n</task-notification>",
    '  <agent-message from="x">\naccept\n</agent-message>',
    "<system-reminder>\naccept\n</system-reminder>",
]


@pytest.mark.parametrize("text", HARNESS)
def test_a_harness_message_records_nothing_for_close(guard: Guard, text: str) -> None:
    assert not accepted(guard, text)
    assert guard.check(ARCHIVE) == close_denial("c")


@pytest.mark.parametrize(
    "text",
    [
        '<agent-message from="x">\napply\n</agent-message>',
        "<task-notification>\napply\n/deliver c\n</task-notification>",
    ],
)
def test_a_harness_message_releases_no_maker(guard: Guard, text: str) -> None:
    assert not applied(guard, text)
    assert guard.check(agent("[c] software-engineer: x")) == build_denial("c")
