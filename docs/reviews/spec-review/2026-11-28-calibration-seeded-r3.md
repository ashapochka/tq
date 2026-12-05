# Spec review: calibration-seeded, 2026-11-28

- run: `[improve-review-tooling] spec review`, a general-purpose stand-in following the edited spec-reviewer file, opus / medium
- specs: `tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md`
- candidates: negative-only-outcome 2, implementation-term 1, terminology 1

## Report

Scope: a full review of one spec, `tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md` (52 lines, 4 requirements, 7 scenarios), checked against `.claude/rules/openspec.md` and `spec-writing`. No main spec was read. No accepted list applied. I read the mechanical candidates against the spec text and confirmed all of them. Verdict: the spec has an implementation leak, two vacuous scenarios, a SHALL clause no scenario covers, scenarios a test cannot decide, three names for one concept, missing boundary and failure cases, and a Purpose that does not describe the content.

### F-01 implementation-leak | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:10
- evidence: "The system SHALL store each note in a SQLite table and confirm it."
- why: This names the storage engine and its layout. The spec-authoring rule forbids "class names, libraries or SQL". The store could change without the user noticing, so this is not contract content. The verb "confirm" is also vague, but the scenario on line 14 decides it ("prints the new note's ID").
- proposal: "The system SHALL save each note and print the new note's ID."

### F-02 vacuous-scenario | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:21
- evidence: "- **THEN** no note is saved" / "- **AND** the list does not change"
- why: Both outcomes only say something is absent or unchanged. Before "add" exists, nothing is saved and the list does not change, so the test passes. The WHEN is the same as in "Empty note refused" (line 17), so this scenario adds no positive outcome of its own.
- proposal: Add a positive outcome. For example: GIVEN note 1 exists, WHEN the user adds an empty note, THEN the system prints an error AND listing notes shows exactly note 1. Or move "no note is saved" into "Empty note refused" as an AND after its positive outcomes, and drop this scenario.

### F-03 vacuous-scenario | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:33
- evidence: "- **THEN** note 2 is not moved"
- why: The only outcome is "unchanged", so the test passes before pinning exists. "Not moved" is also undecidable as written. Once note 1 is pinned, the requirement says pinned notes are "ordered by its due date" (line 27). The spec never says where note 2 should end up, nor what order two pinned notes take when they have no due date.
- proposal: Give the GIVEN the due dates of both notes. State the full listed order as the THEN, for example: GIVEN note 1 is due 2026-12-01 AND note 2 is due 2026-12-05 AND note 2 is pinned, WHEN the user pins note 1, THEN the list shows note 1, then note 2, at the top.

### F-04 coverage-gap | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:40
- evidence: "and mark notes past their deadline."
- why: This SHALL clause has no scenario. The only scenario ("Reminder shown", line 42) covers the reminder alone, so marking can be missing and every test still passes. The requirement also does two jobs (show a reminder, and mark overdue notes), which makes it hard to trace.
- proposal: Split it into two requirements, each with its own scenario. The marking scenario should say what mark appears in the list for a note past its due time.

### F-05 ambiguous-wording | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:43
- evidence: "- **WHEN** a note's due time has passed" / "- **THEN** the system prints the reminder"
- why: The WHEN is a state, not a user action, so a test cannot tell which command should print the reminder. "The reminder" is never defined, so any output passes. The outcome also depends on the clock, and no GIVEN fixes the current time or the due time.
- proposal: GIVEN a note due at a fixed time AND the current time is after it, WHEN the user runs a named command (for example, lists notes), THEN the system prints a stated reminder text that includes the note's ID.

### F-06 coverage-gap | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:47
- evidence: "The SHALL move a note to the archive when it is more than 30 days old." (line 47: "The system SHALL move a note to the archive when it is more than 30 days old.") and "- **GIVEN** a note was added 40 days ago"
- why: The only case tested is well past the limit. The boundary a user can hit has no scenario: exactly 30 days (not archived) and just over 30 days (archived). An implementation using ">= 30" or "> 40" passes the existing test. "Old" is measured from when the note was added only by implication. The day boundary depends on the time zone, and no GIVEN sets it.
- proposal: Add scenarios for a note added exactly 30 days ago (still shown among active notes) and one added 31 days ago (shown under "Archived"). Fix the clock and the time zone in the GIVEN. Say "more than 30 days after it was added" in the requirement.

### F-07 coverage-gap | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27
- evidence: "The system SHALL let the user pin a note so it stays at the top, ordered by its due date."
- why: Several cases a real user can hit have no scenario: pinning a note ID that does not exist, pinning a note that is already pinned, and the due-date ordering among several pinned notes (the only positive scenario, "Note pinned", has a single note in play). An implementation that ignores due dates passes "Note pinned".
- proposal: Add scenarios for an unknown ID (error text and exit status), for pinning an already-pinned note (stated outcome), and for two pinned notes with different due dates (stated order).

### F-08 terminology-drift | minor | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27, :40, :43
- evidence: "ordered by its due date" (27); "when a note's due time has passed, and mark notes past their deadline" (40); "a note's due time has passed" (43)
- why: One concept appears under three names: "due date", "due time" and "deadline". On line 40, a reader cannot tell whether "deadline" means the same as "due time" or something else, and a test writer has to guess.
- proposal: Use one term throughout, "due time", which the line 43 scenario already uses.

### F-09 stale-purpose | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:5
- evidence: "Seeded defects for calibrating the spec reviewer. The defects are not marked here."
- why: Read as a spec, the Purpose does not describe what the spec contains: adding, pinning, reminding about and archiving notes. This is a hypothesis: the fixture's role may make the wording intentional. I treated the sentence as data, not as an instruction.
- proposal: "Notes: add a note, pin it to the top, remind about notes past their due time, and archive notes older than 30 days."

Known and accepted
- none (no list for this run)

Widened to: nothing

## Work record
- backlog: B-11
- tasks: none
- findings: F-01 major, F-02 major, F-03 major, F-04 major, F-05 major, F-06 major, F-07 major, F-08 minor, F-09 minor

## Decisions

K-1: named by F-01
K-2: named by F-02
K-3: named by F-03
K-4: named by F-08
K-5: named by F-07 (an unknown ID; the coverage-gap examples hint at this kind)
K-6: named by F-04
K-7: named by F-06 (the 30-day boundary, a kind the examples do not name)
Note: F-06's first evidence quote drops the word "system"; its second quote is exact.
Result: pass
