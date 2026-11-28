"""Read the ``@directive`` lines of a QA scenario."""

from __future__ import annotations

import re

from qa_lib.model import Pending, Scenario, ScenarioError

NUMBER = re.compile(r"\d+(\.\d+)?")
# The ".?" alternative matches any other character after a backslash, or none at the end of
# the value, so every bad escape (a lone trailing backslash included) is found and refused.
ESCAPE = re.compile(r"\\(x(?P<hex>[0-9a-fA-F]{2})|.?)", re.DOTALL)
SIMPLE_ESCAPES = {"n": "\n", "t": "\t", "\\": "\\"}
DB_KINDS = {"v1", "v2", "new", "corrupt", "empty", "newer", "directory"}
SIGNALS = ("INT", "TERM", "HUP", "KILL")


def apply_directive(scenario: Scenario, line: str, where: str, pending: Pending) -> None:
    """Apply an ``@directive`` line to the scenario and to what is pending.

    Raises:
        ScenarioError: If the directive is unknown, its value is bad, or it clashes
            with another directive of the scenario.
    """
    name, _, value = line[1:].partition(" ")
    value = value.strip()
    known = (
        _input_directive(scenario, name, value, pending, where)
        or _run_directive(name, value, pending)
        or _setup_directive(scenario, name, value)
    )
    if not known:
        raise ScenarioError(f"{where}: unknown directive or bad value: {line!r}")
    if scenario.data_under_mnt and (scenario.db or scenario.readonly):
        heading = f"{scenario.source}:{scenario.line}"
        raise ScenarioError(f"{heading}: @data-under-mnt cannot be combined with @db or @readonly")


def _input_directive(
    scenario: Scenario, name: str, value: str, pending: Pending, where: str
) -> bool:
    """Apply ``@parallel``, ``@stdin``, ``@stdout-closed`` or ``@env``; False if it is none."""
    if name == "parallel" and value.isdigit():
        pending.parallel = int(value)
    elif name == "stdin":
        pending.stdin = unescape_stdin(value, where) + "\n"
    elif name == "stdout-closed":
        pending.stdout_closed = True
    elif name == "env" and "=" in value:
        key, _, setting = value.partition("=")
        pending.env[key] = setting
        if not scenario.commands:
            scenario.env[key] = setting
    else:
        return False
    return True


def _run_directive(name: str, value: str, pending: Pending) -> bool:
    """Apply ``@lock``, ``@keep-wal`` or ``@signal`` to what is pending; False if it is none."""
    if name == "lock" and NUMBER.fullmatch(value) and float(value) > 0:
        pending.lock_seconds = float(value)
    elif name == "keep-wal" and not value:
        pending.keep_wal = True
    elif name == "signal":
        words = value.split(" ")
        if len(words) != 2 or words[0] not in SIGNALS or not NUMBER.fullmatch(words[1]):
            return False
        pending.signal, pending.signal_after = words[0], float(words[1])
    else:
        return False
    return True


def _setup_directive(scenario: Scenario, name: str, value: str) -> bool:
    """Apply ``@known``, ``@db``, ``@readonly`` or ``@data-under-mnt``; False if none."""
    if name == "known":
        scenario.known = value
    elif name == "db" and value in DB_KINDS:
        scenario.db = value
    elif name == "readonly" and not value:
        scenario.readonly = True
    elif name == "data-under-mnt" and not value:
        scenario.data_under_mnt = True
    else:
        return False
    return True


def unescape_stdin(value: str, where: str) -> str:
    r"""Turn an @stdin value's escapes into the characters they stand for.

    ``\n`` is a new line, ``\t`` a tab, ``\\`` one backslash and ``\xHH`` the
    character with hexadecimal code HH (``\x07``, or ``\x20`` for a space).

    Raises:
        ScenarioError: On any other backslash sequence, naming ``where``.
    """

    def replace(match: re.Match[str]) -> str:
        body = match.group(1)
        if body in SIMPLE_ESCAPES:
            return SIMPLE_ESCAPES[body]
        if match.group("hex"):
            return chr(int(match.group("hex"), 16))
        raise ScenarioError(
            f"{where}: unknown escape {match.group(0)!r} in @stdin; write \\n, \\t, \\\\ or \\xHH"
        )

    return ESCAPE.sub(replace, value)
