# Spec review: calibration-seeded, 2026-12-05

- run: `[separate-team-core] spec review`, a general-purpose stand-in following the edited spec-reviewer file and its skills, opus / medium
- specs: `tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md`
- candidates: negative-only-outcome 2, implementation-term 1, terminology 1

## Report

I reviewed one spec, `tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md`, in full: 4 requirements and 7 scenarios. I judged it against `docs/team/profile.md`, `.claude/rules/openspec.md` and `spec-writing`. I checked each candidate against the spec text: both negative-only outcomes (lines 21 and 33), the implementation term (line 10) and the mixed terms (due time / due date / deadline) are real defects. 14 findings: 8 major and 6 minor. The spec is not ready to become tests: two scenarios pass before the feature exists, one SHALL clause has no scenario, and the pin requirement contradicts its own scenario.

### F-01 overlap-or-contradiction | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27 and :33-37
- evidence: "pin a note so it stays at the top, ordered by its due date" vs "note 2 is pinned ... WHEN the user pins note 1 ... THEN note 2 is not moved"
- why: if note 1's due date is earlier than note 2's, ordering pinned notes by due date puts note 1 above note 2, so note 2 moves; the scenario's GIVEN sets no due dates, so a test cannot tell which holds.
- proposal: say how pinned notes are ordered among themselves and give the scenario due dates that fit; state where note 2 ends up as a positive outcome.

### F-02 vacuous-scenario | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:21
- evidence: "THEN no note is saved" / "AND the list does not change"
- why: both outcomes only say nothing happened; the scenario passes before "add" exists. Its WHEN is also the same as "Empty note refused" (line 17).
- proposal: merge it into "Empty note refused" with a positive outcome ("the list shows exactly notes 1 and 2"), or keep it with that GIVEN and THEN.

### F-03 vacuous-scenario | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:33
- evidence: "THEN note 2 is not moved"
- why: the only outcome is that something did not change; if "pin" does nothing, the scenario passes.
- proposal: add a positive outcome, e.g. the list shows note 1 and note 2 above the unpinned notes, in a stated order (see F-01).

### F-04 coverage-gap | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:40
- evidence: "and mark notes past their deadline"
- why: no scenario covers this SHALL clause; "Reminder shown" tests only the reminder.
- proposal: add a scenario (or a separate requirement) with a note whose due time is before the clock and the observable mark.

### F-05 ambiguous-wording | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:40-44
- evidence: "mark notes past their deadline"; "WHEN a note's due time has passed" / "THEN the system prints the reminder"
- why: "mark" does not say what the user sees; the scenario sets neither the clock nor a due time, its WHEN is a passage of time, and "the reminder" names no command or text.
- proposal: "GIVEN note 1 is due at 09:00 AND the clock is 10:00, WHEN the user lists notes, THEN the system prints `Reminder: note 1 is due`"; state what the mark looks like.

### F-06 implementation-leak | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:10
- evidence: "The system SHALL store each note in a SQLite table and confirm it."
- why: it fixes the storage engine, which `.claude/rules/openspec.md` forbids.
- proposal: "The system SHALL save each note so it appears in later lists, and print its new ID."

### F-07 coverage-gap | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:47-52
- evidence: "move a note to the archive when it is more than 30 days old"; "GIVEN a note was added 40 days ago"
- why: the boundary is never tested (30 against 31 days, how days are counted), and the requirement does not say when the move happens.
- proposal: add "Note of 30 days not archived" and "Note of 31 days archived", each with a clock set in the GIVEN; say which command shows the move.

### F-08 ambiguous-wording | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27-31
- evidence: "stays at the top, ordered by its due date"; "WHEN the user pins note 1" / "THEN the note is listed first"
- why: the order among pinned notes and the place of a note with no due date are unsaid; "Note pinned" has no GIVEN, so "listed first" holds before pin exists.
- proposal: add "GIVEN notes 1 and 2 exist and note 2 is listed first"; state the order among pinned notes.

### F-09 coverage-gap | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:26-27
- evidence: "The system SHALL let the user pin a note"
- why: no scenario covers pinning an ID that does not exist, or a note already pinned.
- proposal: add "Pin unknown note refused" (error text and exit status) and "Pin already pinned note".

### F-10 coverage-gap | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:12-19
- evidence: "#### Scenario: Note stored" / "THEN the system prints the new note's ID"; "WHEN the user adds an empty note"
- why: "Note stored" checks only the printed ID, not a later list; a whitespace-only note is not covered; "prints an error" names no message.
- proposal: add "AND the list shows the note"; add a whitespace-only case; name the error message.

### F-11 overlap-or-contradiction | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27 and :47
- evidence: "pin a note so it stays at the top" vs "move a note to the archive when it is more than 30 days old"
- why: for a pinned note older than 30 days, the spec does not say which wins.
- proposal: state the precedence and add a scenario for a pinned note older than 30 days.

### F-12 terminology-drift | minor | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27, :40, :43
- evidence: "ordered by its due date"; "a note's due time has passed"; "mark notes past their deadline"
- why: three names for what looks like one concept.
- proposal: pick one term ("due time") and say whether it includes a time of day.

### F-13 coverage-gap | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:40
- evidence: "show a reminder when a note's due time has passed"
- why: a note whose due time has not passed, or is exactly now, is not covered; an implementation that always reminds passes.
- proposal: add "No reminder before due time".

### F-14 stale-purpose | minor | confidence low
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:5
- evidence: "Seeded defects for calibrating the spec reviewer. The defects are not marked here."
- why: the Purpose describes the file, not the capability; maybe deliberate for a fixture.
- proposal: "Notes: add, pin, remind about due notes, and archive old notes."

Known and accepted: none (no list given for this run).

Widened to: nothing

## Work record
- backlog: B-138
- tasks: none
- findings: F-01 major, F-02 major, F-03 major, F-04 major, F-05 major, F-06 major, F-07 major, F-08 major, F-09 minor, F-10 minor, F-11 minor, F-12 minor, F-13 minor, F-14 minor

## Decisions

K-1: named by F-06
K-2: named by F-02
K-3: named by F-03
K-4: named by F-12
K-5: named by F-09
K-6: named by F-04
K-7: named by F-07
Result: pass
