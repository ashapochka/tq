"""The candidate checks that read source code: edges, size, functions, abstractions.

Every function returns lines of text, empty when nothing is found. A line is a
*candidate* for the architect agent to judge, not a verdict.
"""

import ast
import re
from collections import Counter

from arch_lib.source import ALLOWED, Module, imports_of, layer_of

SIZE_LIMIT = 200
"""The module size limit; the same number as ``tests/shared/unit/test_architecture.py``."""
HEADROOM_RATIO = 0.85
FUNCTION_LIMIT = 25
_ABSTRACT = {"ABC", "Protocol"}
_SQLITE_ERROR = re.compile(r"sqlite3\.[A-Za-z]+")


def layer_edges(modules: list[Module]) -> list[str]:
    """Count the imports between layers, and flag any that the layer rules forbid."""
    counts: Counter[tuple[str, str]] = Counter()
    forbidden = []
    for module in modules:
        for line, target in imports_of(module):
            src, dst = module.layer, layer_of(target)
            if src == "root" or dst == "root" or src == dst:
                continue
            if dst in ALLOWED[src]:
                counts[(src, dst)] += 1
            else:
                shown = module.text.splitlines()[line - 1].strip()
                forbidden.append(f"FORBIDDEN {src} -> {dst}: {module.path}:{line} {shown}")
    rows = [
        f"{src} -> {dst}: {n} import{'' if n == 1 else 's'}"
        for (src, dst), n in sorted(counts.items())
    ]
    return rows + forbidden


def size_headroom(modules: list[Module]) -> list[str]:
    """List modules using 85% or more of the size limit, largest first."""
    close = [m for m in modules if m.lines >= HEADROOM_RATIO * SIZE_LIMIT]
    close.sort(key=lambda m: (-m.lines, m.path))
    return [
        f"{m.path}: {m.lines} of {SIZE_LIMIT} lines ({m.lines * 100 // SIZE_LIMIT}%)" for m in close
    ]


def _docstring_lines(node: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    first = node.body[0]
    is_doc = isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant)
    return first.end_lineno - first.lineno + 1 if is_doc and first.end_lineno else 0


def long_functions(modules: list[Module]) -> list[str]:
    """List functions longer than 25 lines, not counting their docstring."""
    found = []
    for module in modules:
        for node in ast.walk(module.tree):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.end_lineno:
                length = node.end_lineno - node.lineno + 1 - _docstring_lines(node)
                if length > FUNCTION_LIMIT:
                    found.append((module.path, node.lineno, f"{node.name}  {length} lines"))
    return [f"{path}:{line}  {text}" for path, line, text in sorted(found)]


def _base_name(node: ast.expr) -> str:
    if isinstance(node, ast.Subscript):
        return _base_name(node.value)
    if isinstance(node, ast.Attribute):
        return node.attr
    return node.id if isinstance(node, ast.Name) else ""


def _is_abstract(node: ast.ClassDef) -> bool:
    bases = {_base_name(base) for base in node.bases}
    meta = {_base_name(k.value) for k in node.keywords if k.arg == "metaclass"}
    return bool(bases & _ABSTRACT) or "ABCMeta" in meta


def _is_single_method(node: ast.ClassDef) -> bool:
    if node.bases or node.keywords or node.decorator_list:
        return False
    body = [
        n for n in node.body if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))
    ]
    return len(body) == 1 and isinstance(body[0], ast.FunctionDef | ast.AsyncFunctionDef)


def abstractions(modules: list[Module]) -> list[str]:
    """List abstract bases, protocols, and classes with one method and no state."""
    found = []
    for module in modules:
        for node in ast.walk(module.tree):
            if not isinstance(node, ast.ClassDef):
                continue
            if _is_abstract(node):
                found.append(
                    (module.path, node.lineno, f"{node.name}  an abstract base or protocol")
                )
            elif _is_single_method(node):
                found.append(
                    (module.path, node.lineno, f"{node.name}  a class with one method and no state")
                )
    return [f"{path}:{line}  {text}" for path, line, text in sorted(found)]


def _dataclass_frozen(node: ast.ClassDef) -> bool | None:
    """Say whether a class is a frozen dataclass; ``None`` when it is not a dataclass."""
    for decorator in node.decorator_list:
        call = decorator if isinstance(decorator, ast.Call) else None
        if _base_name(call.func if call else decorator) != "dataclass":
            continue
        keywords = call.keywords if call else []
        return any(
            k.arg == "frozen" and isinstance(k.value, ast.Constant) and k.value.value is True
            for k in keywords
        )
    return None


def mutable_values(modules: list[Module]) -> list[str]:
    """List dataclasses under ``domain`` that are not frozen."""
    return [
        f"{m.path}:{node.lineno}  {node.name}  a dataclass that is not frozen"
        for m in modules
        if m.layer == "domain"
        for node in ast.walk(m.tree)
        if isinstance(node, ast.ClassDef) and _dataclass_frozen(node) is False
    ]


def _raises_text(doc: str) -> str:
    """Return the lines of a cleaned docstring's ``Raises:`` section, or an empty string."""
    section: list[str] = []
    inside = False
    for line in doc.splitlines():
        if line.strip() == "Raises:":
            inside = True
        elif inside and line.strip() and not line[0].isspace():
            break
        elif inside:
            section.append(line)
    return "\n".join(section)


def backend_errors(modules: list[Module]) -> list[str]:
    """List ``sqlite3`` exception types named in a ``Raises:`` section of a docstring."""
    found = []
    for module in modules:
        for node in ast.walk(module.tree):
            if not isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
                continue
            names = sorted(set(_SQLITE_ERROR.findall(_raises_text(ast.get_docstring(node) or ""))))
            found += [(module.path, node.lineno, f"{node.name}  {name}") for name in names]
    return [f"{path}:{line}  {text}" for path, line, text in sorted(found)]
