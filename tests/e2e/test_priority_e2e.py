"""End-to-end tests of priorities: the installed ``tq``, real processes, real files."""

from pathlib import Path

from qa_lib.old_database import build_version_1_database
from support.e2e_helpers import database_path, schema_version, start_tq, stored_tasks


def test_several_commands_upgrading_the_same_old_database_at_once(
    tq_executable: Path, tq_env: dict[str, str], data_home: Path
) -> None:
    build_version_1_database(database_path(data_home))
    processes = [
        start_tq(tq_executable, tq_env, "add", f"task {n}", "-p", "high") for n in range(6)
    ]
    outputs = [process.communicate(timeout=60) for process in processes]
    assert [process.returncode for process in processes] == [0] * 6, outputs
    assert schema_version(data_home) == 3
    rows = stored_tasks(data_home)
    assert len(rows) == 2 + 6
    assert len({row["id"] for row in rows}) == 8
    assert [row["priority"] for row in rows[:2]] == [2, 2]
    assert [row["priority"] for row in rows[2:]] == [1] * 6
