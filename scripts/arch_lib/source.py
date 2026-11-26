"""Read the ``src/tq`` package with ``ast``: its modules, their layers and imports."""

import ast
from dataclasses import dataclass
from pathlib import Path

LAYERS = ("cli", "render", "service", "domain", "storage")
"""The layer folders and modules directly under ``tq``."""

ALLOWED = {
    "cli": {"render", "service", "domain"},
    "render": {"domain"},
    "service": {"storage", "domain"},
    "storage": {"domain"},
    "domain": set(),
}
"""For each layer, the other layers it may import. Imports inside a layer are free."""


@dataclass(frozen=True)
class Module:
    """One source file: where it is, what it is called, its layer, text and syntax tree."""

    path: str
    name: str
    layer: str
    lines: int
    text: str
    tree: ast.Module


def layer_of(name: str) -> str:
    """Give the layer of a dotted module name; ``root`` for the package itself."""
    parts = name.split(".")
    return parts[1] if len(parts) > 1 and parts[1] in LAYERS else "root"


def _module_name(relative: Path) -> str:
    parts = list(relative.with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def load_modules(root: Path) -> list[Module]:
    """Parse every Python file under ``root/src/tq``, sorted by path."""
    found = []
    for path in sorted((root / "src" / "tq").rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        name = _module_name(path.relative_to(root / "src"))
        found.append(
            Module(
                path=path.relative_to(root).as_posix(),
                name=name,
                layer=layer_of(name),
                lines=len(text.splitlines()),
                text=text,
                tree=ast.parse(text),
            )
        )
    return found


def imports_of(module: Module) -> list[tuple[int, str]]:
    """List ``(line, dotted name)`` for each absolute import of a ``tq`` module."""
    found = []
    for node in ast.walk(module.tree):
        if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names = [node.module]
        elif isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        else:
            continue
        found += [(node.lineno, n) for n in names if n == "tq" or n.startswith("tq.")]
    return sorted(found)
