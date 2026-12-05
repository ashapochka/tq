"""The test of the KPI record reader that reads the real record (area rule, ADR-36 decision 6).

Split from ``tests/tooling/unit/team/test_kpi_records.py``: it reads ``docs/team/kpis.md``
(records) with ``team_lib.kpi_records`` (tooling), so it lies in ``tests/shared``.
"""

from pathlib import Path

from team_lib import kpi_records


def test_the_real_record_holds_every_key_once_and_an_other_box() -> None:
    path = Path(__file__).resolve().parents[3] / "docs" / "team" / "kpis.md"
    keys = [target.key for target in kpi_records.read_targets(path)]
    assert sorted(keys) == sorted(kpi_records.KEYS)
    assert "other" in kpi_records.read_time_boxes(path)
