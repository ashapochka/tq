"""Service layer: the wait for the Google sign-in, from the browser or from a pasted address."""

from collections.abc import Callable

from tq.domain.calendar_auth import SignInResult, read_redirect_target
from tq.storage.calendar_redirect import RedirectListener


class SignInWait:
    """Waits for the browser's redirect and, meanwhile, for an address pasted at the terminal."""

    def __init__(
        self, listener: RedirectListener, clock: Callable[[], float], seconds: int
    ) -> None:
        """Keep the listener and the time limit.

        Args:
            listener: The listener of the redirect.
            clock: A monotonic clock, in seconds.
            seconds: The whole time limit of the sign-in.
        """
        self._listener = listener
        self._clock = clock
        self._seconds = seconds

    def wait(
        self,
        state: str,
        terminal_fd: int | None,
        read_pasted_line: Callable[[], str | None],
        ask_again: Callable[[], None],
    ) -> SignInResult:
        """Wait until the sign-in ends one way or the other.

        Args:
            state: The random value of this sign-in.
            terminal_fd: The terminal to watch for a pasted line, or ``None`` for none.
            read_pasted_line: Reads one pasted line; ``None`` at the end of the input.
            ask_again: Asks the user again after a line that is not the address.

        Returns:
            The code, the refusal, the wrong state or the time-up of the sign-in.
        """
        deadline = self._clock() + self._seconds
        while True:
            result = self._listener.wait(state, terminal_fd, deadline - self._clock())
            if result.kind != "terminal_line":
                return result
            line = read_pasted_line()
            if line is None:
                terminal_fd = None
                continue
            pasted = read_redirect_target(line, state)
            if pasted.kind != "unusable":
                return pasted
            ask_again()
