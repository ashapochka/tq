"""End-to-end tests of ``done``, ``rm``, ``restore`` and the list views: the installed command."""

import re
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from qa_lib.old_database import EARLIER_TITLES, build_version_2_database

TIME = r"[A-Z][a-z]{2} \d{1,2} [A-Z][a-z]{2}( \d{4})? \d{2}:\d{2}"


def states(data_home: Path) -> list[tuple[int, bool, bool]]:
    """Each task's ID, whether it is done and whether it is in the bin, read from the file."""
    connection = sqlite3.connect(data_home / "tq" / "tq.db")
    try:
        rows = connection.execute(
            "SELECT id, completed_utc IS NOT NULL, removed_utc IS NOT NULL FROM tasks ORDER BY id"
        ).fetchall()
    finally:
        connection.close()
    return [(row[0], bool(row[1]), bool(row[2])) for row in rows]


def add_three(tq) -> None:
    for title in ("first", "second", "third"):
        assert tq("add", title).returncode == 0


def test_a_task_goes_through_done_rm_restore_and_the_views(tq) -> None:
    add_three(tq)

    done = tq("done", "1")
    assert (done.returncode, done.stdout, done.stderr) == (0, "done #1  first\n", "")
    removed = tq("rm", "2")
    assert (removed.returncode, removed.stderr) == (0, "")
    assert removed.stdout == "removed #2  second  (restore with: tq restore 2)\n"

    assert tq("list").stdout == "#3  -  -  third\n"
    (done_line,) = tq("list", "--done").stdout.splitlines()
    assert re.fullmatch(rf"#1  -  {TIME}  first", done_line), done_line
    (bin_line,) = tq("list", "--bin").stdout.splitlines()
    assert re.fullmatch(rf"#2  -  {TIME}  second", bin_line), bin_line

    restored = tq("restore", "2")
    assert (restored.returncode, restored.stdout) == (0, "restored #2  second\n")
    assert tq("list").stdout == "#2  -  -  second\n#3  -  -  third\n"
    assert tq("list", "--bin").stdout == "Nothing in the bin.\n"


def test_a_done_task_is_undone_and_listed_again(tq, data_home: Path) -> None:
    add_three(tq)
    assert tq("done", "1").stdout == "done #1  first\n"
    undone = tq("undo", "1")
    assert (undone.returncode, undone.stdout, undone.stderr) == (0, "undone #1  first\n", "")
    assert tq("list").stdout == "#1  -  -  first\n#2  -  -  second\n#3  -  -  third\n"
    assert tq("list", "--done").stdout == "No done tasks.\n"
    assert tq("undo", "1").stdout == "#1 is not done\n"
    assert states(data_home)[0] == (1, False, False)


def test_nothing_is_ever_erased(tq, data_home: Path) -> None:
    add_three(tq)
    tq("rm", "1", "2", "3")
    assert states(data_home) == [(1, False, True), (2, False, True), (3, False, True)]
    tq("restore", "1")
    assert states(data_home) == [(1, False, False), (2, False, True), (3, False, True)]


def test_restoring_a_task_that_was_done_leaves_it_done(tq, data_home: Path) -> None:
    add_three(tq)
    tq("done", "1")
    tq("rm", "1")
    tq("restore", "1")
    assert states(data_home)[0] == (1, True, False)
    assert tq("list", "--done").stdout.endswith("  first\n")


def test_the_hash_form_works_without_a_shell(tq, data_home: Path) -> None:
    add_three(tq)
    assert tq("done", "#2").stdout == "done #2  second\n"
    assert states(data_home)[1] == (2, True, False)


def test_an_unknown_id_is_refused_and_nothing_changes(tq, data_home: Path) -> None:
    add_three(tq)
    result = tq("done", "1", "9")
    assert (result.returncode, result.stdout) == (1, "")
    assert result.stderr == "tq: There is no task #9.\n"
    assert states(data_home) == [(1, False, False), (2, False, False), (3, False, False)]


def test_a_task_in_the_bin_cannot_be_marked_done(tq, data_home: Path) -> None:
    add_three(tq)
    tq("rm", "2")
    result = tq("done", "1", "2")
    assert result.returncode == 1
    assert result.stderr == "tq: Task #2 is in the bin; restore it first with: tq restore 2\n"
    assert states(data_home)[0] == (1, False, False)


def test_bad_arguments_are_usage_errors(tq) -> None:
    for args in (["done"], ["done", "milk"], ["rm"], ["restore", "x"], ["list", "--done", "--bin"]):
        result = tq(*args)
        assert result.returncode == 2, args
        assert result.stdout == ""
        assert "usage" in result.stderr.lower()


def test_a_version_2_database_is_upgraded_on_the_first_run(tq, data_home: Path) -> None:
    build_version_2_database(data_home / "tq" / "tq.db")
    result = tq("list")
    assert result.returncode == 0
    titles = [line.split("  ")[-1] for line in result.stdout.splitlines()]
    assert sorted(titles) == sorted(EARLIER_TITLES)  # urgency order puts the dated task first
    assert tq("done", "1").stdout == f"done #1  {EARLIER_TITLES[0]}\n"
    connection = sqlite3.connect(data_home / "tq" / "tq.db")
    try:
        assert connection.execute("PRAGMA user_version").fetchone()[0] == 3
    finally:
        connection.close()


def test_many_commands_at_once_all_succeed_and_every_task_is_done(tq, data_home: Path) -> None:
    for number in range(8):
        assert tq("add", f"task {number}").returncode == 0

    def mark(task_id: int) -> int:
        return tq("done", str(task_id)).returncode

    with ThreadPoolExecutor(max_workers=8) as pool:
        codes = list(pool.map(mark, range(1, 9)))

    assert codes == [0] * 8
    assert [done for _, done, _ in states(data_home)] == [True] * 8
