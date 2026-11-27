"""Tests of TaskService: the steps behind each user action."""

import sqlite3
from collections.abc import Iterator
from dataclasses import replace
from datetime import UTC, datetime, time, timedelta
from pathlib import Path

import pytest

from support.configuration import configured_settings
from tq.domain.due import ACCEPTED_FORMS_HELP
from tq.domain.errors import (
    AmbiguousDueError,
    DueTimeError,
    InvalidPriorityError,
    InvalidTitleError,
    PartlyRecognizedDueError,
    TaskInBinError,
    UnknownTaskError,
    UnrecognizedDueError,
)
from tq.domain.priority import Priority
from tq.domain.task import Task
from tq.domain.views import View
from tq.service.due_text import check_due_text
from tq.service.opening import open_task_service
from tq.service.tasks import TaskService
from tq.storage.environment import Environment
from tq.storage.paths import database_path
from tq.storage.task_store import TaskStore

NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)
SETTINGS = configured_settings()


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "tq.db"


@pytest.fixture
def service(db_path: Path) -> Iterator[TaskService]:
    created = TaskService(TaskStore(db_path, SETTINGS), SETTINGS)
    yield created
    created.close()


def stored_priorities(db_path: Path) -> list[int]:
    connection = sqlite3.connect(db_path)
    try:
        return [row[0] for row in connection.execute("SELECT priority FROM tasks ORDER BY id")]
    finally:
        connection.close()


def stored_titles(db_path: Path) -> list[str]:
    connection = sqlite3.connect(db_path)
    try:
        return [row[0] for row in connection.execute("SELECT title FROM tasks ORDER BY id")]
    finally:
        connection.close()


def test_add_task_without_a_due_time(service: TaskService, db_path: Path) -> None:
    task = service.add_task("buy milk", None, NOW)
    assert task == Task(id=task.id, title="buy milk", due=None, created=NOW)
    assert stored_titles(db_path) == ["buy milk"]


def test_the_title_is_trimmed(service: TaskService) -> None:
    assert service.add_task("  write report \n", None, NOW).title == "write report"


@pytest.mark.parametrize(
    ("due_text", "expected"),
    [
        ("+2h", NOW + timedelta(hours=2)),
        ("+1d", NOW + timedelta(days=1)),
        ("09:00", datetime(2026, 11, 24, 9, 0, tzinfo=UTC)),
        ("2026-11-25 09:00", datetime(2026, 11, 25, 9, 0, tzinfo=UTC)),
    ],
)
def test_each_due_form_is_parsed_and_stored(
    due_text: str, expected: datetime, service: TaskService
) -> None:
    assert service.add_task("x", due_text, NOW).due == expected


def test_an_empty_title_is_rejected_and_nothing_is_stored(
    service: TaskService, db_path: Path
) -> None:
    with pytest.raises(InvalidTitleError):
        service.add_task("   ", None, NOW)
    assert stored_titles(db_path) == []


@pytest.mark.parametrize(
    "due_text", ["tomorrow at 9", "2020-01-01 09:00", "+0m", "2026-13-45 25:99"]
)
def test_a_bad_due_time_is_rejected_and_nothing_is_stored(
    due_text: str, service: TaskService, db_path: Path
) -> None:
    with pytest.raises(DueTimeError):
        service.add_task("write report", due_text, NOW)
    assert stored_titles(db_path) == []


def test_the_title_is_checked_before_the_due_time(service: TaskService) -> None:
    with pytest.raises(InvalidTitleError):
        service.add_task("", "not a time", NOW)


def test_a_failed_add_does_not_stop_later_adds(service: TaskService, db_path: Path) -> None:
    with pytest.raises(DueTimeError):
        service.add_task("bad", "nonsense", NOW)
    service.add_task("good", None, NOW)
    assert stored_titles(db_path) == ["good"]


def test_open_task_service_uses_the_default_database_location() -> None:
    opened = open_task_service(SETTINGS)
    try:
        opened.add_task("in the default place", None, NOW)
    finally:
        opened.close()
    default_path = database_path(Environment.of_this_process(), SETTINGS)
    assert stored_titles(default_path) == ["in the default place"]


def test_open_task_service_names_the_data_location_from_the_settings(data_home: Path) -> None:
    named = replace(SETTINGS, data_directory="elsewhere", database_file="other.db")
    opened = open_task_service(named)
    opened.close()
    assert (data_home / "elsewhere" / "other.db").exists()


def test_a_date_without_a_time_gets_the_default_due_time_of_the_settings(db_path: Path) -> None:
    settings = replace(SETTINGS, default_due_time=time(11, 30))
    service = TaskService(TaskStore(db_path, settings), settings)
    try:
        task = service.add_task("x", "tomorrow", NOW)
    finally:
        service.close()
    assert task.due == datetime(2026, 11, 25, 11, 30, tzinfo=UTC)


def test_a_closed_service_cannot_add(db_path: Path) -> None:
    closed = TaskService(TaskStore(db_path, SETTINGS), SETTINGS)
    closed.close()
    with pytest.raises(sqlite3.ProgrammingError):
        closed.add_task("x", None, NOW)


# --- priority ---------------------------------------------------------------


@pytest.mark.parametrize(
    ("priority_text", "expected"),
    [
        ("high", Priority.HIGH),
        ("L", Priority.LOW),
        ("1", Priority.HIGH),
        ("Medium", Priority.MEDIUM),
    ],
)
def test_priority_text_is_parsed_and_stored(
    priority_text: str, expected: Priority, service: TaskService, db_path: Path
) -> None:
    task = service.add_task("x", None, NOW, priority_text=priority_text)
    assert task.priority is expected
    assert stored_priorities(db_path) == [int(expected)]


def test_without_priority_text_the_task_is_medium(service: TaskService, db_path: Path) -> None:
    assert service.add_task("x", None, NOW).priority is Priority.MEDIUM
    assert stored_priorities(db_path) == [2]


def test_an_invalid_priority_is_rejected_and_nothing_is_stored(
    service: TaskService, db_path: Path
) -> None:
    with pytest.raises(InvalidPriorityError):
        service.add_task("x", None, NOW, priority_text="urgent")
    assert stored_titles(db_path) == []


def test_priority_works_together_with_a_due_time(service: TaskService) -> None:
    task = service.add_task("x", "+2h", NOW, priority_text="h")
    assert task.priority is Priority.HIGH
    assert task.due == NOW + timedelta(hours=2)


def test_the_title_is_checked_before_the_priority_and_the_priority_before_the_due_time(
    service: TaskService,
) -> None:
    with pytest.raises(InvalidTitleError):
        service.add_task("", "nonsense", NOW, priority_text="urgent")
    with pytest.raises(InvalidPriorityError):
        service.add_task("x", "nonsense", NOW, priority_text="urgent")


# --- flexible due text, the hint about swallowed title words, previews -------


def test_a_due_text_that_swallowed_the_title_words_names_the_part_that_was_understood(
    service: TaskService, db_path: Path
) -> None:
    with pytest.raises(PartlyRecognizedDueError) as caught:
        service.add_task("x", "tomorrow 9am call dentist", NOW)
    message = str(caught.value)
    assert message == (
        f"Unrecognized due time 'tomorrow 9am call dentist'. Use {ACCEPTED_FORMS_HELP}. "
        "Only 'tomorrow 9am' reads as a due time."
    )
    assert caught.value.understood == "tomorrow 9am"
    assert isinstance(caught.value.__cause__, UnrecognizedDueError)
    assert stored_titles(db_path) == []


def test_the_service_gives_no_advice_about_the_title(service: TaskService) -> None:
    # ADR-16 rule 2: the advice about `--` is worded by the command line layer.
    with pytest.raises(PartlyRecognizedDueError) as caught:
        service.add_task("x", "tomorrow 9am call dentist", NOW)
    assert "--" not in str(caught.value)
    assert "title" not in str(caught.value)


def test_no_hint_when_no_part_of_the_due_text_is_understood(service: TaskService) -> None:
    with pytest.raises(DueTimeError) as caught:
        service.add_task("x", "blah blah", NOW)
    assert "--" not in str(caught.value)


def test_no_hint_for_a_single_word(service: TaskService) -> None:
    with pytest.raises(DueTimeError) as caught:
        service.add_task("x", "blah", NOW)
    assert "--" not in str(caught.value)


def test_no_hint_when_the_whole_text_is_understood_but_wrong(service: TaskService) -> None:
    with pytest.raises(DueTimeError) as caught:
        service.add_task("x", "2020-01-01 09:00", NOW)
    assert "--" not in str(caught.value)


def test_no_hint_when_a_valid_prefix_is_followed_by_a_different_kind_of_error(
    service: TaskService,
) -> None:
    # "today" alone is a valid due time (09:00), but the real problem is that 08:00 has passed.
    at_nine_thirty = datetime(2026, 11, 24, 9, 30, tzinfo=UTC)
    with pytest.raises(DueTimeError) as caught:
        service.add_task("x", "today 8am", at_nine_thirty)
    assert "past" in str(caught.value)
    assert "--" not in str(caught.value)


def test_an_ambiguous_date_keeps_its_own_message(service: TaskService) -> None:
    with pytest.raises(AmbiguousDueError, match="month name"):
        service.add_task("x", "3/4 10:00", NOW)


def test_check_due_text_gives_the_same_error_without_needing_a_store() -> None:
    with pytest.raises(PartlyRecognizedDueError, match="Only 'tomorrow 9am' reads as a due time"):
        check_due_text("tomorrow 9am call dentist", NOW, SETTINGS)
    assert check_due_text("fri 5pm", NOW, SETTINGS) == datetime(2026, 11, 27, 17, 0, tzinfo=UTC)


def test_check_due_text_reports_the_same_errors_as_add(service: TaskService) -> None:
    for text in ("3/4 10:00", "blah blah", "+0m", "tomorrow 9am call dentist"):
        with pytest.raises(DueTimeError) as check_error:
            check_due_text(text, NOW, SETTINGS)
        with pytest.raises(DueTimeError) as add_error:
            service.add_task("x", text, NOW)
        assert str(check_error.value) == str(add_error.value)
        assert type(check_error.value) is type(add_error.value)


# --- listing -----------------------------------------------------------------


def test_listing_an_empty_service(service: TaskService) -> None:
    assert service.list_tasks() == []


def test_tasks_are_listed_most_urgent_first_whatever_the_order_they_were_added_in(
    service: TaskService,
) -> None:
    service.add_task("low and dated", "tomorrow 9am", NOW, priority_text="low")
    service.add_task("medium, no due time", None, NOW)
    service.add_task("high, later", "fri 5pm", NOW, priority_text="high")
    service.add_task("medium, soon", "tomorrow 9am", NOW)
    service.add_task("high, sooner", "tomorrow 9am", NOW, priority_text="high")

    assert [task.title for task in service.list_tasks()] == [
        "high, sooner",
        "high, later",
        "medium, soon",
        "medium, no due time",
        "low and dated",
    ]


def test_listed_tasks_carry_every_field(service: TaskService) -> None:
    added = service.add_task("call dentist", "tomorrow 9am", NOW, priority_text="high")
    assert service.list_tasks() == [added]


def test_listing_does_not_change_what_is_stored(service: TaskService, db_path: Path) -> None:
    service.add_task("x", "+2h", NOW)
    service.list_tasks()
    service.list_tasks()
    assert stored_titles(db_path) == ["x"]


def test_a_closed_service_cannot_list(db_path: Path) -> None:
    closed = TaskService(TaskStore(db_path, SETTINGS), SETTINGS)
    closed.close()
    with pytest.raises(sqlite3.ProgrammingError):
        closed.list_tasks()


# --- done, remove, restore and the views -----------------------------------------


@pytest.fixture
def three(service: TaskService) -> TaskService:
    for title in ("first", "second", "third"):
        service.add_task(title, None, NOW)
    return service


def titles(tasks: list[Task]) -> list[str]:
    return [task.title for task in tasks]


def test_complete_tasks_marks_them_done_and_they_leave_the_active_list(three: TaskService) -> None:
    outcomes = three.complete_tasks([1, 3], NOW)
    assert [(o.task.title, o.changed) for o in outcomes] == [("first", True), ("third", True)]
    assert titles(three.list_tasks()) == ["second"]
    assert titles(three.list_tasks(View.DONE)) == ["third", "first"]


def test_remove_tasks_moves_them_to_the_bin(three: TaskService) -> None:
    three.remove_tasks([2], NOW)
    assert titles(three.list_tasks()) == ["first", "third"]
    assert titles(three.list_tasks(View.BIN)) == ["second"]


def test_restore_tasks_puts_them_back(three: TaskService) -> None:
    three.remove_tasks([2], NOW)
    outcomes = three.restore_tasks([2])
    assert [o.changed for o in outcomes] == [True]
    assert titles(three.list_tasks()) == ["first", "second", "third"]


def test_a_restored_done_task_stays_done(three: TaskService) -> None:
    three.complete_tasks([1], NOW)
    three.remove_tasks([1], NOW)
    three.restore_tasks([1])
    assert titles(three.list_tasks(View.DONE)) == ["first"]
    assert "first" not in titles(three.list_tasks())


def test_the_service_passes_the_store_refusals_on(three: TaskService) -> None:
    three.remove_tasks([3], NOW)
    with pytest.raises(UnknownTaskError):
        three.complete_tasks([1, 9], NOW)
    with pytest.raises(TaskInBinError):
        three.complete_tasks([1, 3], NOW)
    assert titles(three.list_tasks()) == ["first", "second"]


def test_list_tasks_defaults_to_the_active_view(three: TaskService) -> None:
    three.complete_tasks([1], NOW)
    assert three.list_tasks() == three.list_tasks(View.ACTIVE)


@pytest.mark.parametrize("action", ["complete", "remove", "restore"])
def test_more_than_a_thousand_ids_are_refused_before_any_read(
    service: TaskService, action: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    from tq.domain.errors import TooManyTaskIdsError

    reads: list[object] = []
    # Patch the name where the store's transitions look it up, and record rather than
    # raise, so a later exception cannot hide that a read happened.
    monkeypatch.setattr("tq.storage.transitions.load_tasks", lambda *a: reads.append(a) or [])
    ids = list(range(1, SETTINGS.max_ids_per_command + 2))
    calls = {
        "complete": lambda: service.complete_tasks(ids, NOW),
        "remove": lambda: service.remove_tasks(ids, NOW),
        "restore": lambda: service.restore_tasks(ids),
    }
    with pytest.raises(TooManyTaskIdsError):
        calls[action]()
    assert reads == []


def test_the_limit_on_task_ids_is_the_one_in_the_settings(db_path: Path) -> None:
    from tq.domain.errors import TooManyTaskIdsError

    settings = replace(SETTINGS, max_ids_per_command=3)
    limited = TaskService(TaskStore(db_path, settings), settings)
    try:
        for title in ("a", "b", "c", "d"):
            limited.add_task(title, None, NOW)
        assert len(limited.complete_tasks([1, 2, 3], NOW)) == 3  # exactly the limit: accepted
        with pytest.raises(TooManyTaskIdsError):
            limited.remove_tasks([1, 2, 3, 4], NOW)
    finally:
        limited.close()
