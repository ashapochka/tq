"""Tests of the notebook runner (D5): the folder and the records options (two kernel starts)."""

import re

import pytest

from support.notebook_runs import FIXTURES, Run, load, run_main, stdout_text


@pytest.fixture(scope="module")
def folder_run(tmp_path_factory: pytest.TempPathFactory) -> Run:
    """One call: no name, two copies of ``ok``, a relative records and output folder."""
    base = tmp_path_factory.mktemp("folder")
    folder = base / "notebooks"
    folder.mkdir()
    for name in ("zeta", "alpha"):
        (folder / f"{name}.ipynb").write_bytes((FIXTURES / "ok.ipynb").read_bytes())
    (base / "records").mkdir()
    (base / "out").mkdir()
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(base)
        code, text = run_main(["--notebooks", str(folder), "--records", "records", "--out", "out"])
    return Run(code, text, base / "out")


def test_no_name_runs_every_notebook_of_the_folder_in_sorted_order(folder_run: Run) -> None:
    assert folder_run.code == 0
    text = folder_run.text
    ran = re.findall(r"^ran (\w+)(?:\.ipynb)? in \d+\.\d s$", text, re.MULTILINE)
    assert ran == ["alpha", "zeta"]
    assert (folder_run.out / "alpha.ipynb").exists()
    assert (folder_run.out / "zeta.ipynb").exists()
    assert text.rstrip().splitlines()[-1] == "notebooks run: 2, failed: 0"


def test_a_relative_records_folder_reaches_the_kernel_as_an_absolute_path(
    folder_run: Run,
) -> None:
    assert folder_run.code == 0, folder_run.text
    written = load(folder_run.out / "alpha.ipynb")
    assert f"records={folder_run.out.parent / 'records'}\n" in stdout_text(written)
