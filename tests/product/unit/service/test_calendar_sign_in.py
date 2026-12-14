"""The wait loop of the sign-in: the browser's redirect, a pasted line and the time limit."""

import pytest

from support.calendar_fakes import FakeClock, FakeListener, Step, Terminal
from tq.domain.calendar_auth import SignInResult
from tq.service.calendar_sign_in import SignInWait

STATE = "state-" + "s" * 10
SECONDS = 300
FD = 7


def address(**query: str) -> str:
    """A pasted address of the redirect, with the given query values and this sign-in's state."""
    fields = {"state": STATE, **query}
    return "http://127.0.0.1:40123/?" + "&".join(f"{k}={v}" for k, v in fields.items())


def waiting(*steps: Step) -> tuple[SignInWait, FakeListener, FakeClock]:
    clock = FakeClock()
    listener = FakeListener(clock, *steps)
    return SignInWait(listener, clock, SECONDS), listener, clock  # type: ignore[arg-type]  # fake listener


def wait_on(sign_in: SignInWait, terminal: Terminal, terminal_fd: int | None = FD) -> SignInResult:
    return sign_in.wait(STATE, terminal_fd, terminal.read_line, terminal.ask_again)


def test_the_browser_redirect_ends_the_wait_with_its_code() -> None:
    """Rules out reading the terminal when the listener already has the code."""
    sign_in, listener, _ = waiting(Step(SignInResult(kind="code", code="from-browser")))
    terminal = Terminal("never read")
    assert wait_on(sign_in, terminal) == SignInResult(kind="code", code="from-browser")
    assert terminal.reads == 0
    assert [(w.state, w.terminal_fd) for w in listener.waits] == [(STATE, FD)]


def test_the_listener_gets_the_whole_time_limit_at_the_start() -> None:
    """Rules out a wrong or unconverted time limit passed to the listener."""
    sign_in, listener, _ = waiting(Step(SignInResult(kind="code", code="c")))
    wait_on(sign_in, Terminal())
    assert listener.waits[0].seconds == SECONDS


def test_a_pasted_address_ends_the_wait_with_its_code() -> None:
    """Rules out ignoring a terminal line the listener reported."""
    sign_in, _, _ = waiting(Step(SignInResult(kind="terminal_line")))
    terminal = Terminal(address(code="pasted"))
    assert wait_on(sign_in, terminal) == SignInResult(kind="code", code="pasted")
    assert terminal.reads == 1
    assert terminal.asked_again == 0


def test_a_pasted_decline_is_a_refusal() -> None:
    """Rules out reading a pasted error as a code."""
    sign_in, _, _ = waiting(Step(SignInResult(kind="terminal_line")))
    terminal = Terminal(address(error="access_denied"))
    assert wait_on(sign_in, terminal) == SignInResult(kind="refused", error="access_denied")


def test_a_pasted_address_of_another_sign_in_is_a_wrong_state() -> None:
    """Rules out accepting the code of another sign-in."""
    sign_in, _, _ = waiting(Step(SignInResult(kind="terminal_line")))
    terminal = Terminal("http://127.0.0.1:1/?state=other&code=stolen")
    assert wait_on(sign_in, terminal) == SignInResult(kind="wrong_state")


def test_a_line_that_is_not_the_address_is_asked_for_again_and_the_wait_goes_on() -> None:
    """Rules out ending the wait on an unusable line, or not asking again."""
    sign_in, listener, _ = waiting(
        Step(SignInResult(kind="terminal_line")),
        Step(SignInResult(kind="terminal_line")),
    )
    terminal = Terminal("not an address", address(code="second"))
    assert wait_on(sign_in, terminal) == SignInResult(kind="code", code="second")
    assert terminal.asked_again == 1
    assert [w.terminal_fd for w in listener.waits] == [FD, FD]


def test_the_browser_may_answer_after_an_unusable_line() -> None:
    """Rules out dropping the listener after a bad line."""
    sign_in, _, _ = waiting(
        Step(SignInResult(kind="terminal_line")),
        Step(SignInResult(kind="code", code="browser")),
    )
    terminal = Terminal("nonsense")
    assert wait_on(sign_in, terminal) == SignInResult(kind="code", code="browser")
    assert terminal.asked_again == 1


def test_the_end_of_input_stops_watching_the_terminal() -> None:
    """Rules out polling a closed terminal again (a busy loop), or ending the wait."""
    sign_in, listener, _ = waiting(
        Step(SignInResult(kind="terminal_line")),
        Step(SignInResult(kind="code", code="browser")),
    )
    terminal = Terminal(None)
    assert wait_on(sign_in, terminal) == SignInResult(kind="code", code="browser")
    assert [w.terminal_fd for w in listener.waits] == [FD, None]
    assert terminal.asked_again == 0


def test_the_time_left_shrinks_by_what_the_clock_counted() -> None:
    """Rules out giving the listener the whole limit again after a pasted line."""
    sign_in, listener, _ = waiting(
        Step(SignInResult(kind="terminal_line"), takes=100.0),
        Step(SignInResult(kind="time_up"), takes=200.0),
    )
    terminal = Terminal("nonsense")
    assert wait_on(sign_in, terminal) == SignInResult(kind="time_up")
    assert [w.seconds for w in listener.waits] == [SECONDS, SECONDS - 100]


def test_no_terminal_is_waited_on_alone() -> None:
    """Rules out inventing a terminal descriptor when there is none."""
    sign_in, listener, _ = waiting(Step(SignInResult(kind="code", code="c")))
    wait_on(sign_in, Terminal(), terminal_fd=None)
    assert listener.waits[0].terminal_fd is None


@pytest.mark.parametrize(
    "result",
    [
        pytest.param(SignInResult(kind="refused", error="access_denied"), id="declined"),
        pytest.param(SignInResult(kind="wrong_state"), id="wrong state"),
        pytest.param(SignInResult(kind="time_up"), id="time up"),
    ],
)
def test_what_the_listener_ends_with_is_passed_on_unchanged(result: SignInResult) -> None:
    """Rules out the loop rewriting or retrying a final answer of the listener."""
    sign_in, listener, _ = waiting(Step(result))
    assert wait_on(sign_in, Terminal()) == result
    assert len(listener.waits) == 1
