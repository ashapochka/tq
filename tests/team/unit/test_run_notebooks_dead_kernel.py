"""Tests of the notebook runner (D5): a kernel that dies (two kernel starts) or fails (none)."""

import re
from pathlib import Path
from typing import Any

import nbclient
import pytest
from jupyter_client.kernelspec import NoSuchKernel

from team_support.notebook_runs import run_in_new_folder


def test_a_kernel_that_dies_is_named_and_the_next_notebook_still_runs(tmp_path: Path) -> None:
    run = run_in_new_folder(tmp_path, ["dies", "ok"])
    assert run.code == 1
    assert re.search(r"^dies(\.ipynb)?: the kernel died in cell 1$", run.text, re.MULTILINE)
    assert re.search(r"^ran ok(\.ipynb)? in ", run.text, re.MULTILINE)
    assert not (run.out / "dies.ipynb").exists()
    assert (run.out / "ok.ipynb").exists()
    assert run.text.rstrip().splitlines()[-1] == "notebooks run: 2, failed: 1"


@pytest.mark.parametrize(
    ("error", "message"),
    [
        (
            RuntimeError("Kernel didn't respond in 60 seconds"),
            "Kernel didn't respond in 60 seconds",
        ),
        (NoSuchKernel("python3"), "No such kernel named python3"),
    ],
)
def test_a_kernel_that_cannot_start_is_named_and_the_run_goes_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, error: Exception, message: str
) -> None:
    def no_answer(*args: Any, **kwargs: Any) -> None:
        raise error

    monkeypatch.setattr(nbclient.NotebookClient, "execute", no_answer)
    run = run_in_new_folder(tmp_path, ["ok", "interpreter"])
    assert run.code == 1
    for name in ("ok", "interpreter"):
        assert re.search(
            rf"^{name}(\.ipynb)?: cannot start the kernel: {re.escape(message)}$",
            run.text,
            re.MULTILINE,
        )
        assert not (run.out / f"{name}.ipynb").exists()
    assert run.text.rstrip().splitlines()[-1] == "notebooks run: 2, failed: 2"


def test_a_runtime_error_after_a_cell_started_names_the_cell_and_the_run_goes_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fails_in_a_cell(self: nbclient.NotebookClient, *args: Any, **kwargs: Any) -> None:
        self.on_cell_start(self.nb.cells[0], 0)
        raise RuntimeError("boom")

    monkeypatch.setattr(nbclient.NotebookClient, "execute", fails_in_a_cell)
    run = run_in_new_folder(tmp_path, ["ok", "interpreter"])
    assert run.code == 1
    for name in ("ok", "interpreter"):
        assert re.search(
            rf"^{name}(\.ipynb)?: cell 1 failed: RuntimeError: boom$", run.text, re.MULTILINE
        )
        assert not (run.out / f"{name}.ipynb").exists()
    assert "cannot start the kernel" not in run.text
    assert run.text.rstrip().splitlines()[-1] == "notebooks run: 2, failed: 2"
