"""The QA scenario format: parse transcripts, and match expected output against actual output.

A scenario file is Markdown. Each scenario is a heading ``## QA-012 Title [tag, tag]``
followed by optional ``- key: value`` metadata, ``@directive`` lines and a transcript:

    $ tq add buy milk          a command (it must be tq; it runs without a shell)
    added #1  buy milk         expected standard output, one line each
    ! tq: some error           expected standard error
    [exit 1]                   expected exit status (default 0)
    ~ Title                    an expected toast line (a lone ~ is an empty one)

A line ``<BLANK>`` stands for an empty output line (real blank lines in the file are
ignored). Expected text (standard output, ``!`` and ``~`` lines) may contain ``<TIME>``
(a displayed date and time such as ``Wed 25 Nov 09:00``), ``<ANY>`` (any text) and
``<DIGITS:n>`` (the same n-digit number it stands for in a command; a bad one is refused
when the file is read); a line ``...`` matches any number of lines.

Directives: ``@db v1|v2|new|corrupt|empty|newer|directory`` (the starting database),
``@readonly`` (no write permission on the data directory), ``@data-under-mnt`` (the data
directory is a path under /mnt; not with @db or @readonly), ``@env KEY=value`` (before
the first command it applies to all of them, after a command only to the later ones),
``@known D-nn`` (expected to fail until that defect is fixed), ``@stdin text`` (input for
the next command; ``\\n``, ``\\t``, ``\\\\`` and ``\\xHH`` are escapes), ``@lock N`` (hold a
write lock on the database for N seconds), ``@keep-wal`` (leave the next command's writes
in the write-ahead log), ``@signal NAME N`` (send INT, TERM, HUP or KILL to the next
command after N seconds), ``@parallel N`` (run the next N commands at the same time; only
their exit status is checked, so follow them with a command that checks the result; no
@lock, @keep-wal or @signal on them, and no ``~`` line after them) and ``@stdout-closed``
(run the next command with its standard output already closed, as in
``tq list | head -0``). Also ``@tty`` (the next
command's standard input is a terminal), ``@db tasks N`` and ``@db damaged``, ``@noenter``
(no search permission on the data directory), ``@data-link-to-mnt`` (the data directory is
a link to a missing path under /mnt) and ``@fake-powershell [fail]`` (a fake powershell.exe
first on PATH; a ``~`` line needs it before it). ``@advance N`` moves the fake clock N seconds
ahead for the later commands; ``@clock YYYY-MM-DD HH:MM[:SS]`` pins it to that time.
A line ``[exit any]`` accepts any exit status. An empty standard-error line is ``!``,
``! `` or ``! <BLANK>``. In a command, ``<RANGE:1-5>`` stands for ``1 2 3 4 5`` and
``<DIGITS:n>`` for a number of n digits.
"""

from __future__ import annotations

import re
import shlex

from qa_lib.directives import apply_directive
from qa_lib.expand import expand_command, expand_digits
from qa_lib.model import Command, Pending, Scenario, ScenarioError

HEADING = re.compile(r"^## (QA-\d{3,}) (.+?)\s*\[([A-Za-z0-9_, -]+)\]\s*$")
METADATA = re.compile(r"^- ([a-z-]+): ?(.*)$")
EXIT_LINE = re.compile(r"^\[exit (\d+|any)\]$")


def parse_scenarios(text: str, source: str) -> list[Scenario]:
    """Read every scenario in a file's text.

    Args:
        text: The file text.
        source: The file name, used in error messages.

    Returns:
        The scenarios in file order.

    Raises:
        ScenarioError: If the text is malformed.
    """
    scenarios: list[Scenario] = []
    pending = Pending()
    for number, line in enumerate(text.splitlines(), 1):
        where = f"{source}:{number}"
        heading = HEADING.match(line)
        if heading:
            tags = [tag.strip() for tag in heading.group(3).split(",") if tag.strip()]
            scenarios.append(Scenario(heading.group(1), heading.group(2), tags, source, number))
            pending = Pending()
        elif line.startswith("## "):
            scenarios.append(Scenario("", "", [], source, number))  # an ordinary section
        elif scenarios and scenarios[-1].id:
            _read_line(scenarios[-1], line, where, pending)
    scenarios = [scenario for scenario in scenarios if scenario.id]
    _check(scenarios, source)
    return scenarios


def _read_line(scenario: Scenario, line: str, where: str, pending: Pending) -> None:
    """Apply one line to the current scenario, updating what is pending for the next command."""
    if line.startswith("$ "):
        scenario.commands.append(_command(line, where, pending))
        pending.parallel = max(pending.parallel - 1, 0)
        pending.stdin, pending.stdout_closed = None, False
        pending.lock_seconds, pending.keep_wal = None, False
        pending.signal, pending.signal_after = None, 0.0
        pending.tty = False
    elif line.startswith("@"):
        apply_directive(scenario, line, where, pending)
    elif scenario.commands and (line == "~" or line.startswith("~ ")):
        _toast_line(scenario, line, where)
    elif scenario.commands:
        _expected(scenario.commands[-1], line, where)
    elif METADATA.match(line):
        key, _, value = line[2:].partition(":")
        scenario.meta[key.strip()] = value.strip()


def _command(line: str, where: str, pending: Pending) -> Command:
    """The command of a ``$`` line, with the directives pending for it."""
    words = _split(line[2:], where)
    if not words or words[0] != "tq":
        raise ScenarioError(f"{where}: a scenario may only run tq, not {line[2:]!r}")
    try:
        expand_command(line[2:])  # a bad token is refused now, not when the command runs
    except ScenarioError as error:
        raise ScenarioError(f"{where}: {error}") from error
    number = int(where.rsplit(":", 1)[1])
    command = Command(line[2:].strip(), number, pending.stdin, pending.parallel > 0)
    command.stdout_closed = pending.stdout_closed
    command.lock_seconds = pending.lock_seconds
    command.keep_wal = pending.keep_wal
    command.signal, command.signal_after = pending.signal, pending.signal_after
    command.env = dict(pending.env)
    command.tty = pending.tty
    command.clock_offset, command.clock_at = pending.clock_offset, pending.clock_at
    if command.tty and (command.parallel or command.stdout_closed):
        raise ScenarioError(
            f"{where}: @tty cannot apply to a command run with @parallel or @stdout-closed"
        )
    if command.parallel and (command.lock_seconds or command.keep_wal or command.signal):
        raise ScenarioError(
            f"{where}: @lock, @keep-wal and @signal cannot apply to a command run with @parallel"
        )
    return command


def _toast_line(scenario: Scenario, line: str, where: str) -> None:
    """Record an expected toast line of the last command (``~ text``, or ``~`` when empty).

    Raises:
        ScenarioError: If the scenario has no ``@fake-powershell`` yet, the command ran
            with ``@parallel``, or the line has a bad ``<DIGITS:n>``.
    """
    if scenario.fake_powershell is None:
        raise ScenarioError(f"{where}: a '~' line needs @fake-powershell")
    if scenario.commands[-1].parallel:
        raise ScenarioError(f"{where}: a '~' line cannot follow a command run with @parallel")
    _check_digits(line, where)
    scenario.commands[-1].expected_toast.append(line[2:])


def _check_digits(line: str, where: str) -> None:
    """Refuse a bad ``<DIGITS:n>`` in an expected line now, not when the pass runs."""
    try:
        expand_digits(line)
    except ScenarioError as error:
        raise ScenarioError(f"{where}: {error}") from error


def _expected(command: Command, line: str, where: str) -> None:
    """Record an expected-output line of the last command."""
    _check_digits(line, where)
    if line.startswith("[exit"):
        match = EXIT_LINE.match(line)
        if match is None:
            raise ScenarioError(f"{where}: bad exit line {line!r}; write [exit N] or [exit any]")
        command.exit_code = None if match.group(1) == "any" else int(match.group(1))
    elif line == "!" or line.startswith("! "):
        text = line[2:]
        command.expected_err.append("" if text == "<BLANK>" else text)
    elif line == "<BLANK>":
        command.expected_out.append("")
    elif line.strip():
        command.expected_out.append(line)


def _split(command: str, where: str) -> list[str]:
    try:
        return shlex.split(command)
    except ValueError as error:
        raise ScenarioError(f"{where}: cannot read the command: {error}") from error


def _check(scenarios: list[Scenario], source: str) -> None:
    """Every scenario has a command, and IDs are unique in the file."""
    seen: set[str] = set()
    for scenario in scenarios:
        where = f"{source}:{scenario.line}"
        if scenario.id in seen:
            raise ScenarioError(f"{where}: duplicate scenario ID {scenario.id}")
        seen.add(scenario.id)
        if not scenario.commands:
            raise ScenarioError(f"{where}: {scenario.id} has no command")
