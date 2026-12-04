"""The hint after a command name that follows task IDs (task-show, program-help)."""

import pytest

from support.cli_runner import Runner


def test_dup_with_a_date_that_ends_in_a_number_still_counts_one_task_id(run: Runner) -> None:
    result = run("4", "dup", "--due", "nov", "25")
    assert result.code == 2
    assert (
        result.err.splitlines()[-1] == "tq: to run dup on these tasks, write: tq dup 4 --due nov 25"
    )


@pytest.mark.parametrize("argv", [("1", "2", "dup"), ("1", "dup", "2")])
def test_dup_with_two_task_ids_gets_no_command_first_hint(
    run: Runner, argv: tuple[str, ...]
) -> None:
    result = run(*argv)
    assert result.code == 2
    assert "tq: to run" not in result.err


@pytest.mark.parametrize("command", ["done", "undo", "rm", "restore", "purge"])
def test_every_id_command_after_a_task_id_gets_the_hint(run: Runner, command: str) -> None:
    result = run("1", command)
    assert result.code == 2
    assert result.err.splitlines()[-1] == (
        f"tq: to run {command} on these tasks, write: tq {command} 1"
    )


def test_a_command_that_takes_no_task_ids_gets_no_hint(run: Runner) -> None:
    result = run("1", "list", "done")
    assert result.code == 2
    last = result.err.splitlines()[-1]
    assert last.startswith("tq: error:")
    assert "'list'" in last
    assert "tq: to run" not in result.err
