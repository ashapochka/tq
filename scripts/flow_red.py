"""The red task of the workflow script: its steps, the lane-fingerprint step it shares with green,
its id check and the red-run judge (ADR-23, RK-07).

It reads the short summary that ``pytest -rA`` prints: one ``OUTCOME test-id - message`` line
per test. For a module that fails at import it also reads the message line of its
``ERROR collecting`` section (the first ``E`` line not starting with whitespace).
A check script: in the devops engineer's lane, watched at G2.
"""

import os
import re
from collections.abc import Sequence
from pathlib import Path

from flow_qa import PY
from flow_steps import TAIL, Judge, Step, Verdict, exit_zero

FINGERPRINT = (*PY, "scripts/lane_fingerprint.py")
RED_ARGV = ("uv", "run", "pytest", "-q", "-rA", "--continue-on-collection-errors")
RED_ENV = (("COLUMNS", "250"),)  # pytest cuts summary lines to the terminal width
# An id is a run of non-space characters, or one whose bracketed parameter part may hold
# spaces: up to the first "]" that ends the line or comes before " - " and the message.
OUTCOME = re.compile(r"^(PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS) (\S*\[.*?\]|\S+)(?: - (.*))?$")

# The header of a collection error's section in pytest's ERRORS part.
COLLECTING = re.compile(r"^_+ ERROR collecting (\S+) _+$")


def fingerprint_step(action: str, lane: str, folder: str) -> Step:
    """Check or save a lane's fingerprint in ``folder``."""
    return Step(f"fingerprint {action} {lane}", (*FINGERPRINT, action, lane, folder), exit_zero)


def red_step(ids: Sequence[str], passing: Sequence[str]) -> Step:
    """The red run: ``RED_ARGV`` with every id (``ids`` then ``passing``)."""
    return Step("red run", (*RED_ARGV, *ids, *passing), red_judge(ids, passing), RED_ENV)


def red_steps(
    test_fp: str, maker_fp: str, ids: Sequence[str], passing: Sequence[str], lane: str = "code"
) -> tuple[Step, ...]:
    """Check the test lane, run the red tests, save the next maker's lane (fingerprint folders)."""
    return (
        fingerprint_step("check", "test", test_fp),
        red_step(ids, passing),
        fingerprint_step("save", lane, maker_fp),
    )


def id_problem(ids: Sequence[str], passing: Sequence[str]) -> str | None:
    """What is wrong with the ids of a red run (a message), or None when they are usable."""
    bad = [value for value in (*ids, *passing) if value != value.strip() or not value]
    if bad:
        return f"an empty id, or one with spaces at its ends: '{bad[0]}'"
    if not ids and not passing:
        return "red needs at least one id or --passing id"
    return None


def covers(given: str, test_id: str) -> bool:
    """Whether ``test_id`` is the given id, a test in it, or one of its parameters."""
    folder = given.rstrip("/") + "/"
    prefixes = (given,) if given.endswith("::") else (f"{given}::", f"{given}[", folder)
    return test_id == given or test_id.startswith(prefixes)


def _absolute(test_id: str) -> str:
    """Pytest prints a file outside the current folder as ``../..``; give it back as absolute."""
    if not test_id.startswith(".."):
        return test_id
    return os.path.normpath(Path.cwd() / test_id)


def collection_errors(output: str) -> dict[str, str]:
    """The message of each ``ERROR collecting <path>`` section, by path as printed.

    It is the first ``E`` line whose text after the prefix does not start with whitespace;
    a syntax error's indented ``E`` lines come before it and are passed over.
    """
    messages: dict[str, str] = {}
    path: str | None = None
    for line in output.splitlines():
        if header := COLLECTING.match(line):
            path = header[1]
        elif line.startswith(("___", "===")):
            path = None  # another section starts: this one had no E line
        elif path and line.startswith("E   ") and not line[4:5].isspace():
            messages[path] = line[4:].strip()
            path = None
    return messages


def _section_message(errors: dict[str, str], test_id: str) -> str:
    """The message of the section for ``test_id``, or "" when it has none.

    The section header names the path from pytest's rootdir, which can be only the file name
    when the file is outside the current folder; so a header path also matches the end of the id.
    """
    if test_id in errors:
        return errors[test_id]
    for path, message in errors.items():
        if test_id.endswith(f"/{path}"):
            return message
    return ""


def _outcomes(output: str) -> list[tuple[str, str, str]]:
    """Each outcome line as (outcome, absolute test id, message)."""
    errors = collection_errors(output)
    ran: list[tuple[str, str, str]] = []
    for line in output.splitlines():
        if match := OUTCOME.match(line):
            test_id = _absolute(match[2])
            # Only a module's ERROR line has a matching section.
            ran.append((match[1], test_id, match[3] or _section_message(errors, test_id)))
    return ran


def red_judge(ids: Sequence[str], passing: Sequence[str]) -> Judge:
    """ok when each test failed, or passed if a ``passing`` id covers it, and every id ran."""

    def judge(code: int, output: str) -> Verdict:
        ran = _outcomes(output)
        if not ran:
            tail = tuple(output.splitlines()[-TAIL:])
            return Verdict(False, f"no test ran (pytest exit {code})", tail)
        details: list[str] = []
        as_expected = 0
        # A collection error names a module (no "::"): the tests inside it never ran.
        modules = [
            test_id for outcome, test_id, _ in ran if outcome == "ERROR" and "::" not in test_id
        ]
        for outcome, test_id, message in ran:
            if test_id in modules:
                should_pass = any(
                    covers(given, test_id) or covers(test_id, given) for given in passing
                )
                expected = not should_pass
            else:
                should_pass = any(covers(given, test_id) for given in passing)
                expected = outcome == ("PASSED" if should_pass else "FAILED")
            as_expected += expected
            line = f"{outcome:<7} {test_id}  {message or ''}"
            if not expected:
                line += f"  (unexpected: expected to {'pass' if should_pass else 'fail'})"
            details.append(line.rstrip())
        missing = [
            given
            for given in (*ids, *passing)
            if not any(covers(given, test_id) for _, test_id, _ in ran)
            and not any(covers(module, given) for module in modules)
        ]
        details.extend(f"MISSING {given}  (no test ran)" for given in missing)
        if missing:
            # Pytest cannot run a node id inside a module that fails at import.
            details.extend(
                f"HINT    {module} fails at import: give it by its path, "
                "not its node ids, so the other ids run"
                for module in modules
                if any(covers(module, given) and given != module for given in (*ids, *passing))
            )
        ok = as_expected == len(ran) and not missing
        return Verdict(ok, f"{as_expected} of {len(ran)} tests as expected", tuple(details))

    return judge
