"""The devops engineer's own shell commands (ADR-31, rule 2).

Beyond what every maker may run (``guard_makers``), the devops engineer may sync the
environment, lock and change the dev dependencies, reinstall the product command from the
checkout, and list processes. Each command has an allow-list of options; any other option
is denied, whatever its spelling. A package word is a name with an optional version, never
a path or a URL. The caller has already refused shell operators and split the command.

A guard script: only the Lead edits it.
"""

from __future__ import annotations

import re

PACKAGE = r"[A-Za-z0-9][A-Za-z0-9._-]*([<>=!~]=?[0-9][A-Za-z0-9.*+]*)?"
OPS_COMMANDS = (
    "uv sync (--frozen, --locked, -q), uv lock (--check, --locked, --upgrade-package, -q), "
    "uv add --dev or uv remove --dev with package names (-q), "
    "uv tool install --reinstall ., or ps"
)
REINSTALL = ["uv", "tool", "install", "--reinstall", "."]
_QUIET = frozenset({"-q", "--quiet"})
# Each command: its options, whether it takes package words, and whether it needs one.
_FORMS: dict[tuple[str, str], tuple[frozenset[str], bool, bool]] = {
    ("uv", "sync"): (frozenset({"--frozen", "--locked"}) | _QUIET, False, False),
    ("uv", "lock"): (frozenset({"--check", "--locked", "--upgrade-package"}) | _QUIET, True, False),
    ("uv", "add"): (frozenset({"--dev"}) | _QUIET, True, True),
    ("uv", "remove"): (frozenset({"--dev"}) | _QUIET, True, True),
}


def ops_command_allowed(words: list[str]) -> bool:
    """Say whether ``words`` is one of the devops engineer's own commands.

    Args:
        words: The command, split into words, without shell operators.
    """
    if words == REINSTALL or words[:1] == ["ps"]:
        return True
    form = _FORMS.get((words[0], words[1])) if len(words) >= 2 else None
    if form is None:
        return False
    options, takes_packages, needs_package = form
    rest = words[2:]
    packages = [word for word in rest if not word.startswith("-")]
    if any(word not in options for word in rest if word.startswith("-")):
        return False
    if needs_package and ("--dev" not in rest or not packages):
        return False
    if packages and not takes_packages:
        return False
    return all(re.fullmatch(PACKAGE, word) for word in packages)
