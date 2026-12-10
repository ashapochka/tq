"""The backfill of the code metrics record from git history (ADR-44, design D4).

Each test runs on a temporary git repository built from the small tree of
``tests/team/fixtures/metrics-tree/``: ``src`` exists from the first commit, ``scripts`` from the
second (the commit that archives ``alpha``), ``tests`` from the third (the commit that archives
``beta`` and ``plain``); ``src/alpha.py`` grows at the third commit and the working tree changes
once more after the last commit, so a figure taken from the working tree would be wrong.
"""

import shutil
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from unittest import mock

import pytest

import code_metrics
from team_lib import code_metrics as measuring
from team_lib import metrics_backfill, metrics_record, metrics_tools
from team_support import git_repo, metrics_tree
from team_support.git_repo import git
from team_support.metrics_tree import EXPECTED_FIGURES

ARCHIVE = "archive"
AREAS = ("src", "tests", "scripts")
GROWTH = "\n\ndef extra():\n    return 1\n"
MAP = (
    metrics_tree.FIXTURE.joinpath("STRUCTURE.md")
    .read_text(encoding="utf-8")
    .replace(
        "\n## Entries\n",
        "| archived changes | one | the archived changes |\n\n## Entries\n",
    )
    + "- `archive/` (key: archived changes): the archived changes.\n"
)

ALPHA_TIME = "2026-11-02T12:30:00Z"  # committed as 14:30 at +02:00
BETA_TIME = "2026-11-05T08:00:00Z"


@dataclass(frozen=True)
class Repo:
    root: Path
    record: Path
    alpha: str
    beta: str


def commit_at(root: Path, when: str, message: str) -> str:
    """Commit what is added, with the committer time ``when``; return the commit's hash."""
    with mock.patch.dict(git_repo.IDENTITY, {"GIT_COMMITTER_DATE": when}):
        git(root, "commit", "-q", "-m", message)
    return git(root, "rev-parse", "HEAD").strip()


def note(root: Path, folder: str, text: str = "note") -> None:
    (root / ARCHIVE / folder).mkdir(parents=True, exist_ok=True)
    (root / ARCHIVE / folder / "note.md").write_text(text, encoding="utf-8")


@pytest.fixture
def repo(tmp_path: Path) -> Repo:
    source = metrics_tree.copy_tree(tmp_path / "source")
    root = tmp_path / "repo"
    root.mkdir()
    (root / "STRUCTURE.md").write_text(MAP, encoding="utf-8")
    git(root, "init", "-q")
    shutil.copytree(source / "src", root / "src")
    git(root, "add", "-A")
    commit_at(root, "2026-11-01T10:00:00+02:00", "src")
    shutil.copytree(source / "scripts", root / "scripts")
    note(root, "2026-11-02-alpha")
    git(root, "add", "-A")
    alpha = commit_at(root, "2026-11-02T14:30:00+02:00", "alpha")
    shutil.copytree(source / "tests", root / "tests")
    with (root / "src" / "alpha.py").open("a", encoding="utf-8") as handle:
        handle.write(GROWTH)
    note(root, "2026-11-05-beta")
    note(root, "plain")
    git(root, "add", "-A")
    beta = commit_at(root, "2026-11-05T08:00:00+00:00", "beta and plain")
    note(root, "2026-11-02-alpha", "changed later")
    git(root, "add", "-A")
    commit_at(root, "2026-11-06T09:00:00Z", "later")
    note(root, "2026-11-09-ghost")  # in the working tree, never committed
    (root / "src" / "alpha.py").write_text("x = 1\n", encoding="utf-8")
    folder = tmp_path / "out"
    folder.mkdir()
    return Repo(root, folder / "code-metrics.csv", alpha, beta)


def earlier_row(time: str, change: str, source: str) -> metrics_record.MetricsRow:
    stamp = metrics_record.RunStamp(time, change, source, "c" * 40, "no", "3.13.1", "6.0.1", "")
    figures = metrics_tree_figures()
    return metrics_record.make_row(stamp, "src", figures, None)


def metrics_tree_figures() -> measuring.AreaFigures:
    return measuring.AreaFigures(1, 1, 5, 4, 4, 0, 0, 1, 1.0, 1, 90.0, 90.0)


def changes_and_areas(record: Path) -> list[tuple[str, str]]:
    return [(row.change, row.area) for row in metrics_record.read_rows(record)]


# --- archived_changes ----------------------------------------------------------------------


def test_archived_changes_gives_each_folder_with_its_first_commit_and_utc_time(
    repo: Repo,
) -> None:
    found = metrics_backfill.archived_changes(repo.root, ARCHIVE)

    assert found == [
        metrics_backfill.ArchivedChange(name="alpha", commit=repo.alpha, time=ALPHA_TIME),
        metrics_backfill.ArchivedChange(name="beta", commit=repo.beta, time=BETA_TIME),
        metrics_backfill.ArchivedChange(name="plain", commit=repo.beta, time=BETA_TIME),
    ]


def test_a_folder_git_has_no_commit_for_is_left_out(repo: Repo) -> None:
    names = [change.name for change in metrics_backfill.archived_changes(repo.root, ARCHIVE)]

    assert "ghost" not in names
    assert (repo.root / ARCHIVE / "2026-11-09-ghost").is_dir()


def test_a_committed_file_in_the_archive_folder_is_not_a_change(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    git(root.parent, "init", "-q", str(root))
    (root / ARCHIVE).mkdir()
    (root / ARCHIVE / ".gitkeep").write_text("", encoding="utf-8")
    note(root, "2026-11-02-alpha")
    note(root, "2026-11-05-beta")
    git(root, "add", "-A")
    commit_at(root, "2026-11-02T14:30:00+02:00", "archive")

    names = [change.name for change in metrics_backfill.archived_changes(root, ARCHIVE)]

    assert names == ["alpha", "beta"]


def test_a_git_failure_is_a_refusal_with_the_first_line_of_its_message(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    root = tmp_path / "plain"
    (root / ARCHIVE / "2026-11-02-alpha").mkdir(parents=True)

    with pytest.raises(metrics_tools.MetricsError) as refused:
        metrics_backfill.archived_changes(root, ARCHIVE)

    assert str(refused.value).startswith("git failed: fatal: not a git repository")


# --- backfill ------------------------------------------------------------------------------


def test_backfill_writes_a_row_per_present_area_for_each_change(repo: Repo) -> None:
    result = metrics_backfill.backfill(repo.root, repo.record, AREAS, ARCHIVE)

    assert result == (3, 0, 8)
    assert changes_and_areas(repo.record) == [
        ("alpha", "src"),
        ("alpha", "scripts"),
        ("beta", "src"),
        ("beta", "tests"),
        ("beta", "scripts"),
        ("plain", "src"),
        ("plain", "tests"),
        ("plain", "scripts"),
    ]


def test_a_backfill_row_carries_the_commit_its_time_and_no_coverage(repo: Repo) -> None:
    metrics_backfill.backfill(repo.root, repo.record, AREAS, ARCHIVE)

    rows = metrics_record.read_rows(repo.record)
    alpha_src = rows[0]
    assert (alpha_src.time, alpha_src.commit) == (ALPHA_TIME, repo.alpha)
    assert (alpha_src.source, alpha_src.tree_changes) == ("backfill", "no")
    assert alpha_src.coverage == ""
    assert (alpha_src.statements, alpha_src.statements_covered) == (None, None)
    assert (alpha_src.branches, alpha_src.branches_covered) == (None, None)
    assert alpha_src.branch_percent is None
    assert all(row.source == "backfill" for row in rows)


def test_the_figures_are_those_of_the_tree_at_the_commit_not_of_the_working_tree(
    repo: Repo,
) -> None:
    metrics_backfill.backfill(repo.root, repo.record, AREAS, ARCHIVE)

    rows = {(row.change, row.area): row for row in metrics_record.read_rows(repo.record)}
    expected = EXPECTED_FIGURES["src"]
    alpha = rows["alpha", "src"]
    assert (alpha.files, alpha.functions, alpha.lines, alpha.code) == (
        expected["files"],
        expected["functions"],
        expected["lines"],
        expected["code"],
    )
    assert (alpha.cc_mean, alpha.cc_max) == (expected["cc_mean"], expected["cc_max"])
    # beta's commit added a function and two blank lines to src/alpha.py
    beta = rows["beta", "src"]
    assert (beta.files, beta.functions, beta.lines, beta.code, beta.blank) == (2, 4, 23, 16, 6)
    assert (beta.cc_mean, beta.cc_max) == (2.5, 4)
    scripts = rows["alpha", "scripts"]
    assert (scripts.files, scripts.functions, scripts.code) == (2, 3, 8)


def test_an_area_absent_at_the_commit_gets_no_row(repo: Repo) -> None:
    metrics_backfill.backfill(repo.root, repo.record, AREAS, ARCHIVE)

    assert ("alpha", "tests") not in changes_and_areas(repo.record)


def test_a_change_with_a_backfill_row_is_skipped_and_counted(repo: Repo) -> None:
    metrics_record.write_rows(
        repo.record, [earlier_row("2026-11-02T12:30:00Z", "alpha", "backfill")]
    )

    result = metrics_backfill.backfill(repo.root, repo.record, AREAS, ARCHIVE)

    assert result == (2, 1, 6)
    assert changes_and_areas(repo.record) == [
        ("alpha", "src"),
        ("beta", "src"),
        ("beta", "tests"),
        ("beta", "scripts"),
        ("plain", "src"),
        ("plain", "tests"),
        ("plain", "scripts"),
    ]


def test_a_change_with_a_record_row_is_skipped_and_counted(repo: Repo) -> None:
    # A change recorded at its CLOSE is not measured again (D4; code review F-04).
    metrics_record.write_rows(repo.record, [earlier_row("2026-12-01T09:00:00Z", "alpha", "record")])

    result = metrics_backfill.backfill(repo.root, repo.record, AREAS, ARCHIVE)

    assert result == (2, 1, 6)
    assert [(row.change, row.source) for row in metrics_record.read_rows(repo.record)][-1] == (
        "alpha",
        "record",
    )
    assert ("alpha", "scripts") not in changes_and_areas(repo.record)


def test_the_record_is_rewritten_sorted_by_time_and_keeps_the_record_rows(repo: Repo) -> None:
    metrics_record.write_rows(repo.record, [earlier_row("2026-11-03T00:00:00Z", "adhoc", "record")])

    metrics_backfill.backfill(repo.root, repo.record, AREAS, ARCHIVE)

    rows = metrics_record.read_rows(repo.record)
    assert [row.time for row in rows] == sorted(row.time for row in rows)
    assert [row.change for row in rows] == ["alpha"] * 2 + ["adhoc"] + ["beta"] * 3 + ["plain"] * 3
    assert [row.source for row in rows].count("record") == 1


def test_a_change_archived_before_any_area_existed_is_measured_with_no_rows(
    tmp_path: Path,
) -> None:
    root = tmp_path / "early"
    root.mkdir()
    git(root, "init", "-q")
    note(root, "2026-11-01-early")
    git(root, "add", "-A")
    commit_at(root, "2026-11-01T10:00:00+00:00", "early")
    record = tmp_path / "code-metrics.csv"

    result = metrics_backfill.backfill(root, record, AREAS, ARCHIVE)

    assert result == (0, 0, 0)
    assert changes_and_areas(record) == []


def test_a_second_backfill_writes_nothing(repo: Repo) -> None:
    metrics_backfill.backfill(repo.root, repo.record, AREAS, ARCHIVE)
    before = repo.record.read_text(encoding="utf-8")

    result = metrics_backfill.backfill(repo.root, repo.record, AREAS, ARCHIVE)

    assert result == (0, 3, 0)
    assert repo.record.read_text(encoding="utf-8") == before


# --- main(["backfill"]) --------------------------------------------------------------------


@pytest.fixture
def backfill_main(repo: Repo, capsys: pytest.CaptureFixture[str]) -> Callable[..., tuple[int, str]]:
    def call(record: Path) -> tuple[int, str]:
        argv = ["backfill", "--repo", str(repo.root), "--record", str(record)]
        code = code_metrics.main(argv)
        return code, capsys.readouterr().out

    return call


def test_main_backfill_prints_the_counts_and_the_record(
    repo: Repo, backfill_main: Callable[..., tuple[int, str]]
) -> None:
    code, out = backfill_main(repo.record)

    assert code == 0
    assert out == (
        f"Backfilled 3 archived changes (0 already in the record): 8 rows written to "
        f"{repo.record}.\n"
    )


def test_main_backfill_of_one_change_with_one_area_uses_the_singular(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tmp_path / "solo"
    root.mkdir()
    (root / "STRUCTURE.md").write_text(MAP, encoding="utf-8")
    git(root, "init", "-q")
    shutil.copytree(metrics_tree.FIXTURE / "src", root / "src")
    note(root, "2026-11-01-solo")
    git(root, "add", "-A")
    commit_at(root, "2026-11-01T10:00:00+00:00", "solo")
    record = tmp_path / "code-metrics.csv"

    code = code_metrics.main(["backfill", "--repo", str(root), "--record", str(record)])

    assert code == 0
    assert capsys.readouterr().out == (
        f"Backfilled 1 archived change (0 already in the record): 1 row written to {record}.\n"
    )


def test_main_backfill_shows_a_record_under_the_repository_relative_to_it(
    repo: Repo, backfill_main: Callable[..., tuple[int, str]]
) -> None:
    inside = repo.root / "records" / "code-metrics.csv"
    inside.parent.mkdir()

    code, out = backfill_main(inside)

    assert code == 0
    assert out.endswith("8 rows written to records/code-metrics.csv.\n")


def test_main_backfill_refuses_a_map_with_no_metric_areas_and_leaves_the_record(
    repo: Repo, capsys: pytest.CaptureFixture[str]
) -> None:
    lines = MAP.splitlines(keepends=True)
    kept = [line for line in lines if "key: metric areas" not in line]
    (repo.root / "STRUCTURE.md").write_text("".join(kept), encoding="utf-8")
    metrics_record.write_rows(repo.record, [earlier_row("2026-12-01T09:00:00Z", "one", "record")])
    before = repo.record.read_text(encoding="utf-8")

    code = code_metrics.main(["backfill", "--repo", str(repo.root), "--record", str(repo.record)])

    captured = capsys.readouterr()
    assert (code, captured.out) == (1, "")
    assert captured.err == "code_metrics: the map names no metric areas (key: metric areas)\n"
    assert repo.record.read_text(encoding="utf-8") == before


def test_main_backfill_run_again_reports_all_changes_as_already_in_the_record(
    repo: Repo, backfill_main: Callable[..., tuple[int, str]]
) -> None:
    backfill_main(repo.record)

    code, out = backfill_main(repo.record)

    assert code == 0
    assert out == (
        f"Backfilled 0 archived changes (3 already in the record): 0 rows written to "
        f"{repo.record}.\n"
    )
