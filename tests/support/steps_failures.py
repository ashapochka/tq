"""Step definitions for failure reporting and the task-ID limits.

The surroundings are broken for real where that is cheap and safe: folder
permissions with ``chmod``, a text file in place of the database, a write lock
held by a second SQLite connection, and a real pipe whose reader has gone away.
Only the busy timeout is shortened, so the "busy" scenario takes 0.2 s instead of
5 s; the end-to-end test keeps the real timeout.
"""

import contextlib
import io
import os
import re
import shlex
import sqlite3
import stat
import threading
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import TextIO

import pytest
from pytest_bdd import given, parsers, then, when

from support.configuration import configured_settings
from support.steps_common import WINDOWS_MOUNT_LOCATION
from support.world import TerminalInput, World, set_time_zone
from support.write_lock import take_write_lock

NOT_A_DATABASE = b"These are my notes, not a database.\n"


@dataclass
class Surroundings:
    """What a scenario broke, so it can be checked and put right afterwards."""

    lock: sqlite3.Connection | None = None
    timer: threading.Timer | None = None  # releases the lock soon, in "busy for a moment"
    read_only: list[Path] = field(default_factory=list)
    file_before: bytes | None = None  # the database file as the scenario left it, for "unchanged"
    folder_files: dict[str, bytes] = field(default_factory=dict)  # a folder's files, same use


@pytest.fixture
def surroundings() -> Iterator[Surroundings]:
    """Break things for one scenario; always release the lock and restore permissions."""
    state = Surroundings()
    yield state
    if state.timer is not None:
        state.timer.join()
    if state.lock is not None:
        state.lock.close()
    for folder in state.read_only:
        folder.chmod(stat.S_IRWXU)


def _skip_if_root() -> None:
    if os.geteuid() == 0:
        pytest.skip("root ignores folder permissions, so the failure cannot be produced")


def _make_read_only(folder: Path, surroundings: Surroundings) -> None:
    _skip_if_root()
    folder.chmod(stat.S_IRUSR | stat.S_IXUSR)
    surroundings.read_only.append(folder)


def seed_active_tasks(
    db_path: Path,
    count: int,
    completed_utc: int | None = None,
    removed_utc: int | None = None,
) -> None:
    """Store ``count`` tasks with IDs 1 to ``count`` in one transaction.

    The tasks are active, done at ``completed_utc`` when that is given, or in the bin
    since ``removed_utc`` when that is given.
    """
    from tq.storage.task_store import TaskStore  # creates the file and the schema

    TaskStore(db_path, configured_settings()).close()
    connection = sqlite3.connect(db_path)
    try:
        with connection:
            connection.executemany(
                "INSERT INTO tasks (title, created_utc, completed_utc, removed_utc) "
                "VALUES (?, ?, ?, ?)",
                # Long titles make each listed line about 60 bytes: 20 tasks fit in one
                # 8192-byte write, and 20,000 overflow the 64 KB pipe buffer.
                [
                    (f"task {number} " + "." * 40, 1_795_000_000, completed_utc, removed_utc)
                    for number in range(1, count + 1)
                ],
            )
    finally:
        connection.close()


# --- Given -------------------------------------------------------------------


@given(
    parsers.re(
        r"the data location exists and holds a task database, but the user may not write to it$"
    )
)
def _given_location_not_writable(world: World, surroundings: Surroundings) -> None:
    assert world.run(["add", "existing task"]) == 0, world.stderr
    _make_read_only(world.db_path.parent, surroundings)


@given(
    parsers.re(
        r"the data location does not exist and the folder that would contain it may not be "
        r"written$"
    )
)
def _given_parent_not_writable(world: World, surroundings: Surroundings) -> None:
    world.data_home.mkdir(parents=True)
    _make_read_only(world.data_home, surroundings)


@given(parsers.re(r"the task database file holds text that is not a database$"))
def _given_not_a_database(world: World, surroundings: Surroundings) -> None:
    world.db_path.parent.mkdir(parents=True)
    world.db_path.write_bytes(NOT_A_DATABASE)
    surroundings.file_before = NOT_A_DATABASE


@given(parsers.re(r"the task database holds (?P<count>\d+) tasks$"))
def _given_database_holds_tasks(world: World, count: str) -> None:
    world.db_path.parent.mkdir(parents=True, exist_ok=True)
    seed_active_tasks(world.db_path, int(count))


@given(
    parsers.re(
        r"the beginning of the file is intact, but the part of the file that holds the tasks "
        r"is overwritten with other bytes, so that `tq list` must read the damaged part$"
    )
)
def _given_pages_overwritten(world: World, surroundings: Surroundings) -> None:
    connection = sqlite3.connect(world.db_path)
    try:
        page_size = connection.execute("PRAGMA page_size").fetchone()[0]
    finally:
        connection.close()
    size = world.db_path.stat().st_size
    assert size > 2 * page_size, "the file should hold more than its first page"
    with world.db_path.open("r+b") as file:  # keep page 1: the header and the schema stay intact
        file.seek(page_size)
        file.write(b"\xff" * (size - page_size))
    surroundings.file_before = world.db_path.read_bytes()


@given(
    parsers.re(
        r"the task database was made by a version of `tq` whose schema version is "
        r"(?P<version>\d+)$"
    )
)
def _given_newer_database(world: World, surroundings: Surroundings, version: str) -> None:
    from tq.storage.task_store import TaskStore  # creates the file and the schema

    world.db_path.parent.mkdir(parents=True, exist_ok=True)
    TaskStore(world.db_path, configured_settings()).close()
    connection = sqlite3.connect(world.db_path)
    try:
        connection.execute(f"PRAGMA user_version = {int(version)}")
    finally:
        connection.close()
    surroundings.file_before = world.db_path.read_bytes()


@given(parsers.re(r"a folder holding one file stands where the task database file should be$"))
def _given_folder_with_a_file(world: World, surroundings: Surroundings) -> None:
    world.db_path.mkdir(parents=True)
    (world.db_path / "note.txt").write_bytes(b"keep me\n")
    surroundings.folder_files = {"note.txt": b"keep me\n"}


@given(parsers.re(r"a folder stands where the task database file should be$"))
def _given_folder(world: World) -> None:
    world.db_path.mkdir(parents=True)


@given(parsers.re(r"the user may still enter the data location and read the files in it$"))
def _given_may_still_enter(world: World) -> None:
    assert os.access(world.db_path.parent, os.R_OK | os.X_OK)


@given(parsers.re(r'the data location holds a task database with the task "(?P<title>[^"]+)"$'))
def _given_location_with_task(world: World, title: str) -> None:
    assert world.run(["add", title]) == 0, world.stderr


@given(parsers.re(r"the data location holds a task database$"))
def _given_location_with_database(world: World) -> None:
    assert world.run(["list"]) == 0, world.stderr


@given(
    parsers.re(
        r"the user has no permission at all on the data location: not to enter it, list it "
        r"or write to it$"
    )
)
def _given_no_permission(world: World, surroundings: Surroundings) -> None:
    _skip_if_root()
    folder = world.db_path.parent
    folder.chmod(0)
    surroundings.read_only.append(folder)


@given(
    parsers.re(
        r"another program holds a write lock on the task database and keeps it for longer "
        r"than five seconds$"
    )
)
def _given_lock_held(world: World, surroundings: Surroundings) -> None:
    assert world.run(["list"]) == 0, world.stderr
    surroundings.lock = take_write_lock(world)


@given(
    parsers.re(
        r"another program holds a write lock on the task database and releases it after about "
        r"one second$"
    )
)
def _given_lock_released_soon(world: World, surroundings: Surroundings) -> None:
    # The configured 5 s timeout stays; the timer releases the lock after 0.3 s, far inside it.
    assert world.run(["list"]) == 0, world.stderr
    lock = take_write_lock(world, shorten_timeout=False, release_from_timer=True)
    surroundings.lock = lock
    surroundings.timer = threading.Timer(0.3, lock.execute, ["ROLLBACK"])
    surroundings.timer.start()


@given(parsers.re(r"20 000 active tasks, more than a pipe can hold$"))
def _given_more_than_a_pipe(world: World) -> None:
    world.db_path.parent.mkdir(parents=True, exist_ok=True)
    seed_active_tasks(world.db_path, 20_000)


@given(parsers.re(r"(?P<count>\d+) active tasks(?: with IDs 1 to (?P=count))?$"))
def _given_active_tasks(world: World, count: str) -> None:
    world.db_path.parent.mkdir(parents=True, exist_ok=True)
    seed_active_tasks(world.db_path, int(count))


@given(parsers.re(r"(?P<count>\d+) done tasks with IDs 1 to (?P=count)$"))
def _given_done_tasks(world: World, count: str) -> None:
    world.db_path.parent.mkdir(parents=True, exist_ok=True)
    seed_active_tasks(world.db_path, int(count), completed_utc=1_795_000_100)


@given(parsers.re(r"(?P<count>\d+) tasks in the bin with IDs 1 to (?P=count)$"))
def _given_tasks_in_bin(world: World, count: str) -> None:
    world.db_path.parent.mkdir(parents=True, exist_ok=True)
    seed_active_tasks(world.db_path, int(count), removed_utc=1_795_000_100)


@given(parsers.re(r"the data location is a symbolic link to a folder under `/mnt`$"))
def _given_data_location_links_to_windows_mount(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Point the data home at a link in the test's folder that leads under ``/mnt``."""
    target = Path(WINDOWS_MOUNT_LOCATION)
    assert not target.exists(), f"{target} exists; the scenario needs it to be absent"
    link = tmp_path / "link-to-windows-mount"
    link.symlink_to(target)
    monkeypatch.setenv("XDG_DATA_HOME", str(link))


@given(parsers.re(r"the line `(?P<line>[^`]+)` is waiting on standard input$"))
def _given_line_waiting(world: World, line: str) -> None:
    world.waiting_input = line + "\n"


@given(parsers.re(r"`TZ` is set to `(?P<zone>[^`]+)`(?:, the rule for .+)?$"))
def _given_tz_is_set(world: World, monkeypatch: pytest.MonkeyPatch, zone: str) -> None:
    set_time_zone(monkeypatch, zone)


@given(parsers.re(r"the current time is 2026-11-24 08:00 UTC$"))
def _given_current_time_in_utc(world: World) -> None:
    world.fixed_now = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)


def _damage_configuration(world: World, monkeypatch: pytest.MonkeyPatch, file: Path) -> None:
    """Make ``tq`` read ``file`` as its configuration file, through the real entry point."""
    from tq.storage import configuration

    monkeypatch.setattr(configuration, "CONFIGURATION_FILE", file)
    world.configuration_file = file
    world.through_entry_point = True


@given(parsers.re(r"the configuration file of the installed `tq` is missing$"))
def _given_configuration_missing(
    world: World, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _damage_configuration(world, monkeypatch, tmp_path / "no-such-config.toml")


@given(
    parsers.re(r"the configuration file of the installed `tq` holds text that cannot be parsed$")
)
def _given_configuration_unparsable(
    world: World, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    file = tmp_path / "config.toml"
    file.write_text("version = \n", encoding="utf-8")
    _damage_configuration(world, monkeypatch, file)


@given(parsers.re(r"the configuration file of the installed `tq` has no version$"))
def _given_configuration_without_version(
    world: World, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from tq.storage.configuration import CONFIGURATION_FILE

    lines = CONFIGURATION_FILE.read_text(encoding="utf-8").splitlines(keepends=True)
    kept = [line for line in lines if not line.startswith("version")]
    assert len(kept) == len(lines) - 1, "the real file should have exactly one version line"
    file = tmp_path / "config.toml"
    file.write_text("".join(kept), encoding="utf-8")
    _damage_configuration(world, monkeypatch, file)


# --- When --------------------------------------------------------------------


@when(
    parsers.re(
        r"the user runs `tq (?P<command>done|undo|rm|restore|purge)(?P<yes> --yes)?` with the "
        r"(?P<count>\d+) IDs (?P<first>\d+) to (?P<last>\d+)$"
    )
)
def _when_many_ids(
    world: World, command: str, yes: str | None, count: str, first: str, last: str
) -> None:
    ids = [str(number) for number in range(int(first), int(last) + 1)]
    assert len(ids) == int(count)
    world.run([command, *(yes or "").split(), *ids])


@when(
    parsers.re(
        r"the user runs `tq (?P<command>done|undo|rm|restore|purge)(?P<yes> --yes)?` with the "
        r"ID (?P<task_id>\d+) given (?P<count>\d+) times$"
    )
)
def _when_one_id_many_times(
    world: World, command: str, yes: str | None, task_id: str, count: str
) -> None:
    world.run([command, *(yes or "").split(), *[task_id] * int(count)])


def _run_into_pipe(
    world: World, argv: list[str], read_first_line: bool, stdin: TextIO | None = None
) -> None:
    """Run a command whose standard output is a pipe, as ``cli.run`` would.

    With ``read_first_line`` the reader reads exactly the first line, byte by byte,
    then closes; otherwise it has closed before the command starts. The scenario's
    output is larger than any pipe holds, so a write is bound to find the reader gone.
    """
    from tq.cli import exits, main

    read_end, write_end = os.pipe()
    reader = threading.Thread(target=_read_one_line_then_close, args=(read_end,))
    if read_first_line:
        reader.start()
    else:
        os.close(read_end)
    stdout = io.TextIOWrapper(io.FileIO(write_end, "w"), encoding="utf-8", line_buffering=True)
    err = io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(err):
        code = exits.finish(
            lambda: main(
                argv,
                stdin if stdin is not None else io.StringIO(world.waiting_input),
                world.now,
                world.settings,
            ),
            stdout,
            world.settings.command,
        )
    if read_first_line:
        reader.join(timeout=10)
    with contextlib.suppress(OSError):  # the stream's buffer may still hold text for the pipe
        stdout.close()
    world.exit_code, world.stdout, world.stderr = code, "", err.getvalue()


def _read_one_line_then_close(read_end: int) -> None:
    while os.read(read_end, 1) not in (b"\n", b""):
        pass
    os.close(read_end)


@when(
    parsers.re(
        r"the user runs `tq list` and the program reading its output closes the pipe after "
        r"the first line$"
    )
)
def _when_list_reader_goes_away(world: World) -> None:
    _run_into_pipe(world, ["list"], read_first_line=True)


@when(
    parsers.re(
        r"the user runs `tq (?P<words>(?:done|undo|rm|restore|dup|purge --yes) [\d ]+)` and the "
        r"program reading its output has already closed the pipe$"
    )
)
def _when_ids_reader_gone(world: World, words: str) -> None:
    _run_into_pipe(world, words.split(), read_first_line=False)


@when(
    parsers.re(
        r"the user runs `tq (?P<words>\d+ --due \+1h)` and the "
        r"program reading its output has already closed the pipe$"
    )
)
def _when_due_reader_gone(world: World, words: str) -> None:
    _run_into_pipe(world, words.split(), read_first_line=False)


@when(
    parsers.re(
        r"the user runs `tq (?P<words>purge [\d ]+)` at a terminal, answers `(?P<answer>[^`]*)`, "
        r"and the program reading its output has already closed the pipe$"
    )
)
def _when_purge_at_terminal_reader_gone(world: World, words: str, answer: str) -> None:
    _run_into_pipe(world, words.split(), read_first_line=False, stdin=TerminalInput(answer))


@when(
    parsers.re(
        r"the user runs `tq (?P<words>add [^`]+)` and the program reading its output has "
        r"already closed the pipe$"
    )
)
def _when_add_reader_gone(world: World, words: str) -> None:
    _run_into_pipe(world, shlex.split(words), read_first_line=False)


@when(
    parsers.re(
        r"the user runs `tq add` with no title words and the program reading its output has "
        r"already closed the pipe$"
    )
)
def _when_add_without_title_reader_gone(world: World) -> None:
    _run_into_pipe(world, ["add"], read_first_line=False)


# --- Then --------------------------------------------------------------------


def _one_tq_line(world: World) -> str:
    lines = world.stderr.splitlines()
    assert len(lines) == 1, world.stderr
    assert lines[0].startswith("tq: "), world.stderr
    assert "Traceback" not in world.stderr
    return lines[0]


def _says(line: str, *phrases: str) -> None:
    for phrase in phrases:
        assert re.search(phrase, line, re.IGNORECASE), f"{phrase!r} not in {line!r}"


@then(
    parsers.re(
        r"the command prints one line starting `tq: ` that names the data location, says the "
        r"task data there cannot be written, and asks the user to check that they may write "
        r"to it$"
    )
)
def _then_not_writable(world: World) -> None:
    line = _one_tq_line(world)
    assert str(world.db_path.parent) in line, line
    _says(line, r"cannot (?:be )?writ", r"check that you may write")


@then(
    parsers.re(
        r"the command prints one line starting `tq: ` that names the data location, says it "
        r"cannot be created, and suggests creating it or setting `XDG_DATA_HOME` to a folder "
        r"the user owns$"
    )
)
def _then_not_created(world: World) -> None:
    line = _one_tq_line(world)
    assert str(world.db_path.parent) in line, line
    _says(line, r"cannot (?:be )?creat", r"create it yourself", r"XDG_DATA_HOME", r"you own")


@then(
    parsers.re(
        r"the command prints one line starting `tq: ` that names the file, says it is not a "
        r"tq task database, and suggests moving it aside to start a new one$"
    )
)
def _then_not_a_database(world: World) -> None:
    line = _one_tq_line(world)
    assert str(world.db_path) in line, line
    _says(line, r"not a tq task database", r"move it aside")


@then(
    parsers.re(
        r"the command prints on standard error one line starting `tq: ` that names the data "
        r"location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux "
        r"filesystem$"
    )
)
def _then_windows_mount_refused(world: World) -> None:
    assert world.stdout == "", world.stdout
    line = _one_tq_line(world)
    location = Path(os.environ["XDG_DATA_HOME"]) / world.settings.data_directory
    assert str(location) in line, line
    _says(line, r"XDG_DATA_HOME", r"Linux filesystem")


@then(
    parsers.re(
        r"the command prints on standard error one line starting `tq: ` that names the data "
        r"location and the folder under `/mnt` it leads to, and tells the user to set "
        r"`XDG_DATA_HOME` to a folder on the Linux filesystem$"
    )
)
def _then_linked_windows_mount_refused(world: World) -> None:
    assert world.stdout == "", world.stdout
    line = _one_tq_line(world)
    location = Path(os.environ["XDG_DATA_HOME"]) / world.settings.data_directory
    leads_to = Path(WINDOWS_MOUNT_LOCATION) / world.settings.data_directory
    assert str(location) in line, line
    assert str(leads_to) in line, line
    _says(line, r"XDG_DATA_HOME", r"Linux filesystem")


@then(parsers.re(r"nothing is created at the folder the link points to$"))
def _then_nothing_at_link_target(world: World) -> None:
    assert world.stderr != "", "the command should have said what is wrong"
    assert not Path(WINDOWS_MOUNT_LOCATION).exists()


@then(parsers.re(r"the command prints `tq: A title is required\.` on standard error$"))
def _then_title_required_line(world: World) -> None:
    assert world.stderr == "tq: A title is required.\n"


@then(parsers.re(r"the file's content is unchanged$"))
def _then_file_unchanged(world: World, surroundings: Surroundings) -> None:
    assert surroundings.file_before is not None
    assert world.db_path.read_bytes() == surroundings.file_before


@then(parsers.re(r"the folder still holds that one file, unchanged$"))
def _then_folder_unchanged(world: World, surroundings: Surroundings) -> None:
    assert world.db_path.is_dir()
    held = {file.name: file.read_bytes() for file in world.db_path.iterdir()}
    assert held == surroundings.folder_files


@then(
    parsers.re(
        r"the command prints on standard error one line starting `tq: The task database ` "
        r"that names the file, says it is damaged, says it has not been changed, and names "
        r"SQLite's `\.recover` command, a backup and moving it aside$"
    )
)
def _then_damaged(world: World) -> None:
    line = _one_tq_line(world)
    assert line.startswith("tq: The task database "), line
    assert str(world.db_path) in line, line
    _says(line, r"damaged", r"not been changed", r"\.recover", r"backup", r"move it aside")


@then(
    parsers.re(
        r"standard error is the line `(?P<line>[^`]+<file>[^`]*)`, with the path of the "
        r"database file for `<file>`$"
    )
)
def _then_stderr_line_with_file(world: World, line: str) -> None:
    assert world.stderr == line.replace("<file>", str(world.db_path)) + "\n"


@then(
    parsers.re(
        r"standard error is the line `(?P<line>[^`]+<folder>[^`]*)`, with the path of the "
        r"data location for `<folder>`$"
    )
)
def _then_stderr_line_with_folder(world: World, line: str) -> None:
    assert world.stderr == line.replace("<folder>", str(world.db_path.parent)) + "\n"


@then(
    parsers.re(
        r"once the user has every permission on the data location again, `tq list` prints "
        r"the line `(?P<line>[^`]+)`$"
    )
)
def _then_after_permissions_back(world: World, surroundings: Surroundings, line: str) -> None:
    for folder in surroundings.read_only:
        folder.chmod(stat.S_IRWXU)
    assert world.run(["list"]) == 0, world.stderr
    assert line in world.stdout.splitlines()


@then(
    parsers.re(
        r"the command prints one line starting `tq: ` that names the file, says the task "
        r"database is busy, and asks the user to try again$"
    )
)
def _then_busy(world: World) -> None:
    line = _one_tq_line(world)
    assert str(world.db_path) in line, line
    _says(line, r"\bbusy\b", r"try again")


@then(parsers.re(r'after the lock is released, `tq list` shows no task "(?P<title>[^"]+)"$'))
def _then_after_release(world: World, surroundings: Surroundings, title: str) -> None:
    lock = surroundings.lock
    assert lock is not None
    lock.execute("ROLLBACK")
    lock.close()
    surroundings.lock = None
    assert world.run(["list"]) == 0, world.stderr
    assert title not in world.stdout
    assert world.stdout.strip(), "the list should still show the earlier state"


@then(
    parsers.re(r"the command prints an error saying a title is required and exits with status 1$")
)
def _then_title_required_status_1(world: World) -> None:
    assert world.exit_code == 1, world.stderr
    _says(_one_tq_line(world), r"title.*required|required.*title")


@then(
    parsers.re(r"the command prints an error listing the accepted forms and exits with status 1$")
)
def _then_due_formats_status_1(world: World) -> None:
    assert world.exit_code == 1, world.stderr
    for form in ("YYYY-MM-DD HH:MM", "+30m", "HH:MM"):
        assert form in world.stderr, f"{form!r} missing from: {world.stderr!r}"


@then(
    parsers.re(
        r"the command prints an error listing the accepted priority values and exits with "
        r"status 1$"
    )
)
def _then_priorities_status_1(world: World) -> None:
    assert world.exit_code == 1, world.stderr
    for value in ("high", "medium", "low"):
        assert value in world.stderr, f"{value!r} missing from: {world.stderr!r}"


@then(
    parsers.re(
        r"standard error is one line that starts with `tq: `, names the configuration file, "
        r"says (?P<problem>.+), and ends with `Reinstall tq\.`$"
    )
)
def _then_configuration_line(world: World, problem: str) -> None:
    lines = world.stderr.splitlines()
    assert len(lines) == 1, world.stderr
    line = lines[0]
    assert "Traceback" not in world.stderr
    assert line.startswith("tq: "), line
    assert world.configuration_file is not None
    opening = f"cannot use the configuration file {world.configuration_file}: "
    assert opening in line, line
    assert problem.removeprefix("that ").replace("`", "") in line, line
    assert line.endswith("Reinstall tq."), line


@then(parsers.re(r"nothing is created at the data location$"))
def _then_nothing_at_data_location(world: World) -> None:
    assert world.stderr != "", "the command should have said what is wrong"
    assert not world.data_home.exists(), list(world.data_home.rglob("*"))


@then(parsers.re(r"standard error is the line `(?P<line>[^`]+)`$"))
def _then_stderr_is_line(world: World, line: str) -> None:
    assert world.stderr == line + "\n"


@then(parsers.re(r"nothing is written to standard error$"))
def _then_stderr_empty(world: World) -> None:
    assert world.stderr == ""


@then(parsers.re(r"the command exits with status (?P<code>141)$"))
def _then_exit_141(world: World, code: str) -> None:
    assert world.exit_code == int(code)


@then(parsers.re(r"`tq list(?P<view>| --done| --bin)` lists (?P<count>\d+) tasks$"))
def _then_list_count(world: World, view: str, count: str) -> None:
    assert world.run(["list", *view.split()]) == 0, world.stderr
    assert len(world.stdout.splitlines()) == int(count)


@then(parsers.re(r'`tq list --done` lists the tasks "(?P<one>[^"]+)" and "(?P<two>[^"]+)"$'))
def _then_done_titles(world: World, one: str, two: str) -> None:
    assert world.run(["list", "--done"]) == 0, world.stderr
    titles = [line.rsplit("  ", 1)[-1] for line in world.stdout.splitlines()]
    assert sorted(titles) == sorted([one, two]), world.stdout
