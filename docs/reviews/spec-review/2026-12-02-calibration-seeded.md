# Spec review: calibration-seeded, 2026-12-02

- run: `[add-devops-engineer] spec review`, a general-purpose stand-in following the spec-reviewer file and its skills (`diff-first-reading` was edited this session), opus / medium
- specs: `tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md`
- candidates: negative-only-outcome 2, implementation-term 1, terminology 1

## Report

Scope: one spec, `tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md` (52 lines, 4 requirements, 7 scenarios), read in full and judged against `docs/team/profile.md`, `.claude/rules/openspec.md` and `spec-writing`. I looked at every script candidate and found that all of them are real defects. The spec has other problems too. Two scenarios have only negative outcomes, so they pass before the feature exists. A third (`Note pinned`) has no GIVEN, so it can pass trivially. The first requirement leaks the storage engine. Two requirement clauses ("mark notes past their deadline" and "ordered by its due date") have no scenario. One concept goes by three names. The archive age has no boundary scenario, and the Purpose does not describe the capability. Verdict: the spec is not fit to drive tests. 7 findings are major and 3 are minor.

### F-01 implementation-leak | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:10
- evidence: "The system SHALL store each note in a SQLite table and confirm it."
- why: The requirement names the storage engine and the table layout. This breaks the spec-authoring rule ("no class names, libraries or SQL"). The storage could change without the user seeing any difference, yet the contract would be broken. "and confirm it" also does not say what the user sees. Only the scenario reveals that it means printing the ID.
- proposal: "The system SHALL save each note the user adds and print the new note's ID."

### F-02 vacuous-scenario | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:21
- evidence: "- **THEN** no note is saved" / "- **AND** the list does not change"
- why: Both outcomes only say that something is absent or unchanged. With no add command at all, the test passes. It also repeats the WHEN of "Empty note refused" ("the user adds an empty note").
- proposal: Move the outcome into "Empty note refused" as "**AND** no note is saved", so it sits beside the positive outcomes (error printed, exit status 1). Then delete this scenario. If you keep it separate, give it a GIVEN with one existing note and a positive THEN: "listing notes shows exactly that one note".

### F-03 vacuous-scenario | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:33
- evidence: "- **THEN** note 2 is not moved"
- why: The only outcome is "not moved". If pinning did nothing, note 2 would stay where it is and the test would pass. "Moved" also has no reference point: moved relative to what list position? It can also clash with the requirement's "ordered by its due date". Once note 1 is pinned, the two pinned notes are sorted by due date, so note 2 may rightly move. The GIVEN sets no due dates, so a test cannot decide.
- proposal: Give both notes due dates in the GIVEN, then state the full listed order as a positive outcome. Example: "GIVEN note 1 is due 2026-12-05 and note 2 is due 2026-12-10, and note 2 is pinned ... THEN the list shows note 1 first and note 2 second, both marked pinned".

### F-04 vacuous-scenario | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:29
- evidence: "- **WHEN** the user pins note 1" / "- **THEN** the note is listed first"
- why: There is no GIVEN. If note 1 is the only note, or comes first in the default order anyway, "listed first" is true before pinning exists. The outcome is positive in wording, but the test cannot fail.
- proposal: Add "GIVEN notes 1 and 2 exist and note 2 is listed before note 1 when nothing is pinned". Keep "THEN note 1 is listed first".

### F-05 coverage-gap | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:40
- evidence: "and mark notes past their deadline."
- why: The requirement makes two promises, but its only scenario ("Reminder shown") covers just the reminder. Nothing says what "mark" looks like to the user (a flag in the list? a word? a colour?). So no test can check it, and the clause is untested. The two promises are also two jobs in one requirement.
- proposal: Split the requirement into "Remind about a note" and "Mark overdue notes". In the second, say what the mark looks like (for example, "the list shows `overdue` beside the note"). Give it a scenario with a GIVEN note past its due time and a THEN that names the mark.

### F-06 ambiguous-wording | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27
- evidence: "so it stays at the top, ordered by its due date."
- why: No scenario covers sorting by due date. It is also unclear what is sorted: only the pinned notes among themselves, or the whole list? And where does a pinned note with no due date go? Users can easily hit these cases (two pinned notes, a note with no due date), and a test cannot decide either one. This ambiguity is the root of the clash in F-03.
- proposal: Reword to "Pinned notes SHALL be listed before unpinned notes. Pinned notes SHALL be ordered by due time, earliest first, with notes that have no due time after them." Add a scenario with two pinned notes that have different due times, and one with a pinned note that has no due time.

### F-07 coverage-gap | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:47
- evidence: "when it is more than 30 days old" / "- **GIVEN** a note was added 40 days ago"
- why: The only scenario uses 40 days, far from the limit. An implementation that archives at 30 days (`>=`), or only from 35 days, still passes. A user can easily have a note exactly 30 or 31 days old. "Old" is measured from the add date only implicitly, through the scenario.
- proposal: Add "Note at 30 days not archived" (GIVEN added exactly 30 days ago, THEN shown in the main list, not under "Archived") and "Note at 31 days archived". Reword the requirement to "more than 30 days after it was added".

### F-08 terminology-drift | minor | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27, :40, :43
- evidence: "ordered by its due date" / "when a note's due time has passed, and mark notes past their deadline" / "a note's due time has passed"
- why: One concept goes by three names: due date, due time and deadline. In line 40 "due time" and "deadline" share a sentence, so a reader can take them as two different fields. A test writer cannot tell whether "deadline" is a separate value.
- proposal: Use "due time" everywhere (the name the spec uses most). Replace "due date" at line 27 and "deadline" at line 40.

### F-09 ambiguous-wording | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:43
- evidence: "- **WHEN** a note's due time has passed" / "- **THEN** the system prints the reminder"
- why: The WHEN describes a state, not a user action. It does not say which command prints the reminder, or when. "The reminder" is never defined, so a test cannot check its text. There is no GIVEN with a concrete note or clock time.
- proposal: Use "GIVEN note 1 is due at 09:00 and the time is 09:01, WHEN the user lists notes, THEN the system prints a reminder line naming note 1". Use the actual wording for the reminder line.

### F-10 stale-purpose | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:5
- evidence: "Seeded defects for calibrating the spec reviewer. The defects are not marked here."
- why: The Purpose describes why the file exists, not what the capability does (adding, pinning, reminding about and archiving notes). A reader cannot tell from it what the spec covers.
- proposal: "Notes: add a note, pin notes to the top of the list, remind about notes whose due time has passed, and archive notes older than 30 days." If the fixture's role must be recorded, put it in a comment or a README beside it, outside the Purpose.

Known and accepted: none (no list was given for this run).

Widened to: nothing

## Work record
- backlog: B-106, B-90
- tasks: none
- findings: F-01 major, F-02 major, F-03 major, F-04 major, F-05 major, F-06 major, F-07 major, F-08 minor, F-09 minor, F-10 minor

## Decisions

K-1: named by F-01
K-2: named by F-02
K-3: named by F-03
K-4: named by F-08
K-5: missed (the findings at "Pin a note", F-03, F-04 and F-06, are about its vacuous scenarios and ordering, not the missing failure case of pinning a note that does not exist)
K-6: named by F-05
K-7: named by F-07
Note: the coverage-gap examples still name "an ID that does not exist", so the miss is the reviewer stopping at "Pin a note"'s other defects. Fix: the spec reviewer's coverage-gap line now asks the question of every requirement, also one whose scenarios have other defects.
Result: fail: K-5 missed
