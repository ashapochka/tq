"""Tests of the architecture candidates script and its helper modules.

The script lists *candidates* for the solution-architect agent: layer edges,
modules close to the size limit, long functions, abstractions, mutable value
objects, backend exception types in documented contracts, decision-log numbers,
a structural trigger for a review, and archives since the last audit. Each check
is tested on a small source tree written to a temporary folder.
"""

from pathlib import Path

import pytest

import architecture_candidates as script
from arch_lib import checks, decisions, source, triggers
from team_lib import records
from team_support.git_repo import git

ROOT = Path(__file__).resolve().parents[3]


def write_tree(root: Path, files: dict[str, str]) -> None:
    """Write ``files`` (path to text) under ``root``, making folders as needed."""
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def modules(tmp_path: Path, files: dict[str, str]) -> list[source.Module]:
    """Write a source tree and load it."""
    write_tree(tmp_path, {f"src/tq/{name}": text for name, text in files.items()})
    return source.load_modules(tmp_path)


def lines_of(count: int) -> str:
    """Python text of exactly ``count`` lines."""
    return "".join(f"x{n} = {n}\n" for n in range(count))


# --- source -----------------------------------------------------------------


def test_layers_are_read_from_module_names() -> None:
    assert source.layer_of("tq.cli.parsers") == "cli"
    assert source.layer_of("tq.cli") == "cli"
    assert source.layer_of("tq.render") == "render"
    assert source.layer_of("tq.service") == "service"
    assert source.layer_of("tq.domain.due.dates") == "domain"
    assert source.layer_of("tq.storage.rows") == "storage"
    assert source.layer_of("tq") == "root"


def test_modules_are_loaded_with_names_layers_and_line_counts(tmp_path: Path) -> None:
    found = modules(
        tmp_path, {"__init__.py": "A = 1\n", "cli/__init__.py": "", "cli/p.py": "x = 1\n"}
    )
    by_name = {m.name: m for m in found}
    assert set(by_name) == {"tq", "tq.cli", "tq.cli.p"}
    assert by_name["tq.cli.p"].layer == "cli"
    assert by_name["tq.cli.p"].path == "src/tq/cli/p.py"
    assert by_name["tq.cli.p"].lines == 1


def test_only_absolute_tq_imports_are_reported(tmp_path: Path) -> None:
    text = (
        "import os\nfrom tq.domain.task import Task\n"
        "import tq.storage.rows\nfrom tq import COMMAND_NAME\n"
    )
    (module,) = modules(tmp_path, {"service.py": text})
    assert source.imports_of(module) == [
        (2, "tq.domain.task"),
        (3, "tq.storage.rows"),
        (4, "tq"),
    ]


# --- layer edges ------------------------------------------------------------


def test_layer_edges_count_cross_layer_imports_and_flag_forbidden_ones(tmp_path: Path) -> None:
    found = modules(
        tmp_path,
        {
            "cli/__init__.py": "from tq.domain.task import Task\nfrom tq.service import S\n",
            "service.py": "from tq.domain.task import Task\nfrom tq.cli import main\n",
            "domain/task.py": "from tq.domain.errors import E\nfrom tq import COMMAND_NAME\n",
            "domain/errors.py": "",
        },
    )
    out = checks.layer_edges(found)
    assert "cli -> domain: 1 import" in out
    assert "cli -> service: 1 import" in out
    assert "service -> domain: 1 import" in out
    assert "FORBIDDEN service -> cli: src/tq/service.py:2 from tq.cli import main" in out
    assert not any("root" in line for line in out)
    assert not any(line.startswith("domain -> domain") for line in out)


def test_layer_edges_say_none_without_cross_layer_imports(tmp_path: Path) -> None:
    assert checks.layer_edges(modules(tmp_path, {"domain/a.py": "x = 1\n"})) == []


# --- size headroom ----------------------------------------------------------


def test_modules_at_85_percent_of_the_limit_are_listed(tmp_path: Path) -> None:
    found = modules(
        tmp_path,
        {"a.py": lines_of(169), "b.py": lines_of(170), "c.py": lines_of(200)},
    )
    out = checks.size_headroom(found)
    assert out == [
        "src/tq/c.py: 200 of 200 lines (100%)",
        "src/tq/b.py: 170 of 200 lines (85%)",
    ]


# --- long functions ---------------------------------------------------------


def _function(body_lines: int, docstring: bool = False) -> str:
    doc = '    """Doc\n\n    more\n    """\n' if docstring else ""
    return "def f() -> None:\n" + doc + "".join(f"    x{n} = {n}\n" for n in range(body_lines))


def test_functions_over_25_lines_are_listed_without_counting_the_docstring(tmp_path: Path) -> None:
    found = modules(
        tmp_path,
        {"ok.py": _function(24, docstring=True), "long.py": _function(26, docstring=True)},
    )
    out = checks.long_functions(found)
    assert out == ["src/tq/long.py:1  f  27 lines"]


def test_a_function_of_exactly_25_lines_is_fine(tmp_path: Path) -> None:
    assert checks.long_functions(modules(tmp_path, {"a.py": _function(24)})) == []
    assert checks.long_functions(modules(tmp_path, {"b.py": _function(25)})) == [
        "src/tq/b.py:1  f  26 lines"
    ]


# --- abstractions -----------------------------------------------------------


def test_abstract_bases_and_protocols_are_listed(tmp_path: Path) -> None:
    text = (
        "import abc\nimport typing\nfrom abc import ABC\nfrom typing import Protocol\n"
        "class A(ABC):\n    x = 1\n"
        "class B(abc.ABC):\n    x = 1\n"
        "class C(Protocol):\n    x = 1\n"
        "class D(typing.Protocol):\n    x = 1\n"
        "class E(metaclass=abc.ABCMeta):\n    x = 1\n"
        "class Plain:\n    x = 1\n"
    )
    out = checks.abstractions(modules(tmp_path, {"m.py": text}))
    assert [line.split()[1] for line in out] == ["A", "B", "C", "D", "E"]
    assert all("abstract base or protocol" in line for line in out)


def test_a_class_with_one_method_and_no_state_is_listed(tmp_path: Path) -> None:
    text = (
        "class One:\n    def run(self) -> None:\n        pass\n"
        "class Two:\n    def run(self) -> None:\n        pass\n"
        "    def stop(self) -> None:\n        pass\n"
        "class WithState:\n    def __init__(self) -> None:\n        self.x = 1\n"
        "    def run(self) -> None:\n        pass\n"
        "class Data:\n    x: int\n    def run(self) -> None:\n        pass\n"
        "class Sub(Exception):\n    def run(self) -> None:\n        pass\n"
    )
    out = checks.abstractions(modules(tmp_path, {"m.py": text}))
    assert out == ["src/tq/m.py:1  One  a class with one method and no state"]


# --- mutable values ---------------------------------------------------------

_DATACLASSES = (
    "from dataclasses import dataclass\nimport dataclasses\n"
    "@dataclass(frozen=True)\nclass Frozen:\n    x: int\n"
    "@dataclass\nclass Plain:\n    x: int\n"
    "@dataclass(frozen=False)\nclass Explicit:\n    x: int\n"
    "@dataclasses.dataclass(order=True)\nclass Dotted:\n    x: int\n"
    "@dataclasses.dataclass(frozen=True)\nclass DottedFrozen:\n    x: int\n"
)


def test_domain_dataclasses_that_are_not_frozen_are_listed(tmp_path: Path) -> None:
    out = checks.mutable_values(modules(tmp_path, {"domain/v.py": _DATACLASSES}))
    assert [line.split()[1] for line in out] == ["Plain", "Explicit", "Dotted"]


def test_dataclasses_outside_the_domain_are_not_listed(tmp_path: Path) -> None:
    assert checks.mutable_values(modules(tmp_path, {"service.py": _DATACLASSES})) == []


# --- backend errors in contracts --------------------------------------------

_DOCS = '''
def raises_it() -> None:
    """Do it.

    Raises:
        sqlite3.OperationalError: If the file is locked.
        ValueError: If the value is bad.
    """


def prose_only() -> None:
    """Uses sqlite3.connect internally, and sqlite3.Row too."""


def other_section() -> None:
    """Do it.

    Returns:
        A value made with sqlite3.Row.

    Raises:
        ValueError: If bad.
    """


class Store:
    """A store.

    Raises:
        sqlite3.IntegrityError: If a row is refused.
    """
'''


def test_sqlite_exceptions_named_in_raises_sections_are_listed(tmp_path: Path) -> None:
    out = checks.backend_errors(modules(tmp_path, {"storage/s.py": _DOCS}))
    assert out == [
        "src/tq/storage/s.py:2  raises_it  sqlite3.OperationalError",
        "src/tq/storage/s.py:26  Store  sqlite3.IntegrityError",
    ]


# --- structural trigger -----------------------------------------------------


def test_a_new_or_removed_module_is_a_trigger() -> None:
    changes = [("A", "src/tq/storage/epoch.py"), ("D", "src/tq/old.py"), ("M", "src/tq/a.py")]
    out = triggers.structural_triggers(changes, {}, ("", ""))
    assert out == [
        "TRIGGER: module added: src/tq/storage/epoch.py",
        "TRIGGER: module removed: src/tq/old.py",
    ]


def test_files_outside_src_never_trigger_by_being_added() -> None:
    changes = [("A", "tests/unit/test_x.py"), ("A", "docs/a.md"), ("D", "scripts/old.py")]
    assert triggers.structural_triggers(changes, {}, ("", "")) == []


def test_an_added_cross_layer_import_is_a_trigger_but_a_same_layer_one_is_not() -> None:
    changes = [("M", "src/tq/service.py"), ("M", "src/tq/domain/task.py")]
    diff = {
        "src/tq/service.py": ["+from tq.cli import main", "-from tq.domain import x"],
        "src/tq/domain/task.py": [
            "+from tq.domain.errors import E",
            "+from tq import COMMAND_NAME",
        ],
    }
    assert triggers.structural_triggers(changes, diff, ("", "")) == [
        "TRIGGER: cross-layer import added: src/tq/service.py: from tq.cli import main"
    ]


_DEP_TRIGGER = "TRIGGER: dependency change in pyproject.toml"
_BASE = '[project]\nname = "x"\ndependencies = []\n'
_PYTEST_OLD = _BASE + '[tool.pytest.ini_options]\nmarkers = ["slow: a"]\n'
_PYTEST_NEW = _BASE + '[tool.pytest.ini_options]\nmarkers = ["slow: a", "fast: b"]\n'


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("[project]\ndependencies = []\n", '[project]\ndependencies = ["rich"]\n'),
        (
            "[project]\n[project.optional-dependencies]\ndev = []\n",
            '[project]\n[project.optional-dependencies]\ndev = ["x"]\n',
        ),
        ('[project]\nrequires-python = ">=3.11"\n', '[project]\nrequires-python = ">=3.12"\n'),
        ("[dependency-groups]\ndev = []\n", '[dependency-groups]\ndev = ["pytest"]\n'),
        ("", '[project]\ndependencies = ["rich"]\n'),
        ('[project]\ndependencies = ["rich"]\n', ""),
    ],
)
def test_dependencies_changed_is_true_when_a_dependency_key_differs(old: str, new: str) -> None:
    assert triggers.dependencies_changed(old, new) is True


@pytest.mark.parametrize(
    ("old", "new"),
    [
        (_PYTEST_OLD, _PYTEST_NEW),
        (_BASE + "[tool.ruff]\nline-length = 90\n", _BASE + "[tool.ruff]\nline-length = 100\n"),
        (_BASE, _BASE),
        ("", ""),
        (
            '[project]\nname = "x"\nversion = "1"\ndependencies = []\n',
            '[project]\nname = "x"\nversion = "2"\ndependencies = []\n',
        ),
    ],
)
def test_dependencies_changed_is_false_for_other_changes(old: str, new: str) -> None:
    assert triggers.dependencies_changed(old, new) is False


@pytest.mark.parametrize("bad", ["[project\n= nonsense", "project = 'x'\n", "[[project]]\n"])
def test_dependencies_changed_is_true_for_text_that_is_not_toml_or_has_no_project_table(
    bad: str,
) -> None:
    good = "[project]\ndependencies = []\n"
    assert triggers.dependencies_changed(good, bad) is True
    assert triggers.dependencies_changed(bad, good) is True


def test_a_dependency_change_in_pyproject_is_a_trigger() -> None:
    changes = [("M", "pyproject.toml")]
    changed = (_BASE, _BASE.replace("[]", '["rich>=13"]'))
    assert triggers.structural_triggers(changes, {}, changed) == [_DEP_TRIGGER]
    assert triggers.structural_triggers(changes, {}, (_PYTEST_OLD, _PYTEST_NEW)) == []
    # pyproject.toml is not among the changes: the texts are not read
    assert triggers.structural_triggers([("M", "src/tq/a.py")], {}, changed) == []


def test_a_schema_version_change_is_a_trigger() -> None:
    changes = [("M", "src/tq/storage/schema.py")]
    diff = {"src/tq/storage/schema.py": ["-SCHEMA_VERSION = 3", "+SCHEMA_VERSION = 4"]}
    assert triggers.structural_triggers(changes, diff, ("", "")) == [
        "TRIGGER: schema version changed"
    ]
    other = {
        "src/tq/storage/schema.py": [
            "+# SCHEMA_VERSION is documented here",
            "+# SCHEMA_VERSION = 3 in the docs",
            "+OLD_SCHEMA_VERSION = 2",
        ]
    }
    assert triggers.structural_triggers(changes, other, ("", "")) == []


def test_no_changes_means_no_trigger() -> None:
    assert triggers.structural_triggers([], {}, ("", "")) == []


def test_a_unified_diff_is_split_into_changed_lines_per_file() -> None:
    text = (
        "diff --git a/src/tq/a.py b/src/tq/a.py\n--- a/src/tq/a.py\n+++ b/src/tq/a.py\n"
        "@@ -1,2 +1,2 @@\n-old\n+new\n context\n"
        "diff --git a/pyproject.toml b/pyproject.toml\n--- a/pyproject.toml\n+++ b/pyproject.toml\n"
        "@@ -3 +3 @@\n+dependencies = []\n"
    )
    assert triggers.parse_diff(text) == {
        "src/tq/a.py": ["-old", "+new"],
        "pyproject.toml": ["+dependencies = []"],
    }


# --- decisions and the audit marker -----------------------------------------


def _adr(status: str) -> str:
    return f"# ADR-01 T\n- status: {status}\n- date: 2026-11-26\n- origin: initial exploration\n"


def _map(run_records: str = "records/team/") -> str:
    return (
        "- `docs/team/` (key: team folder): carried records\n"
        f"- `{run_records}` (key: run records): run records\n"
    )


def test_the_decisions_scan_reads_mentions_in_both_team_homes(tmp_path: Path) -> None:
    write_tree(
        tmp_path,
        {
            "STRUCTURE.md": _map(),
            "docs/architecture/decisions/01-a.md": _adr("accepted"),
            "docs/team/roster.md": "see ADR-77 here\n",
            "records/team/retro-log.md": "and ADR-88 there\n",
        },
    )
    lines = decisions.decision_lines(tmp_path)
    assert "unresolved: docs/team/roster.md:1: ADR-77" in lines
    assert "unresolved: records/team/retro-log.md:1: ADR-88" in lines


def test_the_decisions_scan_reads_the_run_records_folder_of_the_scanned_map(
    tmp_path: Path,
) -> None:
    write_tree(
        tmp_path,
        {
            "STRUCTURE.md": _map("runs/"),
            "docs/architecture/decisions/01-a.md": _adr("accepted"),
            "runs/retro-log.md": "and ADR-88 there\n",
            "records/team/old.md": "and ADR-99 there\n",
        },
    )
    lines = decisions.decision_lines(tmp_path)
    assert "unresolved: runs/retro-log.md:1: ADR-88" in lines
    assert not any("ADR-99" in line for line in lines)


def test_a_broken_map_ends_in_a_parser_error_not_a_traceback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    message = 'STRUCTURE.md: the key "run records" names no path'

    def broken(*args: object, **kwargs: object) -> Path:
        raise ValueError(message)

    write_tree(tmp_path, {"docs/architecture/decisions/01-a.md": _adr("accepted")})
    monkeypatch.setattr(records, "map_path", broken)
    monkeypatch.setattr("sys.argv", ["scripts/architecture_candidates.py"])
    with pytest.raises(SystemExit) as exited:
        script.main(["--root", str(tmp_path), "--no-git"])
    assert exited.value.code == 2
    err = capsys.readouterr().err
    assert err.splitlines()[-1] == f"architecture_candidates.py: error: {message}"
    assert "Traceback" not in err


def test_decisions_report_counts_by_status_and_unresolved_references(tmp_path: Path) -> None:
    write_tree(
        tmp_path,
        {
            "STRUCTURE.md": _map(),
            "docs/architecture/decisions/01-a.md": _adr("accepted"),
            "docs/architecture/decisions/02-b.md": _adr("accepted").replace("01", "02"),
            "docs/architecture/decisions/03-c.md": _adr("proposed").replace("01", "03"),
            "CLAUDE.md": "see ADR-01 and ADR-07\n",
            "src/tq/m.py": "# ADR-09 here\n# ADR-02\n",
        },
    )
    assert decisions.decision_lines(tmp_path) == [
        "decisions: 3 (accepted: 2, proposed: 1)",
        "unresolved: CLAUDE.md:1: ADR-07",
        "unresolved: src/tq/m.py:1: ADR-09",
    ]


def test_no_decision_folder_is_reported_plainly(tmp_path: Path) -> None:
    assert decisions.decision_lines(tmp_path) == ["decisions: none recorded"]


def _archives(root: Path, *names: str) -> None:
    for name in names:
        (root / "openspec" / "changes" / "archive" / name).mkdir(parents=True)


def test_archives_since_the_last_audit_use_a_marker_of_names(tmp_path: Path) -> None:
    _archives(tmp_path, "2026-11-24-a", "2026-11-25-b")
    assert decisions.archives_since_audit(tmp_path) == "never audited (2 archives)"
    assert decisions.mark(tmp_path) == 0
    assert decisions.archives_since_audit(tmp_path) == "0 archives since the last audit"
    _archives(tmp_path, "2026-11-26-c")
    assert decisions.archives_since_audit(tmp_path) == "1 archives since the last audit"
    marker = tmp_path / "docs" / "architecture" / ".audited"
    assert marker.read_text(encoding="utf-8").split() == ["2026-11-24-a", "2026-11-25-b"]


def test_marking_with_no_archives_fails(tmp_path: Path) -> None:
    assert decisions.mark(tmp_path) == 1
    assert not (tmp_path / "docs" / "architecture" / ".audited").exists()


# --- git and the report -----------------------------------------------------


def test_git_changes_include_modified_added_deleted_and_untracked_files(tmp_path: Path) -> None:
    write_tree(
        tmp_path,
        {
            "src/tq/a.py": "x = 1\n",
            "src/tq/gone.py": "y = 1\n",
            "pyproject.toml": "[project]\ndependencies = []\n",
        },
    )
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "first")
    write_tree(
        tmp_path,
        {
            "src/tq/a.py": "x = 2\n",
            "src/tq/new.py": "from tq.cli import main\n",
            "pyproject.toml": '[project]\ndependencies = ["rich"]\n',
        },
    )
    (tmp_path / "src/tq/gone.py").unlink()
    changes, diff, pyproject = script.git_changes(tmp_path, "HEAD")
    assert pyproject == ("[project]\ndependencies = []\n", '[project]\ndependencies = ["rich"]\n')
    assert sorted(changes) == [
        ("A", "src/tq/new.py"),
        ("D", "src/tq/gone.py"),
        ("M", "pyproject.toml"),
        ("M", "src/tq/a.py"),
    ]
    assert diff["src/tq/a.py"] == ["-x = 1", "+x = 2"]
    assert diff["src/tq/new.py"] == ["+from tq.cli import main"]
    assert triggers.structural_triggers(changes, diff, pyproject) == [
        _DEP_TRIGGER,
        "TRIGGER: module removed: src/tq/gone.py",
        "TRIGGER: module added: src/tq/new.py",
        "TRIGGER: cross-layer import added: src/tq/new.py: from tq.cli import main",
    ]


def test_a_pytest_only_change_in_pyproject_gives_no_trigger_through_git(tmp_path: Path) -> None:
    write_tree(tmp_path, {"pyproject.toml": _PYTEST_OLD})
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "first")
    write_tree(tmp_path, {"pyproject.toml": _PYTEST_NEW})
    changes, diff, pyproject = script.git_changes(tmp_path, "HEAD")
    assert changes == [("M", "pyproject.toml")]
    assert pyproject == (_PYTEST_OLD, _PYTEST_NEW)
    assert triggers.structural_triggers(changes, diff, pyproject) == []
    lines = script.report(tmp_path, changes, diff, pyproject)
    assert lines[lines.index("## structural-trigger") + 1] == "none"


def test_a_pyproject_new_since_the_revision_has_an_empty_old_text(tmp_path: Path) -> None:
    write_tree(tmp_path, {"src/tq/a.py": "x = 1\n"})
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "first")
    write_tree(tmp_path, {"pyproject.toml": '[project]\ndependencies = ["rich"]\n'})
    changes, diff, pyproject = script.git_changes(tmp_path, "HEAD")
    assert changes == [("A", "pyproject.toml")]
    assert pyproject == ("", '[project]\ndependencies = ["rich"]\n')
    lines = script.report(tmp_path, changes, diff, pyproject)
    assert lines[lines.index("## structural-trigger") + 1] == _DEP_TRIGGER


def test_a_deleted_pyproject_is_a_dependency_trigger_through_git(tmp_path: Path) -> None:
    text = '[project]\ndependencies = ["rich"]\n'
    write_tree(tmp_path, {"pyproject.toml": text})
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "first")
    (tmp_path / "pyproject.toml").unlink()
    changes, diff, pyproject = script.git_changes(tmp_path, "HEAD")
    assert changes == [("D", "pyproject.toml")]
    assert pyproject == (text, "")
    lines = script.report(tmp_path, changes, diff, pyproject)
    assert lines[lines.index("## structural-trigger") + 1] == _DEP_TRIGGER


def test_the_pyproject_texts_are_required_by_the_trigger_and_the_report(tmp_path: Path) -> None:
    with pytest.raises(TypeError):
        triggers.structural_triggers([], {})  # type: ignore[call-arg]  # checks the missing argument
    with pytest.raises(TypeError):
        script.report(tmp_path, [], {})  # type: ignore[call-arg]  # checks the missing argument


def test_the_report_has_one_heading_per_section_and_none_when_empty(tmp_path: Path) -> None:
    write_tree(tmp_path, {"src/tq/domain/a.py": "x = 1\n"})
    lines = script.report(tmp_path, [], {}, ("", ""))
    headings = [line for line in lines if line.startswith("## ")]
    assert headings == [
        "## layer-edges",
        "## size-headroom",
        "## long-functions",
        "## abstractions",
        "## mutable-values",
        "## backend-errors-in-contracts",
        "## decisions",
        "## structural-trigger",
        "## archives-since-last-audit",
    ]
    assert lines[lines.index("## size-headroom") + 1] == "none"
    assert lines[lines.index("## structural-trigger") + 1] == "none"
    assert lines[lines.index("## decisions") + 1] == "decisions: none recorded"


def test_main_prints_the_report_and_marks_with_a_flag(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_tree(tmp_path, {"src/tq/a.py": "x = 1\n"})
    _archives(tmp_path, "2026-11-24-a")
    assert script.main(["--root", str(tmp_path), "--no-git"]) == 0
    assert "## layer-edges" in capsys.readouterr().out
    assert script.main(["--root", str(tmp_path), "--mark"]) == 0
    assert "marked 1 archives as audited" in capsys.readouterr().out


# --- gaps: subscripted bases, other decorators, section ends, skipped files ---


def test_a_subscripted_protocol_base_is_still_abstract(tmp_path: Path) -> None:
    text = (
        "from typing import Generic, Protocol, TypeVar\nT = TypeVar('T')\n"
        "class Reader(Protocol[T]):\n    x = 1\n"
        "class Box(Generic[T]):\n    x = 1\n"
    )
    out = checks.abstractions(modules(tmp_path, {"m.py": text}))
    assert out == ["src/tq/m.py:3  Reader  an abstract base or protocol"]


def test_a_decorator_that_is_not_dataclass_does_not_hide_a_mutable_dataclass(
    tmp_path: Path,
) -> None:
    text = (
        "import functools\nfrom dataclasses import dataclass\n"
        "@functools.total_ordering\nclass Ordered:\n    x = 1\n"
        "@functools.total_ordering\n@dataclass\nclass Both:\n    x: int\n"
    )
    out = checks.mutable_values(modules(tmp_path, {"domain/v.py": text}))
    assert out == ["src/tq/domain/v.py:8  Both  a dataclass that is not frozen"]


def test_a_raises_section_ends_at_the_next_unindented_line(tmp_path: Path) -> None:
    text = '''
def f() -> None:
    """Do it.

    Raises:
        sqlite3.OperationalError: If locked.

    Returns:
        A value made with sqlite3.Row.
    """
'''
    out = checks.backend_errors(modules(tmp_path, {"storage/s.py": text}))
    assert out == ["src/tq/storage/s.py:2  f  sqlite3.OperationalError"]


def test_files_in_pycache_are_not_loaded(tmp_path: Path) -> None:
    found = modules(tmp_path, {"a.py": "x = 1\n", "__pycache__/stale.py": "y = 2\n"})
    assert [m.name for m in found] == ["tq.a"]


def test_untracked_files_outside_src_or_not_python_are_changes_without_lines(
    tmp_path: Path,
) -> None:
    write_tree(
        tmp_path,
        {"src/tq/a.py": "x = 1\n", "pyproject.toml": "[project]\ndependencies = []\n"},
    )
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "first")
    write_tree(
        tmp_path,
        {"notes.py": "z = 1\n", "src/tq/data.txt": "text\n", "src/tq/new.py": "w = 1\n"},
    )
    changes, diff, pyproject = script.git_changes(tmp_path, "HEAD")
    assert changes == [
        ("A", "notes.py"),
        ("A", "src/tq/data.txt"),
        ("A", "src/tq/new.py"),
    ]
    assert diff == {"src/tq/new.py": ["+w = 1"]}
    assert pyproject == ("", "")


def test_main_without_a_git_repository_reports_it_and_still_prints_the_report(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    write_tree(tmp_path, {"src/tq/a.py": "x = 1\n"})
    assert script.main(["--root", str(tmp_path)]) == 0
    captured = capsys.readouterr()
    assert "git could not be read" in captured.err
    assert "no structural trigger" in captured.err
    assert "## structural-trigger" in captured.out
