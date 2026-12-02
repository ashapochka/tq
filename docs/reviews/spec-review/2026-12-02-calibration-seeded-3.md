# Spec review: calibration-seeded, 2026-12-02

- run: `[add-devops-engineer] spec review`, a general-purpose stand-in following the edited spec-reviewer file and its skills, opus / medium
- specs: `tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md`
- candidates: negative-only-outcome 2, implementation-term 1, terminology 1

## Report

## Spec review: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md

I read the whole spec (52 lines, 4 requirements, 7 scenarios) and judged it against the profile, `.claude/rules/openspec.md` and `spec-writing`. I checked every script candidate against the spec text, and all of them hold up. The spec is not ready to become tests. Two scenarios pass before the feature exists, one requirement names its storage engine, one SHALL clause has no scenario, and none of the four requirements tests its failure or boundary case. The reminder and pin scenarios also depend on time and due values that their GIVEN steps never set. There are 12 findings: 9 major and 3 minor.

### F-01 vacuous-scenario | major | confidence high
- where: openspec/specs/demo/spec.md:21
- evidence: "- **THEN** no note is saved" / "- **AND** the list does not change"
- why: Both outcomes only say that nothing happened. With no add command at all, nothing is saved and the list does not change, so the test passes before the feature exists. Its WHEN ("the user adds an empty note") is the same as in "Empty note refused" (line 17), so this scenario only works as an extra check on that one.
- proposal: Give it a concrete state and an outcome you can see, for example: "GIVEN the list holds one note 'milk' / WHEN the user adds an empty note / THEN the system prints an error / AND listing notes shows exactly one note, 'milk'". Another option is to move "AND listing notes shows only the notes that existed before" into "Empty note refused" and drop this scenario.

### F-02 vacuous-scenario | major | confidence high
- where: openspec/specs/demo/spec.md:33
- evidence: "- **THEN** note 2 is not moved"
- why: The only outcome is that nothing changed, and it does not say where note 2 should be, so a pin command that does nothing passes. The requirement orders pinned notes "by its due date" (line 27), but the GIVEN sets no due dates for notes 1 and 2, so a test cannot work out the expected order.
- proposal: Set due dates in the GIVEN and state the full order. For example: "GIVEN note 1 is due on 2026-01-05 and note 2 is due on 2026-01-03 / AND note 2 is pinned / WHEN the user pins note 1 / THEN the list shows note 2 first and note 1 second".

### F-03 implementation-leak | major | confidence high
- where: openspec/specs/demo/spec.md:10
- evidence: "The system SHALL store each note in a SQLite table and confirm it."
- why: This fixes the storage engine and its layout. The spec-authoring rule bans that ("no class names, libraries or SQL"). Moving to another engine would break the contract even though the user sees no difference. "confirm it" also does not say what the user sees, although the scenario shows that the confirmation is the printed ID.
- proposal: "The system SHALL save each note and print the new note's ID."

### F-04 coverage-gap | major | confidence high
- where: openspec/specs/demo/spec.md:40
- evidence: "and mark notes past their deadline."
- why: This SHALL clause has no scenario. The only scenario, "Reminder shown", covers the reminder. Marking can be missing or wrong and every test still passes.
- proposal: Add a scenario that shows the mark. For example: "GIVEN a note's due time was yesterday / WHEN the user lists notes / THEN that note is shown with the overdue mark <exact mark>".

### F-05 coverage-gap | major | confidence high
- where: openspec/specs/demo/spec.md:26-37
- evidence: "#### Scenario: Note pinned" / "- **WHEN** the user pins note 1"
- why: No scenario covers pinning a note ID that does not exist, something a user can easily type. Pinning a note that is already pinned is not covered either. Neither scenario has a GIVEN that note 1 exists.
- proposal: Add "Pin an unknown note": "GIVEN no note 9 exists / WHEN the user pins note 9 / THEN the system prints an error naming note 9 / AND exits with status 1". Also add a scenario for pinning an already-pinned note, with its observable result.

### F-06 coverage-gap | major | confidence medium
- where: openspec/specs/demo/spec.md:27
- evidence: "so it stays at the top, ordered by its due date."
- why: No scenario ever exercises ordering by due date. "Note pinned" shows one pinned note at the top, and F-02 shows that the scenario with two pinned notes sets no dates. No scenario says where a pinned note without a due date goes, a case a user can hit.
- proposal: Add a scenario with two pinned notes that have different due dates and state the order. Add one with a pinned note that has no due date and state where it is listed.

### F-07 ambiguous-wording | major | confidence high
- where: openspec/specs/demo/spec.md:42-44
- evidence: "- **WHEN** a note's due time has passed" / "- **THEN** the system prints the reminder"
- why: The WHEN describes a state, not a user action, so a test cannot tell which command should print the reminder. "the reminder" has no defined text. The outcome depends on the clock, but no GIVEN sets the current time or the note's due time, so the result holds only by chance on a real machine.
- proposal: "GIVEN the current time is 2026-01-05 10:00 / AND note 1 is due at 2026-01-05 09:00 / WHEN the user lists notes / THEN the system prints <exact reminder text naming note 1>".

### F-08 coverage-gap | major | confidence medium
- where: openspec/specs/demo/spec.md:40
- evidence: "The system SHALL show a reminder when a note's due time has passed"
- why: No scenario covers the boundary: a due time still in the future (no reminder), a due time exactly equal to now, or a note with no due time. Users meet all three all the time, and an implementation that shows a reminder for every note would pass.
- proposal: Add "No reminder before the due time" with a positive outcome (for example, the list shows note 1 with no reminder line). Add a scenario that decides the case where the due time equals now, and one for a note without a due time.

### F-09 coverage-gap | major | confidence high
- where: openspec/specs/demo/spec.md:47-52
- evidence: "when it is more than 30 days old." / "- **GIVEN** a note was added 40 days ago"
- why: The only scenario sits far from the limit. Nothing checks a note exactly 30 days old (not archived under "more than") or 31 days old, so an implementation that archives after 20 days, or after 30 days inclusive, passes.
- proposal: Add "Note at 30 days stays active" (added exactly 30 days ago, shown among active notes, not under "Archived") and "Note at 31 days archived". Each GIVEN should set the current time.

### F-10 ambiguous-wording | minor | confidence medium
- where: openspec/specs/demo/spec.md:40
- evidence: "mark notes past their deadline"
- why: "mark" does not say what the user sees (a symbol, a word, a colour, a separate section), so even a scenario added for F-04 could not decide pass or fail from this wording.
- proposal: Name the observable mark in the requirement, for example: "and show the word 'overdue' next to each note whose due time has passed".

### F-11 terminology-drift | minor | confidence high
- where: openspec/specs/demo/spec.md:27, 40, 43
- evidence: "ordered by its due date" / "a note's due time has passed" / "notes past their deadline"
- why: One concept goes by three names, so a reader cannot tell whether "deadline" and "due date" are the same thing as "due time". This leaves F-04 and F-06 open to more than one reading.
- proposal: Use "due time" throughout, as in lines 40 and 43: "ordered by its due time" and "notes whose due time has passed".

### F-12 stale-purpose | minor | confidence low
- where: openspec/specs/demo/spec.md:5
- evidence: "Seeded defects for calibrating the spec reviewer. The defects are not marked here."
- why: The Purpose describes the file's role as a fixture, not the capability in it (adding, pinning, reminding about and archiving notes). A reader cannot tell from it what the spec covers. This may be deliberate for a calibration fixture.
- proposal: Describe the capability, for example: "Notes: adding a note, pinning notes to the top, reminders for notes whose due time has passed, and archiving notes older than 30 days."

Known and accepted: none for this run.

Widened to: nothing

## Work record
- backlog: B-106, B-90
- tasks: none
- findings: F-01 major, F-02 major, F-03 major, F-04 major, F-05 major, F-06 major, F-07 major, F-08 major, F-09 major, F-10 minor, F-11 minor, F-12 minor

## Decisions

K-1: named by F-03
K-2: named by F-01
K-3: named by F-02
K-4: named by F-11
K-5: named by F-05
K-6: named by F-04
K-7: named by F-09
Note: the run after the user's G2 answer (add-devops-engineer), with the coverage-gap sentence "A SHALL clause with no scenario is a `coverage-gap`, even when its wording is also ambiguous: report both".
Result: pass
