"""Start one scenario command as a process: its standard streams, signal and timeout."""

from __future__ import annotations

import os
import pty
import signal
import subprocess
import threading
from contextlib import ExitStack
from pathlib import Path

from qa_lib.model import Command


def _closed_output() -> int:
    """The write end of a pipe with no reader."""
    reader, writer = os.pipe()
    os.close(reader)
    return writer


def _streams(command: Command, descriptors: ExitStack) -> tuple[int, int, int | None]:
    """The standard input and output to give the process, and the terminal's leader end.

    Descriptors opened here are closed when ``descriptors`` closes. The pipe constants are
    ints too (``subprocess.PIPE`` is -1).
    """
    stdin = subprocess.PIPE
    stdout = subprocess.PIPE
    leader = None
    if command.stdout_closed:
        stdout = _closed_output()
        descriptors.callback(os.close, stdout)
    if command.tty:
        leader, stdin = pty.openpty()
        descriptors.callback(os.close, leader)
        descriptors.callback(os.close, stdin)
    return stdin, stdout, leader


def spawn(
    words: list[str], command: Command, env: dict[str, str], cwd: Path, timeout: float
) -> tuple[int, list[str], list[str]]:
    """Start the process, send its signal on time and collect what it printed.

    With ``@tty`` its standard input is a pseudo-terminal that gets the ``@stdin`` text; a
    ``\\x04`` in the text is Ctrl-D. Both ends of the terminal are closed when the command ends.

    Returns:
        The raw return code (negative for a signal) and the lines on standard output and error.
    """
    with ExitStack() as descriptors:
        stdin, stdout, leader = _streams(command, descriptors)
        with subprocess.Popen(
            words,
            stdin=stdin,
            stdout=stdout,
            stderr=subprocess.PIPE,
            text=True,
            env=env,
            cwd=cwd,
        ) as process:
            if leader is not None and command.stdin:
                os.write(leader, command.stdin.encode())
            timer = _signal_timer(process, command)
            try:
                typed = None if command.tty else command.stdin or ""
                out, err = process.communicate(typed, timeout=timeout)
            except subprocess.TimeoutExpired:
                process.kill()
                process.communicate()
                raise
            finally:
                if timer is not None:
                    timer.cancel()
    return process.returncode, (out or "").splitlines(), err.splitlines()


def _signal_timer(process: subprocess.Popen[str], command: Command) -> threading.Timer | None:
    """A started timer that sends the command's signal, or None when it has none."""
    if command.signal is None:
        return None
    number = getattr(signal, f"SIG{command.signal}")
    timer = threading.Timer(command.signal_after, process.send_signal, [number])
    timer.start()
    return timer
