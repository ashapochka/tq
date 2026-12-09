"""Exact deny assertions for the maker guards: the whole decision, the mode's own reason."""

from pathlib import Path

from claude_guard import Decision, decide
from guard_makers import REASONS
from support.hook_payloads import PROJECT, bash, write


def assert_denied(mode: str, command: str, project: Path = PROJECT) -> None:
    """Assert the guard denies a bash command with the mode's own reason."""
    decision = decide(mode, bash(command), project)
    assert decision == Decision("deny", REASONS[mode]), command


def assert_write_denied(mode: str, path: str, project: Path = PROJECT) -> None:
    """Assert the guard denies a write to the path with the mode's own reason."""
    decision = decide(mode, write(path), project)
    assert decision == Decision("deny", REASONS[mode]), path
