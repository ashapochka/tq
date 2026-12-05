"""Tests of the records folder (D2) and of reading the estimates record."""

import re
from pathlib import Path

import pytest

from team_lib import records
from team_lib.estimates import Estimate, read_estimates

REPO_ROOT = Path(__file__).resolve().parents[4]
EN = chr(0x2013)  # the en dash the estimates record writes for "not recorded"

# --- the records folder --------------------------------------------------------


def test_the_variable_is_team_records() -> None:
    assert records.RECORDS_VARIABLE == "TEAM_RECORDS"


def test_an_absolute_value_is_the_records_folder(tmp_path: Path) -> None:
    assert (
        records.records_dir({"TEAM_RECORDS": str(tmp_path)}, lambda: Path("/default")) == tmp_path
    )


def test_the_default_is_not_called_when_the_variable_is_set(tmp_path: Path) -> None:
    def refused() -> Path:
        raise AssertionError("the default was called")

    assert records.records_dir({"TEAM_RECORDS": str(tmp_path)}, refused) == tmp_path


@pytest.mark.parametrize("environ", [{}, {"TEAM_RECORDS": ""}, {"OTHER": "/x"}])
def test_an_unset_or_empty_variable_gives_the_default(environ: dict[str, str]) -> None:
    assert records.records_dir(environ, lambda: Path("/default")) == Path("/default")


@pytest.mark.parametrize("value", ["relative/dir", ".", "docs/team"])
def test_a_relative_value_is_refused_with_its_message(value: str) -> None:
    with pytest.raises(ValueError, match="TEAM_RECORDS must be an absolute path") as raised:
        records.records_dir({"TEAM_RECORDS": value}, lambda: Path("/default"))
    assert str(raised.value) == f"TEAM_RECORDS must be an absolute path, not '{value}'"


def test_the_keys_are_the_map_names_of_the_two_homes() -> None:
    assert records.RUN_RECORDS_KEY == "run records"
    assert records.CARRIED_RECORDS_KEY == "team folder"


def test_the_run_records_home_is_records_team_of_the_repository() -> None:
    assert records.default_records() == REPO_ROOT / "records" / "team"


def test_the_carried_records_home_is_docs_team_of_the_repository() -> None:
    assert records.default_carried() == REPO_ROOT / "docs" / "team"


def sample_map(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "STRUCTURE.md"
    path.write_text(text, encoding="utf-8")
    return path


def test_map_folder_gives_the_path_without_its_trailing_slash(tmp_path: Path) -> None:
    path = sample_map(tmp_path, "- `a/b/` (key: home): the home.\n- `c.py` (key: other): c.\n")
    assert records.map_folder("home", path) == Path("a/b")


def test_map_folder_of_an_unreadable_map_raises_with_the_reason(tmp_path: Path) -> None:
    path = tmp_path / "STRUCTURE.md"
    message = re.escape(f"cannot read {path}: No such file or directory")
    with pytest.raises(ValueError, match=f"^{message}$"):
        records.map_folder("home", path)


def test_map_folder_of_a_malformed_tag_raises_with_the_line(tmp_path: Path) -> None:
    line = "- `x/` (keys: a, b: text"
    path = sample_map(tmp_path, f"- `ok/` (key: k): fine\n{line}\n")
    message = re.escape(f"{path}: line 2: a key tag that does not parse: {line}")
    with pytest.raises(ValueError, match=f"^{message}$"):
        records.map_folder("k", path)


def test_map_folder_of_a_key_without_path_raises(tmp_path: Path) -> None:
    path = sample_map(tmp_path, "- `a/` (key: k): fine\n")
    message = re.escape(f'{path}: the key "home" names no path')
    with pytest.raises(ValueError, match=f"^{message}$"):
        records.map_folder("home", path)


def test_map_folder_of_a_key_with_two_paths_raises(tmp_path: Path) -> None:
    path = sample_map(tmp_path, "- `a/` (key: home): a.\n- `b/` (key: home): b.\n")
    message = re.escape(f'{path}: the key "home" names 2 paths; it must name one')
    with pytest.raises(ValueError, match=f"^{message}$"):
        records.map_folder("home", path)


def test_carried_path_joins_the_name_to_the_variable_folder(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("TEAM_RECORDS", str(tmp_path))
    assert records.carried_path("kpis.md") == tmp_path / "kpis.md"


def test_the_two_homes_without_the_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TEAM_RECORDS", raising=False)
    assert records.carried_path("estimates.md") == REPO_ROOT / "docs" / "team" / "estimates.md"
    assert records.carried_path("kpis.md") == REPO_ROOT / "docs" / "team" / "kpis.md"
    assert records.path("agent-runs.csv") == REPO_ROOT / "records" / "team" / "agent-runs.csv"


def test_the_variable_names_the_one_folder_for_both_kinds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("TEAM_RECORDS", str(tmp_path))
    assert records.carried_path("estimates.md") == tmp_path / "estimates.md"
    assert records.carried_path("kpis.md") == tmp_path / "kpis.md"
    assert records.path("agent-runs.csv") == tmp_path / "agent-runs.csv"


def test_carried_path_with_a_relative_variable_is_refused(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TEAM_RECORDS", "relative")
    with pytest.raises(ValueError, match="must be an absolute path"):
        records.carried_path("kpis.md")


def test_path_joins_the_name_to_the_folder_the_variable_names(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("TEAM_RECORDS", str(tmp_path))
    assert records.path("agent-runs.csv") == tmp_path / "agent-runs.csv"


def test_path_without_the_variable_uses_the_default_folder(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("TEAM_RECORDS", raising=False)
    assert records.path("agent-runs.csv") == REPO_ROOT / "records" / "team" / "agent-runs.csv"


def test_path_with_a_relative_variable_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TEAM_RECORDS", "relative")
    with pytest.raises(ValueError, match="must be an absolute path"):
        records.path("x.csv")


def test_load_reads_a_csv_with_the_header_its_first_line_gives(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("TEAM_RECORDS", str(tmp_path))
    (tmp_path / "own.csv").write_text('a,b\n1,two\n3,"four, five"\n', encoding="utf-8")
    assert records.load("own.csv") == [{"a": "1", "b": "two"}, {"a": "3", "b": "four, five"}]


def test_load_of_a_missing_file_raises_file_not_found_naming_the_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("TEAM_RECORDS", str(tmp_path))
    with pytest.raises(FileNotFoundError, match=r"gone\.csv"):
        records.load("gone.csv")


def test_load_names_the_file_of_a_row_with_the_wrong_field_count(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("TEAM_RECORDS", str(tmp_path))
    (tmp_path / "own.csv").write_text("a,b\n1\n", encoding="utf-8")
    with pytest.raises(ValueError, match=r"own\.csv"):
        records.load("own.csv")


# --- read_estimates ------------------------------------------------------------

HEADER = (
    "| Change | Archived | Size | Groups | Files | Estimate USD | Actual USD "
    "| Estimate min | Actual min |"
)
SEPARATOR = "|---|---|---|---|---|---|---|---|---|"


def estimates_file(tmp_path: Path, *rows: str, before: str = "", after: str = "") -> Path:
    path = tmp_path / "estimates.md"
    lines = [before, HEADER, SEPARATOR, *rows, after]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def test_a_full_row_is_read_with_its_ranges_and_actuals(tmp_path: Path) -> None:
    path = estimates_file(
        tmp_path,
        "| 2026-11-30-add-x | 2026-11-30 | large | 4 | 48 | 28-48 | 31.5 | 60-130 | 95 |",
    )
    assert read_estimates(path) == [
        Estimate(
            change="add-x",
            archived="2026-11-30",
            size="large",
            groups=4,
            files=48,
            cost_low=28.0,
            cost_high=48.0,
            cost=31.5,
            minutes_low=60,
            minutes_high=130,
            minutes=95,
        )
    ]


@pytest.mark.parametrize("dash", ["-", EN])
def test_a_dash_cell_is_none_in_every_column(tmp_path: Path, dash: str) -> None:
    cells = " | ".join([dash] * 7)
    row = f"| 2026-11-26-old | 2026-11-26 | {cells} |"
    (estimate,) = read_estimates(estimates_file(tmp_path, row))
    assert estimate == Estimate(
        change="old",
        archived="2026-11-26",
        size=None,
        groups=None,
        files=None,
        cost_low=None,
        cost_high=None,
        cost=None,
        minutes_low=None,
        minutes_high=None,
        minutes=None,
    )


def test_a_range_may_use_a_hyphen_or_an_en_dash(tmp_path: Path) -> None:
    rows = [
        "| 2026-12-01-a | 2026-12-01 | small | 1 | 5 | 1.5-2.5 | 2 | 10-20 | 15 |",
        f"| 2026-12-02-b | 2026-12-02 | small | 1 | 5 | 1.5{EN}2.5 | 2 | 10{EN}20 | 15 |",
    ]
    first, second = read_estimates(estimates_file(tmp_path, *rows))
    assert (first.cost_low, first.cost_high) == (1.5, 2.5)
    assert (first.minutes_low, first.minutes_high) == (10, 20)
    assert (second.cost_low, second.cost_high) == (1.5, 2.5)
    assert (second.minutes_low, second.minutes_high) == (10, 20)


def test_the_date_prefix_of_the_change_is_dropped_and_the_rest_kept(tmp_path: Path) -> None:
    row = "| 2026-11-27-add-2026-style-x | 2026-11-27 | - | 3 | 7 | - | 7.75 | - | - |"
    (estimate,) = read_estimates(estimates_file(tmp_path, row))
    assert (estimate.change, estimate.archived) == ("add-2026-style-x", "2026-11-27")


def test_rows_come_in_the_order_of_the_file_and_other_text_is_ignored(tmp_path: Path) -> None:
    other = "| Name | Value |\n|---|---|\n| 2026-01-01-nope | 1 |\n"
    path = estimates_file(
        tmp_path,
        f"| 2026-11-26-b | 2026-11-26 | {EN} | 1 | 1 | {EN} | 1 | {EN} | {EN} |",
        "| 2026-11-25-a | 2026-11-25 | - | 1 | 1 | - | 2 | - | - |",
        before="# Estimates\n\nSome prose with | a pipe.\n",
        after="\n" + other,
    )
    assert [e.change for e in read_estimates(path)] == ["b", "a"]


def test_a_file_without_the_table_has_no_estimates(tmp_path: Path) -> None:
    path = tmp_path / "estimates.md"
    path.write_text("# Estimates\n\nNothing yet.\n", encoding="utf-8")
    assert read_estimates(path) == []


def test_a_row_with_the_wrong_number_of_cells_is_named_by_file_and_line(tmp_path: Path) -> None:
    path = estimates_file(
        tmp_path,
        "| 2026-11-26-a | 2026-11-26 | - | 1 | 1 | - | 1 | - | - |",
        "| 2026-11-26-b | 2026-11-26 | - | 1 | 1 | - | 1 | - |",
    )
    with pytest.raises(ValueError, match=re.escape(f"{path}: line 5: ")):
        read_estimates(path)


@pytest.mark.parametrize(
    "row",
    [
        "| 2026-11-26-b | 2026-11-26 | - | many | 1 | - | 1 | - | - |",
        "| 2026-11-26-b | 2026-11-26 | - | 1 | 1.5 | - | 1 | - | - |",
        "| 2026-11-26-b | 2026-11-26 | - | 1 | 1 | - | cheap | - | - |",
        "| 2026-11-26-b | 2026-11-26 | - | 1 | 1 | 5-x | 1 | - | - |",
        "| 2026-11-26-b | 2026-11-26 | - | 1 | 1 | - | 1 | 10-20-30 | - |",
        "| 2026-11-26-b | 2026-11-26 | - | 1 | 1 | - | 1 | - | 7.5 |",
    ],
)
def test_a_cell_that_is_no_dash_number_or_range_is_named_by_file_and_line(
    tmp_path: Path, row: str
) -> None:
    path = estimates_file(tmp_path, row)
    with pytest.raises(ValueError, match=re.escape(f"{path}: line 4: ")):
        read_estimates(path)
