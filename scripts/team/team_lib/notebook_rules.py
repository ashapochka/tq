"""The rules a committed notebook keeps (ADR-33): ``clean`` makes one, ``problems`` checks one.

No notebook library is needed: a notebook is the plain dict of its JSON file.
"""

import ast
import copy
import sys
from typing import Any

KERNELSPEC = {"display_name": "Python 3 (ipykernel)", "language": "python", "name": "python3"}
LANGUAGE_INFO = {"name": "python"}
ALLOWED_TYPES = {"text/plain", "text/markdown", "image/png"}
# Compound statements: control flow and definitions belong in team_lib, not in a cell.
COMPOUND_STATEMENTS = (
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.If,
    ast.With,
    ast.AsyncWith,
    ast.Try,
    ast.TryStar,
    ast.Match,
    ast.FunctionDef,
    ast.AsyncFunctionDef,
    ast.ClassDef,
)
# Modules a cell may import: the standard library and the project's own two.
ALLOWED_MODULES = sys.stdlib_module_names | {"team_lib", "team_charts"}


def clean(notebook: dict[str, Any]) -> dict[str, Any]:
    """Return a copy without the cells' execution metadata and with the kernel pinned."""
    cleaned = copy.deepcopy(notebook)
    for cell in cleaned["cells"]:
        cell["metadata"].pop("execution", None)
    cleaned["metadata"]["kernelspec"] = dict(KERNELSPEC)
    cleaned["metadata"]["language_info"] = dict(LANGUAGE_INFO)
    return cleaned


def _output_problems(output: dict[str, Any]) -> list[str]:
    if output["output_type"] == "error":
        return ["error output"]
    if output["output_type"] == "stream":
        return ["stderr output"] if output["name"] == "stderr" else []
    return [
        f"output type {mime} not allowed"
        for mime in output.get("data", {})
        if mime not in ALLOWED_TYPES
    ]


def _imported_modules(statement: ast.stmt) -> list[str]:
    """The top-level module of each name a statement imports (none for a relative import)."""
    if isinstance(statement, ast.Import):
        return [alias.name.split(".")[0] for alias in statement.names]
    if isinstance(statement, ast.ImportFrom) and statement.level == 0 and statement.module:
        return [statement.module.split(".")[0]]
    return []


def _statement_problems(cell: dict[str, Any]) -> list[str]:
    """Name each compound statement and foreign import at the top level of a code cell."""
    if cell["cell_type"] != "code":
        return []
    source = cell["source"] if isinstance(cell["source"], str) else "".join(cell["source"])
    try:
        body = ast.parse(source).body
    except SyntaxError as error:
        return [f"not plain Python (line {error.lineno})"]
    found: list[str] = []
    for statement in body:
        if isinstance(statement, COMPOUND_STATEMENTS):
            found.append(f"a {type(statement).__name__.lower()} statement")
        found += [
            f"an import of {module}"
            for module in _imported_modules(statement)
            if module not in ALLOWED_MODULES
        ]
    return found


def problems(notebook: dict[str, Any]) -> list[str]:
    """List what makes a notebook unfit to commit, one line each, in cell order."""
    found: list[str] = []
    for number, cell in enumerate(notebook["cells"], start=1):
        if "execution" in cell["metadata"]:
            found.append(f"cell {number}: execution metadata")
        if "id" not in cell:
            found.append(f"cell {number}: no id")
        for output in cell.get("outputs", []):
            found += [f"cell {number}: {line}" for line in _output_problems(output)]
        found += [f"cell {number}: {line}" for line in _statement_problems(cell)]
    metadata = notebook["metadata"]
    if metadata.get("kernelspec") != KERNELSPEC:
        found.append("kernelspec not pinned")
    if metadata.get("language_info") != LANGUAGE_INFO:
        found.append("language_info not pinned")
    return found
