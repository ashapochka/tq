"""Tests of the defect log parser and the archive gate."""

from qa_lib.defects import Defect, blocking, parse_defects

LOG = """\
# Defects

Some text.

### D-01 Huge ID ends in a traceback
- severity: crash
- status: open
- found: pre-existing
- repro: tq done 99999999999999999999
- expected: There is no task #99999999999999999999.
- actual: OverflowError traceback
- scenario: QA-031

### D-02 Deferred crash
- severity: crash
- status: open
- found: abc1234
- repro: tq x
- expected: a
- actual: b
- scenario: QA-032
- deferred: B-18

### D-03 Fixed crash
- severity: crash
- status: verified
- found: abc1234
- repro: tq y
- expected: a
- actual: b
- scenario: QA-033
- fixed-in: some-change

### D-04 Rough edge
- severity: rough
- status: open
- found: abc1234
- repro: tq z
- expected: a
- actual: b
- scenario: QA-034
"""


def test_defects_are_parsed_with_their_fields() -> None:
    defects = parse_defects(LOG)
    assert [d.id for d in defects] == ["D-01", "D-02", "D-03", "D-04"]
    first = defects[0]
    assert first.title == "Huge ID ends in a traceback"
    assert (first.severity, first.status, first.scenario) == ("crash", "open", "QA-031")
    assert first.fields["repro"] == "tq done 99999999999999999999"
    assert defects[1].fields["deferred"] == "B-18"


def test_only_an_open_crash_defect_that_is_not_deferred_blocks() -> None:
    assert [d.id for d in blocking(parse_defects(LOG))] == ["D-01"]


def test_a_defect_without_a_severity_is_never_silently_ignored() -> None:
    (defect,) = parse_defects("### D-09 Odd\n- status: open\n")
    assert isinstance(defect, Defect)
    assert defect.severity == ""
    assert blocking([defect]) == [defect]


def test_an_empty_log_has_no_defects() -> None:
    assert parse_defects("# Defects\n\nNone yet.\n") == []
    assert blocking([]) == []
