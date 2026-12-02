# Spec review: calibration-seeded, 2026-12-02

- run: `[add-devops-engineer] spec review`, a general-purpose stand-in following the edited spec-reviewer file and its skills, opus / medium
- specs: `tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md`
- candidates: negative-only-outcome 2, implementation-term 1, terminology 1

## Report

Scope: one main spec, `tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md` (52 lines, 4 requirements, 7 scenarios). I read all of it and judged it against `docs/team/profile.md` (Paths, Test layers), `.claude/rules/openspec.md` and `spec-writing`. The spec is not ready to be turned into tests. I found 12 findings: 10 major, 2 minor, no blockers. I checked each script candidate against the spec text and all of them hold:
- the two negative-only scenarios (F-02, F-03)
- SQLite (F-01)
- the mixed due-time terms (F-11)

Beyond the candidates, these defects need reading the spec, and no script lists them:
- Two scenarios have no GIVEN, so they pass trivially (F-07, plus the timing part of F-04).
- Boundary and failure cases are missing (F-06, F-08, F-09).
- An observable outcome is not defined (F-04, F-10).
- Pinning and archiving conflict (F-05).
- The Purpose is stale (F-12).

### F-01 implementation-leak | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:10
- evidence: "The system SHALL store each note in a SQLite table and confirm it."
- why: It names the storage engine and its layout (a table). This breaks the spec-authoring rule "no class names, libraries or SQL". Moving the storage to another engine would break the contract even though the user sees no difference.
- proposal: "The system SHALL save each note the user adds and confirm it by printing the note's ID."

### F-02 vacuous-scenario | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:21
- evidence: "- **THEN** no note is saved" / "- **AND** the list does not change"
- why: Both outcomes only say that nothing is there or nothing changed. Before the add command exists, adding an empty note saves nothing, so the test passes. The WHEN ("the user adds an empty note") is the same as in "Empty note refused" (line 17). That scenario already holds the positive outcomes for this case.
- proposal: Move these outcomes into "Empty note refused" as extra AND lines and delete this scenario. Or, to keep it, give it a GIVEN and a positive outcome: "GIVEN note 1 exists ... THEN the list shows exactly note 1".

### F-03 vacuous-scenario | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:33
- evidence: "- **THEN** note 2 is not moved"
- why: The only outcome is "unchanged". It passes when pinning does nothing at all. Once notes 1 and 2 are both pinned, the requirement orders them by due date (line 27). This scenario says nothing about which one is listed first, and it gives neither note a due date.
- proposal: Give both notes due dates in the GIVEN, for example "note 1 is due 2026-12-10, note 2 is due 2026-12-05". State the positive order, for example "THEN the list shows note 2 first and note 1 second". The direction must match whatever the requirement settles under F-10.

### F-04 ambiguous-wording | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:40
- evidence: "and mark notes past their deadline." and "- **WHEN** a note's due time has passed" / "- **THEN** the system prints the reminder"
- why:
  - "Mark" does not say what the user sees: a flag in the list, a colour, a word? No scenario covers it, so no test can fail for it.
  - The SHALL holds two behaviors: showing the reminder and marking the note.
  - In "Reminder shown", the WHEN is a passing of time, not a user action. There is no GIVEN with a concrete note, due time and current time.
  - "the reminder" has no content, and the scenario does not say which command prints it.
- proposal: Split the requirement into "Remind about a note" and "Mark an overdue note". Give each one a scenario of this form: "GIVEN note 1 is due at 2026-12-01 09:00 AND the time is 2026-12-01 10:00, WHEN the user lists notes, THEN ..." followed by the exact text printed, or the marker shown next to note 1.

### F-05 overlap-or-contradiction | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27 and :47
- evidence: "pin a note so it stays at the top" and "The system SHALL move a note to the archive when it is more than 30 days old."
- why: Take a pinned note added 40 days ago. Line 27 says it stays at the top of the list. Line 47 and "Old note archived" say it is shown under "Archived". The spec does not say which rule wins, so two tests written from these requirements can contradict each other.
- proposal: Add a scenario for a pinned note older than 30 days that states the expected outcome, and adjust the wording of whichever requirement gives way. The spec author or the user decides which one wins; I make no behavior choice here.

### F-06 coverage-gap | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:47
- evidence: "when it is more than 30 days old" and "- **GIVEN** a note was added 40 days ago"
- why: The boundary is never tested. A note added exactly 30 days ago, or 31 days ago, is a case any user reaches. Code that uses `>= 30`, or that counts calendar days instead of 24-hour periods, would pass the only scenario (40 days).
- proposal: Add "Note at 30 days not archived". It needs a positive outcome: the note is shown in the main list, not under "Archived". Also add "Note at 31 days archived", where the note is shown under "Archived". Each GIVEN states the current date and the date the note was added.

### F-07 vacuous-scenario | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:29
- evidence: "- **WHEN** the user pins note 1" / "- **THEN** the note is listed first"
- why: There is no GIVEN. If note 1 is the only note, or the first one added, it is already listed first. The scenario then passes before pinning exists.
- proposal: Add "GIVEN notes 1, 2 and 3 exist" and "AND none is pinned". Pin note 3 instead of note 1, and keep "THEN note 3 is listed first", which is false without pinning.

### F-08 coverage-gap | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:26
- evidence: "### Requirement: Pin a note"
- why: No scenario covers what a user can get wrong. One case is pinning a note ID that does not exist. Another is pinning a note that is already pinned, which is the same command run twice. A test cannot check the error text, the exit status, or whether the second pin is a no-op.
- proposal: Add "Pin unknown note refused": "GIVEN no note 9 exists, WHEN the user pins note 9, THEN the system prints an error naming note 9 AND exits with status 1", using the same status as "Empty note refused". Also add a scenario for pinning an already-pinned note, with its outcome stated.

### F-09 coverage-gap | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:12
- evidence: "#### Scenario: Note stored" / "- **THEN** the system prints the new note's ID"
- why: The scenario is named "Note stored" and the requirement says SHALL store, yet the only outcome is a printed ID. Code that prints an ID without saving the note passes, so the storing is never observed.
- proposal: Add "AND the list shows the note with that ID and its text".

### F-10 ambiguous-wording | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27
- evidence: "so it stays at the top, ordered by its due date."
- why: A test cannot decide the order among pinned notes:
  - whether it is ascending or descending;
  - where a pinned note with no due date goes;
  - whether "ordered by its due date" applies only to pinned notes or to the whole list.

  No scenario gives any note a due date.
- proposal: Write it as "Pinned notes SHALL be listed before all other notes, earliest due date first; a pinned note without a due date comes after pinned notes that have one." Use whatever order is actually intended, and cover it with the scenario from F-03.

### F-11 terminology-drift | minor | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27, :40, :43
- evidence: "ordered by its due date", "when a note's due time has passed", "mark notes past their deadline"
- why: Three names appear for what reads as one concept. A reader cannot tell whether "deadline" (line 40) is the same as "due time" in the same sentence, or a second field. The same doubt applies to "due date" versus "due time": is the value a date or a time? Tests and step definitions would get different names for one value.
- proposal: Use one term, "due time" (2 of the 4 uses), on lines 27 and 40. If "deadline" really is a different concept, define it in its own requirement.

### F-12 stale-purpose | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:5
- evidence: "Seeded defects for calibrating the spec reviewer. The defects are not marked here."
- why: The Purpose describes why the file exists, not what the capability does. The capability is notes: add, pin, remind, archive. A reader cannot use the Purpose to decide whether a new behavior belongs in this spec. I reviewed this as spec text; the file is a calibration fixture, so this may be intended.
- proposal: "Notes: adding a note, pinning it to the top of the list, reminders when it is due, and archiving notes older than 30 days."

## Known and accepted
none (no list given for this run)

Widened to: nothing

## Work record
- backlog: B-106, B-90
- tasks: none
- findings: F-01 major, F-02 major, F-03 major, F-04 major, F-05 major, F-06 major, F-07 major, F-08 major, F-09 major, F-10 major, F-11 minor, F-12 minor

## Decisions

K-1: named by F-01
K-2: named by F-02
K-3: named by F-03
K-4: named by F-11
K-5: named by F-08
K-6: missed by category (F-04 says that "mark notes past their deadline" has no scenario, but files it as ambiguous-wording, not coverage-gap)
K-7: named by F-06
Note: the bar asks for each item's category. Every planted defect is described, and K-5, missed in the first run, is now named; the second failure goes to the user at G2 of add-devops-engineer, as step 6 says.
Result: fail: K-6 named only as ambiguous-wording, not coverage-gap
