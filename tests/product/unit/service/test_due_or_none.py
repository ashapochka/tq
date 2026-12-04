"""Tests of check_due_or_none: a --due text that may also be ``none`` (design D2)."""

from datetime import UTC, datetime

import pytest

from support.configuration import configured_settings
from tq.domain.errors import TqError
from tq.service.due_text import check_due_text

SETTINGS = configured_settings()
NOW = datetime(2026, 11, 24, 8, 0, tzinfo=UTC)


@pytest.mark.parametrize("text", ["none", "NONE", " None ", "nOnE"])
def test_none_in_any_letter_case_means_no_due_time(text: str) -> None:
    from tq.service.due_text import check_due_or_none

    assert check_due_or_none(text, NOW, SETTINGS) is None


def test_other_text_is_read_as_check_due_text_reads_it() -> None:
    from tq.service.due_text import check_due_or_none

    expected = check_due_text("tomorrow 9am", NOW, SETTINGS)
    assert check_due_or_none("tomorrow 9am", NOW, SETTINGS) == expected
    assert expected is not None


def test_none_with_more_words_is_refused_as_check_due_text_refuses_it() -> None:
    from tq.service.due_text import check_due_or_none

    with pytest.raises(TqError) as expected:
        check_due_text("none tomorrow", NOW, SETTINGS)
    with pytest.raises(TqError) as caught:
        check_due_or_none("none tomorrow", NOW, SETTINGS)
    assert type(caught.value) is type(expected.value)
    assert str(caught.value) == str(expected.value)
