"""The checked copies of ``src/tq/config.toml`` (design D9, ADR-22 rules 4 and 5).

The configuration file holds the version, the names and the tuning values. Everything
that repeats one of them is checked here: ``pyproject.toml`` takes the version from the
file; the docs keep the names and tuning values as readable literals that must equal the
file; the version is written literally nowhere else; and no string in the source names a
configured value. Each check is a small function over text, tried first on a sample that
must fail, then on the real repository.
"""

import ast
import copy
import re
import subprocess
import sys
import tomllib
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from support.configuration import configured_settings

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "src" / "tq"
CONFIGURATION = SRC / "config.toml"
HATCH_PATH = "src/tq/config.toml"

# Records of the past and generated files: they keep the version they were written with.
VERSION_EXEMPT = (
    "src/tq/config.toml",
    "uv.lock",
    "openspec/changes/archive/",
    "BACKLOG.md",
    "docs/team/",
    "records/team/",
    "qa/LOG.md",
    "qa/DEFECTS.md",
)

NUMBER_WORDS = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]


# --- pyproject.toml takes the version from the configuration file ---------------------


def pyproject_problems(
    pyproject: dict[str, Any], configuration: dict[str, Any], configuration_text: str
) -> list[str]:
    """What is wrong in the way ``pyproject.toml`` names the command and takes the version."""
    problems: list[str] = []
    project = pyproject.get("project", {})
    command = configuration["names"]["command"]
    if project.get("name") != command:
        problems.append(f"project.name is {project.get('name')!r}, not {command!r}")
    if list(project.get("scripts", {})) != [command]:
        problems.append(
            f"project.scripts has {list(project.get('scripts', {}))}, not [{command!r}]"
        )
    if project.get("dynamic") != ["version"]:
        problems.append(f"project.dynamic is {project.get('dynamic')!r}, not ['version']")
    if "version" in project:
        problems.append("project.version is written; the version comes from the file")
    hatch = pyproject.get("tool", {}).get("hatch", {}).get("version", {})
    if hatch.get("path") != HATCH_PATH:
        problems.append(f"tool.hatch.version.path is {hatch.get('path')!r}, not {HATCH_PATH!r}")
    problems += pattern_problems(hatch.get("pattern"), configuration, configuration_text)
    return problems


def pattern_problems(
    pattern: str | None, configuration: dict[str, Any], configuration_text: str
) -> list[str]:
    """Whether hatch's version pattern finds exactly the configured version, once."""
    if pattern is None:
        return ["tool.hatch.version.pattern is missing"]
    found = list(re.finditer(pattern, configuration_text))
    if len(found) != 1:
        return [f"tool.hatch.version.pattern matches {len(found)} times, not once"]
    wanted = configuration["project"]["version"]
    if found[0].group(1) != wanted:
        return [f"tool.hatch.version.pattern finds {found[0].group(1)!r}, not {wanted!r}"]
    return []


SAMPLE_CONFIGURATION_TEXT = '[project]\nversion = "4.5.6"\n\n[names]\ncommand = "xq"\n'
SAMPLE_CONFIGURATION = tomllib.loads(SAMPLE_CONFIGURATION_TEXT)
SAMPLE_PYPROJECT: dict[str, Any] = {
    "project": {"name": "xq", "dynamic": ["version"], "scripts": {"xq": "xq.cli:run"}},
    "tool": {
        "hatch": {
            "version": {
                "path": HATCH_PATH,
                "pattern": '(?m)^version = "(?P<version>[^"]+)"',
            }
        }
    },
}


def broken(change: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
    """A copy of the good sample pyproject, changed by ``change``."""
    sample = copy.deepcopy(SAMPLE_PYPROJECT)
    change(sample)
    return sample


def test_a_pyproject_that_takes_its_version_from_the_file_has_no_problem() -> None:
    problems = pyproject_problems(SAMPLE_PYPROJECT, SAMPLE_CONFIGURATION, SAMPLE_CONFIGURATION_TEXT)
    assert problems == []


@pytest.mark.parametrize(
    "change",
    [
        lambda p: p["project"].update(name="other"),
        lambda p: p["project"].update(scripts={"other": "x:y"}),
        lambda p: p["project"].update(scripts={"xq": "x:y", "other": "x:y"}),
        lambda p: p["project"].update(dynamic=[]),
        lambda p: p["project"].update(dynamic=["version", "readme"]),
        lambda p: p["project"].update(version="4.5.6"),
        lambda p: p["tool"]["hatch"]["version"].update(path="elsewhere.toml"),
        lambda p: p["tool"]["hatch"]["version"].pop("path"),
        lambda p: p["tool"]["hatch"]["version"].pop("pattern"),
        lambda p: p["tool"]["hatch"]["version"].update(pattern='^version = "(no)"'),
        lambda p: p["tool"]["hatch"]["version"].update(pattern=r"(?m)^(\[project\])"),
        lambda p: p["tool"]["hatch"]["version"].update(pattern=r'"([^"]+)"'),
    ],
    ids=[
        "name",
        "script key",
        "two scripts",
        "not dynamic",
        "dynamic with more",
        "static version",
        "path",
        "no path",
        "no pattern",
        "pattern matches nothing",
        "pattern finds another value",
        "pattern matches more than once",
    ],
)
def test_each_way_a_pyproject_can_go_wrong_is_found(
    change: Callable[[dict[str, Any]], None],
) -> None:
    sample = broken(change)
    assert pyproject_problems(sample, SAMPLE_CONFIGURATION, SAMPLE_CONFIGURATION_TEXT) != []


def test_pyproject_takes_the_version_from_the_configuration_file() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text())
    text = CONFIGURATION.read_text()
    assert pyproject_problems(pyproject, tomllib.loads(text), text) == []


# --- mypy checks against the floor of requires-python (design D12.10) ------------------


def requires_python_floor(pyproject: dict[str, Any]) -> str | None:
    """The major.minor of the ``>=`` floor of ``requires-python``, or None when it has none."""
    requires = pyproject.get("project", {}).get("requires-python", "")
    floor = re.fullmatch(r">=(\d+\.\d+)(?:\.\d+)?", requires)
    return None if floor is None else floor.group(1)


NOT_A_FLOOR = "requires-python is not a '>=major.minor' floor"


def mypy_floor_problems(pyproject: dict[str, Any]) -> list[str]:
    """What is wrong when mypy's ``python_version`` is not the floor of ``requires-python``."""
    floor = requires_python_floor(pyproject)
    if floor is None:
        return [NOT_A_FLOOR]
    python_version = pyproject.get("tool", {}).get("mypy", {}).get("python_version")
    if python_version != floor:
        return [f"tool.mypy.python_version is {python_version!r}, not {floor!r}"]
    return []


@pytest.mark.parametrize(
    "pyproject",
    [
        {"project": {"requires-python": ">=3.11"}, "tool": {"mypy": {"python_version": "3.12"}}},
        {"project": {"requires-python": ">=3.11"}, "tool": {"mypy": {}}},
        {"project": {"requires-python": ">=3.11"}},
        {"project": {"requires-python": "~=3.11"}, "tool": {"mypy": {"python_version": "3.11"}}},
        {"project": {}, "tool": {"mypy": {"python_version": "3.11"}}},
    ],
    ids=["other version", "no version", "no mypy table", "not a floor", "no requires-python"],
)
def test_a_mypy_version_that_is_not_the_floor_is_found(pyproject: dict[str, Any]) -> None:
    assert mypy_floor_problems(pyproject) != []


def test_a_mypy_version_equal_to_the_floor_has_no_problem() -> None:
    sample = {
        "project": {"requires-python": ">=3.11"},
        "tool": {"mypy": {"python_version": "3.11"}},
    }
    assert mypy_floor_problems(sample) == []
    patch = {
        "project": {"requires-python": ">=3.11.4"},
        "tool": {"mypy": {"python_version": "3.11"}},
    }
    assert mypy_floor_problems(patch) == []


def test_mypy_checks_against_the_python_floor_of_the_project() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text())
    assert mypy_floor_problems(pyproject) == []


# --- the floor of requires-python is the Python of the gate (ADR-22, B-190) -------------


def running_python_floor_problems(pyproject: dict[str, Any], running: tuple[int, int]) -> list[str]:
    """What is wrong when the floor of ``requires-python`` is not the running Python."""
    floor = requires_python_floor(pyproject)
    if floor is None:
        return [NOT_A_FLOOR]
    version = f"{running[0]}.{running[1]}"
    if floor != version:
        return [f"requires-python floor is {floor!r}, not the running {version!r}"]
    return []


@pytest.mark.parametrize(
    "requires",
    [">=3.11", ">=3.14", "~=3.13", ""],
    ids=["floor below", "floor above", "not a floor", "no requires-python"],
)
def test_a_floor_that_is_not_the_running_python_is_found(requires: str) -> None:
    pyproject = {"project": {"requires-python": requires}}
    assert running_python_floor_problems(pyproject, (3, 13)) != []


@pytest.mark.parametrize("requires", [">=3.13", ">=3.13.2"], ids=["minor", "patch"])
def test_a_floor_equal_to_the_running_python_has_no_problem(requires: str) -> None:
    pyproject = {"project": {"requires-python": requires}}
    assert running_python_floor_problems(pyproject, (3, 13)) == []


def test_the_python_floor_of_the_project_is_the_python_of_the_gate() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text())
    running = (sys.version_info.major, sys.version_info.minor)
    assert running_python_floor_problems(pyproject, running) == []


# --- the version is written literally nowhere else ------------------------------------


def literal_version(text: str, version: str) -> bool:
    """Whether ``version`` stands in ``text`` as a whole token, not inside a longer number."""
    return re.search(rf"(?<![\d.]){re.escape(version)}(?!\.?\d)", text) is not None


def is_exempt(path: str) -> bool:
    """Whether ``path`` is the configuration file or a record of the past."""
    return any(
        path == name or (name.endswith("/") and path.startswith(name)) for name in VERSION_EXEMPT
    )


def tracked_and_new_files() -> list[str]:
    """Every file git lists, plus untracked files that are not ignored."""
    listed: list[str] = []
    for options in (["ls-files"], ["ls-files", "--others", "--exclude-standard"]):
        done = subprocess.run(
            ["git", *options], cwd=ROOT, capture_output=True, text=True, check=True
        )
        listed += done.stdout.splitlines()
    return sorted(set(listed))


def files_with_the_version(version: str) -> list[str]:
    """The listed files, outside the exempt ones, that write ``version`` literally."""
    found = []
    for name in tracked_and_new_files():
        path = ROOT / name
        if is_exempt(name) or not path.is_file():
            continue
        if literal_version(path.read_text(errors="replace"), version):
            found.append(name)
    return found


@pytest.mark.parametrize(
    "text",
    ["7.8.9", "tq 7.8.9", 'version = "7.8.9"', "(7.8.9)", "see 7.8.9.", "7.8.9\n", "v7.8.9"],
)
def test_the_version_as_a_whole_token_is_found(text: str) -> None:
    assert literal_version(text, "7.8.9")


@pytest.mark.parametrize("text", ["17.8.9", "7.8.9.1", "7.8.91", "1.7.8.9", "7.8.99", "tq 7.8", ""])
def test_the_version_inside_a_longer_number_is_not_found(text: str) -> None:
    assert not literal_version(text, "7.8.9")


@pytest.mark.parametrize(
    "path",
    [
        "src/tq/config.toml",
        "uv.lock",
        "openspec/changes/archive/2026-01-01-x/design.md",
        "BACKLOG.md",
        "docs/team/profile.md",
        "qa/LOG.md",
        "qa/DEFECTS.md",
    ],
)
def test_the_configuration_file_and_the_records_of_the_past_are_exempt(path: str) -> None:
    assert is_exempt(path)


@pytest.mark.parametrize(
    "path",
    [
        "README.md",
        "pyproject.toml",
        "qa/scenarios/70-settle.md",
        "openspec/changes/route-external-reads-through-storage/design.md",
        "docs/architecture/risks.md",
        "src/tq/config.toml.bak",
        "docs/teamwork.md",
    ],
)
def test_other_files_are_not_exempt(path: str) -> None:
    assert not is_exempt(path)


def test_the_listing_holds_tracked_and_new_files() -> None:
    listed = tracked_and_new_files()
    assert "pyproject.toml" in listed
    assert "tests/shared/unit/test_configuration_copies.py" in listed  # new, until it is committed


def test_the_version_is_written_literally_in_no_other_file() -> None:
    version = tomllib.loads(CONFIGURATION.read_text())["project"]["version"]
    assert files_with_the_version(version) == []


# --- anchored copies of the names and tuning values -----------------------------------


def busy_timeout_text(seconds: float) -> str:
    """The busy timeout as the spec writes it: a word for one to ten, digits otherwise."""
    whole = int(seconds) if float(seconds).is_integer() else None
    if whole is not None and 1 <= whole <= 10:
        return NUMBER_WORDS[whole - 1]
    return str(whole if whole is not None else seconds)


def copy_of(text: str, pattern: str) -> str | None:
    """The group of ``pattern`` when it is found exactly once in ``text``, else ``None``."""
    found = re.findall(pattern, text)
    return found[0] if len(found) == 1 else None


COPIES: list[tuple[str, str, str]] = [
    (
        "openspec/specs/due-expressions/spec.md",
        r"SHALL use (\d\d:\d\d) local time when a due expression gives a date but no time",
        "default_due_time",
    ),
    ("README.md", r"A date with \*\*no time\*\* gets \*\*(\d\d:\d\d)\*\*", "default_due_time"),
    (
        "openspec/specs/task-completion/spec.md",
        r"SHALL accept up to (\d+) task IDs in one `done` command",
        "max_ids_per_command",
    ),
    (
        "openspec/specs/task-removal/spec.md",
        r"SHALL accept up to (\d+) task IDs in one `rm` or `restore` command",
        "max_ids_per_command",
    ),
    (
        "openspec/specs/failure-reporting/spec.md",
        r"keeps it for longer than (\w+) seconds",
        "busy_timeout_seconds",
    ),
    ("README.md", r"Tasks are kept in `([^`]+)` inside the data location", "database_file"),
    ("README.md", r"under `~/.local/share/([^/`]+)/`", "data_directory"),
]


def configured_text(name: str) -> str:
    """How the copies write the configured value ``name``."""
    settings = configured_settings()
    if name == "default_due_time":
        return settings.default_due_time.strftime("%H:%M")
    if name == "busy_timeout_seconds":
        return busy_timeout_text(settings.busy_timeout_seconds)
    return str(getattr(settings, name))


def test_the_busy_timeout_is_a_word_from_one_to_ten_and_digits_otherwise() -> None:
    assert [busy_timeout_text(n) for n in (1, 5.0, 10)] == ["one", "five", "ten"]
    assert [busy_timeout_text(n) for n in (11, 0.5, 100)] == ["11", "0.5", "100"]


def test_a_pattern_found_once_gives_its_group() -> None:
    assert copy_of("gets **09:00** here", r"gets \*\*(HH:MM|\d\d:\d\d)\*\*") == "09:00"


@pytest.mark.parametrize("text", ["nothing here", "gets 09:00 gets 09:00"])
def test_a_pattern_found_never_or_twice_gives_nothing(text: str) -> None:
    assert copy_of(text, r"gets (\d\d:\d\d)") is None


def test_a_copy_that_differs_from_the_configured_value_is_found() -> None:
    pattern = COPIES[2][1]
    assert copy_of("SHALL accept up to 99 task IDs in one `done` command", pattern) == "99"
    assert copy_of("SHALL accept up to 99 task IDs in one `done` command", pattern) != (
        configured_text("max_ids_per_command")
    )


@pytest.mark.parametrize(("name", "pattern", "value"), COPIES)
def test_each_copy_is_found_once_and_equals_the_configured_value(
    name: str, pattern: str, value: str
) -> None:
    found = copy_of((ROOT / name).read_text(), pattern)
    assert found == configured_text(value), f"{name}: {pattern}"


# --- the source names no configured value ---------------------------------------------


def docstring_ids(module: ast.Module) -> set[int]:
    """The ids of the string nodes that are docstrings."""
    found: set[int] = set()
    for node in ast.walk(module):
        if isinstance(node, ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef):
            first = node.body[0] if node.body else None
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                found.add(id(first.value))
    return found


def configured_strings(source: str, names: dict[str, str]) -> list[str]:
    """String constants (not docstrings) that name the command as a word, the data
    directory, the database file, the calendar credentials file or the version. ``names``
    maps a kind to its value."""
    module = ast.parse(source)
    skip = docstring_ids(module)
    found = []
    for node in ast.walk(module):
        if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
            continue
        if id(node) in skip:
            continue
        text = node.value
        word = re.compile(rf"(?<![\w.-]){re.escape(names['command'])}(?![\w.-])")
        if (
            word.search(text)
            or text == names["data_directory"]
            or names["database_file"] in text
            or names["calendar_credentials_file"] in text
            or names["version"] in text
        ):
            found.append(text)
    return found


SAMPLE_NAMES = {
    "command": "tq",
    "data_directory": "tqdata",
    "database_file": "tq.db",
    "calendar_credentials_file": "creds.json",
    "version": "4.5.6",
}


@pytest.mark.parametrize(
    "source",
    [
        "x = 'tq'",
        "x = 'restore it with tq restore 3'",
        "x = 'tq: no such task'",
        "x = ('tqdata')",
        "x = 'files/tq.db'",
        "x = 'dir/creds.json'",
        "x = 'version 4.5.6'",
        "def f():\n    '''Doc.'''\n    return 'tq'",
        "x = f'{y} tq is here'",
    ],
)
def test_a_string_naming_a_configured_value_is_found(source: str) -> None:
    assert configured_strings(source, SAMPLE_NAMES) != []


@pytest.mark.parametrize(
    "source",
    [
        "'''Module about tq 4.5.6 and tqdata.'''\nx = 1",
        "def f():\n    '''The tq command.'''",
        "class A:\n    '''Writes tq.db.'''",
        "x = 'tqx'",
        "x = 'the tqueue'",
        "x = f'{command}: {error}'",
        "x = 'a task list'",
    ],
)
def test_docstrings_and_other_words_are_not_configured_values(source: str) -> None:
    assert configured_strings(source, SAMPLE_NAMES) == []


def test_the_source_names_no_configured_value() -> None:
    settings = configured_settings()
    names = {
        "command": settings.command,
        "data_directory": settings.data_directory,
        "database_file": settings.database_file,
        "calendar_credentials_file": settings.calendar_credentials_file,
        "version": settings.version,
    }
    found = {
        str(path.relative_to(SRC)): configured_strings(path.read_text(), names)
        for path in sorted(SRC.rglob("*.py"))
    }
    assert {name: texts for name, texts in found.items() if texts} == {}
