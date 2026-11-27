"""Fitness tests for design rules that the import tests in ``test_architecture.py`` cannot see.

Each rule is a checker over source text or the syntax tree, tested first on a small
sample that breaks it (so the check can fail), then on the real package. The rules
come from ``.claude/rules/architecture.md``, ``storage.md`` and ADR-16.
"""

import ast
import re
from collections.abc import Callable
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[2] / "src" / "tq"
BACKEND_ERROR = re.compile(r"\bsqlite3\.|\bOSError\b|\bPermissionError\b")
SECTION = re.compile(r"^\s*(Args|Returns|Raises|Yields|Attributes|Examples?|Note):\s*$")
CLOCK_CALLS = {"now", "utcnow", "today"}


def modules(*parts: str) -> list[Path]:
    return sorted(SRC.joinpath(*parts).rglob("*.py")) if parts else sorted(SRC.rglob("*.py"))


def tree(source: str) -> ast.Module:
    return ast.parse(source)


def raises_sections(source: str) -> list[str]:
    """Return the lines of every ``Raises:`` section in the docstrings of ``source``."""
    found: list[str] = []
    for node in ast.walk(tree(source)):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef | ast.Module):
            doc = ast.get_docstring(node) or ""
            inside = False
            for line in doc.splitlines():
                header = SECTION.match(line)
                if header:
                    inside = header.group(1) == "Raises"
                elif inside:
                    found.append(line)
    return found


def backend_errors_in_contracts(source: str) -> list[str]:
    """Raises lines that name a backend exception instead of a ``TqError`` (ADR-16)."""
    return [line.strip() for line in raises_sections(source) if BACKEND_ERROR.search(line)]


def imported_modules(source: str) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(tree(source)):
        if isinstance(node, ast.Import):
            names |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module.split(".")[0])
    return names


def terminal_use(source: str) -> list[str]:
    """Calls of ``print`` or ``input`` and uses of ``sys.exit`` or the standard streams."""
    found = []
    for node in ast.walk(tree(source)):
        is_call = isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        if is_call and node.func.id in ("print", "input"):
            found.append(node.func.id)
        is_sys = isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
        if is_sys and node.value.id == "sys" and node.attr in ("exit", "stdin", "stdout", "stderr"):
            found.append(f"sys.{node.attr}")
    return found


def clock_reads(source: str) -> list[str]:
    """Calls that read the wall clock: ``.now()``, ``.utcnow()``, ``.today()``, ``time.time()``."""
    found = []
    for node in ast.walk(tree(source)):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            attr, owner = node.func.attr, node.func.value
            if attr in CLOCK_CALLS or (
                attr == "time" and isinstance(owner, ast.Name) and owner.id == "time"
            ):
                found.append(attr)
    return found


def mutable_dataclasses(source: str) -> list[str]:
    """Classes decorated with ``dataclass`` that are not ``frozen=True``."""
    found = []
    for node in ast.walk(tree(source)):
        if not isinstance(node, ast.ClassDef):
            continue
        for decorator in node.decorator_list:
            name = decorator.func if isinstance(decorator, ast.Call) else decorator
            if isinstance(name, ast.Name) and name.id == "dataclass":
                frozen = isinstance(decorator, ast.Call) and any(
                    k.arg == "frozen" and isinstance(k.value, ast.Constant) and k.value.value
                    for k in decorator.keywords
                )
                if not frozen:
                    found.append(node.name)
    return found


def abstract_bases(source: str) -> list[str]:
    """Classes that derive from ``ABC`` or ``Protocol``, or use ``ABCMeta``."""
    found = []
    for node in ast.walk(tree(source)):
        if isinstance(node, ast.ClassDef):
            names = [ast.unparse(base) for base in node.bases]
            names += [ast.unparse(k.value) for k in node.keywords if k.arg == "metaclass"]
            if any(n.split(".")[-1] in ("ABC", "Protocol", "ABCMeta") for n in names):
                found.append(node.name)
    return found


# --- the checkers can fail ---------------------------------------------------

OLD_STORE_CONTRACT = '''
def add(title):
    """Store a task.

    Raises:
        ValueError: If the time is naive.
        sqlite3.OperationalError: If the database stayed locked.
    """
'''


def test_a_backend_error_in_a_contract_is_found() -> None:
    assert backend_errors_in_contracts(OLD_STORE_CONTRACT) == [
        "sqlite3.OperationalError: If the database stayed locked."
    ]
    assert backend_errors_in_contracts(OLD_STORE_CONTRACT.replace("sqlite3.", "")) == []


def test_a_backend_error_outside_raises_is_not_a_contract() -> None:
    text = '"""Talks to sqlite3.connect and may see an OSError.\n\nReturns:\n    x\n"""\n'
    assert backend_errors_in_contracts(text) == []


@pytest.mark.parametrize(
    ("checker", "source", "expected"),
    [
        (terminal_use, "print('x')\nimport sys\nsys.exit(1)\nsys.stdin.read()", 3),
        (clock_reads, "datetime.now()\ndate.today()\ntime.time()\ntime.monotonic()", 3),
        (mutable_dataclasses, "@dataclass\nclass A: ...\n@dataclass(frozen=True)\nclass B: ...", 1),
        (abstract_bases, "class A(ABC): ...\nclass B(typing.Protocol): ...\nclass C: ...", 2),
    ],
)
def test_each_checker_finds_its_rule_broken(
    checker: Callable[[str], list[str]], source: str, expected: int
) -> None:
    assert len(checker(source)) == expected


# --- the package keeps the rules ---------------------------------------------


def test_storage_contracts_name_only_user_errors() -> None:
    found = {
        str(p.relative_to(SRC)): backend_errors_in_contracts(p.read_text())
        for p in modules("storage")
    }
    assert {name: lines for name, lines in found.items() if lines} == {}


def test_the_service_uses_neither_sqlite_nor_the_operating_system() -> None:
    service_modules = modules("service")
    assert service_modules  # the package exists, so the loop below checks something
    for path in service_modules:
        assert imported_modules(path.read_text()) & {"sqlite3", "os"} == set(), path.name


def test_only_the_command_line_touches_the_terminal() -> None:
    outside = [p for p in modules() if "cli" not in p.relative_to(SRC).parts]
    found = {str(p.relative_to(SRC)): terminal_use(p.read_text()) for p in outside}
    assert {name: uses for name, uses in found.items() if uses} == {}


def test_only_the_command_line_reads_the_clock() -> None:
    outside = [p for p in modules() if "cli" not in p.relative_to(SRC).parts]
    found = {str(p.relative_to(SRC)): clock_reads(p.read_text()) for p in outside}
    assert {name: reads for name, reads in found.items() if reads} == {}


def test_domain_dataclasses_are_frozen() -> None:
    found = {str(p.relative_to(SRC)): mutable_dataclasses(p.read_text()) for p in modules("domain")}
    assert {name: classes for name, classes in found.items() if classes} == {}


def test_there_are_no_abstract_bases_or_protocols() -> None:
    found = {str(p.relative_to(SRC)): abstract_bases(p.read_text()) for p in modules()}
    assert {name: classes for name, classes in found.items() if classes} == {}


def test_migrations_only_add_and_match_the_schema_version() -> None:
    from tq.storage import schema

    assert len(schema._MIGRATIONS) == schema.SCHEMA_VERSION - 1
    for step in schema._MIGRATIONS:
        for statement in step:
            words = statement.split()
            adds_column = words[:2] == ["ALTER", "TABLE"] and words[3:5] == ["ADD", "COLUMN"]
            assert adds_column or words[0] == "CREATE", statement


# --- the storage boundary translates (ADR-16 rule 3) -------------------------


def is_one_translation_block(method: ast.FunctionDef) -> bool:
    """True when the method body is exactly one ``with reported_as_tq_errors(...)`` block."""
    body = method.body[1:] if ast.get_docstring(method) is not None else list(method.body)
    # __init__ may keep its arguments and build plain attributes outside the block
    if method.name == "__init__":
        body = [s for s in body if not isinstance(s, ast.Assign)]
    only = body[0] if len(body) == 1 else None
    return isinstance(only, ast.With) and "reported_as_tq_errors" in ast.unparse(only.items[0])


def untranslated_store_methods(source: str) -> list[str]:
    """Public ``TaskStore`` and ``TaskChanges`` methods (except ``close``, and the constructor
    of ``TaskChanges``, which only keeps its arguments) not made of one translation block."""
    found = []
    for node in ast.walk(tree(source)):
        if not (isinstance(node, ast.ClassDef) and node.name in ("TaskStore", "TaskChanges")):
            continue
        for method in node.body:
            if not isinstance(method, ast.FunctionDef) or method.name == "close":
                continue
            if method.name.startswith("_") and method.name != "__init__":
                continue
            if method.name == "__init__" and node.name == "TaskChanges":
                continue
            if not is_one_translation_block(method):
                found.append(method.name)
    return found


def storage_names_imported(source: str) -> dict[str, set[str]]:
    found: dict[str, set[str]] = {}
    for node in ast.walk(tree(source)):
        if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("tq.storage"):
            found.setdefault(node.module or "", set()).update(a.name for a in node.names)
    return found


def test_an_untranslated_store_method_is_found() -> None:
    sample = "\n".join(
        [
            "class TaskStore:",
            "    def __init__(self, p):",
            "        self._p = p",
            "        with reported_as_tq_errors(p):",
            "            pass",
            "    def add(self):",
            "        '''Doc.'''",
            "        with reported_as_tq_errors(p):",
            "            pass",
            "    def all_tasks(self):",
            "        return 1",
            "    def remove(self):",
            "        rows = read()",
            "        with reported_as_tq_errors(p):",
            "            pass",
            "    def close(self):",
            "        pass",
        ]
    )
    assert untranslated_store_methods(sample) == ["all_tasks", "remove"]


def test_an_untranslated_state_change_is_found() -> None:
    sample = "\n".join(
        [
            "class TaskChanges:",
            "    def __init__(self, connection, p):",
            "        self._connection = connection",
            "    def complete(self, ids):",
            "        '''Doc.'''",
            "        with reported_as_tq_errors(p):",
            "            pass",
            "    def remove(self, ids):",
            "        rows = read()",
            "        with reported_as_tq_errors(p):",
            "            pass",
            "    def restore(self, ids):",
            "        return 1",
            "    def purge(self, ids):",
            "        self._connection.execute('x')",
            "        with reported_as_tq_errors(p):",
            "            pass",
            "    def _helper(self):",
            "        return 2",
        ]
    )
    assert untranslated_store_methods(sample) == ["remove", "restore", "purge"]


def test_every_public_store_method_translates_its_failures() -> None:
    assert untranslated_store_methods((SRC / "storage" / "task_store.py").read_text()) == []


def test_every_state_change_translates_its_failures() -> None:
    source = (SRC / "storage" / "task_changes.py").read_text()
    assert "class TaskChanges" in source
    assert untranslated_store_methods(source) == []


def test_the_service_reaches_storage_only_through_its_boundary() -> None:
    imported = {p.name: storage_names_imported(p.read_text()) for p in modules("service")}
    assert imported == {
        "__init__.py": {},
        "due_text.py": {},
        "opening.py": {
            "tq.storage.paths": {"database_path"},
            "tq.storage.task_store": {"TaskStore"},
        },
        "tasks.py": {"tq.storage.task_store": {"TaskStore"}},
    }


# --- markers re-export nothing; TaskChanges.__init__ only keeps its arguments --


def imports_in_marker(source: str) -> list[str]:
    """Import statements in a module body (a layer marker holds only a docstring)."""
    return [
        ast.unparse(node)
        for node in tree(source).body
        if isinstance(node, ast.Import | ast.ImportFrom)
    ]


def not_plain_attribute_stores(source: str) -> list[str]:
    """Statements of ``TaskChanges.__init__`` (docstring excluded) that are not ``self.x = name``.

    ADR-16 rule 3: the constructor is exempt from the translation block only because it
    runs no storage call, so it may do nothing but keep its arguments.
    """
    found = []
    for node in ast.walk(tree(source)):
        if not (isinstance(node, ast.ClassDef) and node.name == "TaskChanges"):
            continue
        for method in node.body:
            if not (isinstance(method, ast.FunctionDef) and method.name == "__init__"):
                continue
            for stmt in method.body:
                if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
                    continue  # the docstring
                plain = (
                    isinstance(stmt, ast.Assign)
                    and len(stmt.targets) == 1
                    and isinstance(stmt.targets[0], ast.Attribute)
                    and isinstance(stmt.targets[0].value, ast.Name)
                    and stmt.targets[0].value.id == "self"
                    and isinstance(stmt.value, ast.Name)
                )
                if not plain:
                    found.append(ast.unparse(stmt))
    return found


def test_a_marker_that_re_exports_is_found() -> None:
    sample = '"""Marker."""\nfrom tq.service.tasks import TaskService\n'
    assert imports_in_marker(sample) == ["from tq.service.tasks import TaskService"]
    assert imports_in_marker('"""Marker."""\n') == []


@pytest.mark.parametrize("layer", ["domain", "storage", "service"])
def test_a_layer_marker_re_exports_nothing(layer: str) -> None:
    path = SRC / layer / "__init__.py"
    assert imports_in_marker(path.read_text()) == []
    assert ast.get_docstring(tree(path.read_text())) is not None


def test_a_constructor_that_does_work_is_found() -> None:
    sample = "\n".join(
        [
            "class TaskChanges:",
            "    def __init__(self, connection, p):",
            "        '''Doc.'''",
            "        self._connection = connection",
            "        self._x = connection.execute('select 1')",
        ]
    )
    assert not_plain_attribute_stores(sample) == ["self._x = connection.execute('select 1')"]


def test_the_state_changes_constructor_only_keeps_its_arguments() -> None:
    source = (SRC / "storage" / "task_changes.py").read_text()
    assert "def __init__" in source
    assert not_plain_attribute_stores(source) == []
