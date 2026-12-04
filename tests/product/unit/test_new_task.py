"""Tests of check_new_task: the checks before a task is stored."""

from dataclasses import FrozenInstanceError
from datetime import UTC, datetime, timedelta

import pytest

from support.configuration import configured_settings
from tq.domain.errors import DueTimeError, InvalidPriorityError, InvalidTitleError
from tq.domain.priority import Priority
from tq.service.new_task import NewTask, check_new_task

NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)
SETTINGS = configured_settings()


def test_a_valid_request_gives_a_checked_task() -> None:
    new = check_new_task("  write report \n", "+2h", NOW, "high", SETTINGS)
    assert new == NewTask("write report", NOW + timedelta(hours=2), Priority.HIGH)


def test_no_due_text_and_no_priority_give_no_due_and_medium() -> None:
    assert check_new_task("x", None, NOW, None, SETTINGS) == NewTask("x", None, Priority.MEDIUM)


def test_a_new_task_is_frozen() -> None:
    new = NewTask("x", None, Priority.MEDIUM)
    with pytest.raises(FrozenInstanceError):
        new.title = "y"  # type: ignore[misc]  # frozen on purpose: the test checks the error


def test_an_empty_title_is_rejected() -> None:
    with pytest.raises(InvalidTitleError):
        check_new_task("   ", None, NOW, None, SETTINGS)


def test_an_invalid_priority_is_rejected() -> None:
    with pytest.raises(InvalidPriorityError):
        check_new_task("x", None, NOW, "urgent", SETTINGS)


def test_a_bad_due_text_is_rejected() -> None:
    with pytest.raises(DueTimeError):
        check_new_task("x", "nonsense", NOW, None, SETTINGS)


def test_the_first_error_wins() -> None:
    with pytest.raises(InvalidTitleError):
        check_new_task("", "nonsense", NOW, "urgent", SETTINGS)
    with pytest.raises(InvalidPriorityError):
        check_new_task("x", "nonsense", NOW, "urgent", SETTINGS)
