"""Checks that the layering rules from the design are respected by the code.

The rules (see the README "Architecture" section):

* ``domain`` uses the standard library only, and none of ``sqlite3``, ``os``
  or ``sys``; it never calls ``print`` or ``input``.
* Every ``tq.*`` import follows an edge ADR-04 allows (``ALLOWED_EDGES``); a relative
  import is never allowed.
* ``service`` does not import ``argparse`` or ``sys``.
* ``cli`` does not import ``sqlite3``.
* ``render`` (pure text formatting for the screen) uses the standard library and
  ``tq.domain`` only, does no I/O, and never calls ``print`` or ``input``.
"""

import ast
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[3] / "src" / "tq"


def _modules(layer: str) -> list[Path]:
    """List the source files of a layer: a package folder or a single module."""
    package = SRC / layer
    if package.is_dir():
        return sorted(package.rglob("*.py"))
    return [SRC / f"{layer}.py"]


def _imports_in(source: str) -> set[str]:
    """Return every module name imported by a source text, as full dotted names.

    ``from tq import render`` gives ``tq.render``; a relative import keeps its leading dots
    (``..render``), so a check can report it.
    """
    found: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            module = "." * node.level + (node.module or "")
            if module == "tq":
                found.update(f"tq.{alias.name}" for alias in node.names)
            else:
                found.add(module)
    return found


def _imports(path: Path) -> set[str]:
    """Return every module name imported by a file, as full dotted names."""
    return _imports_in(path.read_text(encoding="utf-8"))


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


def _foreign_imports(source: str) -> list[str]:
    """List the imports of a source text that are neither standard library nor ``tq.*``."""
    return [
        name
        for name in sorted(_imports_in(source))
        if not name.startswith(".")
        and name.split(".")[0] not in sys.stdlib_module_names
        and name.split(".")[0] != "tq"
    ]


def test_every_module_uses_only_the_standard_library_and_tq() -> None:
    problems = []
    for path in sorted(SRC.rglob("*.py")):
        for name in _foreign_imports(path.read_text(encoding="utf-8")):
            problems.append(f"{path.relative_to(SRC)}: imports {name}")
    assert problems == []


def test_a_third_party_import_is_found_among_the_allowed_ones() -> None:
    sample = "import os\nimport dateutil\nfrom tq import domain\nfrom json import loads\n"
    assert _foreign_imports(sample) == ["dateutil"]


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


# ADR-04: the layers each layer may import (itself always; the package root ``tq`` anywhere).
ALLOWED_EDGES = {
    "cli": {"render", "service", "domain"},
    "render": {"domain"},
    "storage": {"domain"},
    "service": {"storage", "domain"},
    "domain": set(),
}


def _edge_violations(sources: dict[str, set[str]]) -> list[str]:
    """List ``file: module`` where a ``tq.*`` import crosses an edge ADR-04 forbids.

    ``sources`` maps a path relative to ``src/tq`` (``storage/rows.py``, ``render/table.py``)
    to the module names it imports.
    """
    problems = []
    for file, names in sorted(sources.items()):
        layer = file.split("/")[0].removesuffix(".py")
        for name in sorted(names):
            if name.startswith("."):
                problems.append(f"{file}: {name}")
                continue
            parts = name.split(".")
            if parts[0] != "tq" or len(parts) == 1:
                continue
            target = parts[1]
            if target != layer and target not in ALLOWED_EDGES[layer]:
                problems.append(f"{file}: {name}")
    return problems


def test_edge_check_reports_storage_importing_render() -> None:
    source = (
        "import sqlite3\n"
        "import tq\n"
        "from tq.domain import task\n"
        "from tq import render\n"
        "from ..render import show\n"
        "from . import rows\n"
    )
    sample = {"storage/rows.py": _imports_in(source)}
    assert _edge_violations(sample) == [
        "storage/rows.py: .",
        "storage/rows.py: ..render",
        "storage/rows.py: tq.render",
    ]


def test_every_tq_import_follows_an_edge_adr_04_allows() -> None:
    sources = {
        str(path.relative_to(SRC)): _imports(path)
        for layer in ALLOWED_EDGES
        for path in _modules(layer)
    }
    assert _edge_violations(sources) == []


def test_service_does_not_import_command_line_modules() -> None:
    assert _violations("service", ["argparse", "sys"]) == []


def test_cli_does_not_import_sqlite() -> None:
    assert _violations("cli", ["sqlite3"]) == []


def _render_problems(sources: dict[str, set[str]]) -> list[str]:
    """Report imports a render module may not make: the standard library, the domain and
    the render package itself are allowed."""
    problems = []
    for path, names in sources.items():
        for name in sorted(names):
            if _is(name, "tq.domain") or _is(name, "tq.render") or name == "tq":
                continue
            if name.split(".")[0] not in sys.stdlib_module_names:
                problems.append(f"{path}: imports {name}")
    return problems


def test_render_uses_only_the_standard_library_and_the_domain() -> None:
    sources = {str(path.relative_to(SRC)): _imports(path) for path in _modules("render")}
    assert _render_problems(sources) == []


def test_render_check_reports_other_layers_and_third_party_but_not_its_own_package() -> None:
    sources = {
        "render/a.py": _imports_in(
            "from tq.render.table import x\nimport tq.service\nfrom tq import storage\n"
            "import tq.cli\nimport yaml\nimport re\nfrom tq.domain import y\n"
        )
    }
    assert _render_problems(sources) == [
        "render/a.py: imports tq.cli",
        "render/a.py: imports tq.service",
        "render/a.py: imports tq.storage",
        "render/a.py: imports yaml",
    ]


def test_render_does_no_input_or_output() -> None:
    forbidden = ["argparse", "sys", "os", "sqlite3"]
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
