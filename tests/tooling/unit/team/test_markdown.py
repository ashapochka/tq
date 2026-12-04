"""Tests of the notebook's Markdown text holder (D4)."""

from team_lib.markdown import Markdown


def test_text_joins_the_lines_with_newlines() -> None:
    assert (
        Markdown(["| a | b |", "|---|---|", "| 1 | 2 |"]).text == "| a | b |\n|---|---|\n| 1 | 2 |"
    )


def test_the_markdown_form_and_the_plain_form_are_the_text() -> None:
    shown = Markdown(["**x**", "", "y"])
    assert shown._repr_markdown_() == "**x**\n\ny"
    assert repr(shown) == "**x**\n\ny"


def test_no_lines_give_empty_text() -> None:
    assert Markdown([]).text == ""
