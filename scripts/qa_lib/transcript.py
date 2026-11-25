"""The QA scenario format: parse transcripts, and match expected output against actual output.

A scenario file is Markdown. Each scenario is a heading ``## QA-012 Title [tag, tag]``
followed by optional ``- key: value`` metadata, ``@directive`` lines and a transcript:

    $ tq add buy milk          a command (it must be tq; it runs without a shell)
    added #1  buy milk         expected standard output, one line each
    ! tq: some error           expected standard error
    [exit 1]                   expected exit status (default 0)

A line ``<BLANK>`` stands for an empty output line (real blank lines in the file are
ignored). Expected text may contain ``<TIME>`` (a displayed date and time such as
``Wed 25 Nov 09:00``) and ``<ANY>`` (any text); a line ``...`` matches any number of
lines.

Directives: ``@db v1|v2|new|corrupt`` (the starting database), ``@readonly`` (no write
permission on the data directory), ``@env KEY=value``, ``@known D-nn`` (expected to fail
until that defect is fixed), ``@stdin text`` (input for the next command) and
``@parallel N`` (run the next N commands at the same time; only their exit status is
checked, so follow them with a command that checks the result) and ``@stdout-closed``
(run the next command with its standard output already closed, as in ``tq list | head -0``).
A line ``[exit any]`` accepts any exit status. In a command, ``<RANGE:1-5>`` stands for
``1 2 3 4 5``.
"""

from __future__ import annotations

import re
import shlex
from dataclasses import dataclass, field

HEADING = re.compile(r"^## (QA-\d{3,}) (.+?)\s*\[([A-Za-z0-9_, -]+)\]\s*$")
METADATA = re.compile(r"^- ([a-z-]+): ?(.*)$")
EXIT_LINE = re.compile(r"^\[exit (\d+|any)\]$")
DB_KINDS = {"v1", "v2", "new", "corrupt"}


class ScenarioError(ValueError):
    """A scenario file is malformed; the message says where."""


@dataclass
class Command:
    """One ``tq`` command of a scenario and what it is expected to print."""

    text: str
    line: int
    stdin: str | None = None
    parallel: bool = False
    stdout_closed: bool = False
    expected_out: list[str] = field(default_factory=list)
    expected_err: list[str] = field(default_factory=list)
    exit_code: int | None = 0


@dataclass
class Scenario:
    """A scenario: identity, tags, setup and commands."""

    id: str
    title: str
    tags: list[str]
    source: str
    line: int
    meta: dict[str, str] = field(default_factory=dict)
    env: dict[str, str] = field(default_factory=dict)
    db: str | None = None
    readonly: bool = False
    known: str | None = None
    commands: list[Command] = field(default_factory=list)


@dataclass
class Pending:
    """Directives that apply to the next command(s) of the scenario being read."""

    parallel: int = 0
    stdin: str | None = None
    stdout_closed: bool = False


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
        words = _split(line[2:], where)
        if not words or words[0] != "tq":
            raise ScenarioError(f"{where}: a scenario may only run tq, not {line[2:]!r}")
        number = int(where.rsplit(":", 1)[1])
        command = Command(line[2:].strip(), number, pending.stdin, pending.parallel > 0)
        command.stdout_closed = pending.stdout_closed
        scenario.commands.append(command)
        pending.parallel = max(pending.parallel - 1, 0)
        pending.stdin, pending.stdout_closed = None, False
    elif line.startswith("@"):
        _directive(scenario, line, where, pending)
    elif scenario.commands:
        _expected(scenario.commands[-1], line, where)
    elif METADATA.match(line):
        key, _, value = line[2:].partition(":")
        scenario.meta[key.strip()] = value.strip()


def _expected(command: Command, line: str, where: str) -> None:
    """Record an expected-output line of the last command."""
    if line.startswith("[exit"):
        match = EXIT_LINE.match(line)
        if match is None:
            raise ScenarioError(f"{where}: bad exit line {line!r}; write [exit N] or [exit any]")
        command.exit_code = None if match.group(1) == "any" else int(match.group(1))
    elif line.startswith("! "):
        command.expected_err.append(line[2:])
    elif line == "<BLANK>":
        command.expected_out.append("")
    elif line.strip():
        command.expected_out.append(line)


def _directive(scenario: Scenario, line: str, where: str, pending: Pending) -> None:
    """Apply an ``@directive`` line."""
    name, _, value = line[1:].partition(" ")
    value = value.strip()
    if name == "parallel" and value.isdigit():
        pending.parallel = int(value)
    elif name == "stdin":
        pending.stdin = value.replace("\\n", "\n") + "\n"
    elif name == "stdout-closed":
        pending.stdout_closed = True
    elif name == "readonly":
        scenario.readonly = True
    elif name == "known":
        scenario.known = value
    elif name == "db" and value in DB_KINDS:
        scenario.db = value
    elif name == "env" and "=" in value:
        key, _, setting = value.partition("=")
        scenario.env[key] = setting
    else:
        raise ScenarioError(f"{where}: unknown directive or bad value: {line!r}")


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
