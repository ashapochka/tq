"""Tests of render: the pure text builders for the screen."""

import time
from dataclasses import replace
from datetime import UTC, datetime

import pytest

from support.configuration import configured_settings
from tq.domain.priority import Priority
from tq.domain.task import Outcome, Task
from tq.domain.views import View
from tq.render.hints import (
    TITLE_FIRST_HINT,
    format_give_a_time,
    format_task_in_bin,
    format_unreadable_configuration,
)
from tq.render.results import (
    format_confirmation,
    format_done,
    format_removed,
    format_restored,
    format_undone,
)
from tq.render.table import NO_DONE_TASKS, NOTHING_IN_BIN, format_due, format_task_table

COMMAND = configured_settings().command
NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)  # a Tuesday; unit tests run in UTC


def utc(*args: int) -> datetime:
    return datetime(*args, tzinfo=UTC)


# --- format_due ------------------------------------------------------------


@pytest.mark.parametrize(
    ("due", "expected"),
    [
        (utc(2026, 11, 27, 17, 0), "Fri 27 Nov 17:00"),
        (utc(2026, 11, 24, 8, 0), "Tue 24 Nov 08:00"),
        (utc(2026, 12, 5, 9, 5), "Sat 5 Dec 09:05"),  # no zero padding on the day, but on the time
        (utc(2026, 1, 1, 0, 0), "Thu 1 Jan 00:00"),
        (utc(2027, 3, 5, 14, 0), "Fri 5 Mar 2027 14:00"),  # the year only when it is not this year
        (utc(2099, 1, 1, 9, 0), "Thu 1 Jan 2099 09:00"),
        (utc(2025, 12, 31, 23, 59), "Wed 31 Dec 2025 23:59"),
    ],
)
def test_format_due(due: datetime, expected: str) -> None:
    assert format_due(due, NOW) == expected


def test_format_due_uses_the_local_time_zone(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TZ", "Etc/GMT-3")  # UTC+03:00
    time.tzset()
    assert format_due(utc(2026, 11, 25, 6, 0), NOW) == "Wed 25 Nov 09:00"


def test_the_current_year_is_judged_in_the_local_time_zone(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TZ", "Etc/GMT-3")
    time.tzset()
    late_new_years_eve_utc = utc(2026, 12, 31, 22, 30)  # already 2027 at UTC+03:00
    assert format_due(utc(2027, 1, 5, 9, 0), late_new_years_eve_utc) == "Tue 5 Jan 12:00"
    assert format_due(utc(2026, 12, 31, 22, 0), late_new_years_eve_utc) == "Fri 1 Jan 01:00"


# --- format_confirmation ---------------------------------------------------


def task(**changes: object) -> Task:
    base = Task(id=1, title="buy milk", due=None, created=NOW, priority=Priority.MEDIUM)
    return replace(base, **changes)


@pytest.mark.parametrize(
    ("changes", "expected"),
    [
        ({}, "added #1  buy milk"),
        ({"id": 12, "title": "call dentist"}, "added #12  call dentist"),
        ({"priority": Priority.HIGH}, "added #1  buy milk  [high]"),
        ({"priority": Priority.LOW}, "added #1  buy milk  [low]"),
        ({"priority": Priority.MEDIUM}, "added #1  buy milk"),
        ({"due": utc(2026, 11, 27, 17, 0)}, "added #1  buy milk  (due Fri 27 Nov 17:00)"),
        (
            {"priority": Priority.HIGH, "due": utc(2027, 3, 5, 14, 0)},
            "added #1  buy milk  [high]  (due Fri 5 Mar 2027 14:00)",
        ),
        ({"title": "call mom & dad (urgent!)"}, "added #1  call mom & dad (urgent!)"),
    ],
)
def test_format_confirmation(changes: dict[str, object], expected: str) -> None:
    assert format_confirmation(task(**changes), NOW) == expected


# --- format_task_table -----------------------------------------------------

TEN_AM = datetime(2026, 11, 24, 10, 0, tzinfo=UTC)


def listed(*tasks: Task, now: datetime = NOW) -> list[str]:
    return format_task_table(list(tasks), now)


def test_an_empty_list_says_so() -> None:
    assert format_task_table([], NOW) == ["No tasks."]


def test_a_task_with_every_field() -> None:
    line = task(id=1, title="call dentist", priority=Priority.HIGH, due=utc(2026, 11, 25, 9, 0))
    assert listed(line) == ["#1  high  Wed 25 Nov 09:00  call dentist"]


def test_medium_priority_and_no_due_time_show_as_dashes() -> None:
    assert listed(task(title="buy milk")) == ["#1  -  -  buy milk"]


def test_low_priority() -> None:
    assert listed(task(priority=Priority.LOW)) == ["#1  low  -  buy milk"]


def test_a_title_with_punctuation_is_kept_whole() -> None:
    assert listed(task(title="call mom & dad (urgent!)")) == ["#1  -  -  call mom & dad (urgent!)"]


def test_a_title_with_inner_spaces_and_unicode_is_not_altered() -> None:
    assert listed(task(title="two  spaces ✓ naïve")) == ["#1  -  -  two  spaces ✓ naïve"]


def test_a_very_long_title_is_not_cut() -> None:
    title = "word " * 100 + "end"
    assert listed(task(title=title)) == [f"#1  -  -  {title}"]


def test_columns_are_as_wide_as_their_widest_entry() -> None:
    lines = listed(
        task(id=1, title="a", priority=Priority.HIGH, due=utc(2026, 11, 27, 17, 0)),
        task(id=2, title="b"),
        task(id=3, title="c", priority=Priority.LOW, due=utc(2027, 3, 5, 14, 0)),
    )
    assert lines == [
        "#1  high  Fri 27 Nov 17:00      a",
        "#2  -     -                     b",
        "#3  low   Fri 5 Mar 2027 14:00  c",
    ]


def test_the_id_column_widens_for_two_digit_ids() -> None:
    assert listed(task(id=9, title="nine"), task(id=10, title="ten")) == [
        "#9   -  -  nine",
        "#10  -  -  ten",
    ]


def test_every_title_starts_in_the_same_column_and_no_line_ends_with_a_space() -> None:
    tasks = [
        task(id=n, title=f"title {n}", priority=priority, due=due)
        for n, (priority, due) in enumerate(
            [
                (Priority.HIGH, utc(2026, 11, 25, 9, 0)),
                (Priority.MEDIUM, None),
                (Priority.LOW, utc(2031, 1, 1, 0, 0)),
                (Priority.MEDIUM, utc(2026, 11, 20, 9, 0)),
            ],
            start=1,
        )
    ]
    lines = listed(*tasks)
    starts = {len(line) - len(f"title {n}") for n, line in enumerate(lines, start=1)}
    assert len(starts) == 1
    assert not any(line != line.rstrip() for line in lines)


def test_the_order_given_is_kept() -> None:
    lines = listed(task(id=3, title="c"), task(id=1, title="a"), task(id=2, title="b"))
    assert [line.split("  ")[-1] for line in lines] == ["c", "a", "b"]


# --- the overdue marker ----------------------------------------------------


def test_a_past_due_time_is_marked_overdue() -> None:
    line = task(title="stand-up", due=utc(2026, 11, 24, 9, 0))
    assert listed(line, now=TEN_AM) == ["#1  -  Tue 24 Nov 09:00 (overdue)  stand-up"]


@pytest.mark.parametrize(
    ("due", "marked"),
    [
        (utc(2026, 11, 24, 10, 0, 1), False),  # one second ahead
        (utc(2026, 11, 24, 10, 0, 0), True),  # exactly now
        (utc(2026, 11, 24, 9, 59, 59), True),  # one second ago
        (None, False),  # no due time is never overdue
    ],
)
def test_the_overdue_boundary(due: datetime | None, marked: bool) -> None:
    (line,) = listed(task(due=due), now=TEN_AM)
    assert line.endswith("(overdue)  buy milk") is marked


def test_the_marker_counts_towards_the_width_of_the_due_column() -> None:
    lines = listed(
        task(id=1, title="a", due=utc(2026, 11, 24, 9, 0)),  # overdue at ten o'clock
        task(id=2, title="b", due=utc(2026, 11, 25, 9, 0)),
        now=TEN_AM,
    )
    assert lines == [
        "#1  -  Tue 24 Nov 09:00 (overdue)  a",
        "#2  -  Wed 25 Nov 09:00            b",
    ]


def test_the_year_appears_only_when_it_is_not_the_current_year() -> None:
    lines = listed(
        task(id=1, title="a", due=utc(2026, 12, 1, 9, 0)),
        task(id=2, title="b", due=utc(2027, 1, 1, 9, 0)),
    )
    assert lines[0].split("  ")[2].strip() == "Tue 1 Dec 09:00"
    assert "Fri 1 Jan 2027 09:00" in lines[1]


def test_due_times_are_shown_in_the_local_time_zone(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TZ", "Etc/GMT-3")
    time.tzset()
    assert listed(task(due=utc(2026, 11, 25, 6, 0))) == ["#1  -  Wed 25 Nov 09:00  buy milk"]


# --- done, removed and restored lines ---------------------------------------------


def stamped(completed: datetime | None = None, removed: datetime | None = None) -> Task:
    return Task(id=3, title="buy milk", due=None, created=NOW, completed=completed, removed=removed)


def test_format_done_says_what_was_done() -> None:
    assert format_done(Outcome(stamped(completed=NOW), True)) == "done #3  buy milk"


def test_format_undone_says_what_was_put_back() -> None:
    task = replace(stamped(), id=1, title="buy milk")
    assert format_undone(Outcome(task, True)) == "undone #1  buy milk"


def test_format_undone_says_so_when_the_task_was_not_done() -> None:
    task = replace(stamped(), id=1, title="buy milk")
    assert format_undone(Outcome(task, False)) == "#1 is not done"


def test_format_done_says_so_when_it_was_already_done() -> None:
    assert format_done(Outcome(stamped(completed=NOW), False)) == "#3 is already done"


def test_format_removed_tells_how_to_undo_it() -> None:
    line = format_removed(COMMAND, Outcome(stamped(removed=NOW), True))
    assert line == f"removed #3  buy milk  (restore with: {COMMAND} restore 3)"
    other = format_removed("tqx", Outcome(stamped(removed=NOW), True))
    assert other == "removed #3  buy milk  (restore with: tqx restore 3)"


def test_format_removed_says_so_when_it_was_already_in_the_bin() -> None:
    outcome = Outcome(stamped(removed=NOW), False)
    assert format_removed(COMMAND, outcome) == "#3 is already in the bin"


def test_format_restored_says_what_was_restored() -> None:
    assert format_restored(Outcome(stamped(), True)) == "restored #3  buy milk"


def test_format_restored_says_so_when_it_was_not_in_the_bin() -> None:
    assert format_restored(Outcome(stamped(), False)) == "#3 is not in the bin"


# --- hints about the command line (ADR-16 rules 1 and 2) --------------------------


def test_the_title_first_hint() -> None:
    assert TITLE_FIRST_HINT == (
        "If the rest is your title, put the title first, or write -- after the due time."
    )


@pytest.mark.parametrize(
    ("example", "expected"),
    [
        ("--due today 17:00", "Give a time, for example: --due today 17:00."),
        ("tq when today 17:00", "Give a time, for example: tq when today 17:00."),
    ],
)
def test_format_give_a_time(example: str, expected: str) -> None:
    assert format_give_a_time(example) == expected


def test_format_task_in_bin_names_the_command_that_restores_the_task() -> None:
    assert format_task_in_bin(COMMAND, [5]) == (
        f"Task #5 is in the bin; restore it first with: {COMMAND} restore 5"
    )
    assert format_task_in_bin("tqx", [5]) == (
        "Task #5 is in the bin; restore it first with: tqx restore 5"
    )


def test_format_task_in_bin_gives_one_hint_for_several_tasks_in_the_order_given() -> None:
    assert format_task_in_bin("tqx", [5, 2]) == (
        "Tasks #5 and #2 are in the bin; restore them first with: tqx restore 5 2"
    )
    assert format_task_in_bin("tqx", [3, 1, 2]) == (
        "Tasks #3, #1 and #2 are in the bin; restore them first with: tqx restore 3 1 2"
    )


@pytest.mark.parametrize(
    ("ids", "expected"), [([1], "#1"), ([1, 2], "#1 and #2"), ([1, 2, 3], "#1, #2 and #3")]
)
def test_format_task_names(ids: list[int], expected: str) -> None:
    from tq.render.hints import format_task_names

    assert format_task_names(ids) == expected


@pytest.mark.parametrize(
    ("title", "due", "expected"),
    [
        (["review"], ["today"], "tq add review --due today 17:00"),
        ([], ["today"], "tq add --due today 17:00"),
        (["-x", "go"], ["today"], "tq add --due today 17:00 -- -x go"),
        (["call", "mom", "&", "dad"], ["today"], "tq add call mom '&' dad --due today 17:00"),
    ],
)
def test_format_add_example(title: list[str], due: list[str], expected: str) -> None:
    from tq.render.hints import format_add_example

    assert format_add_example("tq", title, due) == expected


def test_format_priority_hint() -> None:
    from tq.render.hints import format_priority_hint

    assert format_priority_hint("tqx") == "tqx add: for a priority, write -p high (with a space)."


def test_format_unreadable_configuration_names_the_program_the_error_and_the_cure() -> None:
    error = "cannot use the configuration file /opt/tq/config.toml: it does not exist"
    assert format_unreadable_configuration("tqx", COMMAND, error) == (
        f"tqx: cannot use the configuration file /opt/tq/config.toml: it does not exist. "
        f"Reinstall {COMMAND}."
    )


def test_format_unreadable_configuration_is_one_line() -> None:
    line = format_unreadable_configuration("tq", "tq", "cannot use the configuration file x: bad")
    assert line == "tq: cannot use the configuration file x: bad. Reinstall tq."
    assert "\n" not in line


# --- the done and bin views ------------------------------------------------------


def lifecycle_task(
    id: int,
    title: str,
    priority: Priority = Priority.MEDIUM,
    due: datetime | None = None,
    completed: datetime | None = None,
    removed: datetime | None = None,
) -> Task:
    return Task(
        id=id,
        title=title,
        due=due,
        created=NOW,
        priority=priority,
        completed=completed,
        removed=removed,
    )


def test_the_done_view_shows_the_completion_time_in_place_of_the_due_time() -> None:
    task = lifecycle_task(
        1, "call dentist", due=utc(2026, 11, 30, 9, 0), completed=utc(2026, 11, 24, 10, 0)
    )
    assert format_task_table([task], NOW, View.DONE) == ["#1  -  Tue 24 Nov 10:00  call dentist"]


def test_the_done_view_never_marks_a_task_overdue() -> None:
    task = lifecycle_task(1, "late", due=utc(2026, 11, 1, 9, 0), completed=utc(2026, 11, 24, 10, 0))
    (line,) = format_task_table([task], NOW, View.DONE)
    assert "overdue" not in line


def test_the_bin_view_shows_the_removal_time() -> None:
    task = lifecycle_task(1, "call dentist", removed=utc(2026, 11, 24, 10, 0))
    assert format_task_table([task], NOW, View.BIN) == ["#1  -  Tue 24 Nov 10:00  call dentist"]


def test_the_bin_view_marks_a_task_that_was_also_done() -> None:
    task = lifecycle_task(
        1, "call dentist", completed=utc(2026, 11, 24, 9, 0), removed=utc(2026, 11, 24, 10, 0)
    )
    line = format_task_table([task], NOW, View.BIN)[0]
    assert line == "#1  -  Tue 24 Nov 10:00 (done)  call dentist"


def test_the_views_align_the_titles_like_the_active_list() -> None:
    tasks = [
        lifecycle_task(1, "a", Priority.HIGH, completed=utc(2026, 11, 24, 10, 0)),
        lifecycle_task(10, "b", completed=utc(2026, 11, 24, 9, 0)),
    ]
    lines = format_task_table(tasks, NOW, View.DONE)
    title_starts = {len(line) - 1 for line in lines}  # each title is one character long
    assert len(lines) == 2
    assert len(title_starts) == 1
    assert not any(line.endswith(" ") for line in lines)


def test_each_view_has_its_own_empty_message() -> None:
    assert format_task_table([], NOW, View.ACTIVE) == ["No tasks."]
    assert format_task_table([], NOW, View.DONE) == [NO_DONE_TASKS] == ["No done tasks."]
    assert format_task_table([], NOW, View.BIN) == [NOTHING_IN_BIN] == ["Nothing in the bin."]


# --- format_rescheduled ------------------------------------------------------------


@pytest.mark.parametrize(
    ("changes", "expected"),
    [
        (
            {"title": "call dentist", "due": utc(2026, 12, 4, 17, 0)},
            "rescheduled #1  call dentist  (due Fri 4 Dec 17:00)",
        ),
        (
            {"title": "call dentist", "priority": Priority.HIGH, "due": utc(2026, 11, 25, 10, 0)},
            "rescheduled #1  call dentist  [high]  (due Wed 25 Nov 10:00)",
        ),
        ({"title": "call", "due": None}, "rescheduled #1  call  (no due time)"),
        (
            {"id": 12, "title": "call", "priority": Priority.LOW, "due": utc(2027, 3, 5, 14, 0)},
            "rescheduled #12  call  [low]  (due Fri 5 Mar 2027 14:00)",
        ),
    ],
)
def test_format_rescheduled(changes: dict[str, object], expected: str) -> None:
    from tq.render.results import format_rescheduled

    assert format_rescheduled(task(**changes), NOW) == expected


# --- format_task_lines -------------------------------------------------------------


def marks(tasks: list[Task], now: datetime = NOW) -> list[str]:
    from tq.render.table import format_task_lines

    return format_task_lines(tasks, now)


def test_an_active_task_with_a_due_time_shows_it_without_a_mark() -> None:
    line = task(title="buy milk", due=utc(2026, 11, 25, 9, 0), priority=Priority.HIGH)
    assert marks([line]) == ["#1  high  Wed 25 Nov 09:00  buy milk"]


def test_an_active_overdue_task_is_marked_overdue() -> None:
    line = task(title="stand-up", due=utc(2026, 11, 24, 9, 0))
    assert marks([line], TEN_AM) == ["#1  -  Tue 24 Nov 09:00 (overdue)  stand-up"]


def test_a_task_with_no_due_time_shows_a_dash_and_never_overdue() -> None:
    assert marks([task()], TEN_AM) == ["#1  -  -  buy milk"]


@pytest.mark.parametrize(
    ("completed", "removed", "mark"),
    [
        (NOW, None, "(done)"),
        (None, NOW, "(in the bin)"),
        (NOW, NOW, "(done, in the bin)"),
    ],
)
def test_each_state_has_its_mark_and_none_is_overdue(
    completed: datetime | None, removed: datetime | None, mark: str
) -> None:
    past = task(title="late", due=utc(2026, 11, 1, 9, 0), completed=completed, removed=removed)
    assert marks([past], TEN_AM) == [f"#1  -  Sun 1 Nov 09:00 {mark}  late"]
    assert "overdue" not in marks([past], TEN_AM)[0]


def test_a_dash_is_followed_by_the_mark_for_a_task_with_no_due_time() -> None:
    done = task(title="buy milk", completed=NOW)
    assert marks([done]) == ["#1  -  - (done)  buy milk"]


def test_the_columns_are_as_wide_as_their_widest_entry_marks_included() -> None:
    tasks = [
        task(id=1, title="a", priority=Priority.HIGH, due=utc(2026, 11, 24, 7, 0)),
        task(id=10, title="b", completed=NOW),
        task(id=3, title="c", priority=Priority.LOW, due=utc(2027, 3, 5, 14, 0), removed=NOW),
    ]
    cells = [
        ("#1", "high", "Tue 24 Nov 07:00 (overdue)", "a"),
        ("#10", "-", "- (done)", "b"),
        ("#3", "low", "Fri 5 Mar 2027 14:00 (in the bin)", "c"),
    ]
    widths = [max(len(row[column]) for row in cells) for column in range(3)]
    expected = [
        "  ".join(cell.ljust(widths[column]) for column, cell in enumerate(row[:3])) + "  " + row[3]
        for row in cells
    ]
    assert marks(tasks) == expected


def test_the_order_given_is_kept_by_the_task_lines() -> None:
    lines = marks([task(id=3, title="c"), task(id=1, title="a")])
    assert [line.split("  ")[-1] for line in lines] == ["c", "a"]
