"""Tests of the errors for unknown tasks and tasks in the bin."""

import pytest

from tq.domain.errors import TaskInBinError, TqError, UnknownTaskError


def test_both_errors_are_user_facing() -> None:
    assert issubclass(UnknownTaskError, TqError)
    assert issubclass(TaskInBinError, TqError)


def test_an_unknown_task_is_named_in_the_message() -> None:
    assert str(UnknownTaskError([7])) == "There is no task #7."


def test_every_unknown_task_gets_its_own_sentence() -> None:
    assert str(UnknownTaskError([7, 9])) == "There is no task #7. There is no task #9."


def test_the_ids_are_kept_on_the_error() -> None:
    assert UnknownTaskError([7, 9]).ids == [7, 9]
    assert TaskInBinError([2]).ids == [2]


def test_a_task_in_the_bin_is_named_without_a_command_line_hint() -> None:
    # ADR-16 rule 2: the advice to run `tq restore` belongs to the command line layer.
    assert str(TaskInBinError([2])) == "Task #2 is in the bin."


def test_several_tasks_in_the_bin_are_all_named() -> None:
    assert str(TaskInBinError([2, 5])) == "Task #2 is in the bin. Task #5 is in the bin."


@pytest.mark.parametrize("error", [UnknownTaskError, TaskInBinError])
def test_an_error_without_ids_is_not_allowed(error: type[TqError]) -> None:
    with pytest.raises(ValueError, match="at least one"):
        error([])


def test_a_task_not_in_the_bin_is_named_without_a_command_line_hint() -> None:
    from tq.domain.errors import TaskNotInBinError

    assert issubclass(TaskNotInBinError, TqError)
    assert str(TaskNotInBinError([4])) == "Task #4 is not in the bin."


def test_several_tasks_not_in_the_bin_are_all_named_in_the_order_given() -> None:
    from tq.domain.errors import TaskNotInBinError

    error = TaskNotInBinError([5, 2])
    assert error.ids == [5, 2]
    assert str(error) == "Task #5 is not in the bin. Task #2 is not in the bin."


def test_a_task_not_in_the_bin_error_without_ids_is_not_allowed() -> None:
    from tq.domain.errors import TaskNotInBinError

    with pytest.raises(ValueError, match="a TaskNotInBinError needs at least one ID"):
        TaskNotInBinError([])


def test_a_done_task_is_named_without_a_command_line_hint() -> None:
    from tq.domain.errors import TaskDoneError

    assert issubclass(TaskDoneError, TqError)
    assert str(TaskDoneError([2])) == "Task #2 is done."


def test_several_done_tasks_are_all_named_in_the_order_given() -> None:
    from tq.domain.errors import TaskDoneError

    error = TaskDoneError([5, 2])
    assert error.ids == [5, 2]
    assert str(error) == "Task #5 is done. Task #2 is done."


def test_a_done_error_without_ids_is_not_allowed() -> None:
    from tq.domain.errors import TaskDoneError

    with pytest.raises(ValueError, match="a TaskDoneError needs at least one ID"):
        TaskDoneError([])
