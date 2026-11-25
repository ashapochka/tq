"""Tests of sort_by_urgency: the order in which tasks are listed."""

import random
from datetime import datetime, timedelta, timezone
from functools import cmp_to_key

import pytest

from tq.domain.ordering import sort_by_completion, sort_by_removal, sort_by_urgency
from tq.domain.priority import Priority
from tq.domain.task import Task

BASE = datetime(2026, 11, 24, 8, 0, tzinfo=timezone.utc)
CREATED = datetime(2026, 1, 1, tzinfo=timezone.utc)


def make(id: int, priority: Priority = Priority.MEDIUM, days: int | None = None) -> Task:
    """A task due ``days`` after BASE, or with no due time when ``days`` is None."""
    due = None if days is None else BASE + timedelta(days=days)
    return Task(id=id, title=f"t{id}", due=due, created=CREATED, priority=priority)


def ids(tasks: list[Task]) -> list[int]:
    return [task.id for task in tasks]


def test_an_empty_list_stays_empty() -> None:
    assert sort_by_urgency([]) == []


def test_one_task_is_returned_as_it_is() -> None:
    only = make(1)
    assert sort_by_urgency([only]) == [only]


def test_higher_priority_comes_first() -> None:
    tasks = [make(1, Priority.LOW), make(2, Priority.HIGH), make(3, Priority.MEDIUM)]
    assert ids(sort_by_urgency(tasks)) == [2, 3, 1]


def test_within_a_priority_the_soonest_due_time_comes_first() -> None:
    tasks = [make(1, days=5), make(2, days=1), make(3, days=3)]
    assert ids(sort_by_urgency(tasks)) == [2, 3, 1]


def test_within_a_priority_tasks_without_a_due_time_come_last() -> None:
    tasks = [make(1), make(2, days=9), make(3), make(4, days=1)]
    assert ids(sort_by_urgency(tasks)) == [4, 2, 1, 3]


def test_equal_priority_and_due_time_are_ordered_by_id() -> None:
    tasks = [make(5, days=2), make(3, days=2), make(4, days=2)]
    assert ids(sort_by_urgency(tasks)) == [3, 4, 5]


def test_tasks_without_a_due_time_and_equal_priority_are_ordered_by_id() -> None:
    assert ids(sort_by_urgency([make(9), make(2), make(5)])) == [2, 5, 9]


def test_priority_outranks_due_time() -> None:
    tasks = [make(1, Priority.MEDIUM, days=1), make(2, Priority.HIGH, days=30)]
    assert ids(sort_by_urgency(tasks)) == [2, 1]


def test_priority_outranks_having_a_due_time() -> None:
    tasks = [make(1, Priority.LOW, days=1), make(2, Priority.HIGH)]
    assert ids(sort_by_urgency(tasks)) == [2, 1]


def test_a_difference_of_one_second_in_due_time_decides() -> None:
    later = Task(id=1, title="a", due=BASE + timedelta(seconds=1), created=CREATED)
    sooner = Task(id=2, title="b", due=BASE, created=CREATED)
    assert ids(sort_by_urgency([later, sooner])) == [2, 1]


def test_due_times_in_different_zones_are_compared_as_moments() -> None:
    plus_three = timezone(timedelta(hours=3))
    # 12:00 at UTC+03:00 is 09:00 UTC, which is sooner than 10:00 UTC.
    a = Task(
        id=1, title="a", due=datetime(2026, 11, 25, 10, 0, tzinfo=timezone.utc), created=CREATED
    )
    b = Task(id=2, title="b", due=datetime(2026, 11, 25, 12, 0, tzinfo=plus_three), created=CREATED)
    assert ids(sort_by_urgency([a, b])) == [2, 1]


def test_the_input_is_not_modified_and_a_new_list_is_returned() -> None:
    original = [make(3, Priority.LOW), make(1, Priority.HIGH), make(2)]
    before = list(original)
    result = sort_by_urgency(original)
    assert original == before
    assert result is not original


def test_a_mixed_list_of_ten() -> None:
    tasks = [
        make(1, Priority.LOW),
        make(2, Priority.LOW, days=1),
        make(3, Priority.MEDIUM),
        make(4, Priority.MEDIUM, days=4),
        make(5, Priority.MEDIUM, days=2),
        make(6, Priority.HIGH),
        make(7, Priority.HIGH, days=7),
        make(8, Priority.HIGH, days=7),
        make(9, Priority.LOW, days=1),
        make(10, Priority.MEDIUM),
    ]
    assert ids(sort_by_urgency(tasks)) == [7, 8, 6, 5, 4, 3, 10, 2, 9, 1]


def _reference_compare(a: Task, b: Task) -> int:
    """The rules written out as plainly as possible, for the randomized comparison."""
    if a.priority != b.priority:
        return -1 if a.priority < b.priority else 1
    if (a.due is None) != (b.due is None):
        return 1 if a.due is None else -1
    if a.due is not None and b.due is not None and a.due != b.due:
        return -1 if a.due < b.due else 1
    return -1 if a.id < b.id else 1


@pytest.mark.parametrize("seed", range(20))
def test_random_lists_agree_with_the_rules_written_out_plainly(seed: int) -> None:
    generator = random.Random(seed)
    tasks = [
        make(
            number,
            generator.choice(list(Priority)),
            generator.choice([None, 0, 1, 1, 2, 3]),
        )
        for number in range(1, generator.randint(2, 40))
    ]
    generator.shuffle(tasks)
    expected = sorted(tasks, key=cmp_to_key(_reference_compare))
    assert sort_by_urgency(tasks) == expected


def at(hours: int) -> datetime:
    """A moment ``hours`` after BASE."""
    return BASE + timedelta(hours=hours)


def done(id: int, hours: int) -> Task:
    return Task(id=id, title=f"t{id}", due=None, created=CREATED, completed=at(hours))


def removed(id: int, hours: int) -> Task:
    return Task(id=id, title=f"t{id}", due=None, created=CREATED, removed=at(hours))


def test_completion_order_is_latest_first() -> None:
    assert ids(sort_by_completion([done(1, 1), done(2, 3), done(3, 2)])) == [2, 3, 1]


def test_completion_ties_go_to_the_highest_id_first() -> None:
    assert ids(sort_by_completion([done(1, 1), done(3, 1), done(2, 1)])) == [3, 2, 1]


def test_removal_order_is_latest_first_then_highest_id() -> None:
    tasks = [removed(1, 1), removed(2, 3), removed(4, 3), removed(3, 2)]
    assert ids(sort_by_removal(tasks)) == [4, 2, 3, 1]


def test_the_lifecycle_orders_leave_the_input_unchanged() -> None:
    tasks = [done(1, 1), done(2, 2)]
    sort_by_completion(tasks)
    assert ids(tasks) == [1, 2]
