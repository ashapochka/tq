"""Tests of the notebook runner (D5): failing cells and stderr output (three kernel starts)."""

import re

import pytest

from team_support.notebook_runs import Run, load, run_in_new_folder, stdout_text


@pytest.fixture(scope="module")
def bad_run(tmp_path_factory: pytest.TempPathFactory) -> Run:
    base = tmp_path_factory.mktemp("bad")
    return run_in_new_folder(base, ["fails", "stderr", "font-cache"])


def test_a_failing_cell_is_named_with_its_number_and_error(bad_run: Run) -> None:
    assert re.search(
        r"^fails(\.ipynb)?: cell 3 failed: ValueError: boom$", bad_run.text, re.MULTILINE
    )


def test_a_failed_notebook_is_not_written(bad_run: Run) -> None:
    assert not (bad_run.out / "fails.ipynb").exists()
    assert not (bad_run.out / "stderr.ipynb").exists()


def test_a_stderr_output_is_named_with_its_first_line(bad_run: Run) -> None:
    assert re.search(
        r"^stderr(\.ipynb)?: cell 1 wrote to stderr: careful: noise$", bad_run.text, re.MULTILINE
    )


def test_the_font_cache_message_is_dropped_and_not_a_failure(bad_run: Run) -> None:
    assert not re.search(r"^font-cache(\.ipynb)?: cell", bad_run.text, re.MULTILINE)
    assert re.search(r"^ran font-cache(\.ipynb)? in ", bad_run.text, re.MULTILINE)
    written = load(bad_run.out / "font-cache.ipynb")
    streams = [
        output
        for cell in written["cells"]
        for output in cell["outputs"]
        if output["output_type"] == "stream"
    ]
    assert [output["name"] for output in streams] == ["stdout"]
    assert stdout_text(written) == "done\n"


def test_the_summary_counts_the_failed_notebooks_and_the_exit_is_one(bad_run: Run) -> None:
    assert bad_run.code == 1
    assert bad_run.text.rstrip().splitlines()[-1] == "notebooks run: 3, failed: 2"
