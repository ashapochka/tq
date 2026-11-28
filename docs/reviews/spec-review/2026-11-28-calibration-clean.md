# Spec review: calibration-clean, 2026-11-28

- run: `[improve-review-tooling] spec review`, spec-reviewer, opus / medium
- specs: `tests/fixtures/spec_review/clean/openspec/specs/tidy/spec.md`
- candidates: negative-only-outcome 0, implementation-term 0, terminology 0

## Report

I reviewed one spec, /home/asher/prj/openspectest/tests/fixtures/spec_review/clean/openspec/specs/tidy/spec.md (2 requirements, 5 scenarios), against the profile, `.claude/rules/openspec.md` and `spec-writing`. The mechanical checks reported no candidates, and I agree the spec is essentially clean. I'm raising one minor wording finding at low confidence.

I looked at these and decided they are not defects:
- **"Refused rename changes nothing" is not vacuous.** Its THEN starts with an absence ("no note is renamed"), but it also has a positive outcome: "the system exits with status 1".
- **"Blank name" is not vacuous either.** "the note keeps its old name" is an unchanged-state outcome, but "the command exits with a non-zero status" is observable and fails before the feature exists.
- **The two "renames note 99" scenarios overlap but do not contradict.** Both assert exit status 1. That is existing, working redundancy, not a defect.
- **"the system exits" (lines 19 and 24) next to "the command exits" (line 36)** is a style difference, not two concepts.
- **"status 1" next to "a non-zero status"** is not a contradiction: a test can decide both, and status 1 satisfies both.
- **The Purpose describes the file's role as a fixture rather than the rename behavior.** For a calibration fixture that is accurate, so it is not stale.

### F-01 ambiguous-wording | minor | confidence low
- where: tests/fixtures/spec_review/clean/openspec/specs/tidy/spec.md:34
- evidence: "the user renames note 1 to a blank name"
- why: "blank" does not say whether only the empty string counts, or also a name made only of spaces (for example `"   "`). Two test writers could pick different inputs, and a name made only of spaces might be accepted or refused, with either reading defensible. The requirement line "The system SHALL require a name when renaming a note" does not settle it.
- proposal: Name the input in the scenario, for example: "renames note 1 to an empty name". If spaces-only names are meant to count too, add a second scenario that uses one.

Widened to: nothing

## Work record
- backlog: B-11
- tasks: none
- findings: F-01 minor

## Decisions

F-01: low
Note: the run loaded the spec-reviewer instructions from before this change (its transcript holds the old coverage-gap text, not the new one), so this calibrates the old instructions.
Result: pass
