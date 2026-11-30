"""The maker agents' lanes (ADR-19): where each may write and which commands it may run.

Four modes, routed here by ``claude_guard.decide``:

* ``test-write``: the test engineer's Write and Edit. Only files under ``tests/``.
* ``code-write``: the software engineer's Write and Edit. Only files under ``src/tq/``
  and ``scripts/``, except the guard and gate scripts.
* ``test-bash`` and ``code-bash``: each maker's Bash. Only the gates, each with an
  allow-list of reading options (selection, verbosity, reporting to the terminal), the gate
  command with no options, read-only ``git``, and moves, deletes and ruff's fixes and
  formatting on paths inside the maker's own lane (``guard_moves.path_in_lane``), without
  shell operators; or one read-only search (``guard_search``, L-41). Any other option is
  denied, whatever its spelling.

The roots are written here, not read from the project profile: the profile grants no
write path (ADR-17). A unit test checks that they equal the profile's source and test
paths. These hooks catch accidents; pytest runs the makers' code, so the Lead's
fingerprint of the other lane is the real check.
"""

from __future__ import annotations

import shlex
from pathlib import Path

from guard_moves import move_allowed, path_in_lane, shadows_standard_library
from guard_search import SEARCH_REASON, is_read_only_search
from guard_shell import SHELL_OPERATORS, is_read_only_git

MAKER_MODES = ("test-write", "code-write", "test-bash", "code-bash")
TEST_ROOTS = ("tests",)
CODE_ROOTS = ("src/tq", "scripts")
PROTECTED_SCRIPTS = (
    "scripts/claude_guard.py",
    "scripts/guard_makers.py",
    "scripts/guard_shell.py",
    "scripts/check_traceability.py",
    "scripts/run_gates.py",
    "scripts/lane_fingerprint.py",
    "scripts/guard_moves.py",
    "scripts/flow.py",
    "scripts/flow_steps.py",
    "scripts/flow_red.py",
    "scripts/guard_search.py",
)
GATE_COMMAND = ("uv", "run", "python", "scripts/run_gates.py")
_BASH = (
    "may only run the gates with their reading options (uv run pytest with "
    "-q, -v, -x, -s, -l, -k, -m, -r..., --tb=, --maxfail=, --durations=, --cov, --no-cov, "
    "--lf, --ff, --numprocesses=, --dist=loadfile; uv run ruff check --no-cache; "
    "uv run ruff format --check or --diff; "
    "uv run mypy; uv run ruff check --fix or uv run ruff format on paths inside the lane; "
    "uv run python scripts/check_traceability.py --all or --change), "
    "uv run python scripts/run_gates.py with no options, read-only git, and git mv, "
    "git rm (-q, -r, -f, --) or rm (no options) on paths inside "
)
_PLAIN = f", as one plain command without shell operators; or {SEARCH_REASON}."
REASONS = {
    "test-write": "The test engineer may only write files under tests/ in the project.",
    "code-write": (
        "The software engineer may only write files under src/tq/ and scripts/, never tests, "
        "specs, configuration, or the guard and gate scripts."
    ),
    "test-bash": f"The test engineer {_BASH}tests/{_PLAIN}",
    "code-bash": (
        f"The software engineer {_BASH}src/tq/ and scripts/ (never the guard and gate scripts)"
        f"{_PLAIN}"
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
_GATES: dict[tuple[str, ...], tuple[frozenset[str], tuple[str, ...]]] = {
    ("uv", "run", "pytest"): (
        frozenset(
            {
                "-q",
                "-qq",
                "-v",
                "-vv",
                "-x",
                "-s",
                "-l",
                "-k",
                "-m",
                "--cov",
                "--no-cov",
                "--lf",
                "--ff",
                "--dist=loadfile",  # the gate's own distribution, word for word (ADR-26)
            }
        ),
        ("-r", "--tb=", "--maxfail=", "--durations=", "--numprocesses="),
    ),
    _CHECK: (
        frozenset({"--no-cache", "--statistics", "--show-fixes"}),
        ("--output-format=",),
    ),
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
    if mode.endswith("-bash") and is_read_only_search(tool_input.get("command")):
        return True  # reading crosses no lane (L-41)
    if mode == "test-bash":
        return _command_allowed(tool_input.get("command"), project, TEST_ROOTS, ())
    if mode == "code-bash":
        return _command_allowed(tool_input.get("command"), project, CODE_ROOTS, PROTECTED_SCRIPTS)
    if mode == "test-write":
        return _inside(tool_input.get("file_path"), project, TEST_ROOTS, ())
    return _inside(tool_input.get("file_path"), project, CODE_ROOTS, PROTECTED_SCRIPTS)


def _inside(
    file_path: object, project: Path, roots: tuple[str, ...], protected: tuple[str, ...]
) -> bool:
    """True if the real path is a file inside one of ``roots`` and is not ``protected``."""
    if not isinstance(file_path, str) or not Path(file_path).is_absolute():
        return False
    target = Path(file_path).resolve()
    if any(target == (project / name).resolve() for name in protected):
        return False
    if shadows_standard_library(target, project):
        return False
    for root in roots:
        allowed = (project / root).resolve()
        if target.is_relative_to(allowed) and target != allowed:
            return True
    return False


def _command_allowed(
    command: object, project: Path, roots: tuple[str, ...], protected: tuple[str, ...]
) -> bool:
    """True for a gate with only its allowed options, the gate command, read-only git, or a
    move or delete inside the lane given by ``roots`` and ``protected``."""
    if not isinstance(command, str) or SHELL_OPERATORS & set(command):
        return False
    try:
        words = shlex.split(command)
    except ValueError:
        return False
    if tuple(words) == GATE_COMMAND:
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
