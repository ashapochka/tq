"""No file of the repository holds a Telegram-bot-token-shaped string (ADR-27)."""

import re
from pathlib import Path

from support.repo_files import tracked_files
from support.team_files import ROOT
from team_support.notifier_files import fake_token

# ADR-27's shape. A digest such as ``sha256:<hex>`` in uv.lock has it too, so the digits
# must not follow ``sha`` or another digit.
TOKEN_SHAPE = re.compile(r"(?<!\d)(?<!sha)\d+:[A-Za-z0-9_-]{35}")


def files_holding_a_token(root: Path, names: list[str]) -> list[str]:
    """The files among ``names`` (relative to ``root``) with a token-shaped string."""
    found = []
    for name in names:
        path = root / name
        if path.is_file() and TOKEN_SHAPE.search(path.read_bytes().decode("utf-8", "ignore")):
            found.append(name)
    return found


def test_the_checker_finds_a_token_shaped_sample(tmp_path: Path) -> None:
    (tmp_path / "leak.txt").write_text(f"token = {fake_token()}\n", encoding="utf-8")
    (tmp_path / "clean.txt").write_text("12:short\n", encoding="utf-8")
    names = ["leak.txt", "clean.txt", "missing.txt"]
    assert files_holding_a_token(tmp_path, names) == ["leak.txt"]


def test_no_file_of_the_repository_holds_a_token_shaped_string() -> None:
    """Passes by design: a boundary guard for the day a token is pasted into a file."""
    assert files_holding_a_token(ROOT, tracked_files()) == []
