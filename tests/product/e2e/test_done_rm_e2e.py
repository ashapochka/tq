"""End-to-end tests of ``done``, ``rm``, ``restore`` and the list views: the installed command.

The refusals, usage errors and upgrades live in the behavior scenarios.
"""

import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from support.e2e_helpers import database_path, stored_tasks
from support.steps_failures import seed_active_tasks

TIME = r"[A-Z][a-z]{2} \d{1,2} [A-Z][a-z]{2}( \d{4})? \d{2}:\d{2}"


def states(data_home: Path) -> list[tuple[int, bool, bool]]:
    """Each task's ID, whether it is done and whether it is in the bin, read from the file."""
    return [
        (row["id"], row["completed_utc"] is not None, row["removed_utc"] is not None)
        for row in stored_tasks(data_home)
    ]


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


def test_many_commands_at_once_all_succeed_and_every_task_is_done(tq, data_home: Path) -> None:
    path = database_path(data_home)
    path.parent.mkdir(parents=True)
    seed_active_tasks(path, 8)

    def mark(task_id: int) -> int:
        return tq("done", str(task_id)).returncode

    with ThreadPoolExecutor(max_workers=8) as pool:
        codes = list(pool.map(mark, range(1, 9)))

    assert codes == [0] * 8
    assert [done for _, done, _ in states(data_home)] == [True] * 8
