"""Tests of the notebook runner (D5): the folder and the records options (two kernel starts)."""

import re
from pathlib import Path
from typing import Any, ClassVar

import nbformat
import pytest

import run_notebooks
from team_lib import records as team_records
from team_support.notebook_runs import FIXTURES, Run, load, run_main, stdout_text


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


# --- the records option without a kernel ----------------------------------------


class FakeClient:
    """Stands for the kernel client: keeps the environment ``execute`` gets."""

    environments: ClassVar[list[dict[str, str]]] = []
    built_with: ClassVar[list[dict[str, Any]]] = []

    def __init__(self, notebook: Any, **options: Any) -> None:
        self.notebook = notebook
        FakeClient.built_with.append(options)

    def execute(self, env: dict[str, str]) -> None:
        FakeClient.environments.append(env)


def run_with_fake_kernel(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *options: str
) -> tuple[int, str]:
    folder = tmp_path / "notebooks"
    folder.mkdir()
    (folder / "one.ipynb").write_text(nbformat.writes(nbformat.v4.new_notebook()), encoding="utf-8")
    FakeClient.environments = []
    FakeClient.built_with = []
    monkeypatch.setattr(run_notebooks, "NotebookClient", FakeClient)
    return run_main(["--notebooks", str(folder), "--out", str(folder), *options])


def test_the_kernel_client_waits_300_seconds_for_the_kernel_to_start(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    code, text = run_with_fake_kernel(tmp_path, monkeypatch)
    assert code == 0, text
    assert len(FakeClient.built_with) == 1
    assert FakeClient.built_with[0].get("startup_timeout") == 300


def test_without_records_the_kernel_environment_has_no_team_records(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("TEAM_RECORDS", raising=False)
    code, text = run_with_fake_kernel(tmp_path, monkeypatch)
    assert code == 0, text
    assert len(FakeClient.environments) == 1
    assert FakeClient.environments[0].get("TEAM_RECORDS") is None


def test_without_records_an_inherited_variable_is_left_out_too(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("TEAM_RECORDS", str(tmp_path))
    code, text = run_with_fake_kernel(tmp_path, monkeypatch)
    assert code == 0, text
    assert FakeClient.environments[0].get("TEAM_RECORDS") is None


def test_a_given_records_folder_is_passed_to_the_kernel(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    flat = tmp_path / "flat"
    flat.mkdir()
    code, text = run_with_fake_kernel(tmp_path, monkeypatch, "--records", str(flat))
    assert code == 0, text
    assert FakeClient.environments[0]["TEAM_RECORDS"] == str(flat)


@pytest.mark.parametrize("argv", [["--help"], []])
def test_a_broken_map_ends_in_a_parser_error_not_a_traceback(
    argv: list[str], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    message = 'STRUCTURE.md: the key "run records" names no path'

    def broken(*args: object, **kwargs: object) -> Path:
        raise ValueError(message)

    monkeypatch.setattr(team_records, "map_path", broken)
    monkeypatch.setattr("sys.argv", ["scripts/team/run_notebooks.py"])
    with pytest.raises(SystemExit) as exited:
        run_notebooks.main(argv)
    assert exited.value.code == 2
    err = capsys.readouterr().err
    assert "--records" in err.splitlines()[0]
    assert err.splitlines()[-1] == f"run_notebooks.py: error: {message}"
    assert "Traceback" not in err


def test_the_default_notebooks_folder_is_the_map_path_under_the_repository(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "STRUCTURE.md").write_text(
        "- `nb/` (key: notebooks): the notebooks.\n"
        "- `rec/run/` (key: run records): runs.\n"
        "- `rec/` (key: team folder): the team.\n",
        encoding="utf-8",
    )
    folder = tmp_path / "nb"
    folder.mkdir()
    (folder / "one.ipynb").write_text(nbformat.writes(nbformat.v4.new_notebook()), encoding="utf-8")
    out = tmp_path / "out"
    out.mkdir()
    FakeClient.environments = []
    monkeypatch.setattr(run_notebooks, "NotebookClient", FakeClient)
    monkeypatch.setattr(team_records, "repository", lambda: tmp_path)
    code, text = run_main(["--out", str(out)])
    assert code == 0, text
    assert len(FakeClient.environments) == 1
    assert (out / "one.ipynb").exists()
    assert text.rstrip().splitlines()[-1] == "notebooks run: 1, failed: 0"


def test_a_given_records_folder_that_is_missing_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    gone = tmp_path / "gone"
    code, text = run_with_fake_kernel(tmp_path, monkeypatch, "--records", str(gone))
    assert code == 2
    assert f"no records folder {gone}" in text
    assert FakeClient.environments == []
