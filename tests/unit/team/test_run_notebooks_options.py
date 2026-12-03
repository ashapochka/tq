"""Tests of the notebook runner (D5): the folder and the records options (three kernel starts)."""

import re
from pathlib import Path

import pytest

from support.notebook_runs import FIXTURES, load, run_main, stdout_text


def test_no_name_runs_every_notebook_of_the_folder_in_sorted_order(tmp_path: Path) -> None:
    folder = tmp_path / "notebooks"
    folder.mkdir()
    for name in ("zeta", "alpha"):
        (folder / f"{name}.ipynb").write_bytes((FIXTURES / "ok.ipynb").read_bytes())
    records = tmp_path / "records"
    records.mkdir()
    out = tmp_path / "out"
    out.mkdir()
    code, text = run_main(
        ["--notebooks", str(folder), "--records", str(records), "--out", str(out)]
    )
    assert code == 0
    ran = re.findall(r"^ran (\w+)(?:\.ipynb)? in \d+\.\d s$", text, re.MULTILINE)
    assert ran == ["alpha", "zeta"]
    assert (out / "alpha.ipynb").exists()
    assert (out / "zeta.ipynb").exists()
    assert text.rstrip().splitlines()[-1] == "notebooks run: 2, failed: 0"


def test_a_relative_records_folder_reaches_the_kernel_as_an_absolute_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "records").mkdir()
    (tmp_path / "out").mkdir()
    monkeypatch.chdir(tmp_path)
    code, text = run_main(
        ["--notebooks", str(FIXTURES), "--records", "records", "--out", "out", "ok"]
    )
    assert code == 0, text
    written = load(tmp_path / "out" / "ok.ipynb")
    assert f"records={tmp_path / 'records'}\n" in stdout_text(written)
