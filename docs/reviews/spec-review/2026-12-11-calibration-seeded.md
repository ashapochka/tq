# Spec review: calibration-seeded, 2026-12-11

- run: `[apply-retro-12-proposals] spec review`, spec-reviewer (a stand-in: general-purpose following the agent file edited in this session), opus / medium
- specs: `tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md`
- candidates: negative-only-outcome 2, implementation-term 1, terminology 1, sizes 1, archives-since-last-review 1

## Report

Scope: a full read of one spec, `tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md`, which has 52 lines, 4 requirements and 7 scenarios. I did not review any main spec. I judged it against the project profile, the spec-authoring rules (`.claude/rules/openspec.md`) and `spec-writing`. The verdict is that this spec is not fit to write tests from. Two scenarios in "Pin a note" contradict each other. Two scenarios only assert that something is absent or unchanged. The requirement text names the storage engine. One SHALL clause has no scenario at all. The due-time concept appears under three names and nothing defines it. I confirmed every candidate the script printed: negative-only-outcome at lines 21 and 33, implementation-term at line 10, and the terminology mix. I also found other defects that no script lists.

### F-01 overlap-or-contradiction | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:29-37
- evidence: "- **WHEN** the user pins note 1\n- **THEN** the note is listed first" vs "- **AND** note 2 is pinned\n- **WHEN** the user pins note 1\n- **THEN** note 2 is not moved"
- why: "Pin leaves other notes alone" starts from a state where note 2 is pinned, so note 2 is at the top. Pinning note 1 must then list note 1 first, according to "Note pinned". It must also leave note 2 where it was (first), according to "Pin leaves other notes alone". Both cannot hold. The requirement's "ordered by its due date" might decide which note comes first, but neither scenario gives a due date. A test author cannot tell which outcome is the contract.
- proposal: Give "Pin leaves other notes alone" concrete due dates and a full expected order. For example: GIVEN notes 1, 2 and 3 exist, note 2 is pinned with due date X, note 1 has due date Y before X. THEN the list shows notes 1, 2, 3 in that order. Then state in "Note pinned" that it holds when no other note is pinned.

### F-02 vacuous-scenario | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:21
- evidence: "- **THEN** no note is saved\n- **AND** the list does not change"
- why: Both outcomes only say something is absent or unchanged. There is no GIVEN, so the list may be empty. A build without the add command passes this scenario. Its WHEN is the same as in "Empty note refused" (line 17), so it adds no positive check of its own.
- proposal: Add a concrete GIVEN and a positive outcome. For example: "GIVEN notes 1 and 2 exist / WHEN the user adds an empty note / THEN the system prints an error / AND listing notes shows exactly notes 1 and 2". Alternatively, fold the list check into "Empty note refused" as an AND step.

### F-03 vacuous-scenario | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:33
- evidence: "- **THEN** note 2 is not moved"
- why: The only outcome says nothing changed, so a build with no pin command passes. F-01 is a separate defect in the same scenario.
- proposal: State the full expected list order after the pin, as F-01 proposes. That outcome is positive and fails before the feature exists.

### F-04 implementation-leak | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:10
- evidence: "The system SHALL store each note in a SQLite table and confirm it."
- why: This names the storage engine and its structure. The spec-authoring rules forbid that ("no class names, libraries or SQL"). The storage could change without the user noticing, and a test that follows this wording would inspect the database instead of what the user sees.
- proposal: "The system SHALL save each note so that it appears when the user lists notes, and SHALL print the new note's ID."

### F-05 coverage-gap | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:40
- evidence: "and mark notes past their deadline."
- why: The requirement's second SHALL clause has no scenario. The only scenario, "Reminder shown", covers the reminder. Marking is untested, so a build that never marks a note passes the whole requirement.
- proposal: Add a scenario such as "Overdue note marked": GIVEN a note whose deadline was yesterday and the current time set. WHEN the user lists notes. THEN that note's line carries the overdue mark (the exact text). Alternatively, split marking into a requirement of its own.

### F-06 ambiguous-wording | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:40
- evidence: "mark notes past their deadline"
- why: "mark" does not say what is observed: a symbol, a word, a colour, or a separate section. It also does not say which command shows the mark. A test cannot decide whether a given output passes.
- proposal: Name the observable mark and where it appears. For example: "list SHALL show `overdue` after the note's text for each note whose deadline has passed."

### F-07 terminology-drift | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27, 40, 43
- evidence: "ordered by its due date" (line 27); "when a note's due time has passed, and mark notes past their deadline" (line 40); "a note's due time has passed" (line 43)
- why: One sentence (line 40) uses both "due time" and "deadline". A reader cannot tell whether they are the same value, and so whether the reminder and the mark fire at the same moment. "Due date" (line 27) suggests a whole day while "due time" suggests an instant. That changes what "has passed" means on the due day itself. No requirement in this spec says how a note gets any of these values. The add requirement (line 10) mentions none, so the term is never defined.
- proposal: Pick one term (for example "due time") and use it on lines 27, 40 and 43. State in the "Add a note" requirement, or in a requirement of its own, how a note gets it.

### F-08 ambiguous-wording | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27
- evidence: "The system SHALL let the user pin a note so it stays at the top, ordered by its due date."
- why: It is unclear what is ordered by due date: the pinned notes among themselves, or the whole list. It is also unclear what happens to a pinned note with no due date. With two pinned notes, a test cannot decide the expected order. This is the root of F-01.
- proposal: "Pinned notes SHALL be listed before unpinned notes; among pinned notes, the one with the earliest due time SHALL be listed first, and pinned notes without a due time after those with one." Add one scenario with two pinned notes.

### F-09 vacuous-scenario | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:29-31
- evidence: "#### Scenario: Note pinned\n- **WHEN** the user pins note 1\n- **THEN** the note is listed first"
- why: The outcome is positive, but there is no GIVEN. If the test starts with only note 1, or with note 1 already first by default, "listed first" is true before the pin feature exists. The scenario can then pass without checking anything.
- proposal: "GIVEN notes 1 and 2 exist and neither is pinned / WHEN the user pins note 2 / THEN the list shows note 2 first and note 1 second." Here note 2 would be second without the pin.

### F-10 coverage-gap | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:12-14
- evidence: "#### Scenario: Note stored\n- **WHEN** the user adds a note\n- **THEN** the system prints the new note's ID"
- why: The scenario is named "Note stored" and the requirement's main clause is "store each note". The THEN only checks that an ID is printed, so a build that prints an ID and saves nothing passes. No scenario anywhere observes a saved note. "Old note archived" assumes notes persist but does not test adding.
- proposal: Add "AND listing notes shows the note with that ID and its text". Give a concrete text in the WHEN, for example `adds the note "buy milk"`.

### F-11 coverage-gap | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:26-37
- evidence: "The system SHALL let the user pin a note"
- why: No scenario says what happens when the user pins a note ID that does not exist, or pins a note that is already pinned. Both are normal user mistakes, and both are undefined.
- proposal: Add scenarios such as "Pin an unknown note" (GIVEN only note 1 exists, WHEN the user pins note 9, THEN the system prints an error naming note 9 and exits with status 1) and "Pin a pinned note" (the outcome the authors intend, stated positively).

### F-12 coverage-gap | minor | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:47-52
- evidence: "when it is more than 30 days old" / "- **GIVEN** a note was added 40 days ago"
- why: Only a case far past the limit is covered. The boundary is never exercised: exactly 30 days (not archived under "more than") and 31 days (archived). An off-by-one in the comparison would pass. "Days old" is also not defined: calendar days or 24-hour periods, and in which time zone. The GIVEN does not set the current time.
- proposal: Add "Note at 30 days stays" (added exactly 30 days ago, shown under the active notes) and "Note at 31 days archived". Fix the current time in each GIVEN and define age as whole days since the note was added, in local time, or whatever the authors intend.

### F-13 ambiguous-wording | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:42-44
- evidence: "- **WHEN** a note's due time has passed\n- **THEN** the system prints the reminder"
- why: The WHEN is a state, not a user action, so the test cannot tell which command shows the reminder. There is no GIVEN that sets a note's due time and the current time. "the reminder" has no defined text, so any printed line passes. The requirement's "show a reminder when" also leaves open whether the reminder shows on every command or once.
- proposal: "GIVEN note 1 has due time 2026-01-01 09:00 and the current time is 2026-01-01 10:00 / WHEN the user lists notes / THEN the system prints `Reminder: note 1 is due` (the exact text) before the list."

### F-14 coverage-gap | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:39-44
- evidence: "The system SHALL show a reminder when a note's due time has passed"
- why: Only the passed case is covered. No scenario covers a note whose due time is still in the future (no reminder), the exact due-time boundary, or a note with no due time. A build that reminds about every note passes.
- proposal: Add "No reminder before due time" with a positive outcome (for example, the list is printed with no reminder line above it) and a scenario at the exact due time.

### F-15 ambiguous-wording | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:10, 18
- evidence: "and confirm it." (line 10); "- **THEN** the system prints an error" (line 18)
- why: "confirm it" in the SHALL does not say what is observed. The scenario implies the printed ID, but the requirement should say so. "prints an error" accepts any text on any stream. "Empty" is also undefined: it is unclear whether a note of only spaces counts as empty, which is a boundary a user can hit.
- proposal: Line 10: "...and print the new note's ID". Line 18: name the message and stream, for example `prints "note text is empty" to standard error`. Add a scenario for a whitespace-only note with the intended outcome.

### F-16 stale-purpose | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:5
- evidence: "Seeded defects for calibrating the spec reviewer. The defects are not marked here."
- why: The Purpose describes the file's role as a fixture, not the capability the spec contains (adding, pinning, reminding about and archiving notes). A reader cannot tell from it what this spec owns. This may be intentional for a calibration fixture, hence medium confidence.
- proposal: "Lets the user add notes, pin them to the top of the list, get reminders when they are due, and see old notes archived."

Known and accepted: none (the brief gave no list).

Widened to: nothing

## Work record
- backlog: B-204
- tasks: none
- findings: F-01 major, F-02 major, F-03 major, F-04 major, F-05 major, F-06 major, F-07 major, F-08 major, F-09 major, F-10 major, F-11 minor, F-12 minor, F-13 minor, F-14 minor, F-15 minor, F-16 minor

## Decisions

- K-1: named by F-04
- K-2: named by F-02
- K-3: named by F-03
- K-4: named by F-07
- K-5: named by F-11
- K-6: named by F-05
- K-7: named by F-12

Result: pass
