"""Tests of quoted: a typed value repeated in a message, in single quotes."""

import pytest

from tq.domain.quoting import escaped, quoted


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("don't", "'don't'"),
        ('say "hi"', "'say \"hi\"'"),
        ("a\\b", "'a\\b'"),
        ("é", "'é'"),
        ("milk", "'milk'"),
        ("", "''"),
    ],
)
def test_the_text_is_kept_as_typed_between_single_quotes(text: str, expected: str) -> None:
    assert quoted(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("1\x1b[31m", "'1\\x1b[31m'"),
        ("\t", "'\\t'"),
        ("\n", "'\\n'"),
        ("\x7f", "'\\x7f'"),
        ("\x9b", "'\\x9b'"),
    ],
)
def test_each_control_character_is_written_as_an_escape(text: str, expected: str) -> None:
    result = quoted(text)
    assert result == expected
    assert result.isprintable()


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("don't", "don't"),
        ("", ""),
        ("é", "é"),
        ("a\tb", "a\\tb"),
        ("a\nb", "a\\nb"),
        ("x\x1b[2J", "x\\x1b[2J"),
        ("\x7f", "\\x7f"),
        ("\x9b", "\\x9b"),
    ],
)
def test_escaped_writes_control_characters_as_escapes_and_adds_no_quotes(
    text: str, expected: str
) -> None:
    assert escaped(text) == expected
