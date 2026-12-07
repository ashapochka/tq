"""Tests of the harvest's reading of the profile for the command kinds (D6)."""

from pathlib import Path

import pytest

from team_lib import harvest, kinds
from team_support.transcript_files import REPO, prices_file, project

LINES = {
    "gate command": "- gate command: `scripts/check_all.py`",
    "QA runner": "- QA runner: `scripts/probe.py`",
    "review diff": "- review diff: `scripts/show_diff.py`",
    "workflow tasks": "- workflow tasks: `scripts/wf.py`",
    "agent costs and work": "- agent costs and work: `scripts/costs.py`",
}


def profile_without(tmp_path: Path, *labels: str) -> Path:
    body = "\n".join(line for label, line in LINES.items() if label not in labels)
    path = tmp_path / "profile.md"
    path.write_text(f"# Profile\n\n## Scripts\n\n{body}\n", encoding="utf-8")
    return path


def test_a_complete_profile_gives_the_rules_and_no_warning(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rules = harvest.read_rules(profile_without(tmp_path))
    assert kinds.kind_of("uv run python scripts/check_all.py", rules) == "gates"
    assert kinds.kind_of("uv run python scripts/wf.py fixes x", rules) == "fixes"
    captured = capsys.readouterr()
    assert captured.err == ""
    assert captured.out == ""


def test_a_missing_label_warns_once_on_standard_error_and_its_kind_is_unmatched(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rules = harvest.read_rules(profile_without(tmp_path, "review diff"))
    captured = capsys.readouterr()
    assert captured.err == (
        f"harvest: warning: {tmp_path / 'profile.md'} has no Scripts line labelled "
        "'review diff' that names a script; its calls (review diff) get no kind\n"
    )
    assert captured.out == ""
    assert kinds.kind_of("uv run python scripts/show_diff.py x", rules) is None
    assert kinds.kind_of("uv run python scripts/wf.py verify x", rules) == "review diff"


def test_a_label_serving_several_kinds_names_them_all(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rules = harvest.read_rules(profile_without(tmp_path, "workflow tasks"))
    assert capsys.readouterr().err == (
        f"harvest: warning: {tmp_path / 'profile.md'} has no Scripts line labelled "
        "'workflow tasks' that names a script; its calls "
        "(fixes, gates, qa pack, qa pass, red check, review diff, cost report) get no kind\n"
    )
    assert kinds.kind_of("uv run python scripts/wf.py fixes x", rules) is None
    assert kinds.kind_of("uv run python scripts/check_all.py", rules) == "gates"


def test_each_missing_label_warns_once_in_rule_order(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    harvest.read_rules(profile_without(tmp_path, "agent costs and work", "QA runner"))
    lines = capsys.readouterr().err.splitlines()
    profile = tmp_path / "profile.md"
    assert lines == [
        f"harvest: warning: {profile} has no Scripts line labelled 'QA runner' "
        "that names a script; its calls (qa pass) get no kind",
        f"harvest: warning: {profile} has no Scripts line labelled 'agent costs and work' "
        "that names a script; its calls (cost report) get no kind",
    ]


def test_a_labelled_line_naming_no_script_warns_like_a_missing_one(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = profile_without(tmp_path, "review diff")
    path.write_text(
        path.read_text(encoding="utf-8") + "- review diff: none yet\n", encoding="utf-8"
    )
    harvest.read_rules(path)
    assert capsys.readouterr().err == (
        f"harvest: warning: {path} has no Scripts line labelled 'review diff' "
        "that names a script; its calls (review diff) get no kind\n"
    )


def test_the_caller_names_the_warning(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = profile_without(tmp_path, "review diff")
    harvest.read_rules(path, caller="measures")
    err = capsys.readouterr().err
    assert err.startswith(f"measures: warning: {path} has no Scripts line labelled")
    assert "harvest: warning" not in err


def test_an_unreadable_profile_ends_the_harvest_with_the_read_failure(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    home = tmp_path / "home"
    project(home).mkdir(parents=True)
    gone = tmp_path / "gone" / "profile.md"
    files = harvest.HarvestFiles(
        repo=REPO,
        home=home,
        ledger=tmp_path / "agent-runs.csv",
        records=tmp_path / "work-records.csv",
        agent_times=tmp_path / "agent-times.csv",
        lead_calls=tmp_path / "lead-calls.csv",
        prices=prices_file(tmp_path),
        defect_log=tmp_path / "DEFECTS.md",
        defects=tmp_path / "defects.csv",
        profile=gone,
    )
    assert harvest.harvest(files, lambda path: []) == 3
    out = capsys.readouterr().out
    assert out.startswith(
        "cannot read the profile, the prices, the ledger, the work records, "
        "the time records or the defect log: "
    )
    assert str(gone) in out
