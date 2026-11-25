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


def test_a_task_in_the_bin_says_how_to_restore_it() -> None:
    assert str(TaskInBinError([2])) == "Task #2 is in the bin; restore it first with: tq restore 2"


def test_several_tasks_in_the_bin_are_all_named() -> None:
    message = str(TaskInBinError([2, 5]))
    assert message == (
        "Task #2 is in the bin; restore it first with: tq restore 2. "
        "Task #5 is in the bin; restore it first with: tq restore 5"
    )


@pytest.mark.parametrize("error", [UnknownTaskError, TaskInBinError])
def test_an_error_without_ids_is_not_allowed(error: type[TqError]) -> None:
    with pytest.raises(ValueError, match="at least one"):
        error([])
