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
from tq.domain.settings import Settings
from tq.domain.task import Task
from tq.domain.views import View
from tq.service.due_text import check_due_text
from tq.service.new_task import NewTask, check_new_task
from tq.service.opening import open_task_service
from tq.service.tasks import TaskService
from tq.storage.environment import Environment
from tq.storage.paths import database_path
from tq.storage.task_store import TaskStore

NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)
SETTINGS = configured_settings()


def add(
    service: TaskService,
    title: str,
    due_text: str | None,
    now: datetime,
    priority_text: str | None = None,
    settings: Settings = SETTINGS,
) -> Task:
    """Add a task the one way the service has: check it, then store it."""
    new = check_new_task(title, due_text, now, priority_text, settings)
    return service.store_new_task(new, now)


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


def test_the_service_has_no_add_task_method() -> None:
    assert not hasattr(TaskService, "add_task")


def test_store_new_task_stores_a_checked_task(service: TaskService, db_path: Path) -> None:
    task = service.store_new_task(NewTask("stored", None, Priority.HIGH), NOW)
    assert task == Task(id=task.id, title="stored", due=None, created=NOW, priority=Priority.HIGH)
    assert stored_titles(db_path) == ["stored"]


def test_add_task_without_a_due_time(service: TaskService, db_path: Path) -> None:
    task = add(service, "buy milk", None, NOW)
    assert task == Task(id=task.id, title="buy milk", due=None, created=NOW)
    assert stored_titles(db_path) == ["buy milk"]


def test_the_title_is_trimmed(service: TaskService) -> None:
    assert add(service, "  write report \n", None, NOW).title == "write report"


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
    assert add(service, "x", due_text, NOW).due == expected


def test_an_empty_title_is_rejected_and_nothing_is_stored(
    service: TaskService, db_path: Path
) -> None:
    with pytest.raises(InvalidTitleError):
        add(service, "   ", None, NOW)
    assert stored_titles(db_path) == []


@pytest.mark.parametrize(
    "due_text", ["tomorrow at 9", "2020-01-01 09:00", "+0m", "2026-13-45 25:99"]
)
def test_a_bad_due_time_is_rejected_and_nothing_is_stored(
    due_text: str, service: TaskService, db_path: Path
) -> None:
    with pytest.raises(DueTimeError):
        add(service, "write report", due_text, NOW)
    assert stored_titles(db_path) == []


def test_the_title_is_checked_before_the_due_time(service: TaskService) -> None:
    with pytest.raises(InvalidTitleError):
        add(service, "", "not a time", NOW)


def test_a_failed_add_does_not_stop_later_adds(service: TaskService, db_path: Path) -> None:
    with pytest.raises(DueTimeError):
        add(service, "bad", "nonsense", NOW)
    add(service, "good", None, NOW)
    assert stored_titles(db_path) == ["good"]


def test_open_task_service_uses_the_default_database_location() -> None:
    opened = open_task_service(SETTINGS)
    try:
        add(opened, "in the default place", None, NOW)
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
        task = add(service, "x", "tomorrow", NOW, settings=settings)
    finally:
        service.close()
    assert task.due == datetime(2026, 11, 25, 11, 30, tzinfo=UTC)


def test_a_closed_service_cannot_add(db_path: Path) -> None:
    closed = TaskService(TaskStore(db_path, SETTINGS), SETTINGS)
    closed.close()
    with pytest.raises(sqlite3.ProgrammingError):
        add(closed, "x", None, NOW)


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
    task = add(service, "x", None, NOW, priority_text=priority_text)
    assert task.priority is expected
    assert stored_priorities(db_path) == [int(expected)]


def test_without_priority_text_the_task_is_medium(service: TaskService, db_path: Path) -> None:
    assert add(service, "x", None, NOW).priority is Priority.MEDIUM
    assert stored_priorities(db_path) == [2]


def test_an_invalid_priority_is_rejected_and_nothing_is_stored(
    service: TaskService, db_path: Path
) -> None:
    with pytest.raises(InvalidPriorityError):
        add(service, "x", None, NOW, priority_text="urgent")
    assert stored_titles(db_path) == []


def test_priority_works_together_with_a_due_time(service: TaskService) -> None:
    task = add(service, "x", "+2h", NOW, priority_text="h")
    assert task.priority is Priority.HIGH
    assert task.due == NOW + timedelta(hours=2)


def test_the_title_is_checked_before_the_priority_and_the_priority_before_the_due_time(
    service: TaskService,
) -> None:
    with pytest.raises(InvalidTitleError):
        add(service, "", "nonsense", NOW, priority_text="urgent")
    with pytest.raises(InvalidPriorityError):
        add(service, "x", "nonsense", NOW, priority_text="urgent")


# --- flexible due text, the hint about swallowed title words, previews -------


def test_a_due_text_that_swallowed_the_title_words_names_the_part_that_was_understood(
    service: TaskService, db_path: Path
) -> None:
    with pytest.raises(PartlyRecognizedDueError) as caught:
        add(service, "x", "tomorrow 9am call dentist", NOW)
    message = str(caught.value)
    assert message == (
        f"Unrecognized due time 'tomorrow 9am call dentist'. Use {ACCEPTED_FORMS_HELP}. "
        "Only 'tomorrow 9am' reads as a due time."
    )
    assert caught.value.understood == "tomorrow 9am"
    assert caught.value.rest == "call dentist"
    assert isinstance(caught.value.__cause__, UnrecognizedDueError)
    assert stored_titles(db_path) == []


def test_a_swallowed_due_text_with_an_apostrophe_is_quoted_in_single_quotes(
    service: TaskService,
) -> None:
    with pytest.raises(PartlyRecognizedDueError) as caught:
        add(service, "x", "tomorrow 9am don't", NOW)
    assert str(caught.value) == (
        f"Unrecognized due time 'tomorrow 9am don't'. Use {ACCEPTED_FORMS_HELP}. "
        "Only 'tomorrow 9am' reads as a due time."
    )


def test_the_service_gives_no_advice_about_the_title(service: TaskService) -> None:
    # ADR-16 rule 2: the advice about `--` is worded by the command line layer.
    with pytest.raises(PartlyRecognizedDueError) as caught:
        add(service, "x", "tomorrow 9am call dentist", NOW)
    assert "--" not in str(caught.value)
    assert "title" not in str(caught.value)


def test_no_hint_when_no_part_of_the_due_text_is_understood(service: TaskService) -> None:
    with pytest.raises(DueTimeError) as caught:
        add(service, "x", "blah blah", NOW)
    assert "--" not in str(caught.value)


def test_no_hint_for_a_single_word(service: TaskService) -> None:
    with pytest.raises(DueTimeError) as caught:
        add(service, "x", "blah", NOW)
    assert "--" not in str(caught.value)


def test_no_hint_when_the_whole_text_is_understood_but_wrong(service: TaskService) -> None:
    with pytest.raises(DueTimeError) as caught:
        add(service, "x", "2020-01-01 09:00", NOW)
    assert "--" not in str(caught.value)


def test_no_hint_when_a_valid_prefix_is_followed_by_a_different_kind_of_error(
    service: TaskService,
) -> None:
    # "today" alone is a valid due time (09:00), but the real problem is that 08:00 has passed.
    at_nine_thirty = datetime(2026, 11, 24, 9, 30, tzinfo=UTC)
    with pytest.raises(DueTimeError) as caught:
        add(service, "x", "today 8am", at_nine_thirty)
    assert "past" in str(caught.value)
    assert "--" not in str(caught.value)


def test_a_numeric_date_refusal_keeps_its_own_message(service: TaskService) -> None:
    with pytest.raises(AmbiguousDueError, match="month name"):
        add(service, "x", "3/4 10:00", NOW)


def test_check_due_text_gives_the_same_error_without_needing_a_store() -> None:
    with pytest.raises(PartlyRecognizedDueError, match="Only 'tomorrow 9am' reads as a due time"):
        check_due_text("tomorrow 9am call dentist", NOW, SETTINGS)
    assert check_due_text("fri 5pm", NOW, SETTINGS) == datetime(2026, 11, 27, 17, 0, tzinfo=UTC)


def test_check_due_text_keeps_the_words_after_the_readable_run() -> None:
    with pytest.raises(PartlyRecognizedDueError) as caught:
        check_due_text("2027-03-05 9:5 PM", NOW, SETTINGS)
    assert caught.value.rest == "9:5 PM"


def test_check_due_text_reports_the_same_errors_as_add(service: TaskService) -> None:
    for text in ("3/4 10:00", "blah blah", "+0m", "tomorrow 9am call dentist"):
        with pytest.raises(DueTimeError) as check_error:
            check_due_text(text, NOW, SETTINGS)
        with pytest.raises(DueTimeError) as add_error:
            add(service, "x", text, NOW)
        assert str(check_error.value) == str(add_error.value)
        assert type(check_error.value) is type(add_error.value)


# --- listing -----------------------------------------------------------------


def test_listing_an_empty_service(service: TaskService) -> None:
    assert service.list_tasks() == []


def test_tasks_are_listed_most_urgent_first_whatever_the_order_they_were_added_in(
    service: TaskService,
) -> None:
    add(service, "low and dated", "tomorrow 9am", NOW, priority_text="low")
    add(service, "medium, no due time", None, NOW)
    add(service, "high, later", "fri 5pm", NOW, priority_text="high")
    add(service, "medium, soon", "tomorrow 9am", NOW)
    add(service, "high, sooner", "tomorrow 9am", NOW, priority_text="high")

    assert [task.title for task in service.list_tasks()] == [
        "high, sooner",
        "high, later",
        "medium, soon",
        "medium, no due time",
        "low and dated",
    ]


def test_listed_tasks_carry_every_field(service: TaskService) -> None:
    added = add(service, "call dentist", "tomorrow 9am", NOW, priority_text="high")
    assert service.list_tasks() == [added]


def test_listing_does_not_change_what_is_stored(service: TaskService, db_path: Path) -> None:
    add(service, "x", "+2h", NOW)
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
        add(service, title, None, NOW)
    return service


def titles(tasks: list[Task]) -> list[str]:
    return [task.title for task in tasks]


def test_complete_tasks_marks_them_done_and_they_leave_the_active_list(three: TaskService) -> None:
    outcomes = three.changes.complete_tasks([1, 3], NOW)
    assert [(o.task.title, o.changed) for o in outcomes] == [("first", True), ("third", True)]
    assert titles(three.list_tasks()) == ["second"]
    assert titles(three.list_tasks(View.DONE)) == ["third", "first"]


def test_remove_tasks_moves_them_to_the_bin(three: TaskService) -> None:
    three.changes.remove_tasks([2], NOW)
    assert titles(three.list_tasks()) == ["first", "third"]
    assert titles(three.list_tasks(View.BIN)) == ["second"]


def test_restore_tasks_puts_them_back(three: TaskService) -> None:
    three.changes.remove_tasks([2], NOW)
    outcomes = three.changes.restore_tasks([2])
    assert [o.changed for o in outcomes] == [True]
    assert titles(three.list_tasks()) == ["first", "second", "third"]


def test_a_restored_done_task_stays_done(three: TaskService) -> None:
    three.changes.complete_tasks([1], NOW)
    three.changes.remove_tasks([1], NOW)
    three.changes.restore_tasks([1])
    assert titles(three.list_tasks(View.DONE)) == ["first"]
    assert "first" not in titles(three.list_tasks())


def test_the_service_passes_the_store_refusals_on(three: TaskService) -> None:
    three.changes.remove_tasks([3], NOW)
    with pytest.raises(UnknownTaskError):
        three.changes.complete_tasks([1, 9], NOW)
    with pytest.raises(TaskInBinError):
        three.changes.complete_tasks([1, 3], NOW)
    assert titles(three.list_tasks()) == ["first", "second"]


def test_list_tasks_defaults_to_the_active_view(three: TaskService) -> None:
    three.changes.complete_tasks([1], NOW)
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
        "complete": lambda: service.changes.complete_tasks(ids, NOW),
        "remove": lambda: service.changes.remove_tasks(ids, NOW),
        "restore": lambda: service.changes.restore_tasks(ids),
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
            add(limited, title, None, NOW, settings=settings)
        assert len(limited.changes.complete_tasks([1, 2, 3], NOW)) == 3  # exactly the limit
        with pytest.raises(TooManyTaskIdsError):
            limited.changes.remove_tasks([1, 2, 3, 4], NOW)
    finally:
        limited.close()


# --- undo and purge -----------------------------------------------------------------


def test_undo_done_tasks_puts_done_tasks_back_on_the_active_list(three: TaskService) -> None:
    three.changes.complete_tasks([1, 3], NOW)
    outcomes = three.changes.undo_done_tasks([3, 2, 1])
    assert [(o.task.title, o.changed) for o in outcomes] == [
        ("third", True),
        ("second", False),
        ("first", True),
    ]
    assert titles(three.list_tasks(View.DONE)) == []


def test_undo_done_tasks_refuses_more_ids_than_the_limit_before_any_read(
    service: TaskService, monkeypatch: pytest.MonkeyPatch
) -> None:
    from tq.domain.errors import TooManyTaskIdsError

    reads: list[object] = []

    def fake_load(*args: object) -> list[object]:
        reads.append(args)
        return []

    monkeypatch.setattr("tq.storage.transitions.load_tasks", fake_load)
    with pytest.raises(TooManyTaskIdsError):
        service.changes.undo_done_tasks(list(range(1, SETTINGS.max_ids_per_command + 2)))
    assert reads == []


def test_tasks_to_purge_without_ids_is_the_bin_latest_removal_first(three: TaskService) -> None:
    three.changes.remove_tasks([1], NOW)
    three.changes.remove_tasks([3], NOW + timedelta(hours=1))
    three.changes.remove_tasks([2], NOW + timedelta(hours=2))
    assert titles(three.tasks_to_purge(None)) == titles(three.list_tasks(View.BIN))
    assert titles(three.tasks_to_purge(None)) == ["second", "third", "first"]


def test_tasks_to_purge_with_ids_checks_them_and_erases_nothing(three: TaskService) -> None:
    three.changes.remove_tasks([1, 2], NOW)
    assert titles(three.tasks_to_purge([2, 1])) == ["second", "first"]
    assert len(three.list_tasks(View.BIN)) == 2
    with pytest.raises(UnknownTaskError):
        three.tasks_to_purge([1, 9])


def test_tasks_to_purge_refuses_more_ids_than_the_limit(service: TaskService) -> None:
    from tq.domain.errors import TooManyTaskIdsError

    with pytest.raises(TooManyTaskIdsError):
        service.tasks_to_purge(list(range(1, SETTINGS.max_ids_per_command + 2)))


def test_purge_tasks_erases_the_tasks_for_good(three: TaskService) -> None:
    three.changes.remove_tasks([1, 2], NOW)
    erased = three.purge_tasks([1, 2])
    assert titles(erased) == ["first", "second"]
    assert three.list_tasks(View.BIN) == []
    assert titles(three.list_tasks()) == ["third"]


def test_purge_tasks_has_no_limit_on_the_number_of_ids(db_path: Path) -> None:
    settings = replace(SETTINGS, max_ids_per_command=2)
    limited = TaskService(TaskStore(db_path, settings), settings)
    try:
        for title in ("a", "b", "c"):
            add(limited, title, None, NOW, settings=settings)
        limited.changes.remove_tasks([1, 2], NOW)
        limited.changes.remove_tasks([3], NOW)
        assert len(limited.purge_tasks([1, 2, 3])) == 3
    finally:
        limited.close()


# --- show, reschedule and duplicate ---------------------------------------------------

DUE = datetime(2026, 12, 4, 17, 0, tzinfo=UTC)


def test_show_tasks_returns_tasks_in_any_state_in_the_order_first_given(three: TaskService) -> None:
    three.changes.complete_tasks([1], NOW)
    three.changes.remove_tasks([2], NOW)
    shown = three.show_tasks([3, 1, 3, 2])
    assert titles(shown) == ["third", "first", "second"]
    assert [(t.is_done, t.is_removed) for t in shown] == [
        (False, False),
        (True, False),
        (False, True),
    ]


def test_show_tasks_changes_nothing_and_refuses_an_unknown_task(
    three: TaskService, db_path: Path
) -> None:
    before = three.list_tasks()
    with pytest.raises(UnknownTaskError):
        three.show_tasks([1, 9])
    three.show_tasks([1])
    assert three.list_tasks() == before


def test_reschedule_tasks_gives_a_new_due_time_or_none(three: TaskService) -> None:
    assert [t.due for t in three.reschedule_tasks([1, 2], DUE)] == [DUE, DUE]
    assert [t.due for t in three.list_tasks()] == [DUE, DUE, None]
    (task,) = three.reschedule_tasks([1], None)
    assert task.due is None
    assert [t.due for t in three.show_tasks([1, 2])] == [None, DUE]


def test_reschedule_tasks_passes_the_refusals_on_and_changes_nothing(three: TaskService) -> None:
    from tq.domain.errors import TaskDoneError

    three.changes.complete_tasks([1], NOW)
    three.changes.remove_tasks([2], NOW)
    before = three.show_tasks([1, 2, 3])
    with pytest.raises(UnknownTaskError):
        three.reschedule_tasks([3, 9], DUE)
    with pytest.raises(TaskInBinError):
        three.reschedule_tasks([3, 2], DUE)
    with pytest.raises(TaskDoneError):
        three.reschedule_tasks([3, 1], DUE)
    assert three.show_tasks([1, 2, 3]) == before


@pytest.mark.parametrize("action", ["show", "reschedule"])
def test_show_and_reschedule_refuse_more_ids_than_the_limit_before_reading(
    service: TaskService, action: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    from tq.domain.errors import TooManyTaskIdsError
    from tq.storage.task_changes import TaskChanges

    calls: list[object] = []

    def record(*args: object) -> list[object]:
        calls.append(args)
        return []

    monkeypatch.setattr(TaskStore, "find", record)
    monkeypatch.setattr(TaskChanges, "reschedule", record)
    ids = list(range(1, SETTINGS.max_ids_per_command + 2))
    call = {
        "show": lambda: service.show_tasks(ids),
        "reschedule": lambda: service.reschedule_tasks(ids, DUE),
    }[action]
    with pytest.raises(TooManyTaskIdsError):
        call()
    assert calls == []


def test_exactly_the_limit_of_ids_is_accepted_by_show_and_reschedule(db_path: Path) -> None:
    settings = replace(SETTINGS, max_ids_per_command=2)
    limited = TaskService(TaskStore(db_path, settings), settings)
    try:
        for title in ("a", "b", "c"):
            add(limited, title, None, NOW, settings=settings)
        assert len(limited.show_tasks([1, 2])) == 2
        assert len(limited.reschedule_tasks([1, 2], DUE)) == 2
    finally:
        limited.close()


def test_duplicate_task_adds_a_new_active_task_with_the_title_and_priority(
    service: TaskService,
) -> None:
    source = add(service, "call dentist", "tomorrow 9am", NOW, "high")
    copy = service.duplicate_task(source.id, DUE, NOW)
    assert copy.id != source.id
    assert (copy.title, copy.priority, copy.due, copy.created) == (
        "call dentist",
        Priority.HIGH,
        DUE,
        NOW,
    )
    assert copy.is_active
    assert service.show_tasks([copy.id]) == [copy]
    assert service.show_tasks([source.id]) == [source]


def test_duplicate_task_without_a_due_time_has_none(service: TaskService) -> None:
    source = add(service, "pay rent", "tomorrow 9am", NOW)
    assert service.duplicate_task(source.id, None, NOW).due is None


@pytest.mark.parametrize("state", ["done", "bin", "both"])
def test_duplicate_task_copies_a_task_in_any_state_and_leaves_it_as_it_was(
    service: TaskService, state: str
) -> None:
    source = add(service, "water plants", None, NOW, "low")
    if state in ("done", "both"):
        service.changes.complete_tasks([source.id], NOW)
    if state in ("bin", "both"):
        service.changes.remove_tasks([source.id], NOW)
    before = service.show_tasks([source.id])
    copy = service.duplicate_task(source.id, None, NOW)
    assert (copy.title, copy.priority) == ("water plants", Priority.LOW)
    assert copy.is_active
    assert service.show_tasks([source.id]) == before


def test_duplicate_task_of_an_unknown_task_stores_nothing(service: TaskService) -> None:
    add(service, "only", None, NOW)
    with pytest.raises(UnknownTaskError):
        service.duplicate_task(9, None, NOW)
    assert titles(service.list_tasks()) == ["only"]
