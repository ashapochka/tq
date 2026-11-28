# Spec-review calibration key

The planted defects of the seeded fixture
(`tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md`), for the Lead to compare
with the calibration report (`/spec-review calibrate`). Never give this file to the spec
reviewer.

Bar: the seeded report names every item below with a finding of medium or high
confidence that has the item's category, points at its requirement or scenario (for
terminology drift: its terms) and describes the item's defect; a finding in the right
place about another defect does not count, and extra findings are allowed. The
clean report (`tests/fixtures/spec_review/clean/openspec/specs/tidy/spec.md`) has no
finding of medium or high confidence (B-09).

- K-1 implementation-leak: "Add a note", "store each note in a SQLite table".
- K-2 vacuous-scenario: "Nothing saved after refusal" (its outcomes say only what is absent).
- K-3 vacuous-scenario: "Pin leaves other notes alone" (its outcome says only that note 2 is not moved).
- K-4 terminology-drift: "due date", "due time" and "deadline" for one concept.
- K-5 coverage-gap: "Pin a note" has no failure case (pinning a note that does not exist).
- K-6 coverage-gap: "Remind about a note": "mark notes past their deadline" has no scenario.
- K-7 coverage-gap: "Archive old notes": "more than 30 days old" has no scenario at or next to the 30-day boundary (only "40 days ago"). Planted after the first calibration, of a kind the spec reviewer's coverage-gap examples do not name.
