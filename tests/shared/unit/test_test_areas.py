"""The area rule of the test folders, checked by imports (ADR-36 decisions 6 and 8, FT-8).

A test lies in the area whose code it imports. By the syntax tree of each module:

- no module under ``tests/tooling`` or ``tests/records`` imports ``tq`` (the product);
- no module under ``tests/product`` or ``tests/records`` imports a script module (a top-level
  module or package under ``scripts/``), except ``qa_lib.old_database`` from ``tests/product``.

A test that breaks the rule belongs in ``tests/shared``. Each part is tested first on a sample
tree under ``tmp_path`` that breaks it, then on the real tree.
"""

import ast
from pathlib import Path

TESTS = Path(__file__).resolve().parents[2]
SCRIPTS = TESTS.parent / "scripts"

PRODUCT_PACKAGE = "tq"
NO_PRODUCT_AREAS = ("tooling", "records")
NO_SCRIPT_AREAS = ("product", "records")
PRODUCT_MAY_IMPORT = "qa_lib.old_database"


def script_modules(scripts: Path) -> set[str]:
    """The names a test imports a script by: each top-level module and each package."""
    names = {path.stem for path in scripts.glob("*.py") if path.stem != "__init__"}
    names |= {path.name for path in scripts.iterdir() if path.is_dir() and any(path.rglob("*.py"))}
    return names


def imported_names(source: str) -> list[str]:
    """The dotted names a module imports; a relative import names no outside module."""
    names: list[str] = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names += [f"{node.module}.{alias.name}" for alias in node.names]
    return names


def _is_product_may_import(name: str) -> bool:
    return name == PRODUCT_MAY_IMPORT or name.startswith(PRODUCT_MAY_IMPORT + ".")


def _breach(area: str, name: str, scripts: set[str]) -> str | None:
    top = name.split(".")[0]
    if area in NO_PRODUCT_AREAS and top == PRODUCT_PACKAGE:
        return f"imports {name}: a {area} test does not read src/tq"
    if area in NO_SCRIPT_AREAS and top in scripts:
        if area == "product" and _is_product_may_import(name):
            return None
        return f"imports {name}: a {area} test does not read scripts/"
    return None


def area_offenders(tests: Path, scripts: Path) -> list[str]:
    """Each module that breaks the rule, as ``<path under tests>: <what it imports>``."""
    script_names = script_modules(scripts)
    found: set[str] = set()
    for area in ("product", "tooling", "records"):
        for path in sorted((tests / area).rglob("*.py")):
            where = path.relative_to(tests).as_posix()
            for name in imported_names(path.read_text(encoding="utf-8")):
                breach = _breach(area, name, script_names)
                if breach:
                    found.add(f"{where}: {breach}")
    return sorted(found)


def _write(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def _sample(tmp_path: Path, files: dict[str, str]) -> list[str]:
    """Offenders of a sample ``tests`` folder beside a sample ``scripts`` folder."""
    _write(
        tmp_path,
        {
            "scripts/gate_sets.py": "",
            "scripts/qa_lib/__init__.py": "",
            "scripts/qa_lib/old_database.py": "",
            "scripts/qa_lib/runner.py": "",
            "scripts/notebooks_only/readme.txt": "",
            **{f"tests/{name}": text for name, text in files.items()},
        },
    )
    return area_offenders(tmp_path / "tests", tmp_path / "scripts")


def test_the_real_tree_follows_the_area_rule() -> None:
    offenders = area_offenders(TESTS, SCRIPTS)
    assert not offenders, "tests that read two areas belong in tests/shared:\n" + "\n".join(
        offenders
    )


def test_script_modules_are_the_top_level_modules_and_packages(tmp_path: Path) -> None:
    _write(
        tmp_path,
        {
            "a.py": "",
            "pkg/__init__.py": "",
            "pkg/inner.py": "",
            "loose/mod.py": "",
            "data/notes.txt": "",
            "__init__.py": "",
        },
    )
    assert script_modules(tmp_path) == {"a", "pkg", "loose"}


def test_imported_names_reads_every_import_form() -> None:
    source = (
        "import os, tq.cli\n"
        "from tq import render\n"
        "from qa_lib.runner import run\n"
        "from . import sibling\n"
        "from .sibling import thing\n"
        "def f():\n"
        "    import late\n"
    )
    assert imported_names(source) == [
        "os",
        "tq.cli",
        "tq.render",
        "qa_lib.runner.run",
        "late",
    ]


def test_a_tooling_or_records_module_importing_tq_is_found(tmp_path: Path) -> None:
    offenders = _sample(
        tmp_path,
        {
            "tooling/unit/test_a.py": "import tq\n",
            "tooling/unit/test_b.py": "from tq.cli import main\n",
            "records/unit/test_c.py": "from tq import render\n",
            "records/unit/sub/test_d.py": "def f():\n    import tq.domain\n",
        },
    )
    assert offenders == [
        "records/unit/sub/test_d.py: imports tq.domain: a records test does not read src/tq",
        "records/unit/test_c.py: imports tq.render: a records test does not read src/tq",
        "tooling/unit/test_a.py: imports tq: a tooling test does not read src/tq",
        "tooling/unit/test_b.py: imports tq.cli.main: a tooling test does not read src/tq",
    ]


def test_a_product_or_records_module_importing_a_script_is_found(tmp_path: Path) -> None:
    offenders = _sample(
        tmp_path,
        {
            "product/unit/test_a.py": "import gate_sets\n",
            "product/unit/test_b.py": "from qa_lib.runner import run\n",
            "records/unit/test_c.py": "from gate_sets import select\n",
            "records/unit/test_d.py": "import qa_lib.old_database\n",
        },
    )
    assert offenders == [
        "product/unit/test_a.py: imports gate_sets: a product test does not read scripts/",
        "product/unit/test_b.py: imports qa_lib.runner.run: a product test does not read scripts/",
        "records/unit/test_c.py: imports gate_sets.select: a records test does not read scripts/",
        "records/unit/test_d.py: imports qa_lib.old_database: a records test does not read "
        "scripts/",
    ]


def test_a_product_module_may_import_the_old_database_helper(tmp_path: Path) -> None:
    offenders = _sample(
        tmp_path,
        {
            "product/unit/test_a.py": "import qa_lib.old_database\n",
            "product/unit/test_b.py": "from qa_lib.old_database import build\n",
            "product/unit/test_c.py": "from qa_lib import old_database\n",
            "product/unit/test_d.py": "from qa_lib import runner\n",
            "product/unit/test_e.py": "import qa_lib.old_database_extra\n",
        },
    )
    assert offenders == [
        "product/unit/test_d.py: imports qa_lib.runner: a product test does not read scripts/",
        "product/unit/test_e.py: imports qa_lib.old_database_extra: a product test does not "
        "read scripts/",
    ]


def test_a_tooling_module_may_import_scripts_and_a_product_module_tq(tmp_path: Path) -> None:
    offenders = _sample(
        tmp_path,
        {
            "tooling/unit/test_a.py": "import gate_sets\nfrom qa_lib.runner import run\n",
            "product/unit/test_b.py": "from tq import cli\nimport pytest\n",
            "shared/unit/test_c.py": "import tq\nimport gate_sets\n",
            "product/unit/test_d.py": "import tqx\nfrom support import helper\nfrom . import x\n",
            "tooling/unit/test_e.py": "import tq_other\n",
        },
    )
    assert offenders == []


def test_a_sample_without_tests_has_no_offenders(tmp_path: Path) -> None:
    assert _sample(tmp_path, {}) == []
