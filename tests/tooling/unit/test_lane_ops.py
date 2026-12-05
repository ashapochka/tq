"""Tests of the ops lane's extras (ADR-31, design D3): check inputs and the environment line."""

from pathlib import Path

from lane_ops import environment_lines, start_up_paths


def test_environment_lines_without_environment_sums_are_empty(tmp_path: Path) -> None:
    project = tmp_path / "project"
    (project / ".venv" / "lib").mkdir(parents=True)
    (project / ".venv" / "lib" / "a.pth").write_text("x\n", encoding="utf-8")
    folder = tmp_path / "folder"
    folder.mkdir()
    assert environment_lines(project, folder) == []


def test_start_up_paths_are_the_venv_start_up_files_at_any_depth(tmp_path: Path) -> None:
    venv = tmp_path / ".venv" / "lib" / "python3.12" / "site-packages"
    venv.mkdir(parents=True)
    for name in ("a.pth", "sitecustomize.py", "usercustomize.py", "plain.py"):
        (venv / name).write_text("x\n", encoding="utf-8")
    base = ".venv/lib/python3.12/site-packages"
    assert sorted(start_up_paths(tmp_path)) == [
        f"{base}/a.pth",
        f"{base}/sitecustomize.py",
        f"{base}/usercustomize.py",
    ]


def test_start_up_paths_without_a_venv_are_empty(tmp_path: Path) -> None:
    assert start_up_paths(tmp_path) == []
