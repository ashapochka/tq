"""The red-run judge of the workflow script (ADR-23, RK-07).

It reads the short summary that ``pytest -rA`` prints: one ``OUTCOME test-id - message`` line
per test. A check script: in the devops engineer's lane, watched at G2.
"""

import os
import re
from collections.abc import Sequence
from pathlib import Path

from flow_steps import TAIL, Judge, Step, Verdict

RED_ARGV = ("uv", "run", "pytest", "-q", "-rA", "--continue-on-collection-errors")
RED_ENV = (("COLUMNS", "250"),)  # pytest cuts summary lines to the terminal width
# An id is a run of non-space characters, or one whose bracketed parameter part may hold
# spaces: up to the first "]" that ends the line or comes before " - " and the message.
OUTCOME = re.compile(r"^(PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS) (\S*\[.*?\]|\S+)(?: - (.*))?$")


def red_step(ids: Sequence[str], passing: Sequence[str]) -> Step:
    """The red run: ``RED_ARGV`` with every id (``ids`` then ``passing``)."""
    return Step("red run", (*RED_ARGV, *ids, *passing), red_judge(ids, passing), RED_ENV)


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


def red_judge(ids: Sequence[str], passing: Sequence[str]) -> Judge:
    """ok when each test failed, or passed if a ``passing`` id covers it, and every id ran."""

    def judge(code: int, output: str) -> Verdict:
        ran = [
            (match[1], _absolute(match[2]), match[3])
            for line in output.splitlines()
            if (match := OUTCOME.match(line))
        ]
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
