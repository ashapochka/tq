"""Tests of the notebook runner (D5) that start no kernel: clean, problems and refusals."""

import copy
from pathlib import Path
from typing import Any

import run_notebooks
from team_support.notebook_runs import FIXTURES, load, run_main

PINNED_KERNELSPEC = {
    "display_name": "Python 3 (ipykernel)",
    "language": "python",
    "name": "python3",
}


# --- clean ---------------------------------------------------------------------


def dirty() -> dict[str, Any]:
    return {
        "cells": [
            {
                "cell_type": "code",
                "id": "a",
                "metadata": {"execution": {"x": 1}, "tags": ["keep"]},
                "outputs": [],
                "source": [],
            },
            {"cell_type": "markdown", "id": "b", "metadata": {}, "source": []},
        ],
        "metadata": {
            "kernelspec": {"display_name": "Other", "language": "python", "name": "other"},
            "language_info": {"name": "python", "version": "3.13.1"},
            "title": "kept",
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def test_clean_removes_the_execution_metadata_of_every_cell() -> None:
    cleaned = run_notebooks.clean(dirty())
    assert [cell["metadata"] for cell in cleaned["cells"]] == [{"tags": ["keep"]}, {}]


def test_clean_pins_the_kernelspec_and_the_language_info() -> None:
    metadata = run_notebooks.clean(dirty())["metadata"]
    assert metadata["kernelspec"] == PINNED_KERNELSPEC
    assert metadata["language_info"] == {"name": "python"}
    assert metadata["title"] == "kept"


def test_clean_does_not_change_its_input() -> None:
    notebook = dirty()
    before = copy.deepcopy(notebook)
    cleaned = run_notebooks.clean(notebook)
    assert notebook == before
    assert cleaned is not notebook


# --- problems ------------------------------------------------------------------


def test_problems_lists_every_rule_of_the_broken_sample_in_order() -> None:
    notebook = load(FIXTURES / "broken.ipynb")
    assert run_notebooks.problems(notebook) == [
        "cell 1: execution metadata",
        "cell 2: no id",
        "cell 3: error output",
        "cell 4: stderr output",
        "cell 5: output type text/html not allowed",
        "cell 6: a for statement",
        "cell 7: a trystar statement",
        "cell 8: an import of matplotlib",
        "cell 9: not plain Python (line 1)",
        "kernelspec not pinned",
        "language_info not pinned",
    ]


def test_problems_allows_imports_of_the_standard_library_and_the_project_modules() -> None:
    notebook = run_notebooks.clean(load(FIXTURES / "ok.ipynb"))
    notebook["cells"][1]["source"] = [
        "import sys\n",
        "import pathlib\n",
        "import team_lib\n",
        "import team_charts",
    ]
    assert run_notebooks.problems(notebook) == []


def test_problems_finds_nothing_in_a_cleaned_notebook() -> None:
    assert run_notebooks.problems(run_notebooks.clean(load(FIXTURES / "ok.ipynb"))) == []


def test_problems_allows_stdout_text_markdown_and_png_outputs() -> None:
    notebook = run_notebooks.clean(load(FIXTURES / "ok.ipynb"))
    notebook["cells"][1]["outputs"] = [
        {"name": "stdout", "output_type": "stream", "text": ["hi\n"]},
        {
            "data": {"text/plain": ["x"], "text/markdown": ["**x**"], "image/png": "AAAA"},
            "metadata": {},
            "output_type": "display_data",
        },
    ]
    assert run_notebooks.problems(notebook) == []


# --- main: refused before any run -------------------------------------------------


def test_an_unknown_name_is_refused_with_exit_two(tmp_path: Path) -> None:
    code, text = run_main(
        ["--notebooks", str(FIXTURES), "--records", str(tmp_path), "--out", str(tmp_path), "nope"]
    )
    assert code == 2
    assert f"no notebook named 'nope' in {FIXTURES}" in text
    assert "ran " not in text


def test_a_missing_records_folder_is_refused_with_exit_two(tmp_path: Path) -> None:
    missing = tmp_path / "absent"
    code, text = run_main(
        ["--notebooks", str(FIXTURES), "--records", str(missing), "--out", str(tmp_path), "ok"]
    )
    assert code == 2
    assert f"no records folder {missing}" in text
    assert "ran " not in text


def test_a_missing_output_folder_is_refused_with_exit_two(tmp_path: Path) -> None:
    missing = tmp_path / "absent"
    code, text = run_main(
        ["--notebooks", str(FIXTURES), "--records", str(tmp_path), "--out", str(missing), "ok"]
    )
    assert code == 2
    assert f"no output folder {missing}" in text
    assert "ran " not in text
    assert not missing.exists()
