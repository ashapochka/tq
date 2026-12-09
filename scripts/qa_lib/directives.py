"""Read the ``@directive`` lines of a QA scenario."""

from __future__ import annotations

import re

from qa_lib.clock_directive import read_clock
from qa_lib.model import Pending, Scenario, ScenarioError

NUMBER = re.compile(r"\d+(\.\d+)?")
# The ".?" alternative matches any other character after a backslash, or none at the end of
# the value, so every bad escape (a lone trailing backslash included) is found and refused.
ESCAPE = re.compile(r"\\(x(?P<hex>[0-9a-fA-F]{2})|.?)", re.DOTALL)
SIMPLE_ESCAPES = {"n": "\n", "t": "\t", "\\": "\\"}
DB_KINDS = {"v1", "v2", "new", "corrupt", "empty", "newer", "directory", "damaged"}
TASKS = re.compile(r"tasks ([1-9][0-9]*)")  # the value of @db tasks N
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
    _check_clashes(scenario)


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
    """Apply ``@lock``, ``@advance``, ``@clock``, ``@keep-wal``, ``@tty`` or ``@signal``.

    Returns False if the line is none of them or its value is bad.
    """
    if name == "lock" and NUMBER.fullmatch(value) and float(value) > 0:
        pending.lock_seconds = float(value)
    elif name == "advance" and value.isascii() and value.isdigit() and int(value) > 0:
        pending.clock_offset += int(value)
    elif name == "clock":
        return _clock_directive(value, pending)
    elif name == "keep-wal" and not value:
        pending.keep_wal = True
    elif name == "tty" and not value:
        pending.tty = True
    elif name == "signal":
        words = value.split(" ")
        if len(words) != 2 or words[0] not in SIGNALS or not NUMBER.fullmatch(words[1]):
            return False
        pending.signal, pending.signal_after = words[0], float(words[1])
    else:
        return False
    return True


def _clock_directive(value: str, pending: Pending) -> bool:
    """Apply ``@clock``; returns False if its value is not a usable moment."""
    instant = read_clock(value, pending.env.get("TZ"))
    if instant is None:  # not "if not instant": instant 0 is the epoch, a valid value
        return False
    pending.clock_at = instant
    # A @clock discards the seconds of earlier @advance lines (ADR-43, decision 3).
    pending.clock_offset = 0
    return True


def _setup_directive(scenario: Scenario, name: str, value: str) -> bool:
    """Apply a directive that sets up the scenario's world; False if it is none."""
    if name == "known":
        scenario.known = value
    elif name == "db":
        return _db_directive(scenario, value)
    elif name == "fake-powershell" and value in ("", "fail"):
        scenario.fake_powershell = value or "ok"
    elif name == "readonly" and not value:
        scenario.readonly = True
    elif name == "noenter" and not value:
        scenario.noenter = True
    elif name == "data-under-mnt" and not value:
        scenario.data_under_mnt = True
    elif name == "data-link-to-mnt" and not value:
        scenario.data_link_to_mnt = True
    else:
        return False
    return True


def _db_directive(scenario: Scenario, value: str) -> bool:
    """Apply ``@db <kind>`` or ``@db tasks N``; False if the value is neither."""
    tasks = TASKS.fullmatch(value)
    if value in DB_KINDS:
        scenario.db = value
    elif tasks:
        scenario.db, scenario.db_tasks = "tasks", int(tasks.group(1))
    else:
        return False
    return True


def _check_clashes(scenario: Scenario) -> None:
    """Refuse the setups that cannot go together.

    Raises:
        ScenarioError: Naming the scenario's heading.
    """
    heading = f"{scenario.source}:{scenario.line}"
    other_setup = bool(scenario.db or scenario.readonly or scenario.noenter)
    if scenario.data_under_mnt and (other_setup or scenario.data_link_to_mnt):
        raise ScenarioError(
            f"{heading}: @data-under-mnt cannot be combined with "
            "@db, @readonly, @noenter or @data-link-to-mnt"
        )
    if scenario.data_link_to_mnt and other_setup:
        raise ScenarioError(
            f"{heading}: @data-link-to-mnt cannot be combined with @db, @readonly or @noenter"
        )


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
