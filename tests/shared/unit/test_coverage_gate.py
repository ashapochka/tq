"""Checks that the test gate covers the product and its scripts in full (ADR-18).

The floor and the measured code are plain settings in ``pyproject.toml``: loosening
one would let the gate pass while tests go missing, and no other test would notice.
Like the other doc tests, each checker is tested first on a sample that breaks it.
"""

import copy
import itertools
import re
import tomllib
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import run_gates

ROOT = Path(__file__).resolve().parents[3]
MEASURED = ("tq", "scripts")
# Files that coverage, mypy or pytest would read before pyproject.toml.
OTHER_CONFIG = (".coveragerc", "mypy.ini", ".mypy.ini", "setup.cfg", "tox.ini", "pytest.ini")
ONLY_EXCLUSION = ['if __name__ == "__main__":']
# What coverage itself reads as an exclusion: "# pragma: no cover", "# pragma nocover",
# "# PRAGMA: NO COVER", and "# pragma: no branch" for a partial branch. Each must end
# in a reason: "# pragma: no cover - <reason>".
BARE_PRAGMA = re.compile(r"#\s*pragma[:\s]?\s*no\s*(?:cover|branch)\s*(?:-\s*)?$", re.IGNORECASE)


def gate_problems(settings: dict[str, Any]) -> list[str]:
    """What in the coverage, mypy and pytest settings would let untested or untyped code pass."""
    tool = settings.get("tool", {})
    return [
        *coverage_problems(tool.get("coverage", {})),
        *mypy_problems(tool.get("mypy", {})),
        *pytest_problems(tool.get("pytest", {}).get("ini_options", {})),
    ]


def coverage_problems(coverage: dict[str, Any]) -> list[str]:
    run, report = coverage.get("run", {}), coverage.get("report", {})
    problems = run_problems(run) + report_problems(report)
    for section, section_settings in (("run", run), ("report", report)):
        for key in ("omit", "include"):
            if key in section_settings:
                problems.append(f"coverage {section} narrows the measured files with '{key}'")
    return problems


def run_problems(run: dict[str, Any]) -> list[str]:
    measured = run.get("source", [])
    problems = [f"coverage does not measure '{name}'" for name in MEASURED if name not in measured]
    if run.get("branch") is not True:
        problems.append("coverage does not measure branches")
    if "subprocess" not in run.get("patch", []):
        problems.append("coverage does not follow subprocesses")
    if run.get("parallel") is not True:
        problems.append("coverage does not keep one data file per process")
    return problems


def report_problems(report: dict[str, Any]) -> list[str]:
    problems = []
    if report.get("fail_under") != 100:
        problems.append(f"the floor is {report.get('fail_under')}, not 100")
    if report.get("exclude_also") != ONLY_EXCLUSION:
        problems.append("coverage excludes more than the __main__ guard")
    for key in ("exclude_lines", "partial_branches"):
        if key in report:
            problems.append(f"coverage report replaces its default '{key}'")
    return problems


def mypy_problems(mypy: dict[str, Any]) -> list[str]:
    problems = [] if mypy.get("strict") is True else ["mypy is not strict"]
    for name in ("src", "scripts"):
        if name not in mypy.get("files", []):
            problems.append(f"mypy does not check '{name}'")
    if "exclude" in mypy:
        problems.append("mypy excludes files")
    for override in mypy.get("overrides", []):
        if override.get("ignore_errors") is True or override.get("strict") is False:
            problems.append(f"a mypy override loosens {override.get('module')}")
    return problems


def option_name(word: str) -> str:
    """The option a word of ``addopts`` names; stacked short flags holding ``n`` count as ``-n``."""
    option = word.split("=")[0]
    if word.startswith("-") and not word.startswith(("--", "-p")) and "n" in option:
        return "-n"
    for long in ("--numprocesses", "--dist"):
        if option.startswith(long):
            return long
    return option


def pytest_problems(options: dict[str, Any]) -> list[str]:
    addopts = options.get("addopts", [])
    words = addopts.split() if isinstance(addopts, str) else list(addopts)
    problems = []
    for word in words:
        option = option_name(word)
        if option in ("--no-cov", "--cov-fail-under", "--cov-config"):
            problems.append(f"pytest options override the gate with {option}")
        if option in ("-n", "--numprocesses", "--dist"):
            problems.append(f"pytest options start workers with {option}")
        if word == "-pxdist":
            problems.append("pytest options start workers with -p xdist")
    for word, following in itertools.pairwise(words):
        if word == "-p" and following == "xdist":
            problems.append("pytest options start workers with -p xdist")
    return problems


# Every word the gate's pytest command line may hold after ``pytest``.
GATE_WORDS = ("--cov", "--numprocesses=auto", "--dist=loadfile")


def gate_argv_problems(argv: Sequence[str]) -> list[str]:
    """What in the gate's pytest command line (from the word after ``pytest``) narrows the run."""
    words = list(argv[list(argv).index("pytest") + 1 :])
    problems = []
    if "--cov" not in words:
        problems.append("the gate's pytest run does not measure coverage (--cov)")
    for word in words:
        if word not in GATE_WORDS:
            problems.append(f"the gate's pytest run is narrowed by {word}")
    return problems


def pragma_problems(name: str, text: str) -> list[str]:
    """Each coverage pragma without a reason after it on the same line."""
    problems = []
    for number, line in enumerate(text.splitlines(), start=1):
        if BARE_PRAGMA.search(line.rstrip()):
            problems.append(f"{name}:{number}: a coverage pragma needs a reason")
    return problems


# --- the checkers can fail ---------------------------------------------------

GOOD: dict[str, Any] = {
    "tool": {
        "coverage": {
            "run": {
                "source": ["tq", "scripts"],
                "branch": True,
                "patch": ["subprocess"],
                "parallel": True,
            },
            "report": {"fail_under": 100, "exclude_also": ONLY_EXCLUSION},
        },
        "mypy": {"strict": True, "files": ["src", "scripts"]},
        "pytest": {"ini_options": {"addopts": "-ra --no-cov-on-fail"}},
    }
}


def loosened(section: str, key: str, value: object) -> dict[str, Any]:
    """A copy of ``GOOD`` with one setting changed; ``section`` is a dotted path."""
    settings = copy.deepcopy(GOOD)
    place = settings["tool"]
    for part in section.split("."):
        place = place[part]
    place[key] = value
    return settings


def test_a_complete_gate_has_no_problems() -> None:
    assert gate_problems(GOOD) == []


def test_missing_settings_are_found() -> None:
    assert gate_problems({}) == [
        "coverage does not measure 'tq'",
        "coverage does not measure 'scripts'",
        "coverage does not measure branches",
        "coverage does not follow subprocesses",
        "coverage does not keep one data file per process",
        "the floor is None, not 100",
        "coverage excludes more than the __main__ guard",
        "mypy is not strict",
        "mypy does not check 'src'",
        "mypy does not check 'scripts'",
    ]


# One setting loosened at a time: (where, key, value) and the problem it must cause.
LOOSENED = [
    (
        ("coverage.report", "fail_under", 90),
        "the floor is 90, not 100",
    ),
    (
        ("coverage.run", "omit", ["x.py"]),
        "coverage run narrows the measured files with 'omit'",
    ),
    (
        ("coverage.report", "include", ["src/*"]),
        "coverage report narrows the measured files with 'include'",
    ),
    (
        ("coverage.report", "exclude_also", ["def "]),
        "coverage excludes more than the __main__ guard",
    ),
    (
        ("coverage.report", "exclude_lines", ["pass"]),
        "coverage report replaces its default 'exclude_lines'",
    ),
    (
        ("coverage.report", "partial_branches", ["if"]),
        "coverage report replaces its default 'partial_branches'",
    ),
    (
        ("mypy", "strict", False),
        "mypy is not strict",
    ),
    (
        ("mypy", "exclude", "scripts/qa_lib"),
        "mypy excludes files",
    ),
    (
        ("pytest.ini_options", "addopts", "--cov-fail-under=50"),
        "pytest options override the gate with --cov-fail-under",
    ),
    (
        ("pytest.ini_options", "addopts", "--no-cov"),
        "pytest options override the gate with --no-cov",
    ),
    (
        ("pytest.ini_options", "addopts", ["-ra", "--cov-fail-under", "50"]),
        "pytest options override the gate with --cov-fail-under",
    ),
    (
        ("pytest.ini_options", "addopts", "--cov-config=.coveragerc"),
        "pytest options override the gate with --cov-config",
    ),
    (
        ("mypy", "overrides", [{"module": "qa_lib.*", "ignore_errors": True}]),
        "a mypy override loosens qa_lib.*",
    ),
    (
        ("mypy", "overrides", [{"module": "x", "strict": False}]),
        "a mypy override loosens x",
    ),
]


def test_each_loosened_setting_is_found() -> None:
    for (section, key, value), expected in LOOSENED:
        assert gate_problems(loosened(section, key, value)) == [expected], (key, value)


WORKERS = [
    ("-n auto", "-n"),
    ("--numprocesses=auto", "--numprocesses"),
    ("--dist loadgroup", "--dist"),
    (["-ra", "-n", "4"], "-n"),
    ("-nauto", "-n"),
    (["-ra", "-n4"], "-n"),
    ("-qn4", "-n"),
    ("-pxdist", "-p xdist"),
    (["-p", "xdist"], "-p xdist"),
    ("--dist=loadfile", "--dist"),
]


def test_a_worker_option_in_addopts_is_found() -> None:
    for addopts, option in WORKERS:
        settings = loosened("pytest.ini_options", "addopts", addopts)
        expected = [f"pytest options start workers with {option}"]
        assert gate_problems(settings) == expected, addopts


def test_disabling_xdist_in_addopts_is_not_starting_workers() -> None:
    for addopts in (["-p", "no:xdist"], "-pno:xdist", "-ra"):
        settings = loosened("pytest.ini_options", "addopts", addopts)
        assert gate_problems(settings) == [], addopts


def test_a_full_gate_argv_has_no_problems() -> None:
    argv = ("uv", "run", "pytest", "--cov", "--numprocesses=auto", "--dist=loadfile")
    assert gate_argv_problems(argv) == []


def test_a_gate_argv_without_cov_is_found() -> None:
    assert gate_argv_problems(("uv", "run", "pytest")) == [
        "the gate's pytest run does not measure coverage (--cov)"
    ]


NARROWED = (
    "-k",
    "-m",
    "-kfoo",
    "-mslow",
    "-xkgate",
    "-xmslow",
    "-qotestpaths=tests/product",
    "--override-ini=testpaths=tests/product",
    "tests/product",
    "--cov=tq",
    "--no-cov",
    "-p",
    "--lf",
)


def test_each_narrowing_word_in_the_gate_argv_is_found() -> None:
    for word in NARROWED:
        argv = ("uv", "run", "pytest", "--cov", word)
        assert gate_argv_problems(argv) == [f"the gate's pytest run is narrowed by {word}"], word


def test_a_bare_pragma_is_found() -> None:
    sample = "\n".join(
        (
            "a = 1  # pragma: no cover",
            "b = 2  # pragma: no cover -",
            "c = 3  # pragma nocover",
            "d = 4  # PRAGMA: NO COVER",
            "e = 5  # pragma: no branch",
            "f = 6  # pragma: no cover - the OS never says so",
        )
    )
    assert pragma_problems("s.py", sample) == [
        f"s.py:{number}: a coverage pragma needs a reason" for number in (1, 2, 3, 4, 5)
    ]


# --- the repository ------------------------------------------------------------


def test_the_gate_measures_the_product_and_scripts_in_full() -> None:
    settings = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert gate_problems(settings) == []


def test_the_real_pytest_gate_runs_in_full() -> None:
    (gate,) = [gate for gate in run_gates.GATES if gate.name == run_gates.PYTEST]
    assert gate_argv_problems(gate.argv) == []


def test_pytest_collects_the_whole_tests_folder() -> None:
    settings = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert settings["tool"]["pytest"]["ini_options"]["testpaths"] == ["tests"]


def test_every_coverage_pragma_says_why() -> None:
    files = sorted((ROOT / "src").rglob("*.py")) + sorted((ROOT / "scripts").rglob("*.py"))
    problems: list[str] = []
    for path in files:
        problems += pragma_problems(str(path.relative_to(ROOT)), path.read_text(encoding="utf-8"))
    assert problems == []


def test_no_other_config_file_overrides_pyproject() -> None:
    assert [name for name in OTHER_CONFIG if (ROOT / name).exists()] == []
