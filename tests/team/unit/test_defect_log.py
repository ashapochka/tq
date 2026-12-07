"""Tests of the defect log grammar of the core (D6).

The cases are copies of the parser cases of ``tests/tooling/unit/qa/test_defects.py``, which
stays as it is.
"""

from team_lib.defect_log import Defect, parse_defects

LOG = """\
# Defects

Some text.

### D-01 Huge ID ends in a traceback
- severity: crash
- status: open
- found: pre-existing
- repro: app done 99999999999999999999
- expected: There is no task #99999999999999999999.
- actual: OverflowError traceback
- scenario: QA-031

### D-02 Deferred crash
- severity: crash
- status: open
- found: abc1234
- repro: app x
- expected: a
- actual: b
- scenario: QA-032
- deferred: B-18

### D-04 Rough edge
- severity: rough
- status: open
- found: abc1234
- repro: app z
- expected: a
- actual: b
- scenario: QA-034
"""


def test_defects_are_parsed_with_their_fields() -> None:
    defects = parse_defects(LOG)
    assert [d.id for d in defects] == ["D-01", "D-02", "D-04"]
    first = defects[0]
    assert first.title == "Huge ID ends in a traceback"
    assert (first.severity, first.status, first.scenario) == ("crash", "open", "QA-031")
    assert first.fields["repro"] == "app done 99999999999999999999"
    assert defects[1].fields["deferred"] == "B-18"


def test_a_defect_without_a_severity_has_an_empty_one() -> None:
    (defect,) = parse_defects("### D-09 Odd\n- status: open\n")
    assert isinstance(defect, Defect)
    assert defect.severity == ""
    assert defect.status == "open"


def test_an_empty_log_has_no_defects() -> None:
    assert parse_defects("# Defects\n\nNone yet.\n") == []
