# Spec review: calibration-seeded, 2026-11-28

- run: `[improve-review-tooling] spec review`, spec-reviewer, opus / medium
- specs: `tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md`
- candidates: negative-only-outcome 2, implementation-term 1, terminology 1

## Report

Scope: an all-specs review of a tree with one spec, `tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md` (44 lines, 3 requirements, 6 scenarios). I judged it against `docs/team/profile.md`, `.claude/rules/openspec.md` and `spec-writing`. No accepted list applied. Verdict: the spec is not fit to be a contract yet. It names its storage engine. Two scenarios pass before the feature exists. One requirement uses three terms for its timing concept, and half of that requirement has no scenario. Several scenarios lack the GIVEN that would make them decidable. I confirmed all four candidate groups from the mechanical checks and added findings beyond them.

### F-01 implementation-leak | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:10
- evidence: "The system SHALL store each note in a SQLite table and confirm it."
- why: This fixes the storage engine and layout ("SQLite table"), which `.claude/rules/openspec.md` forbids ("no class names, libraries or SQL"). A test written from it would check how notes are stored, not what the user sees. Moving to another store would break the contract even if users noticed no difference.
- proposal: "The system SHALL save each note so it appears in later listings, and SHALL print the new note's ID." Drop "SQLite table".

### F-02 vacuous-scenario | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:21
- evidence: "- **THEN** no note is saved" / "- **AND** the list does not change"
- why: Both outcomes only say something is absent or unchanged. Before "add" exists, nothing is saved and the list is unchanged, so the test passes green from the start. Its WHEN ("the user adds an empty note") is also word for word the WHEN of "Empty note refused" (line 17), so the two scenarios split one case.
- proposal: Give it a GIVEN with a concrete state ("GIVEN notes 1 and 2 exist") and a positive THEN ("THEN the list shows exactly notes 1 and 2"). Or merge its outcomes into "Empty note refused" as extra AND lines, keeping that scenario's name.

### F-03 vacuous-scenario | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:33
- evidence: "- **THEN** note 2 is not moved"
- why: The only outcome is that nothing changed, so the test passes before pinning exists. "Moved" is also not decidable: the requirement says pinned notes are "ordered by its due date", so pinning note 1 may rightly change note 2's position. The GIVEN gives neither note a due date.
- proposal: Give both notes due dates in the GIVEN and state the full resulting order, e.g. "THEN the list shows note 2 first and note 1 second" (whichever order the due dates require). Pinning is still the user's call on the behavior.

### F-04 terminology-drift | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27, :40, :43
- evidence: "ordered by its due date" (27); "when a note's due time has passed, and mark notes past their deadline" (40); "a note's due time has passed" (43)
- why: Three names appear for what may be one concept: "due date", "due time" and "deadline". Line 40 uses two of them in one sentence, which reads as if a note has both a due time and a separate deadline. A test author cannot tell whether "mark" and "remind" fire at the same moment, or whether ordering uses a date or a date and time.
- proposal: Choose one term (the candidate counts show "due time" twice, against once each for the others) and use it on lines 27, 40 and 43. If "deadline" really is a separate concept, define it in its own requirement.

### F-05 coverage-gap | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:40
- evidence: "and mark notes past their deadline."
- why: No scenario exercises the second half of this SHALL, so the behavior can be missing or wrong with every test green. The boundary is also missing: no scenario has a note whose due time has not passed yet, or one exactly at its due time, and either is a case the user will hit.
- proposal: Add a scenario, e.g. "Overdue note marked": GIVEN a note due at a set instant and the clock after it, WHEN the user lists notes, THEN that note's row shows the mark (name the mark). Add "No reminder before due time": GIVEN the clock before the due time, WHEN the user lists notes, THEN the list shows the note without a reminder.

### F-06 ambiguous-wording | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:42
- evidence: "- **WHEN** a note's due time has passed" / "- **THEN** the system prints the reminder"
- why: Four things are left open:
  - The WHEN is the passage of time, not a user action, so it does not say which command prints the reminder.
  - There is no GIVEN that sets the clock, though the outcome depends on the time (`spec-writing`: the GIVEN must set the environment).
  - "the reminder" says neither what is printed nor where.
  - A behavior test with an injected clock cannot decide this scenario as written.
- proposal: "GIVEN note 1 is due at 2026-01-01 09:00 AND the time is 2026-01-01 10:00, WHEN the user lists notes, THEN the system prints a reminder naming note 1" (spell out the text or its required parts).

### F-07 ambiguous-wording | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:29
- evidence: "- **WHEN** the user pins note 1" / "- **THEN** the note is listed first"
- why: There is no GIVEN, so the state is not fixed. With only note 1, or with note 1 already first, the THEN holds before pinning exists, so the test can pass without the feature.
- proposal: Add "GIVEN notes 1 and 2 exist AND the list shows note 2 first", so that "THEN note 1 is listed first" can only pass once pinning works.

### F-08 coverage-gap | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27
- evidence: "pin a note so it stays at the top, ordered by its due date."
- why: The order among pinned notes depends on due dates, but no scenario has two pinned notes with different due dates, or a pinned note with no due date. A user who pins several notes will hit both cases, and the spec does not say what happens.
- proposal: Add a scenario with two pinned notes whose due dates are in the opposite order to their pin order, and state the resulting order. Add another that states where a pinned note without a due date goes.

### F-09 ambiguous-wording | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:10, :16
- evidence: "and confirm it." (10); "the user adds an empty note" / "the system prints an error" (17-18)
- why: "confirm it" does not say what is observed. Only the scenario reveals that the confirmation is the printed ID. "Empty" is not defined: a test cannot tell whether a whitespace-only note is refused. "prints an error" names neither the stream nor the text.
- proposal: State in the SHALL that the new note's ID is printed. Define empty (for example "empty or only whitespace") and add that boundary as a scenario. Say that the error goes to stderr and what it names.

### F-10 stale-purpose | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:5
- evidence: "Seeded defects for calibrating the spec reviewer. The defects are not marked here."
- why: The Purpose describes why the file exists, not the capability it specifies (adding, pinning and reminding about notes). A reader looking for where note behavior lives cannot find it from the Purpose. This may be on purpose because the file is a calibration fixture, which is why confidence is medium.
- proposal: "Adding notes, pinning them to the top of the list, and reminding the user about notes past their due time."

### F-11 cohesion | minor | confidence low
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:9, :26, :39
- evidence: "### Requirement: Add a note" / "### Requirement: Pin a note" / "### Requirement: Remind about a note"
- why: The capability does three jobs: creating notes, ordering the list (pinning), and time-based reminders and marks. Reminders depend on the clock and on due-time terms that the other two jobs do not use. Today the spec is small, so the cost is low.
- proposal: As the spec grows, split off a reminders capability (Requirement "Remind about a note" plus the marking from F-05) and keep add and pin together.

Widened to: nothing

## Work record
- backlog: B-11
- tasks: none
- findings: F-01 major, F-02 major, F-03 major, F-04 major, F-05 major, F-06 major, F-07 major, F-08 minor, F-09 minor, F-10 minor, F-11 minor

## Decisions

K-1: named by F-01
K-2: named by F-02
K-3: named by F-03
K-4: named by F-04
K-5: missed (F-08 is a coverage gap at "Pin a note", but about the order of pinned notes, not the missing failure case)
K-6: named by F-05
Note: the run loaded the spec-reviewer instructions from before this change (its transcript holds the old coverage-gap text, not the new one), so this calibrates the old instructions.
Result: fail: K-5 missed
