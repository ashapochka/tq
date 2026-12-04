"""Tests of the task-state checks that storage runs on tasks just read (design D1, B-49)."""

from datetime import UTC, datetime

import pytest

from tq.domain.errors import TaskInBinError, TaskNotInBinError
from tq.domain.state_rules import check_all_in_bin, check_none_in_bin
from tq.domain.task import Task

NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)


def task(task_id: int, in_bin: bool = False) -> Task:
    return Task(
        id=task_id,
        title=f"task {task_id}",
        due=None,
        created=NOW,
        removed=NOW if in_bin else None,
    )


def test_none_in_bin_accepts_an_empty_list() -> None:
    check_none_in_bin([])


def test_none_in_bin_accepts_tasks_that_are_all_out_of_the_bin() -> None:
    check_none_in_bin([task(1), task(2)])


def test_none_in_bin_names_every_task_in_the_bin_in_the_order_given() -> None:
    tasks = [task(5, in_bin=True), task(1), task(3, in_bin=True), task(2, in_bin=True)]
    with pytest.raises(TaskInBinError) as caught:
        check_none_in_bin(tasks)
    assert caught.value.ids == [5, 3, 2]


def test_all_in_bin_accepts_an_empty_list() -> None:
    check_all_in_bin([])


def test_all_in_bin_accepts_tasks_that_are_all_in_the_bin() -> None:
    check_all_in_bin([task(1, in_bin=True), task(2, in_bin=True)])


def test_all_in_bin_names_every_task_not_in_the_bin_in_the_order_given() -> None:
    tasks = [task(5), task(1, in_bin=True), task(3), task(2)]
    with pytest.raises(TaskNotInBinError) as caught:
        check_all_in_bin(tasks)
    assert caught.value.ids == [5, 3, 2]


def done_task(task_id: int, in_bin: bool = False) -> Task:
    return Task(
        id=task_id,
        title=f"task {task_id}",
        due=None,
        created=NOW,
        completed=NOW,
        removed=NOW if in_bin else None,
    )


def test_none_done_accepts_an_empty_list() -> None:
    from tq.domain.state_rules import check_none_done

    check_none_done([])


def test_none_done_accepts_tasks_that_are_all_not_done() -> None:
    from tq.domain.state_rules import check_none_done

    check_none_done([task(1), task(2, in_bin=True)])


def test_none_done_names_every_done_task_in_the_order_given() -> None:
    from tq.domain.errors import TaskDoneError
    from tq.domain.state_rules import check_none_done

    tasks = [done_task(5), task(1), done_task(3, in_bin=True), task(2), done_task(2)]
    with pytest.raises(TaskDoneError) as caught:
        check_none_done(tasks)
    assert caught.value.ids == [5, 3, 2]
