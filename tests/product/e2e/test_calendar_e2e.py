"""The installed ``tq calendar`` command: what only a real process adds.

No test here reaches Google or completes a sign-in. Every run uses the throwaway data home of
the ``tq_env`` fixture.
"""

import subprocess
from collections.abc import Callable

Run = Callable[..., subprocess.CompletedProcess[str]]


def test_calendar_help_reaches_a_shell_on_standard_output(tq: Run) -> None:
    """Rules out an unregistered command, or help on standard error or with a bad status."""
    result = tq("calendar", "--help")
    assert result.returncode == 0
    assert result.stdout.startswith("usage: tq calendar")
    assert "connect [--client-file PATH]" in result.stdout
    assert result.stderr == ""


def test_disconnect_without_a_connection_does_nothing_and_exits_0(tq: Run) -> None:
    """Rules out a crash, an error status or a credentials file made by a disconnect."""
    result = tq("calendar", "disconnect")
    assert (result.returncode, result.stdout) == (
        0,
        "tq is not connected to Google Calendar; nothing to do.\n",
    )
    assert result.stderr == ""


def test_connect_without_a_client_file_is_refused_with_status_1(tq: Run) -> None:
    """Rules out a sign-in that starts with no client, or a refusal with another status."""
    result = tq("calendar", "connect")
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr == (
        "tq: tq has no Google client yet. Give the client file you downloaded from the "
        "Google Cloud console: tq calendar connect --client-file <path>.\n"
    )
