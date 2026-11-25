"""Checks that the layering rules from the design are respected by the code.

The rules (see the README "Architecture" section):

* ``domain`` uses the standard library only, and none of ``sqlite3``, ``os``
  or ``sys``; it never calls ``print`` or ``input``.
* ``storage`` does not import ``service`` or ``cli``.
* ``service`` does not import ``cli``, ``argparse`` or ``sys``.
* ``cli`` does not import ``sqlite3`` or ``tq.storage``.
* ``render`` (pure text formatting for the screen) uses the standard library and
  ``tq.domain`` only, does no I/O, and never calls ``print`` or ``input``.
"""

import ast
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[2] / "src" / "tq"


def _modules(layer: str) -> list[Path]:
    """List the source files of a layer: a package folder or a single module."""
    package = SRC / layer
    if package.is_dir():
        return sorted(package.rglob("*.py"))
    return [SRC / f"{layer}.py"]


def _imports(path: Path) -> set[str]:
    """Return every module name imported by a file, as full dotted names."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module)
    return found


def _is(name: str, forbidden: str) -> bool:
    """Tell whether ``name`` is the forbidden module or lives inside it."""
    return name == forbidden or name.startswith(forbidden + ".")


def _violations(layer: str, forbidden: list[str]) -> list[str]:
    """List ``file: module`` pairs where a layer imports a forbidden module."""
    problems = []
    for path in _modules(layer):
        for name in sorted(_imports(path)):
            if any(_is(name, bad) for bad in forbidden):
                problems.append(f"{path.relative_to(SRC)}: imports {name}")
    return problems


def test_domain_uses_only_the_standard_library_and_other_domain_modules() -> None:
    problems = []
    for path in _modules("domain"):
        for name in sorted(_imports(path)):
            top = name.split(".")[0]
            if _is(name, "tq.domain") or name == "tq":
                continue
            if top not in sys.stdlib_module_names:
                problems.append(f"{path.relative_to(SRC)}: imports {name}")
    assert problems == []


def test_domain_does_not_use_sqlite_or_operating_system_modules() -> None:
    assert _violations("domain", ["sqlite3", "os", "sys"]) == []


def _called_names(path: Path) -> set[str]:
    """Return the names of plain functions called in a file, such as ``print``."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return {
        node.func.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }


def test_domain_does_not_print_or_read_input() -> None:
    problems = [
        f"{path.relative_to(SRC)}: calls {name}"
        for path in _modules("domain")
        for name in sorted(_called_names(path) & {"print", "input"})
    ]
    assert problems == []


def test_storage_does_not_import_service_or_cli() -> None:
    assert _violations("storage", ["tq.service", "tq.cli"]) == []


def test_service_does_not_import_cli_or_command_line_modules() -> None:
    assert _violations("service", ["tq.cli", "argparse", "sys"]) == []


def test_cli_does_not_import_sqlite_or_storage() -> None:
    assert _violations("cli", ["sqlite3", "tq.storage"]) == []


def test_render_uses_only_the_standard_library_and_the_domain() -> None:
    problems = []
    for path in _modules("render"):
        for name in sorted(_imports(path)):
            if _is(name, "tq.domain") or name == "tq":
                continue
            if name.split(".")[0] not in sys.stdlib_module_names:
                problems.append(f"{path.relative_to(SRC)}: imports {name}")
    assert problems == []


def test_render_does_no_input_or_output() -> None:
    forbidden = ["argparse", "sys", "os", "sqlite3", "tq.storage", "tq.service", "tq.cli"]
    assert _violations("render", forbidden) == []
    problems = [
        f"{path.relative_to(SRC)}: calls {name}"
        for path in _modules("render")
        for name in sorted(_called_names(path) & {"print", "input"})
    ]
    assert problems == []


MAX_MODULE_LINES = 200


def test_modules_stay_within_the_size_limit() -> None:
    """Every module under ``src/tq`` has at most ``MAX_MODULE_LINES`` lines."""
    too_long = []
    for path in sorted(SRC.rglob("*.py")):
        lines = len(path.read_text(encoding="utf-8").splitlines())
        if lines > MAX_MODULE_LINES:
            too_long.append(f"{path.relative_to(SRC)}: {lines} lines")
    assert too_long == [], f"modules over {MAX_MODULE_LINES} lines: split them by job"


def test_scripts_stay_within_the_size_limit() -> None:
    """Every script and every module of the QA tooling has at most ``MAX_MODULE_LINES`` lines."""
    scripts = SRC.parents[1] / "scripts"
    too_long = []
    for path in sorted(scripts.rglob("*.py")):
        lines = len(path.read_text(encoding="utf-8").splitlines())
        if lines > MAX_MODULE_LINES:
            too_long.append(f"{path.relative_to(scripts)}: {lines} lines")
    assert too_long == [], f"scripts over {MAX_MODULE_LINES} lines: split them by job"


@pytest.mark.parametrize("layer", ["domain", "storage", "service", "cli", "render"])
def test_every_layer_has_source_files(layer: str) -> None:
    """Guard against a typo in a layer name making a rule check nothing."""
    assert _modules(layer)
