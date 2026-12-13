"""The maker agents' lanes (ADR-19, ADR-31): where each may write and which commands it may run.

Six modes, routed here by ``claude_guard.decide``, two for each maker:
* ``test-write``, ``code-write``, ``ops-write``: the Write and Edit of the test engineer
  (under ``tests/``), the software engineer (under ``src/tq/``) and the devops engineer
  (under ``scripts/`` except the guard scripts, plus ``pyproject.toml`` and ``uv.lock``).
* ``test-bash``, ``code-bash``, ``ops-bash``: each maker's Bash. Only the gates, each with an
  allow-list of reading options, the gate command plain or with ``--changed`` (ADR-36),
  read-only ``git``, and moves, deletes and ruff's fixes and formatting on paths inside the
  maker's own lane (``path_in_lane``), without shell operators; or one read-only search
  (``guard_search``, L-41); the devops engineer's own commands (``guard_ops``). Any other
  option is denied. One ``rtk`` at the start or after ``uv run`` is dropped first (B-199).

Roots are written here, not read from the map, whose keys grant no path (ADR-17, ADR-37).
Hooks catch accidents, but pytest runs the makers' code: the lane fingerprint is the check.
"""

from __future__ import annotations

import shlex
from pathlib import Path

from guard_moves import move_allowed, path_in_lane, shadows_a_module
from guard_ops import OPS_COMMANDS, ops_command_allowed
from guard_search import SEARCH_REASON, is_read_only_search
from guard_shell import SHELL_OPERATORS, is_read_only_git, without_rtk

MAKER_MODES = ("test-write", "code-write", "ops-write", "test-bash", "code-bash", "ops-bash")
TEST_ROOTS = ("tests",)
CODE_ROOTS = ("src/tq",)
OPS_ROOTS = ("scripts",)
OPS_FILES = ("pyproject.toml", "uv.lock")
PROTECTED_SCRIPTS = (
    "scripts/claude_guard.py",
    "scripts/guard_makers.py",
    "scripts/guard_moves.py",
    "scripts/guard_search.py",
    "scripts/guard_shell.py",
    "scripts/guard_ops.py",
    "scripts/guard_draft.py",
    "scripts/guard_phase.py",
    "scripts/guard_phase_record.py",
    "scripts/guard_phase_report.py",
    "scripts/guard_phase_steps.py",
    "scripts/guard_phase_words.py",
)
# Each lane: its roots, the protected scripts inside them, and the single files it may write.
LANES: dict[str, tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]] = {
    "test": (TEST_ROOTS, (), ()),
    "code": (CODE_ROOTS, (), ()),
    "ops": (OPS_ROOTS, PROTECTED_SCRIPTS, OPS_FILES),
}
GATE_COMMAND = ("uv", "run", "python", "scripts/run_gates.py")
GATE_COMMANDS = (GATE_COMMAND, (*GATE_COMMAND, "--changed"))
_BASH = (
    "may only run the gates with their reading options (uv run pytest with "
    "-q, -v, -x, -s, -l, -k, -m, -r..., --tb=, --maxfail=, --durations=, --cov, --no-cov, "
    "--co, --collect-only, --lf, --ff, --numprocesses=, --dist=loadfile; "
    "uv run ruff check --no-cache; uv run ruff format --check or --diff; "
    "uv run mypy; uv run ruff check --fix or uv run ruff format on paths inside the lane; "
    "uv run python scripts/check_traceability.py --all or --change), "
    "uv run python scripts/run_gates.py with no options, "
    "uv run python scripts/run_gates.py --changed (ADR-36), read-only git, and git mv, "
    "git rm (-q, -r, -f, --) or rm (no options) on paths inside "
)
_PLAIN = f", as one plain command without shell operators; or {SEARCH_REASON}."
REASONS = {
    "test-write": "The test engineer may only write files under tests/ in the project.",
    "code-write": (
        "The software engineer may only write files under src/tq/, never tests, scripts, "
        "specs, configuration or build files."
    ),
    "ops-write": (
        "The devops engineer may only write files under scripts/, pyproject.toml and uv.lock, "
        "never the guard scripts, tests, source, specs or other configuration."
    ),
    "test-bash": f"The test engineer {_BASH}tests/{_PLAIN}",
    "code-bash": f"The software engineer {_BASH}src/tq/{_PLAIN}",
    "ops-bash": (
        f"The devops engineer {_BASH}scripts/ (never the guard scripts); {OPS_COMMANDS}{_PLAIN}"
    ),
}

# Each gate a maker may run, with the only options it may pass. Every other word that
# starts with "-" is denied, so an option that writes files, changes configuration,
# fixes code or installs packages cannot slip through under another spelling.
# Words that do not start with "-" (paths, test ids, option values) are allowed.
_FORMAT = ("uv", "run", "ruff", "format")
_CHECK = ("uv", "run", "ruff", "check")
# Ruff's writing forms (design D4): each with its only options; every path must be in the lane.
_RUFF_WRITES: dict[tuple[str, ...], tuple[frozenset[str], tuple[str, ...]]] = {
    _CHECK: (frozenset({"--fix", "--no-cache", "--show-fixes", "--statistics"}), ("--select=",)),
    _FORMAT: (frozenset({"--no-cache"}), ()),
}
_PYTEST_FLAGS = {"-q", "-qq", "-v", "-vv", "-x", "-s", "-l", "-k", "-m", "--cov", "--no-cov"}
_GATES: dict[tuple[str, ...], tuple[frozenset[str], tuple[str, ...]]] = {
    ("uv", "run", "pytest"): (
        # "--co" and "--collect-only" list the tests without running them (B-84);
        # "--dist=loadfile" is the gate's own distribution, word for word (ADR-26)
        frozenset(_PYTEST_FLAGS | {"--co", "--collect-only", "--lf", "--ff", "--dist=loadfile"}),
        ("-r", "--tb=", "--maxfail=", "--durations=", "--numprocesses="),
    ),
    _CHECK: (frozenset({"--no-cache", "--statistics", "--show-fixes"}), ("--output-format=",)),
    _FORMAT: (frozenset({"--check", "--diff", "--no-cache"}), ()),
    ("uv", "run", "mypy"): (frozenset(), ()),
    ("uv", "run", "python", "scripts/check_traceability.py"): (
        frozenset({"--all", "--change"}),
        (),
    ),
}


def maker_allows(mode: str, tool_input: dict[str, object], project: Path) -> bool:
    """Say whether a maker hook allows this tool call.

    Args:
        mode: One of ``MAKER_MODES``.
        tool_input: The hook input's ``tool_input``.
        project: The project directory.
    """
    lane, kind = mode.split("-", 1)
    roots, protected, files = LANES[lane]
    if kind == "write":
        return _inside(tool_input.get("file_path"), project, roots, protected, files)
    command = without_rtk(tool_input.get("command"))
    if is_read_only_search(command):
        return True  # reading crosses no lane (L-41)
    return _command_allowed(command, project, roots, protected, lane == "ops")


def _inside(
    file_path: object,
    project: Path,
    roots: tuple[str, ...],
    protected: tuple[str, ...],
    files: tuple[str, ...],
) -> bool:
    """True if the real path is one of ``files``, or a file inside one of ``roots`` that is
    not ``protected``."""
    if not isinstance(file_path, str) or not Path(file_path).is_absolute():
        return False
    target = Path(file_path).resolve()
    if any(target == (project / name).resolve() for name in files):
        return True
    if any(target == (project / name).resolve() for name in protected):
        return False
    if shadows_a_module(target, project):
        return False
    return any(
        target.is_relative_to(allowed) and target != allowed
        for allowed in ((project / root).resolve() for root in roots)
    )


def _command_allowed(
    command: object, project: Path, roots: tuple[str, ...], protected: tuple[str, ...], ops: bool
) -> bool:
    """True for a gate with only its allowed options, the gate command, read-only git, a
    move or delete inside the lane, or (``ops``) one of the devops engineer's commands."""
    if not isinstance(command, str) or SHELL_OPERATORS & set(command):
        return False
    try:
        words = shlex.split(command)
    except ValueError:
        return False
    if tuple(words) in GATE_COMMANDS or (ops and ops_command_allowed(words)):
        return True
    lane = (project, roots, protected)
    if move_allowed(words, *lane) or _ruff_writes_in_lane(words, *lane):
        return True
    for gate, (flags, prefixes) in _GATES.items():
        if tuple(words[: len(gate)]) != gate:
            continue
        if gate == _FORMAT and "--check" not in words and "--diff" not in words:
            return False  # without one of these, the formatter rewrites files
        return _options_allowed(words[len(gate) :], flags, prefixes)
    return is_read_only_git(words)


def _options_allowed(words: list[str], flags: frozenset[str], prefixes: tuple[str, ...]) -> bool:
    """True if every option among ``words`` is one of ``flags`` or starts with a prefix."""
    return all(word in flags or word.startswith(prefixes) for word in words if word.startswith("-"))


def _ruff_writes_in_lane(
    words: list[str], project: Path, roots: tuple[str, ...], protected: tuple[str, ...]
) -> bool:
    """True for ``ruff check --fix`` or ``ruff format`` (without ``--check`` or ``--diff``)
    with only its allowed options and at least one path, every path inside the lane."""
    form = tuple(words[:4])
    if form not in _RUFF_WRITES or (form == _CHECK and "--fix" not in words):
        return False
    flags, prefixes = _RUFF_WRITES[form]
    rest = words[4:]
    paths = [word for word in rest if not word.startswith("-")]
    return (
        bool(paths)
        and _options_allowed(rest, flags, prefixes)
        and all(path_in_lane(path, project, roots, protected) for path in paths)
    )
