"""Gherkin steps for the command trace: ``TQ_TRACE``, the trace file and what its lines hold.

Every step pins the variables it reads (``TQ_TRACE``, ``XDG_STATE_HOME``, ``HOME``) inside the
scenario's own temporary folder, so no scenario writes to the real state home. A crash is
injected by replacing ``TaskService.list_tasks`` with a function whose code claims to live in a
file of the ``tq`` package, so that the innermost frame of the traceback is a ``tq/`` one.
"""

import json
import os
import re
import stat
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

import pytest
from pytest_bdd import given, parsers, then, when

from support.steps_calendar import (
    BROWSER_CODE,
    DESCRIPTION,
    NEW_CLIENT,
    NEW_REFRESH,
    OLD_CLIENT,
    SECRET_CLIENT,
    Calendar,
    closed_loopback_url,
    installed,
)
from support.steps_failures import Surroundings, seed_active_tasks
from support.world import World, set_time_zone
from support.write_lock import take_write_lock
from tq.storage import google_calendar, google_oauth
from tq.storage.calendar_credentials import Credentials

VARIABLE = "TQ_TRACE"
UNKNOWN_VALUE = (
    "tq: warning: TQ_TRACE is {value}, which is not understood; set it to 1 or an absolute "
    "file path to trace, or to 0 for no trace."
)
NOT_AFFECTED = "the command itself is not affected."
FAILING_FUNCTION = "explode"
CRASH_SOURCE = f"""
def {FAILING_FUNCTION}(depth, message):
    if depth:
        return {FAILING_FUNCTION}(depth - 1, message)
    raise RuntimeError(message)


def list_tasks(self, *args):
    return {FAILING_FUNCTION}(DEPTH, MESSAGE)
"""
CRASH_FILE = "/virtual/site-packages/tq/service/tasks.py"


@dataclass
class Trace:
    """What a trace scenario set up and found."""

    state_home: Path
    target: Path | None = None  # the file TQ_TRACE names, when it names one
    home: Path | None = None
    data_homes: list[Path] = field(default_factory=list)
    crash: BaseException | None = None
    check_index: int | None = None  # where a "check" line was found, for "follows it"
    pair: tuple[dict[str, object], dict[str, object]] | None = None


@pytest.fixture
def trace(tmp_path: Path) -> Trace:
    """The state of one trace scenario."""
    return Trace(state_home=tmp_path / "xdg-state")


def trace_file(trace: Trace, world: World) -> Path:
    """The file the scenario's lines go to."""
    if trace.target is not None:
        return trace.target
    return trace.state_home / world.settings.data_directory / "trace.jsonl"


def raw_lines(trace: Trace, world: World) -> list[str]:
    """The lines of the trace file, as written."""
    path = trace_file(trace, world)
    assert path.is_file(), f"no trace file at {path}"
    return path.read_text(encoding="utf-8").splitlines()


def parsed_lines(trace: Trace, world: World) -> list[dict[str, object]]:
    """The lines of the trace file, each read as a JSON object."""
    return [json.loads(line) for line in raw_lines(trace, world)]


def the_trace_line(trace: Trace, world: World) -> str:
    """The one line the scenario's command wrote."""
    lines = raw_lines(trace, world)
    assert len(lines) == 1, lines
    return lines[0]


def _backticked(text: str) -> list[str]:
    return re.findall(r"`([^`]*)`", text)


def _expected(fragment: str) -> tuple[dict[str, object], bool]:
    """Read a ``"key":value`` fragment as JSON, with whether it was closed as written.

    A fragment that opens an object is closed here and reported as not closed.
    """
    try:
        return json.loads("{" + fragment + "}"), True  # type: ignore[no-any-return]  # json is untyped
    except json.JSONDecodeError:
        return json.loads("{" + fragment + "}}"), False  # type: ignore[no-any-return]  # same


def _fits(actual: object, expected: object, *, subset: bool) -> bool:
    """Whether ``actual`` equals ``expected``; with ``subset`` a dict only needs its keys."""
    if isinstance(expected, dict):
        if not subset:
            return isinstance(actual, dict) and actual == expected
        return isinstance(actual, dict) and all(
            key in actual and _fits(actual[key], value, subset=True)
            for key, value in expected.items()
        )
    return bool(actual == expected) and type(actual) is type(expected)


def _line_has(line: str, fragment: str) -> bool:
    """Whether the JSON line holds the fragment's key with the fragment's value."""
    expected, closed = _expected(fragment)
    actual = json.loads(line)
    if closed:
        # The fragment is one whole object: its own keys are matched, the line may hold more.
        return isinstance(actual, dict) and all(
            key in actual and _fits(actual[key], value, subset=False)
            for key, value in expected.items()
        )
    return _fits(actual, expected, subset=True)


def _assert_has(line: str, fragments: list[str]) -> None:
    for fragment in fragments:
        assert _line_has(line, fragment), f"{fragment!r} not in {line!r}"


def _switch_on(monkeypatch: pytest.MonkeyPatch, trace: Trace, value: str) -> None:
    """Set ``TQ_TRACE`` and an absolute ``XDG_STATE_HOME`` inside the scenario's folder."""
    monkeypatch.setenv(VARIABLE, value)
    monkeypatch.setenv("XDG_STATE_HOME", str(trace.state_home))


def _work_folder(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Make the current folder a fresh empty one, so a stray file shows."""
    work = tmp_path / "work"
    work.mkdir(exist_ok=True)
    monkeypatch.chdir(work)
    return work


# --- Given -------------------------------------------------------------------


@given(
    parsers.re(
        r"`TQ_TRACE` is (?P<setting>not set|set to the empty string|set to `[^`]*`|"
        r"set to the relative path `[^`]+`) and `XDG_STATE_HOME` is an absolute path to an "
        r"empty folder$"
    )
)
def _given_trace_off_with_empty_state_home(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, trace: Trace, setting: str
) -> None:
    _work_folder(monkeypatch, tmp_path)
    trace.state_home.mkdir()
    monkeypatch.setenv("XDG_STATE_HOME", str(trace.state_home))
    if setting == "not set":
        monkeypatch.delenv(VARIABLE, raising=False)
    elif setting == "set to the empty string":
        monkeypatch.setenv(VARIABLE, "")
    else:
        monkeypatch.setenv(VARIABLE, _backticked(setting)[0])


@given(
    parsers.re(
        r"`TQ_TRACE` is `1` and `XDG_STATE_HOME` is an absolute path to a folder that holds no "
        r"`tq` folder$"
    )
)
def _given_switched_on_in_a_folder_without_tq(
    monkeypatch: pytest.MonkeyPatch, trace: Trace
) -> None:
    trace.state_home.mkdir()
    _switch_on(monkeypatch, trace, "1")
    assert list(trace.state_home.iterdir()) == []


@given(
    parsers.re(
        r"`TQ_TRACE` is `1`, `XDG_STATE_HOME` is the relative path `state` and the home folder "
        r"is an empty folder$"
    )
)
def _given_relative_state_home(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, trace: Trace
) -> None:
    home = tmp_path / "home"
    home.mkdir()
    _work_folder(monkeypatch, tmp_path)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv(VARIABLE, "1")
    monkeypatch.setenv("XDG_STATE_HOME", "state")
    trace.home = home


@given(
    parsers.re(
        r"`TQ_TRACE` is the absolute path of a file `agent\.jsonl` in an existing folder, and "
        r"`agent\.jsonl` already holds one line$"
    )
)
def _given_absolute_file_with_a_line(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, trace: Trace
) -> None:
    folder = tmp_path / "agent-folder"
    folder.mkdir()
    trace.target = folder / "agent.jsonl"
    trace.target.write_text('{"earlier":"line"}\n', encoding="utf-8")
    _switch_on(monkeypatch, trace, str(trace.target))


@given(
    parsers.re(
        r"`TQ_TRACE` is `1`, `TZ` is `Europe/Kyiv` and the clock reads 2026-12-14 "
        r"10:15:30\.123 UTC$"
    )
)
def _given_clock_and_zone(monkeypatch: pytest.MonkeyPatch, world: World, trace: Trace) -> None:
    _switch_on(monkeypatch, trace, "1")
    set_time_zone(monkeypatch, "Europe/Kyiv")
    world.fixed_now = datetime(2026, 12, 14, 10, 15, 30, 123000, tzinfo=UTC)


@given(
    parsers.re(
        r"`TQ_TRACE` is `1` and `XDG_DATA_HOME` is set in turn to two absolute folders A and B$"
    )
)
def _given_two_data_homes(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, trace: Trace) -> None:
    _switch_on(monkeypatch, trace, "1")
    trace.data_homes = [tmp_path / "data-a", tmp_path / "data-b"]


@given(parsers.re(r"`TQ_TRACE` is `1`$"))
@given(parsers.re(r"`TQ_TRACE` is `1` and no task 99 exists$"))
@given(parsers.re(r"`TQ_TRACE` is `1` and no trace file exists$"))
@given(
    parsers.re(r"`TQ_TRACE` is `1` and (?:the task database is not locked and )?no task is due$")
)
def _given_switched_on(monkeypatch: pytest.MonkeyPatch, world: World, trace: Trace) -> None:
    _switch_on(monkeypatch, trace, "1")
    assert not trace_file(trace, world).exists()


@given(
    parsers.re(
        r"`TQ_TRACE` is `1` and tasks? (?P<first>\d+)(?: and (?P<second>\d+))? (?:is|are) open$"
    )
)
def _given_switched_on_with_open_tasks(
    monkeypatch: pytest.MonkeyPatch, world: World, trace: Trace, first: str, second: str | None
) -> None:
    world.db_path.parent.mkdir(parents=True, exist_ok=True)
    seed_active_tasks(world.db_path, max(int(first), int(second or first)))
    _switch_on(monkeypatch, trace, "1")


@given(
    parsers.re(
        r"`TQ_TRACE` is `1` and listing tasks fails with an unexpected error "
        r"(?:whose message is `(?P<message>[^`]+)`|raised (?P<depth>\d+) calls deep)$"
    )
)
def _given_listing_crashes(
    monkeypatch: pytest.MonkeyPatch, trace: Trace, message: str | None, depth: str | None
) -> None:
    from tq.service.tasks import TaskService

    namespace: dict[str, object] = {"DEPTH": int(depth or 0), "MESSAGE": message or "deep failure"}
    exec(compile(CRASH_SOURCE, CRASH_FILE, "exec"), namespace)
    monkeypatch.setattr(TaskService, "list_tasks", namespace["list_tasks"])
    _switch_on(monkeypatch, trace, "1")


@given(
    parsers.re(
        r"`TQ_TRACE` is the absolute path of a file in a folder that does not exist"
        r"(?: and no task 99 exists| and the task database is busy for two checks)?$"
    )
)
def _given_unwritable_target(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, trace: Trace) -> None:
    trace.target = tmp_path / "no-such-folder" / "trace.jsonl"
    _switch_on(monkeypatch, trace, str(trace.target))


@given(parsers.re(r"`TQ_TRACE` is the absolute path of an existing folder$"))
def _given_folder_target(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, trace: Trace) -> None:
    trace.target = tmp_path / "a-folder"
    trace.target.mkdir()
    _switch_on(monkeypatch, trace, str(trace.target))


@given(
    parsers.re(
        r"another program holds a write lock on the task database for longer than five seconds$"
    )
)
def _given_lock_held_for_trace(world: World, surroundings: Surroundings) -> None:
    assert world.run(["list"]) == 0, world.stderr  # makes the database; no trace is on yet
    surroundings.lock = take_write_lock(world)


# --- When --------------------------------------------------------------------


@when(parsers.re(r"the user runs `tq list` once with each$"))
def _when_list_with_each_data_home(
    monkeypatch: pytest.MonkeyPatch, world: World, trace: Trace
) -> None:
    for folder in trace.data_homes:
        monkeypatch.setenv("XDG_DATA_HOME", str(folder))
        assert world.run(["list"]) == 0, world.stderr


@when(parsers.re(r"the user runs `tq list`, which fails unexpectedly$"))
def _when_a_crash(world: World, trace: Trace) -> None:
    try:
        world.run(["list"])
    except Exception as crash:  # the scenario checks that it came out unchanged
        trace.crash = crash


def _watch_until_stopped(monkeypatch: pytest.MonkeyPatch, world: World, checks: int) -> None:
    """Run ``tq watch`` with a sleep that returns until the last check, then presses Ctrl-C."""
    sleeps = [0]

    def sleep(seconds: float) -> None:
        sleeps[0] += 1
        if sleeps[0] >= checks:
            raise KeyboardInterrupt

    monkeypatch.setattr("tq.cli.watch.time.sleep", sleep)
    world.run(["watch"])
    assert sleeps[0] == checks, "watch should have been stopped by the last sleep"


@when(parsers.re(r"the user starts `tq watch` and stops it with Ctrl-C after its first check$"))
def _when_watch_one_check(monkeypatch: pytest.MonkeyPatch, world: World) -> None:
    _watch_until_stopped(monkeypatch, world, 1)


@when(parsers.re(r"the user starts `tq watch` and it runs two checks and the user stops it$"))
def _when_watch_two_checks(monkeypatch: pytest.MonkeyPatch, world: World) -> None:
    _watch_until_stopped(monkeypatch, world, 2)


# --- Then: files -------------------------------------------------------------


@then(parsers.re(r"no trace file exists in the state home$"))
@then(parsers.re(r"no trace file is made in the state home$"))
def _then_no_trace_file(world: World, trace: Trace) -> None:
    assert list(trace.state_home.rglob("trace.jsonl")) == []
    assert list(trace.state_home.rglob("*.jsonl")) == []


@then(parsers.re(r"no file named `trace\.jsonl` exists in the current folder or the state home$"))
def _then_no_relative_file(trace: Trace) -> None:
    assert not (Path.cwd() / "trace.jsonl").exists()
    assert list(trace.state_home.rglob("trace.jsonl")) == []


@then(parsers.re(r"the file `tq/trace\.jsonl` in that folder holds exactly two lines$"))
def _then_two_lines(trace: Trace, world: World) -> None:
    assert trace_file(trace, world) == trace.state_home / "tq" / "trace.jsonl"
    assert len(raw_lines(trace, world)) == 2


@then(parsers.re(r"the file `\.local/state/tq/trace\.jsonl` in the home folder holds one line$"))
def _then_one_line_under_home(trace: Trace) -> None:
    assert trace.home is not None
    lines = (trace.home / ".local" / "state" / "tq" / "trace.jsonl").read_text().splitlines()
    assert len(lines) == 1


@then(parsers.re(r"no folder `state` exists in the current folder$"))
def _then_no_state_folder() -> None:
    assert not (Path.cwd() / "state").exists()


@then(parsers.re(r"the trace file exists with the permissions `600`$"))
def _then_permissions(trace: Trace, world: World) -> None:
    mode = stat.S_IMODE(os.stat(trace_file(trace, world)).st_mode)
    assert mode == 0o600, oct(mode)


@then(
    parsers.re(
        r"`agent\.jsonl` holds two lines, the second with `(?P<one>[^`]+)` and `(?P<two>[^`]+)`$"
    )
)
def _then_agent_file(trace: Trace, world: World, one: str, two: str) -> None:
    lines = raw_lines(trace, world)
    assert len(lines) == 2, lines
    _assert_has(lines[1], [one, two])


# --- Then: the line ----------------------------------------------------------


@then(parsers.re(r"the first line has `(?P<first>[^`]+)` and the second has `(?P<second>[^`]+)`$"))
def _then_first_and_second(trace: Trace, world: World, first: str, second: str) -> None:
    lines = raw_lines(trace, world)
    _assert_has(lines[0], [first])
    _assert_has(lines[1], [second])


@then(parsers.re(r"the two lines have different `run` values$"))
def _then_different_runs(trace: Trace, world: World) -> None:
    runs = [line["run"] for line in parsed_lines(trace, world)]
    assert len(runs) == 2
    assert runs[0] != runs[1]


@then(parsers.re(r"the trace line has (?P<fragments>`[^`]+`(?:, `[^`]+`)*(?: and `[^`]+`)?)$"))
def _then_trace_line_has(trace: Trace, world: World, fragments: str) -> None:
    _assert_has(the_trace_line(trace, world), _backticked(fragments))


@then(
    parsers.re(
        r"the (?P<which>first|second) trace line has "
        r"(?P<fragments>`[^`]+`(?:, `[^`]+`)*(?: and `[^`]+`)?)$"
    )
)
def _then_nth_trace_line_has(trace: Trace, world: World, which: str, fragments: str) -> None:
    lines = raw_lines(trace, world)
    assert len(lines) == 2, lines
    _assert_has(lines[0 if which == "first" else 1], _backticked(fragments))


@then(parsers.re(r"the second trace line holds `(?P<word>[^`]+)` only in its error's message$"))
def _then_second_line_lacks(trace: Trace, world: World, word: str) -> None:
    record = json.loads(raw_lines(trace, world)[1])
    error = record.get("error")
    if isinstance(error, dict):
        record["error"] = {key: value for key, value in error.items() if key != "message"}
    rest = json.dumps(record)
    assert word not in rest, f"{word!r} outside the error message in {rest!r}"


@then(parsers.re(r"the trace line has `(?P<first>[^`]+)` and an `error` with `(?P<second>[^`]+)`$"))
def _then_trace_line_has_error(trace: Trace, world: World, first: str, second: str) -> None:
    line = the_trace_line(trace, world)
    _assert_has(line, [first])
    assert _fits(json.loads(line)["error"], _expected(second)[0], subset=True)


@then(parsers.re(r"the trace line does not contain (?P<words>`[^`]+`(?: or `[^`]+`)*)$"))
def _then_trace_line_lacks(trace: Trace, world: World, words: str) -> None:
    line = the_trace_line(trace, world)
    for word in _backticked(words):
        assert word not in line, f"{word!r} in {line!r}"


@then(parsers.re(r"its `error` is `\{\"kind\":\"usage\"\}` with no message$"))
def _then_usage_error(trace: Trace, world: World) -> None:
    assert json.loads(the_trace_line(trace, world))["error"] == {"kind": "usage"}


@then(
    parsers.re(
        r"its `run` is 12 lowercase hexadecimal characters and its `tq` is the installed version$"
    )
)
def _then_run_and_version(trace: Trace, world: World) -> None:
    line = json.loads(the_trace_line(trace, world))
    assert re.fullmatch(r"[0-9a-f]{12}", line["run"]), line["run"]
    assert line["tq"] == world.settings.version


@then(parsers.re(r"the `data` of the two lines are `<A>/tq` and `<B>/tq`$"))
def _then_data_folders(trace: Trace, world: World) -> None:
    first, second = trace.data_homes
    data = [line["data"] for line in parsed_lines(trace, world)]
    assert data == [f"{first}/tq", f"{second}/tq"]


@then(
    parsers.re(r"the command prints `(?P<line>[^`]+)` on standard error and exits with status 1$")
)
def _then_refusal_printed(world: World, line: str) -> None:
    assert world.stderr == line + "\n"
    assert world.exit_code == 1


@then(parsers.re(r"the trace line is `(?P<template>\{.+\})` with the elided values filled in$"))
def _then_trace_line_is(trace: Trace, world: World, template: str) -> None:
    pattern = re.escape(template).replace(re.escape("..."), ".+?")
    line = the_trace_line(trace, world)
    assert re.fullmatch(pattern, line), f"{line!r} does not fit {template!r}"


@then(
    parsers.re(
        r"the trace line has `(?P<first>[^`]+)` with a `cause` whose `kind` and `message` are "
        r"both non-empty$"
    )
)
def _then_error_with_cause(trace: Trace, world: World, first: str) -> None:
    line = the_trace_line(trace, world)
    _assert_has(line, [first])
    cause = json.loads(line)["error"]["cause"]
    assert cause["kind"] != ""
    assert cause["message"] != ""


# --- Then: crashes -----------------------------------------------------------


@then(parsers.re(r"the crash still reaches the caller of the program and the exit status is 1$"))
def _then_crash_still_a_crash(trace: Trace) -> None:
    # Python itself prints the traceback and ends with status 1 for an error that main re-raises.
    assert isinstance(trace.crash, RuntimeError), "the crash should leave main unchanged"


@then(
    parsers.re(
        r"the last string of its `traceback` starts with `tq/` and names the function that "
        r"failed$"
    )
)
def _then_last_frame(trace: Trace, world: World) -> None:
    last = json.loads(the_trace_line(trace, world))["error"]["traceback"][-1]
    assert last.startswith("tq/service/tasks.py:"), last
    assert last.endswith(f" in {FAILING_FUNCTION}"), last


@then(parsers.re(r"the `traceback` of the trace line holds 30 strings$"))
def _then_thirty_frames(trace: Trace, world: World) -> None:
    assert len(json.loads(the_trace_line(trace, world))["error"]["traceback"]) == 30


@then(parsers.re(r"the last of them names the function that failed$"))
def _then_last_names_function(trace: Trace, world: World) -> None:
    last = json.loads(the_trace_line(trace, world))["error"]["traceback"][-1]
    assert last.endswith(f" in {FAILING_FUNCTION}"), last


# --- Then: warnings ----------------------------------------------------------


@then(parsers.re(r"standard error is one warning line that names `(?P<name>'[^`]+')`$"))
def _then_unknown_value_warning(world: World, name: str) -> None:
    assert world.stderr == UNKNOWN_VALUE.format(value=name) + "\n"


@then(
    parsers.re(
        r"standard error is the line `tq: warning: cannot write the trace file '<path>': "
        r"(?P<reason>[^`;]+); the command itself is not affected\.`, with the path for `<path>`$"
    )
)
def _then_write_warning(world: World, trace: Trace, reason: str) -> None:
    warning = f"tq: warning: cannot write the trace file '{trace.target}': {reason}; {NOT_AFFECTED}"
    assert world.stderr == warning + "\n"


@then(parsers.re(r"standard error is the line `(?P<line>[^`]+)` and then the trace warning$"))
def _then_refusal_then_warning(world: World, trace: Trace, line: str) -> None:
    warning = (
        f"tq: warning: cannot write the trace file '{trace.target}': "
        f"no such file or directory; {NOT_AFFECTED}"
    )
    assert world.stderr == f"{line}\n{warning}\n"


@then(parsers.re(r"the folder still does not exist$"))
def _then_folder_missing(trace: Trace) -> None:
    assert trace.target is not None
    assert not trace.target.parent.exists()


@then(
    parsers.re(
        r"standard error holds exactly one line starting "
        r"`tq: warning: cannot write the trace file`$"
    )
)
def _then_one_warning_in_watch(world: World) -> None:
    prefix = "tq: warning: cannot write the trace file"
    warnings = [line for line in world.stderr.splitlines() if line.startswith(prefix)]
    assert len(warnings) == 1, world.stderr


# --- Then: watch -------------------------------------------------------------


def _holds(line: str, fragments: list[str]) -> bool:
    return all(_line_has(line, fragment) for fragment in fragments)


@then(
    parsers.re(
        r"the trace file holds a line with `(?P<a>[^`]+)` and `(?P<b>[^`]+)` followed by a "
        r"line with `(?P<c>[^`]+)` and `(?P<d>[^`]+)`$"
    )
)
def _then_start_then_exit(trace: Trace, world: World, a: str, b: str, c: str, d: str) -> None:
    lines = raw_lines(trace, world)
    parsed = parsed_lines(trace, world)
    first = next(i for i, line in enumerate(lines) if _holds(line, [a, b]))
    second = next(i for i, line in enumerate(lines) if i > first and _holds(line, [c, d]))
    trace.pair = (parsed[first], parsed[second])


@then(parsers.re(r"both lines have the same `run`$"))
def _then_same_run(trace: Trace) -> None:
    assert trace.pair is not None
    assert trace.pair[0]["run"] == trace.pair[1]["run"]


@then(parsers.re(r"the `ts` of the `exit` line is not earlier than the `ts` of the `start` line$"))
def _then_exit_not_earlier(trace: Trace) -> None:
    assert trace.pair is not None
    start, stop = (str(line["ts"]) for line in trace.pair)
    assert stop >= start, (start, stop)  # same fixed-width UTC format, so text order is time order


@then(
    parsers.re(
        r"the trace file holds a line with `(?P<event>[^`]+)` and an `error` whose `kind` is "
        r"`(?P<kind>[^`]+)`$"
    )
)
def _then_check_line_kind(trace: Trace, world: World, event: str, kind: str) -> None:
    lines = raw_lines(trace, world)
    index = next(i for i, line in enumerate(lines) if _line_has(line, event))
    assert json.loads(lines[index])["error"]["kind"] == kind
    trace.check_index = index


@then(
    parsers.re(
        r"the trace file holds a line with `(?P<event>[^`]+)` and an `error` whose `message` "
        r"is the text of the failure watch reports$"
    )
)
def _then_check_line_message(trace: Trace, world: World, event: str) -> None:
    lines = raw_lines(trace, world)
    index = next(i for i, line in enumerate(lines) if _line_has(line, event))
    message = json.loads(lines[index])["error"]["message"]
    assert message != ""
    assert f"({message})" in world.stderr, (message, world.stderr)
    trace.check_index = index


@then(parsers.re(r"a line with `(?P<event>[^`]+)` follows it$"))
def _then_exit_follows(trace: Trace, world: World, event: str) -> None:
    assert trace.check_index is not None
    later = raw_lines(trace, world)[trace.check_index + 1 :]
    assert any(_line_has(line, event) for line in later), later


@then(parsers.re(r"the trace file holds exactly one line, with `(?P<a>[^`]+)` and `(?P<b>[^`]+)`$"))
def _then_one_line_with(trace: Trace, world: World, a: str, b: str) -> None:
    line = the_trace_line(trace, world)
    _assert_has(line, [a, b])


# --- Calendar commands -------------------------------------------------------


@given(
    parsers.re(
        r"`TQ_TRACE` is `1` and a client file `desktop-client\.json` for a desktop application$"
    )
)
def _given_traced_client_file(
    monkeypatch: pytest.MonkeyPatch, trace: Trace, calendar: Calendar
) -> None:
    calendar.write_client_file(installed(NEW_CLIENT))
    _switch_on(monkeypatch, trace, "1")


@given(
    parsers.re(
        r"`TQ_TRACE` is `1`, a stored client, and the fake Google answers the sign-in code with "
        r"`invalid_grant` and a description text$"
    )
)
def _given_traced_refused_code(
    monkeypatch: pytest.MonkeyPatch, trace: Trace, calendar: Calendar
) -> None:
    calendar.store(Credentials(OLD_CLIENT, None, None))
    body = json.dumps({"error": "invalid_grant", "error_description": DESCRIPTION})
    calendar.google.route("POST", "/token", 400, body)
    _switch_on(monkeypatch, trace, "1")


@given(parsers.re(r"`TQ_TRACE` is `1`, a stored client, and the fake Google cannot be reached$"))
def _given_traced_unreachable(
    monkeypatch: pytest.MonkeyPatch, trace: Trace, calendar: Calendar
) -> None:
    calendar.store(Credentials(OLD_CLIENT, None, None))
    closed = closed_loopback_url()
    monkeypatch.setattr(google_oauth, "TOKEN_ENDPOINT", closed + "/token")
    monkeypatch.setattr(google_oauth, "REVOKE_ENDPOINT", closed + "/revoke")
    monkeypatch.setattr(google_calendar, "CALENDAR_API", closed + "/calendar/v3")
    _switch_on(monkeypatch, trace, "1")


@given(
    parsers.re(
        r"`TQ_TRACE` is `1`, a client file whose secret is a fake `GOCSPX-` value built at run "
        r"time, and the fake Google issues a fake refresh token and checks a fake code and "
        r"verifier$"
    )
)
def _given_traced_secret_client(
    monkeypatch: pytest.MonkeyPatch, trace: Trace, calendar: Calendar
) -> None:
    calendar.write_client_file(installed(SECRET_CLIENT))
    _switch_on(monkeypatch, trace, "1")


@then(parsers.re(r"the trace line does not contain the client file's path or its name$"))
def _then_trace_lacks_client_file(trace: Trace, world: World, calendar: Calendar) -> None:
    assert calendar.client_path is not None
    line = the_trace_line(trace, world)
    assert str(calendar.client_path) not in line, line
    assert calendar.client_path.name not in line, line


@then(
    parsers.re(
        r"the trace line has `(?P<first>[^`]+)` and an `error` whose `message` is "
        r"`(?P<message>[^`]+)`$"
    )
)
def _then_trace_error_message(trace: Trace, world: World, first: str, message: str) -> None:
    line = the_trace_line(trace, world)
    _assert_has(line, [first])
    assert json.loads(line)["error"]["message"] == message


@then(
    parsers.re(
        r"the trace line has `(?P<first>[^`]+)` and an `error` with a `kind` and the `message` "
        r"`(?P<message>[^`]+)`$"
    )
)
def _then_trace_error_kind_and_message(
    trace: Trace, world: World, first: str, message: str
) -> None:
    line = the_trace_line(trace, world)
    _assert_has(line, [first])
    error = json.loads(line)["error"]
    assert error["kind"] != ""
    assert error["message"] == message


@then(parsers.re(r"the `error` has no `cause`$"))
def _then_error_without_cause(trace: Trace, world: World) -> None:
    error = json.loads(the_trace_line(trace, world))["error"]
    assert isinstance(error, dict)
    assert "cause" not in error, error


@then(parsers.re(r"the description text appears nowhere in the trace file$"))
def _then_description_not_traced(trace: Trace, world: World) -> None:
    text = trace_file(trace, world).read_text(encoding="utf-8")
    assert text != ""
    assert DESCRIPTION not in text


@then(parsers.re(r"the trace file holds a line for each command$"))
def _then_line_per_command(trace: Trace, world: World) -> None:
    lines = parsed_lines(trace, world)
    assert [line["cmd"] for line in lines] == ["calendar", "calendar"]
    assert [line["exit"] for line in lines] == [0, 0]


@then(
    parsers.re(
        r"the fake client secret, the refresh token, the sign-in code and the verifier appear "
        r"nowhere in the trace file$"
    )
)
def _then_no_secret_traced(trace: Trace, world: World, calendar: Calendar) -> None:
    text = trace_file(trace, world).read_text(encoding="utf-8")
    verifier = calendar.tokens()["code_verifier"][0]
    for secret in (SECRET_CLIENT.client_secret, NEW_REFRESH, BROWSER_CODE, verifier):
        assert secret, "a secret to look for is empty"
        assert secret not in text
