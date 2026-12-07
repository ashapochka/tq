"""The watchdog's source is read from the real tree (fitness 1 of the notifier)."""

import ast
from pathlib import Path

import pytest

WATCHDOG_SOURCE = (
    Path(__file__).resolve().parents[3] / "scripts" / "team" / "notify_lib" / "watchdog.py"
)


def refers_to_pause(source: str) -> bool:
    """Whether the syntax tree names ``pause`` as a name, an attribute, an import or a call."""
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Name) and node.id == "pause":
            return True
        if isinstance(node, ast.Attribute) and node.attr == "pause":
            return True
        if isinstance(node, ast.alias) and node.name.split(".")[-1] == "pause":
            return True
        if isinstance(node, ast.FunctionDef) and node.name == "pause":
            return True
    return False


@pytest.mark.parametrize(
    "sample",
    [
        "from notify_lib.heartbeat import pause\n",
        "import notify_lib.heartbeat as h\nh.pause(1)\n",
        "def pause():\n    pass\n",
        "pause(settings)\n",
    ],
)
def test_the_pause_check_finds_a_sample_that_refers_to_it(sample: str) -> None:
    assert refers_to_pause(sample)


def test_the_pause_check_passes_a_sample_that_does_not() -> None:
    assert not refers_to_pause("import os\nos.kill(1, 0)\n")


def test_fitness_1_the_watchdog_module_never_refers_to_pause() -> None:
    assert not refers_to_pause(WATCHDOG_SOURCE.read_text(encoding="utf-8"))
