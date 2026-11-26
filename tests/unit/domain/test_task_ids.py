"""Tests of parse_task_id: the plain and the ``#3`` forms of a task ID."""

import pytest

from tq.domain.errors import InvalidTaskIdError, TqError
from tq.domain.task_ids import parse_task_id


@pytest.mark.parametrize(("text", "expected"), [("3", 3), ("#3", 3), ("12", 12), ("007", 7)])
def test_plain_and_hash_forms_are_read(text: str, expected: int) -> None:
    assert parse_task_id(text) == expected


@pytest.mark.parametrize("text", ["", "#", "milk", "3.5", "-1", "1 2", "#-1", "##3", "٣", "²"])
def test_anything_else_is_refused_naming_the_text(text: str) -> None:
    with pytest.raises(InvalidTaskIdError) as caught:
        parse_task_id(text)
    assert repr(text) in str(caught.value) or text in str(caught.value)


def test_the_refusal_is_a_user_facing_error() -> None:
    assert issubclass(InvalidTaskIdError, TqError)


def test_the_refusal_explains_the_accepted_forms() -> None:
    with pytest.raises(InvalidTaskIdError, match=r"3 or #3"):
        parse_task_id("milk")


def test_up_to_the_limit_of_ids_is_accepted() -> None:
    from tq.domain.task_ids import MAX_IDS_PER_COMMAND, check_id_count

    assert MAX_IDS_PER_COMMAND == 1000
    check_id_count(list(range(1000)))


def test_more_ids_than_the_limit_are_refused() -> None:
    from tq.domain.errors import TooManyTaskIdsError
    from tq.domain.task_ids import check_id_count

    with pytest.raises(TooManyTaskIdsError) as raised:
        check_id_count(list(range(1001)))
    assert str(raised.value) == "At most 1000 task IDs can be given at once; 1001 were given."
