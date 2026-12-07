"""Tests of the notebook runner (D5): the kernel's interpreter and a mixed stderr write."""

import re
import sys

import pytest

from team_support.notebook_runs import Run, load, run_in_new_folder, stdout_text


@pytest.fixture(scope="module")
def kernel_run(tmp_path_factory: pytest.TempPathFactory) -> Run:
    """One call that runs ``font-cache-mixed`` (fails) and ``interpreter`` (passes)."""
    base = tmp_path_factory.mktemp("kernel")
    return run_in_new_folder(base, ["font-cache-mixed", "interpreter"])


def test_a_font_cache_line_with_another_line_in_one_write_names_the_other_line(
    kernel_run: Run,
) -> None:
    assert kernel_run.code == 1
    assert re.search(
        r"^font-cache-mixed(\.ipynb)?: cell 1 wrote to stderr: real warning$",
        kernel_run.text,
        re.MULTILINE,
    )
    assert not (kernel_run.out / "font-cache-mixed.ipynb").exists()
    assert kernel_run.text.rstrip().splitlines()[-1] == "notebooks run: 2, failed: 1"


def test_the_kernel_runs_the_interpreter_of_the_runner(kernel_run: Run) -> None:
    """Passes today: boundary guard of ADR-33 rule 3 (the kernel is the project's python)."""
    assert re.search(r"^ran interpreter(\.ipynb)? in ", kernel_run.text, re.MULTILINE), (
        kernel_run.text
    )
    written = load(kernel_run.out / "interpreter.ipynb")
    assert stdout_text(written) == f"{sys.executable}\n"
