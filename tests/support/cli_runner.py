"""The ``run`` fixture of the in-process command line tests (registered in conftest.py).

``run("add", "milk", stdin="")`` calls ``cli.main`` with a fixed clock and the configured
settings and returns what the command did. A file that needs another clock builds its own
``run`` on ``make_runner``.
"""

import io
from collections.abc import Callable
from datetime import UTC, datetime

import pytest

from support.configuration import configured_settings
from tq import cli

NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)
SETTINGS = configured_settings()


class Result:
    """What a command did: its exit code and what it printed."""

    def __init__(self, code: int, out: str, err: str) -> None:
        self.code, self.out, self.err = code, out, err


Runner = Callable[..., Result]


def make_runner(capsys: pytest.CaptureFixture[str], now: datetime) -> Runner:
    """Build a function that runs ``cli.main`` at ``now`` and captures its output."""

    def _run(*argv: str, stdin: str = "") -> Result:
        code = cli.main(list(argv), io.StringIO(stdin), now, SETTINGS)
        captured = capsys.readouterr()
        return Result(code, captured.out, captured.err)

    return _run


@pytest.fixture
def run(capsys: pytest.CaptureFixture[str]) -> Runner:
    """Run a command at ``NOW`` and return its ``Result``."""
    return make_runner(capsys, NOW)
