"""Fitness test (ADR-41, QS-15): every third-party package the team core imports or runs with
``-m`` is named in step 3 of the team-adoption skill, so a copy installs it.

Mutation that proves it: remove ``radon`` from the bullet "the development dependencies the
core uses" in ``.claude/skills/team-adoption/SKILL.md``; the test must then fail.
"""

import ast
import sys
from itertools import pairwise
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CORE_FOLDERS = [ROOT / "scripts" / "team", ROOT / "tests" / "team"]
SKILL = ROOT / ".claude" / "skills" / "team-adoption" / "SKILL.md"
DISTRIBUTIONS = {
    "coverage": "pytest-cov",
    "pytest_cov": "pytest-cov",
    "xdist": "pytest-xdist",
    "nbclient": "nbclient",
    "nbformat": "nbclient",
    "jupyter_client": "nbclient",
    "ipykernel": "ipykernel",
    "matplotlib": "matplotlib",
    "radon": "radon",
    "pytest": "pytest",
    "ruff": "ruff",
    "mypy": "mypy",
}


def core_files() -> list[Path]:
    return [path for folder in CORE_FOLDERS for path in folder.rglob("*.py")]


def own_modules() -> set[str]:
    """Names of the core's own modules and packages (team_lib, team_support, scripts...)."""
    names = {"team_lib", "team_support"}
    for path in core_files():
        names.add(path.stem)
        if path.name == "__init__.py":
            names.add(path.parent.name)
    return names


def third_party_modules(tree: ast.Module) -> set[str]:
    """Top-level imports, and the module after each ``"-m"`` in a list or tuple literal."""
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            found.add(node.module.split(".")[0])
        elif isinstance(node, ast.List | ast.Tuple):
            items = [e.value if isinstance(e, ast.Constant) else None for e in node.elts]
            found.update(m for flag, m in pairwise(items) if flag == "-m")
    return {name for name in found if isinstance(name, str)}


def needed_distributions() -> set[str]:
    own = own_modules()
    modules: set[str] = set()
    for path in core_files():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        modules |= third_party_modules(tree)
    outside = modules - set(sys.stdlib_module_names) - own
    return {DISTRIBUTIONS.get(name, name) for name in outside}


def adoption_bullet() -> str:
    text = SKILL.read_text(encoding="utf-8")
    start = text.index("the development dependencies the core uses")
    return " ".join(text[start:].split("\n4. ")[0].split())


def test_every_package_the_core_uses_is_named_in_the_adoption_step() -> None:
    bullet = adoption_bullet()

    missing = sorted(d for d in needed_distributions() if f"`{d}`" not in bullet)
    assert missing == []
    assert "radon" in needed_distributions()
