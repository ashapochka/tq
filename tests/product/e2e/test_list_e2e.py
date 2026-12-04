"""End-to-end tests of ``tq list``: what only the installed process adds.

The output, ordering and usage checks live in the ``list`` behavior scenarios.
"""

import subprocess
import sys
import time
from pathlib import Path

from support.e2e_helpers import database_path, start_tq


def test_due_times_are_shown_in_the_users_time_zone(tq, tq_env: dict[str, str]) -> None:
    zone = {**tq_env, "TZ": "Etc/GMT-3"}  # UTC+03:00
    tq("add", "review", "--due", "2099-01-01 09:00", env=zone)
    assert tq("list", env=zone).stdout == "#1  -  Thu 1 Jan 2099 09:00  review\n"
    # The same stored moment, seen from UTC, is three hours earlier.
    assert tq("list").stdout == "#1  -  Thu 1 Jan 2099 06:00  review\n"


HOLD_LOCK = """
import sqlite3, sys, time
lock = sqlite3.connect(sys.argv[1], isolation_level=None)
lock.execute("BEGIN IMMEDIATE")
lock.execute("INSERT INTO tasks (title, created_utc) VALUES ('second', 0)")
print("locked", flush=True)
time.sleep(float(sys.argv[2]))
lock.execute("ROLLBACK")
"""


def test_listing_while_another_process_holds_the_write_lock(tq, data_home: Path) -> None:
    assert tq("add", "first").returncode == 0
    holder = subprocess.Popen(
        [sys.executable, "-I", "-c", HOLD_LOCK, str(database_path(data_home)), "4"],
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert holder.stdout is not None
        assert holder.stdout.readline().strip() == "locked"
        started = time.monotonic()
        result = tq("list")
        elapsed = time.monotonic() - started
    finally:
        holder.wait(timeout=15)
        if holder.stdout is not None:
            holder.stdout.close()
    assert (result.returncode, result.stdout, result.stderr) == (0, "#1  -  -  first\n", "")
    assert elapsed < 3  # well under the 5 s busy timeout


def test_listing_while_other_commands_keep_adding_always_works(
    tq_executable: Path, tq_env: dict[str, str]
) -> None:
    writers = [start_tq(tq_executable, tq_env, "add", f"task {n}", "-p", "high") for n in range(8)]
    listings = []
    while any(writer.poll() is None for writer in writers):
        listings.append(
            subprocess.run(
                [str(tq_executable), "list"],
                env=tq_env,
                capture_output=True,
                text=True,
                check=False,
            )
        )
    outputs = [writer.communicate(timeout=60) for writer in writers]

    assert [writer.returncode for writer in writers] == [0] * 8, outputs
    assert listings
    assert all(listing.returncode == 0 for listing in listings), [x.stderr for x in listings]
    final = subprocess.run(
        [str(tq_executable), "list"], env=tq_env, capture_output=True, text=True, check=False
    )
    assert len(final.stdout.splitlines()) == 8
