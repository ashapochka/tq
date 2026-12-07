"""The records folders compared with this repository's real map."""

from pathlib import Path

import pytest

from team_lib import records

REPO_ROOT = Path(__file__).resolve().parents[3]


def test_the_run_records_home_is_records_team_of_the_repository() -> None:
    assert records.default_records() == REPO_ROOT / "records" / "team"


def test_the_carried_records_home_is_docs_team_of_the_repository() -> None:
    assert records.default_carried() == REPO_ROOT / "docs" / "team"


def test_the_two_homes_without_the_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TEAM_RECORDS", raising=False)
    assert records.carried_path("estimates.md") == REPO_ROOT / "docs" / "team" / "estimates.md"
    assert records.carried_path("kpis.md") == REPO_ROOT / "docs" / "team" / "kpis.md"
    assert records.path("agent-runs.csv") == REPO_ROOT / "records" / "team" / "agent-runs.csv"


def test_path_without_the_variable_uses_the_default_folder(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("TEAM_RECORDS", raising=False)
    assert records.path("agent-runs.csv") == REPO_ROOT / "records" / "team" / "agent-runs.csv"
