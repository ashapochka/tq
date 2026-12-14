"""Fitness tests for design rules that the import tests in ``test_architecture.py`` cannot see.

Each rule is a checker over source text or the syntax tree, tested first on a small
sample that breaks it (so the check can fail), then on the real package. The rules
come from ``.claude/rules/architecture.md``, ``storage.md`` and ADR-16.
"""

import ast
import json
import os
import re
import subprocess
import sys
import tomllib
from collections.abc import Callable, Iterable
from pathlib import Path

import pytest

from support.clock_reads import clock_reads

SRC = Path(__file__).resolve().parents[3] / "src" / "tq"
BACKEND_ERROR = re.compile(r"\bsqlite3\.|\bOSError\b|\bPermissionError\b")
SECTION = re.compile(r"^\s*(Args|Returns|Raises|Yields|Attributes|Examples?|Note):\s*$")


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


def test_a_python_clock_read_an_object_clock_read_and_an_sql_clock_read_are_each_found() -> None:
    sample = "time.time()\ndate.today()\ndb.execute(\"SELECT datetime('now')\")\n"
    assert len(clock_reads(sample)) == 3


@pytest.mark.parametrize("name", ["now", "utcnow", "today"])
def test_a_clock_method_on_any_object_is_found_by_its_name(name: str) -> None:
    assert clock_reads(f"x = moment.{name}()") == [name]


@pytest.mark.parametrize("name", ["time", "time_ns", "localtime", "gmtime", "ctime", "strftime"])
def test_a_clock_function_of_the_time_module_is_found_by_its_name(name: str) -> None:
    assert clock_reads(f"x = time.{name}()") == [name]


@pytest.mark.parametrize(
    "sql",
    ["SELECT 'now'", "SELECT CURRENT_TIMESTAMP", "SELECT CURRENT_DATE", "SELECT CURRENT_TIME"],
)
def test_an_sql_string_that_reads_the_clock_is_found(sql: str) -> None:
    assert len(clock_reads(f'c.execute("{sql}")')) == 1


@pytest.mark.parametrize(
    "source",
    [
        "x = moment.strftime('%H:%M')",
        "time.sleep(1)",
        "time.monotonic()",
        "c.execute('SELECT 1')",
        "x = 'it is now'",
    ],
)
def test_code_that_does_not_read_the_wall_clock_is_not_found(source: str) -> None:
    assert clock_reads(source) == []


# --- the layers below the command line name no command and no option (ADR-16) ----

OPTION = re.compile(r"(?<![\w-])--[a-z]|(?<![\w-])-[a-z]\b|(?<![\w-])--(?![\w-])")


@pytest.mark.parametrize("text", ["--", "write -- after", "(--)", "use '--'.", "a --, b"])
def test_the_option_pattern_finds_a_bare_double_dash(text: str) -> None:
    assert OPTION.search(text)


@pytest.mark.parametrize("text", ["a---b", "x--y", "plain words"])
def test_the_option_pattern_ignores_a_dash_run_inside_a_word(text: str) -> None:
    assert OPTION.search(text) is None


def command_names() -> list[str]:
    from tq import cli

    return sorted(cli._COMMANDS)


def docstring_nodes(module: ast.Module) -> set[int]:
    """The ids of the string nodes that are docstrings."""
    found: set[int] = set()
    for node in ast.walk(module):
        if isinstance(node, ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef):
            first = node.body[0] if node.body else None
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                found.add(id(first.value))
    return found


def message_texts(source: str) -> list[str]:
    """Every string in the code that is not a docstring. An f-string is one text whose
    placeholders are written ``{expression}``, so ``{settings.command}`` stays visible."""
    module = tree(source)
    skip = docstring_nodes(module)
    texts: list[str] = []
    for node in ast.walk(module):
        if isinstance(node, ast.JoinedStr):
            skip |= {id(part) for part in ast.walk(node) if isinstance(part, ast.Constant)}
            parts = [
                part.value
                if isinstance(part, ast.Constant)
                else "{" + ast.unparse(part.value) + "}"
                for part in node.values
                if isinstance(part, ast.Constant | ast.FormattedValue)
            ]
            texts.append("".join(str(part) for part in parts))
    for node in ast.walk(module):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skip:
            texts.append(node.value)
    return texts


def command_line_texts(source: str, commands: list[str]) -> list[str]:
    """Strings that name a command (a placeholder ending in ``command``, or ``tq``, then a
    command) or contain an option."""
    names = "|".join(commands)
    named = re.compile(r"(?:\{[\w.]*(?:command|COMMAND_NAME)\}|(?<![\w-])tq) (" + names + r")\b")
    return [text for text in message_texts(source) if named.search(text) or OPTION.search(text)]


TASK_IN_BIN_BEFORE = '''
class TaskInBinError(TqError):
    """Say `tq restore` and --due here: a docstring is not a message."""
    def __init__(self, ids):
        super().__init__(f"Task #{task_id} is in the bin; restore it first with: "
                         f"{COMMAND_NAME} restore {task_id}")
'''

DEFAULT_TIME_BEFORE = """
def f():
    raise DueTimeError(
        "Today at 09:00 has already passed. Give a time, for example: --due today 17:00."
    )
"""

NEWER_VERSION_STORAGE_MESSAGE = """
def f(found):
    raise DatabaseError(
        f"This database was made by a newer version of {COMMAND_NAME} (schema {found})"
    )
"""

TOO_FAR_MESSAGE = """
def f(shown):
    raise DueTooFarError(
        f"{shown!r} is too far in the future; {COMMAND_NAME} accepts due times before 31 Dec 9999."
    )
"""


def test_a_command_named_in_a_message_is_found() -> None:
    found = command_line_texts(TASK_IN_BIN_BEFORE, command_names())
    assert found == [
        "Task #{task_id} is in the bin; restore it first with: {COMMAND_NAME} restore {task_id}"
    ]


@pytest.mark.parametrize(
    "placeholder", ["{command}", "{settings.command}", "{self._settings.command}"]
)
def test_a_configured_command_name_before_a_command_is_found(placeholder: str) -> None:
    text = f"restore it first with: {placeholder} restore {{task_id}}"
    source = f"def f(task_id):\n    raise TqError(f'{text}')\n"
    assert command_line_texts(source, command_names()) == [text]


def test_a_placeholder_not_ending_in_command_is_not_a_command_name() -> None:
    source = "def f(x):\n    raise TqError(f'{x.commanded} restore')\n"
    assert command_line_texts(source, command_names()) == []


def test_an_option_in_a_message_is_found() -> None:
    found = command_line_texts(DEFAULT_TIME_BEFORE, command_names())
    assert found == [
        "Today at 09:00 has already passed. Give a time, for example: --due today 17:00."
    ]


TITLE_FIRST_BEFORE = """
def f():
    raise UnrecognizedDueError(
        "If the rest is your title, put the title first, or write -- after the due time."
    )
"""

LITERAL_COMMAND_MESSAGE = """
def f(ids):
    raise TaskInBinError("Task #3 is in the bin; restore it first with: tq restore 3")
"""

NAMES_THE_PROGRAM_LITERALLY = """
def f():
    raise DatabaseError("This database was made by a newer version of tq (schema 9).")
"""

DASHES_INSIDE_WORDS = """
def f():
    raise DueTimeError("A range such as 9--5, a dash-- or a long--word is not a due time.")
"""


def test_a_bare_double_dash_in_a_message_is_found() -> None:
    found = command_line_texts(TITLE_FIRST_BEFORE, command_names())
    assert found == [
        "If the rest is your title, put the title first, or write -- after the due time."
    ]


@pytest.mark.parametrize(
    "text",
    [
        "write -- before the words",
        "write --",
        "after the due time --.",
        "after the due time --, then",
        "-- first",
    ],
)
def test_a_bare_double_dash_is_found_wherever_it_stands(text: str) -> None:
    source = f"def f():\n    raise TqError({text!r})\n"
    assert command_line_texts(source, command_names()) == [text]


def test_the_program_name_written_literally_before_a_command_is_found() -> None:
    found = command_line_texts(LITERAL_COMMAND_MESSAGE, command_names())
    assert found == ["Task #3 is in the bin; restore it first with: tq restore 3"]


@pytest.mark.parametrize("command", ["add", "done", "list", "restore", "rm", "when"])
def test_every_command_after_the_literal_program_name_is_found(command: str) -> None:
    source = f"def f():\n    raise TqError('run tq {command} first')\n"
    assert command_line_texts(source, command_names()) == [f"run tq {command} first"]


def test_a_literal_program_name_not_followed_by_a_command_is_not_found() -> None:
    assert command_line_texts(NAMES_THE_PROGRAM_LITERALLY, command_names()) == []
    source = "def f():\n    raise TqError('the tq listing and tq accepts it')\n"
    assert command_line_texts(source, command_names()) == []


def test_dashes_inside_words_are_not_a_bare_double_dash() -> None:
    assert command_line_texts(DASHES_INSIDE_WORDS, command_names()) == []


def test_a_message_that_names_the_program_is_not_found() -> None:
    assert command_line_texts(NEWER_VERSION_STORAGE_MESSAGE, command_names()) == []
    assert command_line_texts(TOO_FAR_MESSAGE, command_names()) == []


def test_every_command_of_the_program_is_a_command_name() -> None:
    assert command_names() == [
        "add",
        "calendar",
        "done",
        "dup",
        "list",
        "purge",
        "restore",
        "rm",
        "undo",
        "watch",
        "when",
    ]


def test_the_layers_below_the_command_line_name_no_command_and_no_option() -> None:
    commands = command_names()
    found = {
        str(path.relative_to(SRC)): command_line_texts(path.read_text(), commands)
        for layer in ("domain", "service", "storage")
        for path in modules(layer)
    }
    assert {name: texts for name, texts in found.items() if texts} == {}


# --- ordinary commands do no version lookup (QS-06, RK-01) -------------------

PROBE = """
import io, sys
from datetime import datetime, timezone
from tq import cli
from tq.storage.configuration import ConfigurationFile

settings = ConfigurationFile().read()
code = cli.main(sys.argv[1:], io.StringIO(""), datetime.now(timezone.utc), settings)
print(code, "importlib.metadata" in sys.modules)
"""


def run_probe(tmp_path: Path, *argv: str) -> tuple[int, bool]:
    """Run ``cli.main(argv)`` in a fresh interpreter: its exit code, and the reader loaded."""
    env = {**os.environ, "XDG_DATA_HOME": str(tmp_path), "TZ": "UTC"}
    result = subprocess.run(
        [sys.executable, "-c", PROBE, *argv],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f"probe crashed: {result.stderr}"
    code, loaded = result.stdout.split()[-2:]
    return int(code), loaded == "True"


def test_a_bare_interpreter_has_not_loaded_the_reader_before_tq_runs(tmp_path: Path) -> None:
    """Control: nothing outside ``tq`` (a ``.pth`` file, the coverage hook) loads it."""
    env = {**os.environ, "XDG_DATA_HOME": str(tmp_path), "TZ": "UTC"}
    code = "import sys; print('importlib.metadata' in sys.modules)"
    result = subprocess.run(
        [sys.executable, "-c", code], env=env, capture_output=True, text=True, check=False
    )
    assert result.stdout.strip() == "False"


@pytest.mark.parametrize("argv", [["list"], ["add", "buy milk"], ["when", "+1h"], ["--version"]])
def test_no_command_loads_the_package_metadata_reader(argv: list[str], tmp_path: Path) -> None:
    code, loaded = run_probe(tmp_path, *argv)
    assert code == 0
    assert not loaded, f"tq {argv[0]} imported importlib.metadata: the version is configured"


# --- no command pays for the notification code (FT-5, QS-06) -----------------------

HEAVY_PROBE = """
import io, json, sys
from datetime import datetime, timezone
BEFORE
from tq import cli
from tq.storage.configuration import ConfigurationFile

settings = ConfigurationFile().read()
code = cli.main(sys.argv[1:], io.StringIO(""), datetime.now(timezone.utc), settings)
heavy = [name for name in sys.modules if name == "subprocess" or name.startswith("xml.etree")]
print(json.dumps([code, sorted(heavy)]))
"""


def heavy_modules_loaded(
    tmp_path: Path, argv: list[str], before: str = ""
) -> tuple[int, list[str]]:
    """Run ``cli.main(argv)`` in a fresh interpreter: its code, and the ``subprocess`` and
    ``xml.etree`` modules loaded afterwards. ``before`` is code run first (a breaking sample)."""
    env = {**os.environ, "XDG_DATA_HOME": str(tmp_path), "TZ": "UTC"}
    result = subprocess.run(
        [sys.executable, "-c", HEAVY_PROBE.replace("BEFORE", before), *argv],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    code, heavy = json.loads(result.stdout.strip().splitlines()[-1])
    return code, heavy


def test_a_bare_interpreter_has_loaded_neither_subprocess_nor_the_xml_reader(
    tmp_path: Path,
) -> None:
    """Control: nothing outside ``tq`` (a ``.pth`` file, the coverage hook) loads them."""
    assert heavy_modules_loaded(tmp_path, ["--version"]) == (0, [])


@pytest.mark.parametrize("before", ["import subprocess", "import xml.etree.ElementTree"])
def test_a_load_of_subprocess_or_the_xml_reader_is_found(before: str, tmp_path: Path) -> None:
    code, heavy = heavy_modules_loaded(tmp_path, ["--version"], before)
    assert code == 0
    assert heavy != []


@pytest.mark.parametrize(
    "argv",
    [["list"], ["add", "buy milk"], ["when", "+1h"], ["--version"], ["watch", "--once"]],
)
def test_no_command_loads_subprocess_or_the_xml_reader(argv: list[str], tmp_path: Path) -> None:
    code, heavy = heavy_modules_loaded(tmp_path, argv)
    assert code == 0
    assert heavy == [], f"tq {argv[0]} loaded {heavy}: only --toast needs them"


# --- subprocess is imported in one module (FT-1) ---------------------------------


def subprocess_imports(source: str) -> list[str]:
    """The imports of ``subprocess``, wherever they stand in the module."""
    found: list[str] = []
    for node in ast.walk(tree(source)):
        if isinstance(node, ast.Import):
            found += [a.name for a in node.names if a.name.split(".")[0] == "subprocess"]
        elif isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == "subprocess":
            found.append(node.module or "")
    return found


@pytest.mark.parametrize(
    "source",
    [
        "import subprocess",
        "import os, subprocess as sp",
        "from subprocess import run",
        "def f():\n    import subprocess\n    return subprocess.run(['x'])",
    ],
)
def test_an_import_of_subprocess_is_found(source: str) -> None:
    assert subprocess_imports(source) != []


@pytest.mark.parametrize(
    "source",
    ["import os", "from tq.storage.desktop import WindowsToast", "subprocess = 1"],
)
def test_code_that_does_not_import_subprocess_is_not_found(source: str) -> None:
    assert subprocess_imports(source) == []


def test_only_the_notification_module_imports_subprocess() -> None:
    desktop = SRC / "storage" / "desktop.py"
    assert desktop.exists()
    found = {
        str(p.relative_to(SRC)): subprocess_imports(p.read_text())
        for p in modules()
        if p != desktop
    }
    assert {name: imports for name, imports in found.items() if imports} == {}


SHARED_CLI_MODULES = {
    "exits",
    "parsers",
    "capture_parsers",
    "prompts",
    "command_parser",
    "trace_output",
}


def cli_imports(source: str) -> set[str]:
    """The ``tq.cli`` modules a source imports, by their short name."""
    found: set[str] = set()
    for node in ast.walk(tree(source)):
        if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            parts = node.module.split(".")
            if parts[:2] == ["tq", "cli"]:
                if len(parts) > 2:
                    found.add(parts[2])
                else:
                    found |= {alias.name for alias in node.names}
        elif isinstance(node, ast.Import):
            for alias in node.names:
                parts = alias.name.split(".")
                if parts[:2] == ["tq", "cli"] and len(parts) > 2:
                    found.add(parts[2])
    return found


@pytest.mark.parametrize(
    "sample",
    [
        "from tq.cli.purge import format_erased\n",
        "from tq.cli import purge\n",
        "import tq.cli.purge\n",
    ],
)
def test_an_import_of_another_command_module_is_found(sample: str) -> None:
    assert cli_imports(sample) - SHARED_CLI_MODULES == {"purge"}


def test_a_command_module_imports_only_the_shared_cli_modules() -> None:
    """ADR-25 rule 2: a command's module never imports another command's."""
    command_modules = sorted(
        p.stem
        for p in (SRC / "cli").glob("*.py")
        if p.stem != "__init__" and p.stem not in SHARED_CLI_MODULES
    )
    assert command_modules
    found = {
        name: sorted(cli_imports((SRC / "cli" / f"{name}.py").read_text()) - SHARED_CLI_MODULES)
        for name in command_modules
    }
    assert {name: bad for name, bad in found.items() if bad} == {}


# --- a typed value is quoted only through quoted() (program-help) -------------------

QUOTE_FREE_NAMES = {"program", "_APP_ID"}


def hand_made_quotes(source: str) -> list[str]:
    """Places that quote a value without ``quoted()``: an ``!r`` conversion, a ``repr(`` call,
    or an interpolation between two single quotes of an f-string (``program`` and ``_APP_ID``
    excepted, see ``QUOTE_FREE_NAMES``)."""
    found = []
    for node in ast.walk(tree(source)):
        if isinstance(node, ast.FormattedValue) and node.conversion == ord("r"):
            found.append(f"!r:{node.lineno}")
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id == "repr":
                found.append(f"repr:{node.lineno}")
        elif isinstance(node, ast.JoinedStr):
            found += between_single_quotes(node)
    return found


def between_single_quotes(node: ast.JoinedStr) -> list[str]:
    """The interpolations of an f-string that stand directly between ``'`` and ``'``."""
    found = []
    parts = node.values
    for before, part, after in zip(parts, parts[1:], parts[2:], strict=False):
        if not (
            isinstance(part, ast.FormattedValue)
            and isinstance(before, ast.Constant)
            and isinstance(after, ast.Constant)
        ):
            continue
        if not (str(before.value).endswith("'") and str(after.value).startswith("'")):
            continue
        if isinstance(part.value, ast.Name) and part.value.id in QUOTE_FREE_NAMES:
            continue
        found.append(f"'{{}}':{part.lineno}")
    return found


@pytest.mark.parametrize(
    "source",
    [
        "x = f'{word!r} is bad'",
        "x = repr(word)",
        "x = f\"unknown '{word}' here\"",
        "x = f\"unknown '{word.strip()}' here\"",
    ],
)
def test_a_hand_made_quote_is_found(source: str) -> None:
    assert len(hand_made_quotes(source)) == 1


@pytest.mark.parametrize(
    "source",
    [
        "x = f'{quoted(word)} is bad'",
        "x = f\"Try '{program} --help'\"",
        "x = f\"in '{_APP_ID}' here\"",
        'x = f"\'{word}"',
        'x = f"{word}\'"',
        'x = f"{word!s}"',
    ],
)
def test_a_quote_made_through_quoted_or_the_program_name_is_not_found(source: str) -> None:
    assert hand_made_quotes(source) == []


def test_messages_quote_values_only_through_quoted() -> None:
    """program-help, "A typed value in a message is quoted in single quotes": no module but
    ``domain/quoting.py`` quotes a value with ``!r``, ``repr(`` or hand-typed quotes
    (``program`` and ``_APP_ID`` excepted, see ``QUOTE_FREE_NAMES``). String concatenation,
    ``%`` and ``.format``, and quotes not next to a single value are left to review."""
    checked = [p for p in modules() if p.relative_to(SRC).as_posix() != "domain/quoting.py"]
    assert checked  # the walk checks something
    found = {p.relative_to(SRC).as_posix(): hand_made_quotes(p.read_text()) for p in checked}
    assert {name: places for name, places in found.items() if places} == {}


# --- every parser is a CommandParser (program-help) ----------------------------


def plain_parser_calls(source: str) -> list[str]:
    """Uses of ``ArgumentParser`` that make a plain parser: a call through the module name
    (``argparse.ArgumentParser(``), a call of the bare name, and an import of the name from
    ``argparse``."""
    found = []
    for node in ast.walk(tree(source)):
        if isinstance(node, ast.Call):
            func = node.func
            through_module = isinstance(func, ast.Attribute) and func.attr == "ArgumentParser"
            bare = isinstance(func, ast.Name) and func.id == "ArgumentParser"
            if through_module or bare:
                found.append(f"ArgumentParser:{node.lineno}")
        elif isinstance(node, ast.ImportFrom) and node.module == "argparse" and node.level == 0:
            found += [f"import:{node.lineno}" for a in node.names if a.name == "ArgumentParser"]
    return found


@pytest.mark.parametrize(
    "source",
    [
        "import argparse\np = argparse.ArgumentParser(prog='x')",
        "import argparse\ndef f():\n    return argparse.ArgumentParser()",
        "import argparse as ap\np = ap.ArgumentParser()",
        "from argparse import ArgumentParser",
        "from argparse import Namespace, ArgumentParser",
        "p = ArgumentParser(prog='x')",
    ],
)
def test_a_plain_argument_parser_is_found(source: str) -> None:
    assert len(plain_parser_calls(source)) == 1


@pytest.mark.parametrize(
    "source",
    [
        "p = CommandParser(prog='x')",
        "import argparse\nclass P(argparse.ArgumentParser):\n    pass",
        "import argparse\nx = argparse.Namespace()",
        "from argparse import Namespace",
    ],
)
def test_a_command_parser_is_not_a_plain_argument_parser(source: str) -> None:
    assert plain_parser_calls(source) == []


def test_every_parser_is_a_command_parser() -> None:
    """program-help: only ``cli/command_parser.py`` makes an ``argparse.ArgumentParser``,
    imports its name from ``argparse`` or calls it by the bare name."""
    checked = [p for p in modules() if p.relative_to(SRC).as_posix() != "cli/command_parser.py"]
    assert checked
    found = {p.relative_to(SRC).as_posix(): plain_parser_calls(p.read_text()) for p in checked}
    assert {name: places for name, places in found.items() if places} == {}


# --- a read transaction writes nothing (.claude/rules/storage.md) ----------------

WRITING_SQL = re.compile(r"^\s*(INSERT|UPDATE|DELETE|REPLACE|CREATE)\b", re.IGNORECASE)


def read_transaction_blocks(source: str) -> list[ast.With]:
    """The ``with`` statements whose items call ``read_transaction``."""
    return [
        node
        for node in ast.walk(tree(source))
        if isinstance(node, ast.With)
        and any(
            isinstance(call, ast.Call)
            and (
                (isinstance(call.func, ast.Name) and call.func.id == "read_transaction")
                or (isinstance(call.func, ast.Attribute) and call.func.attr == "read_transaction")
            )
            for item in node.items
            for call in ast.walk(item.context_expr)
        )
    ]


def writes_in_read_transactions(source: str) -> list[str]:
    """String constants that start a write statement inside a ``with`` whose items call
    ``read_transaction`` (``.claude/rules/storage.md``), as ``"<line>"``. SQL built outside
    the block is left to review."""
    found = []
    for node in read_transaction_blocks(source):
        for statement in node.body:
            found += [
                str(part.lineno)
                for part in ast.walk(statement)
                if isinstance(part, ast.Constant)
                and isinstance(part.value, str)
                and WRITING_SQL.match(part.value)
            ]
    return found


@pytest.mark.parametrize(
    "sql",
    [
        "INSERT INTO t VALUES (1)",
        "  update t SET a = 1",
        "Delete FROM t",
        "REPLACE INTO t",
        "\ncreate TABLE t (a)",
    ],
)
def test_a_write_inside_a_read_transaction_is_found(sql: str) -> None:
    source = f"def f(c):\n    with read_transaction(c):\n        c.execute({sql!r})\n"
    assert writes_in_read_transactions(source) == ["3"]
    attribute = source.replace("read_transaction(c)", "connection.read_transaction(c)")
    assert writes_in_read_transactions(attribute) == ["3"]


@pytest.mark.parametrize(
    "source",
    [
        "def f(c):\n    with read_transaction(c):\n        c.execute('SELECT * FROM tasks')\n",
        "def f(c):\n    with transaction(c):\n        c.execute('DELETE FROM tasks')\n",
        "def f(c):\n    c.execute('DELETE FROM t')\n    with read_transaction(c):\n        pass\n",
    ],
)
def test_a_read_or_a_write_outside_a_read_transaction_is_not_found(source: str) -> None:
    assert writes_in_read_transactions(source) == []


def test_no_write_sql_inside_a_read_transaction_of_storage() -> None:
    """storage.md: a ``with read_transaction`` block of ``src/tq/storage`` holds no write SQL."""
    paths = modules("storage")
    # the rule checks something: erasure.bin_tasks and TaskStore.find today
    assert sum(len(read_transaction_blocks(p.read_text())) for p in paths) >= 2
    found = {
        p.relative_to(SRC).as_posix(): writes_in_read_transactions(p.read_text()) for p in paths
    }
    assert {name: lines for name, lines in found.items() if lines} == {}


# --- the ID commands of the command-first hint match the parsers ------------------


def positional_id_commands() -> set[str]:
    """The commands whose parser has a positional ``ids`` argument with ``nargs`` ``"+"``
    or ``"*"`` (purge takes ``"*"``).

    Each parser is found by name: ``<command>_parser`` in the modules of ``tq.cli``, built
    for the program ``tq``; its ``_actions`` are read.
    """
    import importlib

    from tq import cli

    found: set[str] = set()
    for command in cli._COMMANDS:
        builders = [
            getattr(module, f"{command}_parser")
            for module in (
                importlib.import_module(f"tq.cli.{path.stem}")
                for path in (SRC / "cli").glob("*.py")
                if path.stem != "__init__"
            )
            if hasattr(module, f"{command}_parser")
        ]
        assert builders, f"no {command}_parser in tq.cli"
        parser = builders[0]("tq")
        if any(
            a.dest == "ids" and not a.option_strings and a.nargs in ("+", "*")
            for a in parser._actions
        ):
            found.add(command)
    return found


def test_the_id_commands_are_commands_of_the_dispatch_table() -> None:
    from tq import cli
    from tq.cli import schedule

    assert set(schedule._ID_COMMANDS) | {"dup"} <= set(cli._COMMANDS)


def test_every_command_with_positional_ids_is_an_id_command_of_the_hint() -> None:
    from tq.cli import schedule

    ids_commands = positional_id_commands()
    assert ids_commands  # the walk checks something
    assert ids_commands == set(schedule._ID_COMMANDS)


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
        "calendar_connect.py": {
            "tq.storage.calendar_client_file": {"read_client_file"},
            "tq.storage.calendar_credentials": {
                "Credentials",
                "CredentialsDamagedError",
                "CredentialsStore",
                "credentials_store",
            },
            "tq.storage.calendar_random": {"random_text"},
            "tq.storage.calendar_redirect": {"RedirectListener"},
            "tq.storage.google_calendar": {"GoogleCalendar"},
            "tq.storage.google_http": {"GoogleHttp"},
            "tq.storage.google_oauth": {"AUTHORIZATION_ENDPOINT", "GoogleSignIn"},
        },
        "calendar_disconnect.py": {
            "tq.storage.calendar_credentials": {
                "Credentials",
                "CredentialsStore",
                "credentials_store",
            },
            "tq.storage.google_http": {"GoogleHttp"},
            "tq.storage.google_oauth": {"GoogleSignIn"},
        },
        "calendar_sign_in.py": {"tq.storage.calendar_redirect": {"RedirectListener"}},
        "due_text.py": {},
        "new_task.py": {},
        "opening.py": {
            "tq.storage.environment": {"Environment"},
            "tq.storage.paths": {"database_location", "database_path"},
            "tq.storage.task_store": {"TaskStore"},
        },
        "reminders.py": {
            "tq.storage.desktop": {"WindowsToast"},
            "tq.storage.environment": {"Environment"},
            "tq.storage.failures": {"DatabaseBusyError"},
            "tq.storage.paths": {"database_location"},
            "tq.storage.reminders": {"claim_due_tasks"},
        },
        "settings.py": {"tq.storage.configuration": {"ConfigurationFile"}},
        "state_changes.py": {"tq.storage.task_store": {"TaskStore"}},
        "tasks.py": {"tq.storage.task_store": {"TaskStore"}},
        "time_zone.py": {
            "tq.storage.environment": {"Environment"},
            "tq.storage.zone_database": {"ZoneDatabase"},
        },
        "tracing.py": {
            "tq.storage.environment": {"Environment"},
            "tq.storage.paths": {"data_folder"},
            "tq.storage.trace_file": {
                "TraceNotWrittenError",
                "TraceSettingError",
                "TraceTarget",
                "append_line",
                "new_run_id",
                "trace_target",
            },
        },
    }


# --- only storage reads the process's surroundings (ADR-22 rule 9) -------------

SURROUNDINGS_MODULES = {
    "os",
    "pathlib",
    "zoneinfo",
    "importlib",
    "tomllib",
    "configparser",
    "shutil",
    "glob",
}
SURROUNDINGS_ATTRIBUTES = {"environ", "environb", "getenv"}
EXITS_OS_NAMES = {"devnull", "open", "dup2", "close", "O_WRONLY"}


def surroundings_reads(source: str, may_plumb_output: bool = False) -> list[str]:
    """Imports of modules that read the surroundings, calls of the builtin ``open``, and
    uses of ``environ``, ``environb`` or ``getenv``.

    ``may_plumb_output`` is the one allowance (``tq.cli.exits``): it may import ``os`` and
    use only ``os.devnull``, ``os.open``, ``os.dup2``, ``os.close`` and ``os.O_WRONLY``.
    """
    allowed = {"os"} if may_plumb_output else set()
    imported = imported_modules(source) & SURROUNDINGS_MODULES - allowed
    found = [f"import {name}" for name in sorted(imported)]
    for node in ast.walk(tree(source)):
        if is_builtin_open_call(node):
            found.append("open()")
        elif isinstance(node, ast.ImportFrom) and node.module == "os" and may_plumb_output:
            found.append("from os import")
        elif isinstance(node, ast.Attribute):
            found += attribute_reads(node, may_plumb_output)
    return found


def is_builtin_open_call(node: ast.AST) -> bool:
    """Whether ``node`` is a call of the builtin ``open``."""
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "open"


def attribute_reads(node: ast.Attribute, may_plumb_output: bool) -> list[str]:
    """The reads of the surroundings that the attribute ``node`` makes, if any."""
    if node.attr in SURROUNDINGS_ATTRIBUTES:
        return [f".{node.attr}"]
    uses_os = isinstance(node.value, ast.Name) and node.value.id == "os"
    if may_plumb_output and uses_os and node.attr not in EXITS_OS_NAMES:
        return [f"os.{node.attr}"]
    return []


def bare_astimezone_calls(source: str) -> list[str]:
    """Calls of ``.astimezone()`` with no arguments: the runtime's implicit local zone."""
    return [
        "astimezone()"
        for node in ast.walk(tree(source))
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "astimezone"
        and not node.args
        and not node.keywords
    ]


@pytest.mark.parametrize(
    "source",
    [
        "import os",
        "import os.path",
        "from os import environ",
        "import pathlib",
        "from pathlib import Path",
        "import zoneinfo",
        "from importlib import metadata",
        "import importlib.metadata",
        "import tomllib",
        "import configparser",
        "import shutil",
        "import glob",
        "def f(path):\n    return open(path)",
        "def f(env):\n    return env.environ",
        "def f(m):\n    return m.environb",
        "def f(m):\n    return m.getenv('TZ')",
        "import sys\nx = sys.modules['os'].environ",
    ],
)
def test_a_read_of_the_surroundings_outside_storage_is_found(source: str) -> None:
    assert surroundings_reads(source) != []


@pytest.mark.parametrize(
    "source",
    [
        "import sys\nimport sqlite3\nfrom datetime import datetime",
        "def f(settings):\n    return settings.command",
        "class A:\n    def open(self):\n        return 1\n\ndef f(a):\n    return a.open()",
        "'''Reads os.environ in words only.'''\nx = 'pathlib'",
        "import ostrich",
    ],
)
def test_code_that_reads_no_surroundings_is_not_found(source: str) -> None:
    assert surroundings_reads(source) == []


EXITS_SAMPLE = (
    "import os\n"
    "def f(descriptor):\n"
    "    target = os.open(os.devnull, os.O_WRONLY)\n"
    "    os.dup2(target, descriptor)\n"
)


def test_the_exits_allowance_covers_only_the_output_plumbing() -> None:
    assert surroundings_reads(EXITS_SAMPLE, may_plumb_output=True) == []
    assert surroundings_reads(EXITS_SAMPLE) == ["import os"]


@pytest.mark.parametrize(
    "extra",
    [
        "os.environ",
        "os.getenv('TZ')",
        "os.getcwd()",
        "os.listdir('.')",
        "os.path.exists('x')",
        "os.dup(1)",
        "open('x')",
    ],
)
def test_the_exits_allowance_does_not_cover_other_uses_of_os(extra: str) -> None:
    source = EXITS_SAMPLE + f"    return {extra}\n"
    assert surroundings_reads(source, may_plumb_output=True) != []


def test_the_exits_allowance_does_not_cover_other_imports() -> None:
    assert surroundings_reads("import os\nimport pathlib", may_plumb_output=True) == [
        "import pathlib"
    ]
    assert surroundings_reads("from os import devnull", may_plumb_output=True) == ["from os import"]


def test_no_module_outside_storage_reads_the_surroundings() -> None:
    outside = [p for p in modules() if "storage" not in p.relative_to(SRC).parts]
    assert outside  # the loop below checks something
    found = {}
    for path in outside:
        name = path.relative_to(SRC).as_posix()
        found[name] = surroundings_reads(path.read_text(), may_plumb_output=name == "cli/exits.py")
    assert {name: reads for name, reads in found.items() if reads} == {}


CLI_SAMPLE = "def f(now):\n    return now.astimezone()\n"


def test_a_bare_astimezone_is_found_and_a_zone_argument_is_not() -> None:
    assert bare_astimezone_calls(CLI_SAMPLE) == ["astimezone()"]
    assert bare_astimezone_calls("x = now.astimezone(UTC)") == []
    assert bare_astimezone_calls("x = now.astimezone(tz=zone)") == []
    assert bare_astimezone_calls("x = astimezone()") == []


def test_a_bare_astimezone_is_allowed_only_in_the_domain_and_the_renderer() -> None:
    allowed = [p for p in modules() if p.relative_to(SRC).parts[0] in ("domain", "render")]
    assert allowed  # the allowance names modules that exist
    found = {
        p.relative_to(SRC).as_posix(): bare_astimezone_calls(p.read_text())
        for p in modules()
        if p not in allowed
    }
    assert {name: calls for name, calls in found.items() if calls} == {}


# --- the settings flow (design D12.9, ADR-22) ----------------------------------

CACHES = {"cache", "lru_cache", "cached_property"}


def calls_of(source: str, name: str) -> list[str]:
    """Each call of ``name`` (``name(...)`` or ``x.name(...)``) as ``"module"`` or ``"function"``,
    by where it stands: at the top of the module or the body of a class, or inside a function."""
    found: list[str] = []

    def visit(node: ast.AST, in_function: bool) -> None:
        if isinstance(node, ast.Call):
            callee = node.func
            called = (isinstance(callee, ast.Name) and callee.id == name) or (
                isinstance(callee, ast.Attribute) and callee.attr == name
            )
            if called:
                found.append("function" if in_function else "module")
        inside = in_function or isinstance(
            node, ast.FunctionDef | ast.AsyncFunctionDef | ast.Lambda
        )
        for child in ast.iter_child_nodes(node):
            visit(child, inside)

    visit(tree(source), False)
    return found


def names_of(source: str, name: str) -> list[str]:
    """Every place ``name`` is imported or used as a name or an attribute (not in text)."""
    found = []
    for node in ast.walk(tree(source)):
        if isinstance(node, ast.alias) and node.name.split(".")[-1] == name:
            found.append("import")
        elif isinstance(node, ast.Name) and node.id == name:
            found.append("name")
        elif isinstance(node, ast.ClassDef) and node.name == name:
            found.append("class")
        elif isinstance(node, ast.Attribute) and node.attr == name:
            found.append("attribute")
    return found


def cache_uses(source: str) -> list[str]:
    """Imports of ``functools.cache``, ``lru_cache`` or ``cached_property``, and their use
    through ``functools.``."""
    found = []
    for node in ast.walk(tree(source)):
        if isinstance(node, ast.ImportFrom) and node.module == "functools" and node.level == 0:
            found += [f"from functools import {a.name}" for a in node.names if a.name in CACHES]
        elif (
            isinstance(node, ast.Attribute)
            and node.attr in CACHES
            and isinstance(node.value, ast.Name)
            and node.value.id == "functools"
        ):
            found.append(f"functools.{node.attr}")
    return found


def test_a_load_settings_call_at_module_level_or_in_a_function_is_told_apart() -> None:
    assert calls_of("settings = load_settings()", "load_settings") == ["module"]
    assert calls_of("def f():\n    return service.load_settings()", "load_settings") == ["function"]
    assert calls_of("class A:\n    x = load_settings()", "load_settings") == ["module"]
    assert calls_of("x = load_settings", "load_settings") == []
    assert calls_of("def f():\n    return other()", "load_settings") == []


def test_load_settings_is_called_only_in_a_function_of_the_command_line_package_init() -> None:
    found = {
        p.relative_to(SRC).as_posix(): calls_of(p.read_text(), "load_settings") for p in modules()
    }
    assert found.pop("cli/__init__.py") == ["function"]  # the rule checks something
    assert {name: calls for name, calls in found.items() if calls} == {}


def test_a_name_of_the_configuration_file_class_is_found_wherever_it_stands() -> None:
    assert names_of("from tq.storage.configuration import ConfigurationFile", "ConfigurationFile")
    assert names_of("x = ConfigurationFile()", "ConfigurationFile") == ["name"]
    assert names_of("x = configuration.ConfigurationFile", "ConfigurationFile") == ["attribute"]
    assert names_of("class ConfigurationFile:\n    pass", "ConfigurationFile") == ["class"]
    assert names_of("'''ConfigurationFile in a docstring.'''\nx = 1", "ConfigurationFile") == []


def test_the_configuration_file_class_is_named_only_in_storage_and_the_settings_service() -> None:
    allowed = {"storage/configuration.py", "service/settings.py"}
    found = {
        p.relative_to(SRC).as_posix(): names_of(p.read_text(), "ConfigurationFile")
        for p in modules()
    }
    assert all(found[name] for name in allowed)  # the allowance names modules that use it
    assert {n: uses for n, uses in found.items() if uses and n not in allowed} == {}


@pytest.mark.parametrize(
    "source",
    [
        "from functools import cache",
        "from functools import lru_cache",
        "from functools import cached_property",
        "from functools import wraps, cache",
        "import functools\n@functools.cache\ndef f(): ...",
        "import functools\nx = functools.lru_cache(maxsize=1)",
        "import functools\nclass A:\n    @functools.cached_property\n    def p(self): ...",
    ],
)
def test_a_cache_from_functools_is_found(source: str) -> None:
    assert cache_uses(source) != []


@pytest.mark.parametrize(
    "source",
    ["from functools import wraps", "import functools\nx = functools.partial(f)", "x = cache"],
)
def test_other_uses_of_functools_are_not_a_cache(source: str) -> None:
    assert cache_uses(source) == []


def test_no_module_of_tq_caches_with_functools() -> None:
    found = {p.relative_to(SRC).as_posix(): cache_uses(p.read_text()) for p in modules()}
    assert found  # the loop checks something
    assert {name: uses for name, uses in found.items() if uses} == {}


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


@pytest.mark.parametrize("layer", ["domain", "storage", "service", "render"])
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


# --- only the erasure module deletes rows (ADR-24 rule 8) ----------------------

DELETE_FROM_TASKS = re.compile(r"DELETE\s+FROM\s+tasks", re.IGNORECASE)


def delete_statements(paths: Iterable[Path]) -> list[str]:
    """Each string constant that deletes task rows, as ``"<path relative to src/tq>:<line>"``.

    The parser joins adjacent string literals into one constant, so a statement split over
    several literals is seen (ADR-24). SQL built at run time is not seen.
    """
    found = []
    for path in paths:
        for node in ast.walk(ast.parse(path.read_text())):
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and DELETE_FROM_TASKS.search(node.value)
            ):
                found.append(f"{path.relative_to(SRC).as_posix()}:{node.lineno}")
    return found


def test_a_delete_of_task_rows_is_found_in_every_module(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ADR-24 rule 8: the checker lists each module with a delete line, whatever the case."""
    sample = tmp_path / "tq"
    (sample / "storage").mkdir(parents=True)
    first = sample / "storage" / "a.py"
    second = sample / "b.py"
    clean = sample / "c.py"
    first.write_text('x = 1\nconnection.execute("DELETE FROM tasks WHERE id = 1")\n')
    second.write_text('"delete   from  TASKS"\n')
    clean.write_text('"DELETE FROM other"\n')
    monkeypatch.setitem(globals(), "SRC", sample)
    assert delete_statements([first, second, clean]) == ["storage/a.py:2", "b.py:1"]


def test_a_delete_split_into_adjacent_literals_is_found(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ADR-24 rule 8: adjacent string literals form one statement, on one line or several."""
    one_line = tmp_path / "one.py"
    several = tmp_path / "several.py"
    one_line.write_text('sql = "DELETE FROM " "tasks"\n')
    several.write_text('sql = (\n    "DELETE FROM "\n    "tasks WHERE id = 1"\n)\n')
    monkeypatch.setitem(globals(), "SRC", tmp_path)
    found = delete_statements([one_line, several])
    assert [entry.split(":")[0] for entry in found] == ["one.py", "several.py"]


def test_two_deletes_in_one_module_name_one_module(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ADR-24 rule 8: the modules are counted, not the lines."""
    twice = tmp_path / "twice.py"
    twice.write_text('a = "DELETE FROM tasks"\nb = "DELETE FROM tasks WHERE id = 2"\n')
    monkeypatch.setitem(globals(), "SRC", tmp_path)
    found = delete_statements([twice])
    assert len(found) == 2
    assert {entry.split(":")[0] for entry in found} == {"twice.py"}


def test_only_the_erasure_module_deletes_task_rows() -> None:
    """ADR-24 rule 8: exactly one module deletes rows, ``storage/erasure.py``."""
    found = delete_statements(modules())
    assert {entry.split(":")[0] for entry in found} == {"storage/erasure.py"}


# --- only the reminder claim sets announced_utc (ADR-14 rule 1) -----------------

ANNOUNCED_WRITE = re.compile(r"SET\s+announced_utc|announced_utc\s*=", re.IGNORECASE)
MAY_WRITE_ANNOUNCED = {"storage/reminders.py"}


def announced_writes(paths: Iterable[Path]) -> list[str]:
    """Each string constant that writes ``announced_utc``, as ``"<path>:<line>"``."""
    found = []
    for path in paths:
        for node in ast.walk(ast.parse(path.read_text())):
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and ANNOUNCED_WRITE.search(node.value)
            ):
                found.append(f"{path.relative_to(SRC).as_posix()}:{node.lineno}")
    return found


def test_a_write_of_announced_utc_is_found_and_a_read_is_not(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ADR-14 rule 1: the checker lists a module that sets the mark, not one that reads it."""
    breaking = tmp_path / "other.py"
    equals = tmp_path / "equals.py"
    clean = tmp_path / "clean.py"
    breaking.write_text('sql = "UPDATE tasks SET announced_utc = ?"\n')
    equals.write_text('sql = "announced_utc=1"\n')
    clean.write_text('sql = "SELECT announced_utc FROM tasks WHERE announced_utc IS NULL"\n')
    monkeypatch.setitem(globals(), "SRC", tmp_path)
    assert announced_writes([breaking, equals, clean]) == ["other.py:1", "equals.py:1"]


def test_only_storage_reminders_writes_announced_utc() -> None:
    """ADR-14 rule 1: exactly one module sets the mark, ``storage/reminders.py``.

    It cannot see SQL built from pieces at run time.
    """
    found = announced_writes(modules())
    assert {entry.split(":")[0] for entry in found} == MAY_WRITE_ANNOUNCED


CLEARS_ANNOUNCED = re.compile(r"announced_utc\s*=\s*NULL", re.IGNORECASE)


def announced_writes_outside_their_function(source: str) -> list[str]:
    """Writes of ``announced_utc`` in a function that may not make them.

    A string that sets it to NULL belongs in ``clear_reminded``; any other write belongs in
    ``_claim``. Each wrong one is listed as ``"<function>:<line>"``.
    A write constant outside any function body is listed as ``"<module>:<line>"``.
    """
    found = []
    inside = set()
    parsed = tree(source)
    for function in ast.walk(parsed):
        if not isinstance(function, ast.FunctionDef | ast.AsyncFunctionDef):
            continue
        for node in ast.walk(function):
            inside.add(id(node))
            if not (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and ANNOUNCED_WRITE.search(node.value)
            ):
                continue
            allowed = "clear_reminded" if CLEARS_ANNOUNCED.search(node.value) else "_claim"
            if function.name != allowed:
                found.append(f"{function.name}:{node.lineno}")
    for node in ast.walk(parsed):
        if (
            id(node) not in inside
            and isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and ANNOUNCED_WRITE.search(node.value)
        ):
            found.append(f"<module>:{node.lineno}")
    return found


ANNOUNCED_SAMPLE = """
def clear_reminded(c):
    c.execute("UPDATE tasks SET announced_utc = NULL WHERE id = ?")

def _claim(c):
    c.execute(f"UPDATE tasks SET announced_utc = ? WHERE {_DUE}")

def other(c):
    c.execute("UPDATE tasks SET announced_utc = NULL")
    c.execute("UPDATE tasks SET announced_utc = ?")
    c.execute("SELECT announced_utc FROM tasks")

_RESET = "UPDATE tasks SET announced_utc = NULL"
"""


def test_a_write_of_announced_utc_in_the_wrong_function_is_found() -> None:
    assert announced_writes_outside_their_function(ANNOUNCED_SAMPLE) == [
        "other:9",
        "other:10",
        "<module>:13",
    ]
    wrong_way = ANNOUNCED_SAMPLE.replace("def _claim", "def clear_reminded", 1)
    assert announced_writes_outside_their_function(wrong_way) == [
        "clear_reminded:6",
        "other:9",
        "other:10",
        "<module>:13",
    ]


def test_announced_utc_is_cleared_in_clear_reminded_and_set_in_claim_only() -> None:
    source = (SRC / "storage" / "reminders.py").read_text()
    assert CLEARS_ANNOUNCED.search(source)  # the rule checks something
    assert announced_writes_outside_their_function(source) == []


# --- no inheritance for code reuse (architecture.md, Design judgment) ---------------

ALLOWED_BASES = {"Exception", "TqError", "Enum", "IntEnum"}
# CommandParser overrides error, as argparse documents
ALLOWED_PAIRS = {("CommandParser", "argparse.ArgumentParser")}


def disallowed_bases(sources: Iterable[str]) -> list[str]:
    """``Class(Base)`` pairs whose base is not the error family, ``Enum`` or ``IntEnum``,
    or the pair ``CommandParser(argparse.ArgumentParser)``.

    Rule "no inheritance for code reuse" (``.claude/rules/architecture.md``, Design
    judgment): a base may be ``Exception``, ``TqError`` or a subclass of it defined in the
    same sources, ``Enum`` or ``IntEnum``; the one pair
    ``CommandParser(argparse.ArgumentParser)`` is also allowed.
    """
    trees = [tree(source) for source in sources]
    classes = [n for t in trees for n in ast.walk(t) if isinstance(n, ast.ClassDef)]
    family = set(ALLOWED_BASES)
    for _ in classes:  # each pass adds the subclasses of what is already in the family
        family |= {
            node.name
            for node in classes
            if any(ast.unparse(base).split(".")[-1] in family for base in node.bases)
        }
    found = []
    for node in classes:
        for base in node.bases:
            if (node.name, ast.unparse(base)) in ALLOWED_PAIRS:
                continue
            if ast.unparse(base).split(".")[-1] not in family:
                found.append(f"{node.name}({ast.unparse(base)})")
    return found


def test_a_class_that_inherits_for_reuse_is_found() -> None:
    sample = "class A(B): ...\nclass E(TqError): ...\nclass F(E): ...\nclass K(Enum): ...\n"
    assert disallowed_bases([sample]) == ["A(B)"]


def test_a_class_deriving_from_a_non_error_class_of_the_sources_is_found() -> None:
    sample = "class B: ...\nclass A(B): ...\nclass E(Exception): ...\nclass M(IntEnum): ...\n"
    assert disallowed_bases([sample]) == ["A(B)"]


def test_only_command_parser_may_derive_from_argument_parser() -> None:
    allowed = "class CommandParser(argparse.ArgumentParser): ...\n"
    other_class = "class Other(argparse.ArgumentParser): ...\n"
    other_base = "class CommandParser(argparse.Namespace): ...\n"
    assert disallowed_bases([allowed]) == []
    assert disallowed_bases([other_class]) == ["Other(argparse.ArgumentParser)"]
    assert disallowed_bases([other_base]) == ["CommandParser(argparse.Namespace)"]


def test_no_class_of_tq_inherits_for_code_reuse() -> None:
    """The rule "no inheritance for code reuse": only errors and enums have a base, and the
    one pair ``CommandParser(argparse.ArgumentParser)``."""
    assert modules()  # the walk checks something
    assert disallowed_bases(p.read_text() for p in modules()) == []


# --- D9: no runtime or optional dependency (ADR-01, ADR-31 rule 3) -------------------------


def dependency_problems(text: str) -> list[str]:
    """What in a pyproject.toml text gives the product a runtime or optional dependency."""
    project = tomllib.loads(text).get("project", {})
    problems = []
    if project.get("dependencies"):
        problems.append("[project].dependencies is not empty")
    for group, names in project.get("optional-dependencies", {}).items():
        if names:
            problems.append(f"[project].optional-dependencies.{group} is not empty")
    return problems


def test_a_runtime_or_optional_dependency_is_found() -> None:
    assert dependency_problems('[project]\nname = "x"\ndependencies = ["rich"]\n') == [
        "[project].dependencies is not empty"
    ]
    extra = '[project]\ndependencies = []\n[project.optional-dependencies]\nx = ["rich"]\ny = []\n'
    assert dependency_problems(extra) == ["[project].optional-dependencies.x is not empty"]
    assert dependency_problems('[project]\nname = "x"\ndependencies = []\n') == []


def test_the_product_has_no_runtime_or_optional_dependency() -> None:
    text = (SRC.parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    assert dependency_problems(text) == []


# --- the trace costs nothing when it is off, and reads no source (ADR-48, RK-01) ----------

TRACE_PROBE = """
import io, sys
from datetime import datetime, timezone
BEFORE
from tq import cli
from tq.storage.configuration import ConfigurationFile

settings = ConfigurationFile().read()
code = cli.main(sys.argv[1:], io.StringIO(""), datetime.now(timezone.utc), settings)
print(code, "json" in sys.modules, "tq.domain.trace" in sys.modules)
"""
TRACE_VARIABLE = "TQ_TRACE"  # the name config.toml holds; the probe must not read settings


# coverage's ``patch = ["subprocess"]`` starts coverage in a child through these variables
# (its .pth file); coverage imports ``json`` before ``tq`` runs, which would blind a probe
# that asks whether ``json`` was loaded.
COVERAGE_START_VARIABLES = {"COVERAGE_PROCESS_START", "COVERAGE_PROCESS_CONFIG"}


def without_trace_variable() -> dict[str, str]:
    """The environment of this process with no ``TQ_TRACE`` and no coverage start-up."""
    leave_out = COVERAGE_START_VARIABLES | {TRACE_VARIABLE}
    return {k: v for k, v in os.environ.items() if k not in leave_out}


def trace_modules_loaded(
    tmp_path: Path, argv: list[str], trace: str | None = None, before: str = ""
) -> tuple[int, bool, bool]:
    """Run ``cli.main(argv)`` in a fresh interpreter: its code, and whether ``json`` and
    ``tq.domain.trace`` were loaded. ``trace`` is the value of ``TQ_TRACE`` (unset when None)."""
    env = without_trace_variable()
    env |= {
        "XDG_DATA_HOME": str(tmp_path / "data"),
        "XDG_STATE_HOME": str(tmp_path / "state"),
        "TZ": "UTC",
    }
    if trace is not None:
        env[TRACE_VARIABLE] = trace
    result = subprocess.run(
        [sys.executable, "-c", TRACE_PROBE.replace("BEFORE", before), *argv],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f"probe crashed: {result.stderr}"
    code, json_loaded, trace_loaded = result.stdout.split()[-3:]
    return int(code), json_loaded == "True", trace_loaded == "True"


def test_a_bare_interpreter_has_not_loaded_json_before_tq_runs() -> None:
    """Control: nothing outside ``tq`` (a ``.pth`` file, the coverage hook) loads ``json``."""
    result = subprocess.run(
        [sys.executable, "-c", "import sys; print('json' in sys.modules)"],
        env=without_trace_variable(),
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.stdout.strip() == "False"


def test_a_load_of_json_before_the_command_is_found(tmp_path: Path) -> None:
    code, json_loaded, _ = trace_modules_loaded(tmp_path, ["--version"], before="import json")
    assert code == 0
    assert json_loaded


@pytest.mark.parametrize("argv", [["list"], ["watch", "--once"]])
def test_with_tracing_off_no_command_loads_json_or_the_trace_module(
    argv: list[str], tmp_path: Path
) -> None:
    """Boundary guard: nothing loads the formatter before a target exists."""
    code, json_loaded, trace_loaded = trace_modules_loaded(tmp_path, argv)
    assert code == 0
    assert (json_loaded, trace_loaded) == (False, False), f"tq {argv[0]} loaded them with no trace"


@pytest.mark.parametrize("argv", [["list"], ["watch", "--once"]])
def test_with_tracing_on_the_command_loads_the_trace_module_and_json(
    argv: list[str], tmp_path: Path
) -> None:
    """Rules out: a tracer that never loads the formatter (so that the check above is empty)."""
    code, json_loaded, trace_loaded = trace_modules_loaded(
        tmp_path, argv, trace=str(tmp_path / "trace.jsonl")
    )
    assert code == 0
    assert (json_loaded, trace_loaded) == (True, True)


def test_the_trace_names_every_layer_package_of_tq() -> None:
    """Passes (guard): ``_LAYERS`` of the trace's frame cut (ADR-48) is the sub-packages of tq.

    Rules out: a new layer folder that the cut does not know, so its crash frames lose the path.
    """
    from tq.domain.trace import _LAYERS

    packages = {folder.name for folder in SRC.iterdir() if (folder / "__init__.py").is_file()}
    assert set(_LAYERS) == packages


# --- run ids and random bytes come from storage only (ADR-48, ADR-22) -------------------

RANDOM_MODULES = {"secrets", "random", "uuid"}


def random_imports(source: str) -> list[str]:
    """The imports of ``secrets``, ``random`` or ``uuid``, wherever they stand in the module."""
    return sorted(imported_modules(source) & RANDOM_MODULES)


@pytest.mark.parametrize(
    "source",
    [
        "import secrets",
        "from random import choice",
        "import os, uuid",
        "def f():\n    import uuid\n    return uuid.uuid4()",
    ],
)
def test_an_import_of_a_random_module_is_found(source: str) -> None:
    assert random_imports(source) != []


@pytest.mark.parametrize("source", ["import os", "from tq.storage.trace_file import new_run_id"])
def test_code_that_imports_no_random_module_is_not_found(source: str) -> None:
    assert random_imports(source) == []


def test_only_storage_imports_secrets_random_or_uuid() -> None:
    found = {
        str(path.relative_to(SRC)): random_imports(path.read_text())
        for path in modules()
        if path.relative_to(SRC).parts[0] != "storage"
    }
    assert {name: names for name, names in found.items() if names} == {}


# --- the trace reads no source file (ADR-48, D2) ----------------------------------------

SOURCE_READING_NAMES = {
    "extract_tb",
    "extract_stack",
    "format_tb",
    "format_exception",
    "print_exc",
    "linecache",
}


def source_reading_names(source: str) -> list[str]:
    """Names of ``traceback`` or ``linecache`` tools that open source files, wherever used."""
    found: list[str] = []
    for node in ast.walk(tree(source)):
        if isinstance(node, ast.Name) and node.id in SOURCE_READING_NAMES:
            found.append(node.id)
        elif isinstance(node, ast.Attribute) and node.attr in SOURCE_READING_NAMES:
            found.append(node.attr)
        elif isinstance(node, ast.alias) and node.name.split(".")[-1] in SOURCE_READING_NAMES:
            found.append(node.name)
    return found


@pytest.mark.parametrize(
    "source",
    [
        "import linecache",
        "from traceback import extract_tb",
        "import traceback\ntraceback.format_exception(error)",
        "traceback.print_exc()",
        "frames = extract_stack()",
        "text = traceback.format_tb(tb)",
    ],
)
def test_a_name_that_reads_source_files_is_found(source: str) -> None:
    assert source_reading_names(source) != []


@pytest.mark.parametrize(
    "source",
    ["import traceback\nframes = traceback.walk_tb(tb)", "frame = tb.tb_next\nname = f.co_name"],
)
def test_walking_a_traceback_without_reading_source_is_not_found(source: str) -> None:
    assert source_reading_names(source) == []


def test_no_module_of_tq_names_a_tool_that_reads_source_files() -> None:
    found = {
        str(path.relative_to(SRC)): source_reading_names(path.read_text()) for path in modules()
    }
    assert {name: names for name, names in found.items() if names} == {}


# --- the network and the listener stay in their own modules (ADR-47, ADR-49) ------------


def dotted_imports(source: str) -> set[str]:
    """Every module an import names, dotted, wherever the import stands (``from a import b``
    counts ``a`` and ``a.b``)."""
    names: set[str] = set()
    for node in ast.walk(tree(source)):
        if isinstance(node, ast.Import):
            names |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module)
            names |= {f"{node.module}.{alias.name}" for alias in node.names}
    return names


def importers_of(wanted: set[str]) -> dict[str, set[str]]:
    """The modules of ``src/tq`` that import any of ``wanted``, with the names they import."""
    found = {
        str(path.relative_to(SRC)): dotted_imports(path.read_text()) & wanted for path in modules()
    }
    return {name: names for name, names in found.items() if names}


@pytest.mark.parametrize(
    "source",
    [
        "import urllib.request",
        "from urllib import request",
        "from urllib.request import urlopen",
        "def f():\n    import http.client",
        "from http import client",
    ],
)
def test_an_import_of_the_network_modules_is_found(source: str) -> None:
    assert dotted_imports(source) & {"urllib.request", "http.client"}


@pytest.mark.parametrize("source", ["import urllib.parse", "from http import HTTPStatus"])
def test_an_import_of_a_pure_url_module_is_not_a_network_import(source: str) -> None:
    assert not dotted_imports(source) & {"urllib.request", "http.client"}


def test_only_the_google_http_module_imports_http_client() -> None:
    """Passes (guard): rules out a second module that reaches the network (ADR-49 rule 12)."""
    found = importers_of({"http.client"})
    assert set(found) <= {"storage/google_http.py"}


@pytest.mark.parametrize("source", ["import ssl", "from ssl import create_default_context"])
def test_an_import_of_ssl_is_found(source: str) -> None:
    """Rules out a checker that cannot see the import it is meant to limit."""
    assert dotted_imports(source) & {"ssl"}


def test_only_the_google_http_module_imports_ssl() -> None:
    """Rules out a second module that builds a TLS context (ADR-49 rule 12)."""
    assert set(importers_of({"ssl"})) <= {"storage/google_http.py"}


def test_no_module_of_tq_imports_urllib_request() -> None:
    """Rules out ``urllib.request``, google_http included (ADR-47 rule 2)."""
    assert importers_of({"urllib.request"}) == {}


def test_only_the_redirect_module_imports_socket_select_or_selectors() -> None:
    """Passes (guard): rules out a second module that listens or waits on a socket (ADR-49)."""
    found = importers_of({"socket", "select", "selectors"})
    assert set(found) <= {"storage/calendar_redirect.py"}


@pytest.mark.parametrize("source", ["import termios", "from termios import tcflush"])
def test_an_import_of_termios_is_found(source: str) -> None:
    """Rules out a checker that cannot see the import it is meant to limit."""
    assert dotted_imports(source) & {"termios"}


def test_only_the_calendar_command_imports_termios() -> None:
    """Passes (guard): rules out a second module that touches the terminal (ADR-49 rule 3e)."""
    assert set(importers_of({"termios"})) <= {"cli/calendar.py"}


def test_no_module_of_tq_imports_a_server_module() -> None:
    """Passes (guard): rules out ``http.server`` or ``socketserver`` in ``src/tq`` (ADR-49)."""
    assert importers_of({"http.server", "socketserver"}) == {}


@pytest.mark.parametrize(
    "text", ["_create_unverified_context", "CERT_NONE", "check_hostname = False"]
)
def test_no_module_of_tq_switches_certificate_checks_off(text: str) -> None:
    """Passes (guard): rules out a TLS context that does not verify the certificate."""
    found = [str(path.relative_to(SRC)) for path in modules() if text in path.read_text()]
    assert found == []


NETWORK_PROBE = """
import io, sys
from datetime import datetime, timezone
from tq import cli
from tq.storage.configuration import ConfigurationFile

settings = ConfigurationFile().read()
code = cli.main(sys.argv[1:], io.StringIO(""), datetime.now(timezone.utc), settings)
watched = {
    "urllib.request", "http.client", "ssl", "socket", "select", "selectors", "termios", "hashlib"
}
loaded = sorted(n for n in sys.modules if n in watched or n.startswith("tq.storage.google_"))
print(code, ",".join(loaded))
"""


def loaded_after(tmp_path: Path, argv: list[str]) -> list[str]:
    """Run ``cli.main(argv)`` in a fresh interpreter: the network and listener modules loaded."""
    env = without_trace_variable()
    env |= {
        "XDG_DATA_HOME": str(tmp_path / "data"),
        "XDG_STATE_HOME": str(tmp_path / "state"),
        "TZ": "UTC",
    }
    result = subprocess.run(
        [sys.executable, "-c", NETWORK_PROBE, *argv],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f"probe crashed: {result.stderr}"
    code, _, loaded = result.stdout.strip().splitlines()[-1].partition(" ")
    assert code == "0"
    return [name for name in loaded.split(",") if name]


@pytest.mark.parametrize(
    "argv", [pytest.param(["list"], id="list"), pytest.param(["watch", "--once"], id="watch-once")]
)
def test_a_command_without_the_network_loads_no_network_module(
    tmp_path: Path, argv: list[str]
) -> None:
    """Rules out an import of the network modules at the top of a module every command loads."""
    names = [
        n
        for n in loaded_after(tmp_path, argv)
        if n not in {"socket", "select", "selectors", "termios", "hashlib"}
    ]
    assert names == []


@pytest.mark.parametrize(
    "argv", [pytest.param(["list"], id="list"), pytest.param(["watch", "--once"], id="watch-once")]
)
def test_a_command_without_a_terminal_prompt_loads_no_termios(
    tmp_path: Path, argv: list[str]
) -> None:
    """C2: rules out the top-level ``termios`` import every command pays (ADR-49 rule 3e)."""
    assert "termios" not in loaded_after(tmp_path, argv)


@pytest.mark.parametrize(
    "argv", [pytest.param(["list"], id="list"), pytest.param(["watch", "--once"], id="watch-once")]
)
def test_a_command_without_a_sign_in_loads_no_hashlib(tmp_path: Path, argv: list[str]) -> None:
    """QS-06, RK-01: rules out ``render/calendar_text`` importing ``calendar_auth`` (hashlib)."""
    assert "hashlib" not in loaded_after(tmp_path, argv)


@pytest.mark.parametrize(
    "argv", [pytest.param(["list"], id="list"), pytest.param(["watch", "--once"], id="watch-once")]
)
def test_a_command_without_the_listener_loads_no_socket_module(
    tmp_path: Path, argv: list[str]
) -> None:
    """Rules out an import of ``socket``, ``select`` or ``selectors`` that every command pays."""
    names = [n for n in loaded_after(tmp_path, argv) if n in {"socket", "select", "selectors"}]
    assert names == []


# --- the calendar command loads its modules only when it runs (ADR-47 rule 9) ---------

CALENDAR_PROBE = """
import io, sys
from datetime import datetime, timezone
from tq import cli
from tq.storage.configuration import ConfigurationFile

settings = ConfigurationFile().read()
code = cli.main(sys.argv[1:], io.StringIO(""), datetime.now(timezone.utc), settings)
prefixes = ("tq.service.calendar_", "tq.storage.calendar_")
print(code, ",".join(sorted(n for n in sys.modules if n.startswith(prefixes))))
"""
CALENDAR_CLI = SRC / "cli" / "calendar.py"


def calendar_modules_loaded(tmp_path: Path, argv: list[str]) -> list[str]:
    """Run ``cli.main(argv)`` in a fresh interpreter: the calendar service and storage modules
    that are loaded afterwards."""
    env = without_trace_variable()
    env |= {
        "XDG_DATA_HOME": str(tmp_path / "data"),
        "XDG_STATE_HOME": str(tmp_path / "state"),
        "TZ": "UTC",
    }
    result = subprocess.run(
        [sys.executable, "-c", CALENDAR_PROBE, *argv],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f"probe crashed: {result.stderr}"
    return [
        name for name in result.stdout.strip().splitlines()[-1].partition(" ")[2].split(",") if name
    ]


def toplevel_tq_imports(source: str) -> list[str]:
    """The ``tq.service`` and ``tq.storage`` modules that a module imports outside any function."""
    layers = ("tq.service", "tq.storage")
    found: list[str] = []
    for node in tree(source).body:  # the statements outside every function
        if isinstance(node, ast.ImportFrom) and (node.module or "").startswith(layers):
            found.append(node.module or "")
        elif isinstance(node, ast.Import):
            found += [a.name for a in node.names if a.name.startswith(layers)]
    return found


@pytest.mark.parametrize(
    "source",
    [
        pytest.param("from tq.service.calendar_connect import x", id="from-import"),
        pytest.param("import tq.storage.calendar_credentials", id="plain-import"),
    ],
)
def test_a_top_level_import_of_a_service_or_storage_module_is_found(source: str) -> None:
    """Rules out a checker that cannot see the import it is meant to forbid."""
    assert toplevel_tq_imports(source) != []


def test_an_import_inside_a_function_is_not_a_top_level_import() -> None:
    assert toplevel_tq_imports("def f():\n    from tq.service.calendar_connect import x") == []


def test_the_calendar_command_imports_its_service_modules_only_inside_its_handler() -> None:
    """Rules out a service or storage import at the top of ``cli/calendar.py`` (ADR-47 rule 9)."""
    source = CALENDAR_CLI.read_text()
    assert toplevel_tq_imports(source) == []
    assert "tq.service.calendar_connect" in source  # the handler does import them


@pytest.mark.parametrize(
    "argv", [pytest.param(["list"], id="list"), pytest.param(["watch", "--once"], id="watch-once")]
)
def test_a_command_other_than_calendar_loads_no_calendar_module(
    tmp_path: Path, argv: list[str]
) -> None:
    """Rules out a calendar import that every command pays at start-up."""
    assert calendar_modules_loaded(tmp_path, argv) == []


def test_the_calendar_command_does_load_its_modules(tmp_path: Path) -> None:
    """Control: the probe sees a load, so an empty list above means nothing was loaded."""
    loaded = calendar_modules_loaded(tmp_path, ["calendar", "disconnect"])
    assert "tq.service.calendar_disconnect" in loaded
