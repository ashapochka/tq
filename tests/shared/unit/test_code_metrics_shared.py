"""The code metrics against this repository's own map and record (ADR-44, design D3, D2)."""

from support.team_files import ROOT
from team_lib import metrics_record
from team_lib.repo_map import map_keys

COLUMNS = metrics_record.COLUMNS
read_rows = metrics_record.read_rows
MAP = ROOT / "STRUCTURE.md"
RECORD = ROOT / "records" / "team" / "code-metrics.csv"


def test_the_maps_metric_areas_are_the_source_the_scripts_and_the_tests() -> None:
    areas = map_keys(MAP.read_text(encoding="utf-8")).get("metric areas", ())

    assert sorted(areas) == ["scripts/", "src/", "tests/"]


def test_the_map_names_the_code_metrics_record_and_it_is_the_file_with_that_name() -> None:
    keys = map_keys(MAP.read_text(encoding="utf-8"))

    assert keys.get("code metrics record") == ("records/team/code-metrics.csv",)
    assert RECORD.is_file()


def test_the_header_of_the_record_is_the_columns_of_the_code() -> None:
    first = RECORD.read_text(encoding="utf-8").splitlines()[0]

    assert first == ",".join(COLUMNS)


def test_the_record_reads_with_the_code_that_writes_it() -> None:
    rows = read_rows(RECORD)

    assert all(row.source in ("record", "backfill") for row in rows)
