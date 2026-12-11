"""The kind of a Lead Bash command, for the call times (``times.py``).

A command has a kind when one of its simple commands runs the script or tool; a command
that only mentions it (``grep -n check_all.py README.md``) has none. The scripts' names come
from the profile's Scripts section (``script_names``), never from this module.
"""

import re
from collections.abc import Callable, Mapping
from pathlib import Path

_SEPARATORS = re.compile(r"&&|\|\||[;|\n]")
_ASSIGNMENTS = re.compile(r"^(\w+=\S*\s+)+")
_WRAPPER = re.compile(r"^(uv run\s+)?rtk\s+(bypass\s+)?")
_RUNNER = re.compile(r"^(uv run\s+)?((python3?|\S*/python3?)\s+)?")
_RUNS_PYTEST = re.compile(r"(uv run\s+)?(pytest|(python3?|\S*/python3?)\s+-m\s+pytest)(\s|$)")


def _simple_commands(command: str) -> list[str]:
    """Split a command at ``;``, ``&&``, ``||``, ``|`` and line ends.

    Each simple command loses its VAR=value words and one ``rtk`` or ``rtk bypass``, at its
    start or right after ``uv run`` (the ``uv run`` stays).
    """
    pieces = (piece.strip() for piece in _SEPARATORS.split(command))
    return [_WRAPPER.sub(r"\1", _ASSIGNMENTS.sub("", piece), count=1) for piece in pieces]


def _runs_pytest(command: str) -> bool:
    return any(_RUNS_PYTEST.match(simple) for simple in _simple_commands(command))


def _runs_openspec(command: str) -> bool:
    return any(simple.split(" ")[0] == "openspec" for simple in _simple_commands(command))


def _runs_script(*scripts: str) -> Callable[[str], bool]:
    """Return a rule: a simple command runs one of the scripts.

    A script may carry the task word that follows its name (``name task``).
    """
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


Rules = tuple[tuple[str, Callable[[str], bool]], ...]

# The kinds that run a labelled script, in rule order. An alternative is a label and the
# words after the script's name ("" when the script alone is the call).
_SCRIPT_KINDS: tuple[tuple[str, tuple[tuple[str, str], ...]], ...] = (
    ("fixes", (("workflow tasks", "fixes"),)),
    ("gates", (("gate command", ""), ("workflow tasks", "green"))),
    ("qa pack", (("workflow tasks", "qa-end"),)),  # the whole pack: QS-11 measures it
    ("qa pass", (("workflow tasks", "qa-start"), ("QA runner", ""))),
    ("red check", (("workflow tasks", "red"),)),
    ("review diff", (("workflow tasks", "verify"), ("review diff", ""))),
    ("cost report", (("workflow tasks", "report"), ("agent costs and work", ""))),
)


def _labels_and_kinds() -> dict[str, tuple[str, ...]]:
    """Each label of the profile's Scripts section with the kinds its script serves.

    The labels come in the order the rules first name them.
    """
    served: dict[str, list[str]] = {}
    for kind, alternatives in _SCRIPT_KINDS:
        for label, _words in alternatives:
            served.setdefault(label, []).append(kind)
    return {label: tuple(kinds) for label, kinds in served.items()}


SCRIPT_LABELS: dict[str, tuple[str, ...]] = _labels_and_kinds()

_SCRIPT_TOKEN = re.compile(r"[\w-]+/[\w./-]*[\w-]+\.py")
_SECTION = re.compile(r"^## (.*)$")
_LABELLED = re.compile(r"^- ([^:]+): (.*)$")


def script_names(profile: str) -> dict[str, str]:
    """Return the file name of each labelled script of the profile's ``## Scripts`` section.

    A label has the file name of the first path ending in ``.py`` on its ``- <label>: ...``
    line; a label with no line, or a line with no such path, is left out.
    """
    names: dict[str, str] = {}
    in_scripts = False
    for line in profile.splitlines():
        if section := _SECTION.match(line):
            in_scripts = section.group(1).strip() == "Scripts"
        elif in_scripts and (item := _LABELLED.match(line)) and item.group(1) in SCRIPT_LABELS:
            token = _SCRIPT_TOKEN.search(item.group(2))
            if token:
                names.setdefault(item.group(1), Path(token.group()).name)
    return names


def missing_labels(names: Mapping[str, str]) -> list[str]:
    """Return the labels of ``SCRIPT_LABELS`` that ``names`` lacks, in table order."""
    return [label for label in SCRIPT_LABELS if label not in names]


def kind_rules(names: Mapping[str, str]) -> Rules:
    """Build the rules from the script names; the first rule that matches names the kind.

    An alternative whose script is not in ``names`` is dropped, and a kind left with none
    has no rule.
    """
    rules: list[tuple[str, Callable[[str], bool]]] = []
    for kind, alternatives in _SCRIPT_KINDS:
        scripts = [
            f"{names[label]} {words}".strip() for label, words in alternatives if label in names
        ]
        if scripts:
            rules.append((kind, _runs_script(*scripts)))
    return (
        *rules,
        ("targeted tests", _runs_pytest),
        ("openspec", _runs_openspec),
        ("install", _starts_with("uv tool install")),
        ("commit", _starts_with("git commit")),
    )


def kind_of(command: str, rules: Rules) -> str | None:
    """Return the kind of a Lead command under ``rules``, or None when it has no kind."""
    for kind, matches in rules:
        if matches(command):
            return kind
    return None
