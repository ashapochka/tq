"""Tests of parse_task_id: the plain and the ``#3`` forms of a task ID."""

import pytest

from support.configuration import configured_settings
from tq.domain.errors import InvalidTaskIdError, TqError
from tq.domain.task_ids import parse_task_id


@pytest.mark.parametrize(("text", "expected"), [("3", 3), ("#3", 3), ("12", 12), ("007", 7)])
def test_plain_and_hash_forms_are_read(text: str, expected: int) -> None:
    assert parse_task_id(text) == expected


@pytest.mark.parametrize("text", ["", "#", "milk", "3.5", "-1", "1 2", "#-1", "##3", "٣", "²"])
def test_anything_else_is_refused_naming_the_text(text: str) -> None:
    with pytest.raises(InvalidTaskIdError) as caught:
        parse_task_id(text)
    assert f"'{text}'" in str(caught.value)


def test_the_refusal_quotes_a_text_with_an_apostrophe_in_single_quotes() -> None:
    with pytest.raises(InvalidTaskIdError) as caught:
        parse_task_id("don't")
    assert str(caught.value) == "'don't' is not a task ID. Write the number, like 3 or #3."


def test_the_refusal_is_a_user_facing_error() -> None:
    assert issubclass(InvalidTaskIdError, TqError)


def test_the_refusal_explains_the_accepted_forms() -> None:
    with pytest.raises(InvalidTaskIdError, match=r"3 or #3"):
        parse_task_id("milk")


def test_up_to_the_limit_of_ids_is_accepted() -> None:
    from tq.domain.task_ids import check_id_count

    limit = configured_settings().max_ids_per_command
    check_id_count(list(range(limit)), limit)


def test_more_ids_than_the_limit_are_refused() -> None:
    from tq.domain.errors import TooManyTaskIdsError
    from tq.domain.task_ids import check_id_count

    limit = configured_settings().max_ids_per_command
    with pytest.raises(TooManyTaskIdsError) as raised:
        check_id_count(list(range(limit + 1)), limit)
    assert str(raised.value) == (
        f"At most {limit} task IDs can be given at once; {limit + 1} were given."
    )


def test_the_limit_is_the_one_given_not_a_fixed_number() -> None:
    from tq.domain.errors import TooManyTaskIdsError
    from tq.domain.task_ids import check_id_count

    check_id_count([1, 2, 3], 3)
    with pytest.raises(TooManyTaskIdsError) as raised:
        check_id_count([1, 2, 3, 4], 3)
    assert str(raised.value) == "At most 3 task IDs can be given at once; 4 were given."


@pytest.mark.parametrize("word", ["3", "#3", "0", "#0", "007", "9" * 1000])
def test_a_word_written_as_a_task_id_looks_like_one(word: str) -> None:
    from tq.domain.task_ids import looks_like_task_id

    assert looks_like_task_id(word) is True


@pytest.mark.parametrize("word", ["-3", "3a", "#", "add", "", "##3", "1 2", "#-1", "٣"])
def test_any_other_word_does_not_look_like_a_task_id(word: str) -> None:
    from tq.domain.task_ids import looks_like_task_id

    assert looks_like_task_id(word) is False
