"""Tests of the hidden option paths of the agent scripts (D6): locations come from the map."""

from pathlib import Path

import pytest

import agent_args
from team_lib import records

MAP = """\
- `out/runs/` (key: run records): the run records.
- `out/` (key: team folder): the team folder.
- `logs/DEFECT-LOG.md` (key: defect log): the defects.
- `plans/ROADMAP.md` (key: work plan): the plan.
"""


@pytest.fixture
def sample(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    (tmp_path / "STRUCTURE.md").write_text(MAP, encoding="utf-8")
    monkeypatch.setattr(records, "repository", lambda: tmp_path)
    return tmp_path


def test_the_defect_log_and_the_plan_come_from_the_map_keys(sample: Path) -> None:
    paths = agent_args.hidden_paths()
    assert paths["defect-log"] == sample / "logs" / "DEFECT-LOG.md"
    assert paths["plan"] == sample / "plans" / "ROADMAP.md"


def test_the_profile_is_the_team_profile_under_the_repository(sample: Path) -> None:
    assert agent_args.hidden_paths()["profile"] == sample / "docs" / "team" / "profile.md"


def test_the_record_files_stay_in_the_folders_the_map_gives(sample: Path) -> None:
    paths = agent_args.hidden_paths()
    assert paths["ledger"] == sample / "out" / "runs" / "agent-runs.csv"
    assert paths["kpis"] == sample / "out" / "kpis.md"


def test_a_map_without_the_defect_log_key_raises(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "STRUCTURE.md").write_text(MAP.replace("defect log", "other"), encoding="utf-8")
    monkeypatch.setattr(records, "repository", lambda: tmp_path)
    with pytest.raises(ValueError, match='the key "defect log" names no path'):
        agent_args.hidden_paths()
