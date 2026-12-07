"""The map's key checks: the key table, FT-1 (key soundness) and FT-2 (core citations), ADR-37.

They call the reader ``scripts/team/team_lib/repo_map.py``, so a test that uses them reads the
tooling area: ``tests/tooling/unit/team/test_structure_keys.py`` runs them on samples and
``tests/shared/unit/test_structure_map_shared.py`` on the repository.
"""

import ast
import re
from pathlib import Path

from team_lib.repo_map import map_keys

ENTRY = re.compile(r"^(?:  )?- `([^`]+)`")
PARENTHESIS = re.compile(r"\(([^()]*)\)")
MAP_GROUP = re.compile(r"map: ([^;]*?)(?=;|, map:|$)")
PROFILE_PATHS_WORDING = re.compile(r"profile(?:: |'s )Paths|docs/team/profile\.md` \(Paths")


def key_table(text: str) -> dict[str, str]:
    """The ``## Keys`` table of the map: each key with its count cell (``one`` or ``many``)."""
    table: dict[str, str] = {}
    inside = False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line.strip() == "## Keys"
        elif inside and line.startswith("|"):
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) >= 2 and cells[0] != "Key" and not set(cells[0]) <= set("-: "):
                table[cells[0]] = cells[1]
    return table


def _entry_lines(text: str) -> list[str]:
    """The path of every entry line of the map, top-level or indented, as written."""
    paths: list[str] = []
    for line in text.splitlines():
        match = ENTRY.match(line)
        if match:
            paths.append(match.group(1))
    return paths


def key_problems(text: str, root: Path) -> list[str]:
    """FT-1: what is wrong with the map's keys (ADR-37 rules 2 to 5)."""
    try:
        keys = map_keys(text)
    except ValueError as error:
        return [str(error)]
    table = key_table(text)
    problems = [
        f"key '{key}' is not in the key table" for key in sorted(keys.keys() - table.keys())
    ]
    problems += [
        f"key '{key}' is carried by no entry" for key in sorted(table.keys() - keys.keys())
    ]
    for key, count in sorted(table.items()):
        found = len(keys.get(key, ()))
        if count not in ("one", "many"):
            problems.append(f"key '{key}': count must be one or many, not '{count}'")
        elif count == "one" and found > 1:
            problems.append(f"key '{key}': a one key has exactly one entry, found {found}")
    seen: set[str] = set()
    for path in _entry_lines(text):
        if path.rstrip("/") in seen:
            problems.append(f"path has two entry lines: {path}")
        seen.add(path.rstrip("/"))
    for key, paths in sorted(keys.items()):
        problems += [
            f"key '{key}': path does not exist: {path}"
            for path in paths
            if not (root / path).exists()
        ]
    return problems


def citation_problems(text: str, keys: set[str]) -> list[str]:
    """FT-2 for one core file: a ``(map: KEY)`` key not in ``keys``, and the old Paths wording."""
    problems: list[str] = []
    cited_groups = [
        group for inside in PARENTHESIS.findall(text) for group in MAP_GROUP.findall(inside)
    ]
    for cited in cited_groups:
        problems += [
            f"cites the map key '{key}', which is not in the key table"
            for key in cited.split(", ")
            if key not in keys
        ]
    problems += [
        f"says '{wording}': where things live is the map's"
        for wording in PROFILE_PATHS_WORDING.findall(text)
    ]
    return problems


BACKTICKED_TOKEN = re.compile(r"`([^`\n]+)`")
ALWAYS_NAMEABLE = ("STRUCTURE.md", "docs/team/profile.md")
RECORDS_WITH_ENTRIES = ("lessons record", "estimates record")


def core_files(keys: dict[str, tuple[str, ...]], root: Path) -> list[Path]:
    """The files under the ``team core`` key's paths (ADR-38, ADR-39): a file entry itself, a
    folder entry's ``*.md``, ``*.json`` and ``*.py`` files at any depth (never under
    ``__pycache__``), sorted."""
    found: set[Path] = set()
    for path in keys.get("team core", ()):
        entry = root / path
        if entry.is_dir():
            found.update(
                p
                for pattern in ("*.md", "*.json", "*.py")
                for p in entry.rglob(pattern)
                if "__pycache__" not in p.parts
            )
        else:
            found.add(entry)
    return sorted(found)


def _under(path: Path, entries: tuple[str, ...], root: Path) -> bool:
    """Whether ``path`` is one of the ``entries`` or lies in a folder entry."""
    return any(path == root / e or (root / e) in path.parents for e in entries)


def path_checked(keys: dict[str, tuple[str, ...]], root: Path) -> list[Path]:
    """The core files minus those under the records with entries (D6 b): their text is history."""
    left_out = tuple(p for key in RECORDS_WITH_ENTRIES for p in keys.get(key, ()))
    return [p for p in core_files(keys, root) if not _under(p, left_out, root)]


def _matches(token: str, path: str) -> bool:
    """A token equals a map path, or lies under it when the path is a folder (ends in ``/``)."""
    return token == path or (path.endswith("/") and token.startswith(path))


def core_path_problems(text: str, name: str, keys: dict[str, tuple[str, ...]]) -> list[str]:
    """FT-5 for one core file: a backticked path the map has a key for must be cited by key."""
    core_paths = keys.get("team core", ())
    problems: list[str] = []
    for token in BACKTICKED_TOKEN.findall(text):
        if "/" not in token:
            continue
        if token in ALWAYS_NAMEABLE or any(_matches(token, p) for p in core_paths):
            continue
        for key, paths in keys.items():
            if any(_matches(token, p) for p in paths):
                problems.append(f'{name}: names {token}, the map\'s "{key}"; cite the key')
                break
    return problems


def _runs(tree: ast.AST) -> list[list[str]]:
    """Every maximal run of consecutive string constants in each outermost ``/`` chain
    (``base / "qa" / "DEFECTS.md"`` gives ``["qa", "DEFECTS.md"]``; a non-constant splits runs)."""
    inner: set[int] = set()
    found: list[list[str]] = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div)) or id(node) in inner:
            continue
        operands: list[ast.expr] = []
        current: ast.expr = node
        while isinstance(current, ast.BinOp) and isinstance(current.op, ast.Div):
            inner.add(id(current))
            operands.insert(0, current.right)
            current = current.left
        operands.insert(0, current)
        run: list[str] = []
        for operand in operands:
            if isinstance(operand, ast.Constant) and isinstance(operand.value, str):
                run.append(operand.value)
                continue
            if run:
                found.append(run)
            run = []
        if run:
            found.append(run)
    return found


def _chains(tree: ast.AST) -> list[str]:
    """The joined text of each ``/`` chain whose last two or more operands are string constants
    (``base / "qa" / "DEFECTS.md"`` gives ``qa/DEFECTS.md``); only the outermost chain counts."""
    return ["/".join(run) for run in _runs(tree) if len(run) >= 2]


def _lone_operands(tree: ast.AST) -> list[str]:
    """The string constant that ends a ``/`` chain alone (``base / "notebooks"``)."""
    return [run[0] for run in _runs(tree) if len(run) == 1]


def code_path_problems(source: str, name: str, keys: dict[str, tuple[str, ...]]) -> list[str]:
    """ADR-39 rule 9 (ii) for one core script: a string constant, or a ``/`` chain of constants,
    that equals a map key's path or lies under a folder one names must be cited by key."""
    tree = ast.parse(source)
    core_paths = keys.get("team core", ())
    texts = [
        n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)
    ]
    texts += _chains(tree)
    lone = _lone_operands(tree)
    problems: list[str] = []
    for text in texts:
        if text in ALWAYS_NAMEABLE or any(_matches(text, p) for p in core_paths):
            continue
        for key, paths in keys.items():
            if any(
                _matches(text, p) or (("/" in text or text in lone) and text == p.rstrip("/"))
                for p in paths
            ):
                message = f'{name}: names {text}, the map\'s "{key}"; cite the key'
                if message not in problems:
                    problems.append(message)
                break
    return problems


def names_run_records(text: str, run_records: str) -> bool:
    """FT-4: whether a text names the run records folder literally (the map's ``run records``
    path) instead of citing its key."""
    return run_records in text


def entry_paths(text: str) -> set[str]:
    """Every path the map has an entry line for, indented ones too, without a trailing slash."""
    return {path.rstrip("/") for path in _entry_lines(text)}
