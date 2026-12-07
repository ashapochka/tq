"""The stripped text of a notebook for a review diff (B-127)."""

import json

import pytest

import review_notebook
from team_support.notebook_samples import MARK, notebook


def test_strip_notebook_keeps_source_and_marks_an_image() -> None:
    lines = review_notebook.strip_notebook(notebook("a\nb")).splitlines()
    assert lines == ["=== cell 1 code ===", "a", "b", MARK]


def test_strip_notebook_numbers_cells_and_handles_markdown_and_no_outputs() -> None:
    cells = [
        {"cell_type": "markdown", "metadata": {}, "source": ["# Title"]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "source": ["pass"]},
    ]
    text = json.dumps({"cells": cells, "metadata": {}, "nbformat": 4})
    assert review_notebook.strip_notebook(text).splitlines() == [
        "=== cell 1 markdown ===",
        "# Title",
        "=== cell 2 code ===",
        "pass",
    ]


def test_strip_notebook_summarizes_stream_error_and_text_outputs() -> None:
    outputs = [
        {"output_type": "stream", "name": "stdout", "text": ["a\n", "bc"]},
        {"output_type": "error", "ename": "ValueError", "evalue": "bad", "traceback": ["t"]},
        {"output_type": "execute_result", "data": {"text/plain": ["12", "34"]}, "metadata": {}},
        {"output_type": "display_data", "data": {"text/plain": ["abc"]}, "metadata": {}},
    ]
    cell = {"cell_type": "code", "metadata": {}, "source": ["go()"], "outputs": outputs}
    text = json.dumps({"cells": [cell], "metadata": {}, "nbformat": 4})
    assert review_notebook.strip_notebook(text).splitlines() == [
        "=== cell 1 code ===",
        "go()",
        "[output] stream stdout (4 chars)",
        "[output] error ValueError",
        "[output] execute_result text/plain (4 chars)",
        "[output] display_data text/plain (3 chars)",
    ]


def test_strip_notebook_returns_text_that_is_not_json_unchanged() -> None:
    assert review_notebook.strip_notebook("not json\n") == "not json\n"


def test_text_plain_is_preferred_over_other_mime_types() -> None:
    output = {
        "output_type": "execute_result",
        "data": {"text/html": ["<table/>"], "text/plain": ["df"]},
        "metadata": {},
        "execution_count": 1,
    }
    cell = {"cell_type": "code", "metadata": {}, "source": ["df"], "outputs": [output]}
    text = json.dumps({"cells": [cell], "metadata": {}, "nbformat": 4})
    assert review_notebook.strip_notebook(text).splitlines()[2:] == [
        "[output] execute_result text/plain (2 chars)"
    ]


@pytest.mark.parametrize("text", ['{"cells": [1]}\n', '{"cells": null}\n'])
def test_strip_notebook_returns_json_that_is_not_a_notebook_unchanged(text: str) -> None:
    assert review_notebook.strip_notebook(text) == text


def test_strip_notebook_sizes_an_image_stored_as_a_list_by_its_joined_text() -> None:
    output = {"output_type": "display_data", "data": {"image/svg+xml": ["<svg>\n", "</svg>"]}}
    cell = {"cell_type": "code", "metadata": {}, "source": ["p"], "outputs": [output]}
    text = json.dumps({"cells": [cell], "metadata": {}, "nbformat": 4})
    assert review_notebook.strip_notebook(text).splitlines()[-1] == (
        "[output] display_data image/svg+xml omitted (12 bytes)"
    )


def test_strip_notebook_gives_an_output_with_other_data_or_none_one_line() -> None:
    outputs = [
        {"output_type": "display_data", "data": {"text/html": ["<b>", "x</b>"]}, "metadata": {}},
        {"output_type": "display_data", "data": {}, "metadata": {}},
        {"output_type": "execute_result", "metadata": {}},
    ]
    cell = {"cell_type": "code", "metadata": {}, "source": ["p"], "outputs": outputs}
    text = json.dumps({"cells": [cell], "metadata": {}, "nbformat": 4})
    assert review_notebook.strip_notebook(text).splitlines()[2:] == [
        "[output] display_data text/html (8 chars)",
        "[output] display_data",
        "[output] execute_result",
    ]
