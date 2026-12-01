"""What one command of a "runs each of" step did."""

from dataclasses import dataclass


@dataclass
class CommandRun:
    """The words, exit code and both streams of one command."""

    words: list[str]
    code: int
    stdout: str
    stderr: str
