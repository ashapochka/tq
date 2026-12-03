"""Tests of the notebook runner (D5): a notebook that passes (three kernel starts)."""

import json
import re
from pathlib import Path

import pytest

import run_notebooks
from support.notebook_runs import Run, load, run_fixtures, run_in_new_folder, stdout_text


@pytest.fixture(scope="module")
def ok_run(tmp_path_factory: pytest.TempPathFactory) -> Run:
    return run_in_new_folder(tmp_path_factory.mktemp("ok"), ["ok"])


def test_a_passing_notebook_is_run_and_the_summary_says_so(ok_run: Run) -> None:
    assert ok_run.code == 0
    assert re.search(r"^ran ok(\.ipynb)? in \d+\.\d s$", ok_run.text, re.MULTILINE)
    assert ok_run.text.rstrip().splitlines()[-1] == "notebooks run: 1, failed: 0"


def test_a_run_writes_the_cleaned_notebook_with_its_outputs(ok_run: Run) -> None:
    written = load(ok_run.out / "ok.ipynb")
    assert "hello\n" in stdout_text(written)
    assert run_notebooks.problems(written) == []


def test_the_written_file_has_the_fixed_json_layout(ok_run: Run) -> None:
    written = load(ok_run.out / "ok.ipynb")
    expected = json.dumps(written, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    assert (ok_run.out / "ok.ipynb").read_text(encoding="utf-8") == expected


def test_the_kernel_sees_the_absolute_records_folder(ok_run: Run) -> None:
    written = load(ok_run.out / "ok.ipynb")
    records = ok_run.out.parent / "records"
    assert f"records={records}\n" in stdout_text(written)


def test_a_second_run_writes_the_same_bytes(ok_run: Run, tmp_path: Path) -> None:
    records = ok_run.out.parent / "records"
    second = run_fixtures(tmp_path / "again", records, ["ok"])
    assert second.code == 0
    first_bytes = (ok_run.out / "ok.ipynb").read_bytes()
    assert (second.out / "ok.ipynb").read_bytes() == first_bytes


def test_a_name_may_carry_the_extension(tmp_path: Path) -> None:
    run = run_in_new_folder(tmp_path, ["ok.ipynb"])
    assert run.code == 0
    assert (run.out / "ok.ipynb").exists()
