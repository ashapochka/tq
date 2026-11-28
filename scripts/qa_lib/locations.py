"""What the sandbox modules share: the error they raise and where the task database lives."""

from __future__ import annotations

from pathlib import Path


class SandboxError(Exception):
    """The sandbox would not be safe or a scenario asks for something it may not."""


def database_path(data: Path) -> Path:
    """The task database under a data home: ``data / "tq" / "tq.db"``."""
    return data / "tq" / "tq.db"
