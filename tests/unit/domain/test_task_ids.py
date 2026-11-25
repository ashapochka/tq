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
