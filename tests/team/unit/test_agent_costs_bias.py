"""Tests of the ``bias`` action of ``agent_costs.py``."""

from pathlib import Path

import pytest

import agent_costs as script
import agent_kpis
from team_lib import estimate_bias, kpis
from team_lib.estimates import read_estimates

TABLE_HEAD = (
    "| Change | Archived | Size | Kind | Groups | Files | Estimate USD | Actual USD "
    "| Estimate min | Actual min |\n"
    "|---|---|---|---|---|---|---|---|---|---|\n"
)
ROW = "| 2026-12-01-a | 2026-12-01 | small | team | 1 | 2 | 8-12 | 5.0 | 40-60 | 50 |\n"
TABLE_LINES = [
    "| Changes | Cost below | Cost inside | Cost above | Cost ratio "
    "| Time below | Time inside | Time above | Time ratio |",
    "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    "| 1 | 1 | 0 | 0 | 0.50 | 0 | 1 | 0 | 1.00 |",
    "",
    "Ratio: the median of the actual over the middle of its estimate's range, among the "
    "window's changes with both. Below, inside and above: the actual against the range.",
    "",
    "Cost correction: none (fewer than two windows have a ratio).",
    "Time correction: none (fewer than two windows have a ratio).",
]


def record(tmp_path: Path, row: str = ROW) -> Path:
    path = tmp_path / "estimates.md"
    path.write_text("# Estimates\n\n" + TABLE_HEAD + row, encoding="utf-8")
    return path


def test_bias_prints_the_header_with_the_path_and_the_table(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = record(tmp_path)
    assert script.main(["bias", "--estimates", str(path)]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == (
        f"Estimate bias of the estimates record ({path}), windows of 10 changes, oldest first"
    )
    assert lines[1] == ""
    assert lines[2:] == TABLE_LINES


def test_bias_shows_a_record_inside_the_repository_relative_to_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    path = record(tmp_path)
    monkeypatch.setattr(agent_kpis, "repository", lambda: tmp_path)
    assert script.main(["bias", "--estimates", str(path)]) == 0
    first = capsys.readouterr().out.splitlines()[0]
    assert first == (
        "Estimate bias of the estimates record (estimates.md), windows of 10 changes, oldest first"
    )


def test_the_window_is_10_changes() -> None:
    assert estimate_bias.WINDOW == 10


def test_a_record_of_12_changes_gives_a_window_of_10_and_one_of_2(tmp_path: Path) -> None:
    rows = "".join(ROW.replace("2026-12-01-a", f"2026-12-01-c{n:02d}") for n in range(12))
    cuts = kpis.windows(read_estimates(record(tmp_path, rows)), estimate_bias.WINDOW)
    assert [len(cut) for cut in cuts] == [2, 10]


def test_bias_with_a_malformed_record_exits_with_3_and_prints_only_the_message(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = record(
        tmp_path, "| 2026-12-01-a | 2026-12-01 | small | x | 2 | 8-12 | 5.0 | 40-60 | 50 |\n"
    )
    assert script.main(["bias", "--estimates", str(path)]) == 3
    out = capsys.readouterr().out
    assert out.startswith("cannot read the estimates record: ")
    assert len(out.splitlines()) == 1


def test_bias_with_a_missing_record_exits_with_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert script.main(["bias", "--estimates", str(tmp_path / "none.md")]) == 3
    out = capsys.readouterr().out
    assert out.startswith("cannot read the estimates record: ")
    assert len(out.splitlines()) == 1
