# Spec review: tidy-test-support, 2026-11-30
- run: `[tidy-test-support] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/tidy-test-support/specs/failure-reporting/spec.md`, `openspec/specs/failure-reporting/spec.md`
- candidates: negative-only-outcome 0 lines, implementation-term 6 lines, terminology 0 lines, sizes 1 line, archives-since-last-review 1 line
## Report

I reviewed the delta in full, and the main spec: its Purpose, every requirement heading,
and the old text of "A data location under /mnt is refused" to compare with. The only
change is in the six scenarios' GIVEN lines: "under `/mnt/c`" becomes "under `/mnt`". The
requirement text and the scenario names stay the same, and no scenario was dropped. The
change fixes an inconsistency: the GIVEN lines now use the requirement's own words.

The delta is sound. Every scenario still has a positive, observable outcome. The Purpose
still describes the spec. The delta adds no overlap with the neighbouring requirements. I
found one minor point about wording at the boundary. Nothing blocks writing the tests.

The implementation-term candidates are dismissed: `XDG_DATA_HOME` and `tq: ` are both
visible to the user.

### F-01 ambiguous-wording | minor | confidence medium
- where: openspec/changes/tidy-test-support/specs/failure-reporting/spec.md:4 (and the GIVEN lines 7, 15, 22, 29, 36, 43)
- evidence: "the system SHALL refuse a data location under `/mnt` (where WSL mounts Windows drives)"
- why: A test cannot tell from "under `/mnt`" whether `/mnt` itself is refused, or a sibling
  such as `/mnt2/data`. The code (`src/tq/storage/paths.py:118`) refuses "`/mnt` or inside
  it", but the contract does not say so; with the generic GIVEN lines, the contract's words
  are the only thing that defines the set of refused paths.
- proposal: "a data location that is `/mnt` or inside it (where WSL mounts Windows drives)";
  a new scenario is optional.

Dismissed: terminology drift between the scenario names ("on a Windows mount") and the
GIVENs: the requirement defines `/mnt` as the Windows-mount location, and the names are the
traceability key.

Known and accepted: the list has no entries yet.

Seen in passing (test reviewer): the "nothing is created at that location" lines cannot fail
with a root-owned location; the design accepts this for safety (D1, B-96), and the standard
error outcomes still give each scenario a check that can fail.

## Work record
- backlog: B-96
- tasks: none
- findings: F-01 minor

## Decisions
F-01: accepted, fixed in tidy-test-support (the requirement says "a data location that is `/mnt` or inside it").
