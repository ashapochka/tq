"""Tests of the spec-review candidate script (scripts/spec_review_candidates.py)."""

import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "spec_review_candidates.py"
FIXTURES = REPO / "tests" / "fixtures" / "spec_review"
SEEDED = FIXTURES / "seeded"
CLEAN = FIXTURES / "clean"
DEMO = Path("openspec/specs/demo/spec.md")


def _run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], capture_output=True, text=True, check=False
    )


def _sections(output: str) -> dict[str, list[str]]:
    """Split the report into ``{heading: lines}``; ``none`` lines are dropped."""
    sections: dict[str, list[str]] = {}
    current = ""
    for line in output.splitlines():
        if line.startswith("## "):
            current = line[3:]
            sections[current] = []
        elif line.strip() and line.strip() != "none":
            sections[current].append(line)
    return sections


def _line_of(text: str, root: Path = SEEDED) -> str:
    """Return ``path:line`` of the first line in the seeded demo spec containing ``text``."""
    lines = (root / DEMO).read_text(encoding="utf-8").splitlines()
    number = next(i for i, line in enumerate(lines, 1) if text in line)
    return f"{DEMO}:{number}"


def _report(root: Path, *args: str) -> dict[str, list[str]]:
    result = _run("--root", str(root), *args)
    assert result.returncode == 0, result.stderr
    return _sections(result.stdout)


def _copy(source: Path, target: Path) -> Path:
    shutil.copytree(source, target)
    return target


def test_negative_only_outcome_is_flagged_and_positive_ones_are_not() -> None:
    found = _report(SEEDED)["negative-only-outcome"]
    assert [line.split("  ")[0] for line in found] == [
        _line_of("Nothing saved after refusal"),
        _line_of("Pin leaves other notes alone"),
    ]


def test_an_outcome_with_a_positive_line_is_not_flagged_even_if_another_is_negative() -> None:
    assert _report(CLEAN)["negative-only-outcome"] == []


def test_implementation_term_is_flagged_with_its_line() -> None:
    found = _report(SEEDED)["implementation-term"]
    assert [line.split("  ")[0] for line in found] == [_line_of("SQLite table")]


def test_the_report_has_exactly_the_five_headings_in_order() -> None:
    result = _run("--root", str(SEEDED))
    assert result.returncode == 0, result.stderr
    headings = [line for line in result.stdout.splitlines() if line.startswith("## ")]
    assert headings == [
        "## negative-only-outcome",
        "## implementation-term",
        "## terminology",
        "## sizes",
        "## archives-since-last-review",
    ]


def test_competing_terms_are_counted_and_flagged() -> None:
    found = _report(SEEDED)["terminology"]
    text = "\n".join(found)
    assert "due time: 2" in text
    assert "due date: 1" in text
    assert "deadline: 1" in text
    assert "mixed" in text


def test_sizes_count_requirements_and_scenarios_per_spec() -> None:
    (line,) = _report(SEEDED)["sizes"]
    assert line.startswith(str(DEMO))
    assert "requirements=4" in line
    assert "scenarios=7" in line


def test_a_clean_spec_produces_no_candidates() -> None:
    report = _report(CLEAN)
    for heading in (
        "negative-only-outcome",
        "implementation-term",
        "terminology",
    ):
        assert report[heading] == [], heading


def test_default_scope_is_the_main_specs_and_change_scope_is_one_delta(tmp_path: Path) -> None:
    root = _copy(CLEAN, tmp_path / "root")
    delta = root / "openspec" / "changes" / "foo" / "specs" / "demo"
    delta.mkdir(parents=True)
    shutil.copy(SEEDED / DEMO, delta / "spec.md")
    assert _report(root)["negative-only-outcome"] == []
    changed = _report(root, "--change", "foo")["negative-only-outcome"]
    assert len(changed) == 2
    assert all("changes/foo/specs/demo/spec.md" in line for line in changed)


def _archives(root: Path, *names: str) -> None:
    for name in names:
        (root / "openspec" / "changes" / "archive" / name).mkdir(parents=True)


def test_without_a_marker_the_corpus_counts_as_never_reviewed(tmp_path: Path) -> None:
    root = _copy(CLEAN, tmp_path / "root")
    _archives(root, "2026-01-01-a", "2026-01-02-b")
    (line,) = _report(root)["archives-since-last-review"]
    assert "never reviewed" in line
    assert "2 archives" in line


def test_archives_missing_from_the_marker_are_counted(tmp_path: Path) -> None:
    root = _copy(CLEAN, tmp_path / "root")
    _archives(root, "2026-01-01-a", "2026-01-01-b", "2026-01-01-c", "2026-01-01-d")
    (root / "openspec" / ".spec-review").write_text(
        "2026-01-01-a\n2026-01-01-d\n", encoding="utf-8"
    )
    (line,) = _report(root)["archives-since-last-review"]
    assert line == "2 archives since the last review"


def test_mark_records_every_archive_so_same_day_names_need_no_ordering(tmp_path: Path) -> None:
    root = _copy(CLEAN, tmp_path / "root")
    _archives(root, "2026-01-01-b", "2026-01-01-a")
    assert _run("--root", str(root), "--mark").returncode == 0
    marker = root / "openspec" / ".spec-review"
    assert marker.read_text(encoding="utf-8") == "2026-01-01-a\n2026-01-01-b\n"
    assert _report(root)["archives-since-last-review"] == ["0 archives since the last review"]
    _archives(root, "2026-01-01-c")
    assert _report(root)["archives-since-last-review"] == ["1 archives since the last review"]


def test_mark_without_any_archive_fails_and_writes_nothing(tmp_path: Path) -> None:
    root = _copy(CLEAN, tmp_path / "root")
    result = _run("--root", str(root), "--mark")
    assert result.returncode == 1
    assert "no archived change" in result.stderr
    assert not (root / "openspec" / ".spec-review").exists()


def test_the_real_repository_can_be_reported_on() -> None:
    result = _run()
    assert result.returncode == 0, result.stderr
    assert "## sizes" in result.stdout
