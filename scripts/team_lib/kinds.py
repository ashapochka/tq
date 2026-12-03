"""The kind of a Lead Bash command, for the call times (``times.py``).

A command has a kind when one of its simple commands runs the script or tool; a command
that only mentions it (``grep -n run_gates.py README.md``) has none.
"""

import re
from collections.abc import Callable

_SEPARATORS = re.compile(r"&&|\|\||[;|\n]")
_ASSIGNMENTS = re.compile(r"^(\w+=\S*\s+)+")
_WRAPPER = re.compile(r"^rtk\s+(bypass\s+)?")
_RUNNER = re.compile(r"^(uv run\s+)?((python3?|\S*/python3?)\s+)?")
_RUNS_PYTEST = re.compile(r"(uv run\s+)?(pytest|(python3?|\S*/python3?)\s+-m\s+pytest)(\s|$)")


def _simple_commands(command: str) -> list[str]:
    """Split a command at ``;``, ``&&``, ``||``, ``|`` and line ends.

    Each simple command loses its VAR=value words and a leading ``rtk`` or ``rtk bypass``.
    """
    pieces = (piece.strip() for piece in _SEPARATORS.split(command))
    return [_WRAPPER.sub("", _ASSIGNMENTS.sub("", piece)) for piece in pieces]


def _runs_pytest(command: str) -> bool:
    return any(_RUNS_PYTEST.match(simple) for simple in _simple_commands(command))


def _runs_openspec(command: str) -> bool:
    return any(simple.split(" ")[0] == "openspec" for simple in _simple_commands(command))


def _runs_script(*scripts: str) -> Callable[[str], bool]:
    """Return a rule: a simple command runs a script (``flow.py fixes`` names its task too)."""
    wanted = [script.split() for script in scripts]

    def matches(command: str) -> bool:
        for simple in _simple_commands(command):
            words = _RUNNER.sub("", simple).split()
            if words:
                words[0] = words[0].rsplit("/", 1)[-1]
            if any(words[: len(script)] == script for script in wanted):
                return True
        return False

    return matches


def _starts_with(start: str) -> Callable[[str], bool]:
    """Return a rule that matches when a simple command starts with these words."""
    wanted = start.split()
    return lambda command: any(
        simple.split()[: len(wanted)] == wanted for simple in _simple_commands(command)
    )


# The first rule that matches names the kind.
KIND_RULES: tuple[tuple[str, Callable[[str], bool]], ...] = (
    ("fixes", _runs_script("flow.py fixes")),
    ("gates", _runs_script("run_gates.py", "flow.py green")),
    ("qa pack", _runs_script("flow.py qa-end")),  # the whole pack: QS-11 measures it
    ("qa pass", _runs_script("flow.py qa-start", "qa_run.py")),
    ("red check", _runs_script("flow.py red")),
    ("review diff", _runs_script("flow.py verify", "review_diff.py")),
    ("cost report", _runs_script("flow.py report", "agent_costs.py")),
    ("targeted tests", _runs_pytest),
    ("openspec", _runs_openspec),
    ("install", _starts_with("uv tool install")),
    ("commit", _starts_with("git commit")),
)


def kind_of(command: str) -> str | None:
    """Return the kind of a Lead command, or None when it is of no known kind."""
    for kind, matches in KIND_RULES:
        if matches(command):
            return kind
    return None
