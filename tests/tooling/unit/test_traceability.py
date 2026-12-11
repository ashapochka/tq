"""Tests of the spec-to-Gherkin traceability check (scripts/check_traceability.py)."""

import subprocess
import sys
from pathlib import Path

import pytest

from check_traceability import find_missing, main

REPO = Path(__file__).resolve().parents[3]
SCRIPT = REPO / "scripts" / "check_traceability.py"


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], capture_output=True, text=True, check=False
    )


def _spec(root: Path, where: str, *names: str) -> None:
    path = root / "openspec" / where / "spec.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(f"#### Scenario: {n}\n- **WHEN** x\n- **THEN** y\n" for n in names)
    path.write_text("### Requirement: R\nText.\n\n" + body, encoding="utf-8")


def _feature(root: Path, *lines: str) -> None:
    _feature_at(root / "tests" / "product" / "features" / "a.feature", *lines)


def _feature_at(path: Path, *lines: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("Feature: F\n" + "\n".join(f"  {line}" for line in lines), encoding="utf-8")


def _tasks(root: Path, change: str, text: str) -> None:
    path = root / "openspec" / "changes" / change / "tasks.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_passes_when_every_scenario_has_a_twin(tmp_path: Path) -> None:
    _spec(tmp_path, "specs/cap", "First one", "Second one")
    _feature(tmp_path, "Scenario: First one", "Scenario Outline: Second one")
    assert _run("--root", str(tmp_path)).returncode == 0


def test_fails_and_names_the_missing_scenario(tmp_path: Path) -> None:
    _spec(tmp_path, "specs/cap", "First one", "Second one")
    _feature(tmp_path, "Scenario: First one", "Scenario: Second ONE")
    result = _run("--root", str(tmp_path))
    assert result.returncode == 1
    assert "Second one" in result.stderr
    assert "First one" not in result.stderr


def test_a_feature_file_outside_the_product_features_is_not_a_twin(tmp_path: Path) -> None:
    _spec(tmp_path, "specs/cap", "First one", "Second one")
    _feature(tmp_path, "Scenario: First one")
    _feature_at(tmp_path / "tests" / "fixtures" / "b.feature", "Scenario: Second one")
    result = _run("--root", str(tmp_path))
    assert result.returncode == 1
    assert "Second one" in result.stderr


def test_change_that_has_not_started_is_skipped_unless_all_is_given(tmp_path: Path) -> None:
    _spec(tmp_path, "changes/later/specs/cap", "Not built yet")
    _tasks(tmp_path, "later", "- [ ] 1.1 something\n")
    _feature(tmp_path, "Scenario: Unrelated")
    assert _run("--root", str(tmp_path)).returncode == 0
    assert _run("--root", str(tmp_path), "--all").returncode == 1


def test_change_with_a_ticked_task_is_checked(tmp_path: Path) -> None:
    _spec(tmp_path, "changes/now/specs/cap", "Being built")
    _tasks(tmp_path, "now", "- [x] 1.1 something\n")
    _feature(tmp_path, "Scenario: Unrelated")
    result = _run("--root", str(tmp_path))
    assert result.returncode == 1
    assert "Being built" in result.stderr


def test_archived_changes_are_never_checked(tmp_path: Path) -> None:
    _spec(tmp_path, "changes/archive/old/specs/cap", "Ancient")
    _feature(tmp_path, "Scenario: Unrelated")
    assert _run("--root", str(tmp_path), "--all").returncode == 0


@pytest.mark.parametrize("flag", [["--all", "--change", "x"]])
def test_all_and_change_cannot_be_combined(flag: list[str]) -> None:
    assert _run(*flag).returncode == 2


def test_change_option_checks_only_that_change(tmp_path: Path) -> None:
    _spec(tmp_path, "specs/cap", "Main one")
    _spec(tmp_path, "changes/mine/specs/cap", "Mine one")
    _spec(tmp_path, "changes/other/specs/cap", "Other one")
    _feature(tmp_path, "Scenario: Unrelated")
    result = _run("--root", str(tmp_path), "--change", "mine")
    assert result.returncode == 1
    assert "Mine one" in result.stderr
    assert "Main one" not in result.stderr
    assert "Other one" not in result.stderr
    _feature(tmp_path, "Scenario: Mine one")
    assert _run("--root", str(tmp_path), "--change", "mine").returncode == 0


# A change that removes a requirement (design D5) ----------------------------------------


def _main_spec(root: Path, capability: str) -> None:
    """A main spec with a scenario under requirement Old and one under requirement Kept."""
    path = root / "openspec" / "specs" / capability / "spec.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "### Requirement: Old\nText.\n\n#### Scenario: Old one\n- **WHEN** x\n- **THEN** y\n\n"
        "### Requirement: Kept\nText.\n\n#### Scenario: Kept one\n- **WHEN** x\n- **THEN** y\n",
        encoding="utf-8",
    )


def _removal(root: Path, change: str, capability: str, ticked: bool) -> None:
    """A delta that removes requirement Old, then has a MODIFIED section naming Kept."""
    path = root / "openspec" / "changes" / change / "specs" / capability / "spec.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "## REMOVED Requirements\n\n### Requirement: Old\n\n"
        "## MODIFIED Requirements\n\n### Requirement: Kept\n",
        encoding="utf-8",
    )
    _tasks(root, change, "- [x] 1.1 a\n" if ticked else "- [ ] 1.1 a\n")


def _tree(tmp_path: Path, capability: str, ticked: bool) -> None:
    _main_spec(tmp_path, "cap")
    _removal(tmp_path, "gone", capability, ticked)
    _feature(tmp_path, "Scenario: Unrelated")


def test_scenario_of_a_requirement_a_started_change_removes_is_not_reported(
    tmp_path: Path,
) -> None:
    _tree(tmp_path, "cap", ticked=True)
    assert not any("Old one" in entry for entry in find_missing(tmp_path))


def test_removal_by_a_change_that_has_not_started_hides_nothing(tmp_path: Path) -> None:
    """Passing (boundary guard): the unstarted change is not checked."""
    _tree(tmp_path, "cap", ticked=False)
    assert any("Old one" in entry for entry in find_missing(tmp_path))


def test_scenario_under_another_requirement_is_still_reported(tmp_path: Path) -> None:
    """Passing (boundary guard): a section after REMOVED ends the removal."""
    _tree(tmp_path, "cap", ticked=True)
    assert any("Kept one" in entry for entry in find_missing(tmp_path))


def test_removal_in_another_capability_hides_nothing(tmp_path: Path) -> None:
    """Passing (boundary guard): the removal must be in the same capability."""
    _tree(tmp_path, "other", ticked=True)
    assert any("Old one" in entry for entry in find_missing(tmp_path))


def test_all_counts_the_removal_of_a_change_that_has_not_started(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _tree(tmp_path, "cap", ticked=False)
    assert not any("Old one" in entry for entry in find_missing(tmp_path, check_all=True))
    assert main(["--root", str(tmp_path), "--all"]) == 1
    assert "Old one" not in capsys.readouterr().err
