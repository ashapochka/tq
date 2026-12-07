"""Tests of ``scripts/core_path.py``: it puts the team core's folder first on ``sys.path`` (D2)."""

import importlib
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[3]
CORE = str(ROOT / "scripts" / "team")


def fresh_import(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    """Import ``core_path`` anew with the core folder absent from ``sys.path``."""
    monkeypatch.setattr(sys, "path", [entry for entry in sys.path if entry != CORE])
    monkeypatch.delitem(sys.modules, "core_path", raising=False)
    return importlib.import_module("core_path")


def test_the_core_root_is_scripts_team(monkeypatch: pytest.MonkeyPatch) -> None:
    module = fresh_import(monkeypatch)
    assert module.CORE_ROOT == "scripts/team"
    assert module.REPOSITORY == ROOT


def test_importing_it_puts_the_core_folder_first_on_the_path(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fresh_import(monkeypatch)
    assert sys.path[0] == CORE


def test_a_second_import_does_not_add_the_folder_again(monkeypatch: pytest.MonkeyPatch) -> None:
    fresh_import(monkeypatch)
    monkeypatch.delitem(sys.modules, "core_path")
    importlib.import_module("core_path")
    assert sys.path.count(CORE) == 1
