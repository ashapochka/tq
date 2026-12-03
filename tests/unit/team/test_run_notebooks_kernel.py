"""Tests of the notebook runner (D5): the kernel's interpreter and a mixed stderr write."""

import re
import sys
from pathlib import Path

from support.notebook_runs import load, run_in_new_folder, stdout_text


def test_a_font_cache_line_with_another_line_in_one_write_names_the_other_line(
    tmp_path: Path,
) -> None:
    run = run_in_new_folder(tmp_path, ["font-cache-mixed"])
    assert run.code == 1
    assert re.search(
        r"^font-cache-mixed(\.ipynb)?: cell 1 wrote to stderr: real warning$",
        run.text,
        re.MULTILINE,
    )
    assert not (run.out / "font-cache-mixed.ipynb").exists()


def test_the_kernel_runs_the_interpreter_of_the_runner(tmp_path: Path) -> None:
    """Passes today: boundary guard of ADR-33 rule 3 (the kernel is the project's python)."""
    run = run_in_new_folder(tmp_path, ["interpreter"])
    assert run.code == 0, run.text
    written = load(run.out / "interpreter.ipynb")
    assert stdout_text(written) == f"{sys.executable}\n"
