"""Tests of the notebook runner (D5): a cell past the timeout (two kernel starts)."""

import re
from pathlib import Path

from team_support.notebook_runs import run_in_new_folder


def test_a_cell_past_the_timeout_is_named_and_the_next_notebook_still_runs(
    tmp_path: Path,
) -> None:
    run = run_in_new_folder(tmp_path, ["slow", "ok"], "--timeout", "10")
    assert run.code == 1
    assert re.search(r"^slow(\.ipynb)?: cell 3 timed out after 10 s$", run.text, re.MULTILINE)
    assert re.search(r"^ran ok(\.ipynb)? in ", run.text, re.MULTILINE)
    assert not (run.out / "slow.ipynb").exists()
    assert (run.out / "ok.ipynb").exists()
    assert run.text.rstrip().splitlines()[-1] == "notebooks run: 2, failed: 1"
