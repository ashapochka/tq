# Spec review: calibration-seeded, 2026-11-28

- run: `[improve-review-tooling] spec review`, a general-purpose stand-in following the edited spec-reviewer file, opus / medium
- specs: `tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md`
- candidates: negative-only-outcome 2, implementation-term 1, terminology 1

## Report

I reviewed one spec, `tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md` (44 lines, 3 requirements, 6 scenarios), against `.claude/rules/openspec.md` and `spec-writing`. I read the whole spec, the profile and the rules. I read no main spec, report or calibration key. Overall verdict: the spec is not ready to become tests. Two scenarios have only negative outcomes. The Add requirement names the storage engine. Half of the Remind requirement has no scenario. One concept goes by three names. The "Note pinned" scenario conflicts with the ordering rule in its own requirement. All four candidate groups from the mechanical checks are real findings. I also found a few things the script does not check for.

### F-01 vacuous-scenario | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:21
- evidence: "- **THEN** no note is saved" / "- **AND** the list does not change"
- why: both outcomes only say something is absent or unchanged. With no add command at all, nothing is saved and the list stays the same, so the test passes before the feature exists. The WHEN ("the user adds an empty note") is also word for word the WHEN of "Empty note refused" at line 17, so the two scenarios describe one action.
- proposal: give it a concrete state and a positive outcome. For example: "GIVEN note 1 exists / WHEN the user adds an empty note / THEN the system prints an error / AND the list shows only note 1". Or move the "nothing saved" outcome into "Empty note refused" as an AND line after its positive outcomes.

### F-02 vacuous-scenario | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:33
- evidence: "- **THEN** note 2 is not moved"
- why: the only outcome is that something did not happen. If pinning did nothing at all, note 2 would also not move, so the test passes with no pin feature. "Not moved" is also undecidable: once note 1 is pinned, the requirement orders pinned notes by due date, so note 2 may legitimately change position relative to note 1.
- proposal: state the full expected order as a positive outcome. For example: "GIVEN notes 1, 2 and 3 exist, note 2 is pinned, and note 1's due date is after note 2's / WHEN the user pins note 1 / THEN the list shows note 2, then note 1, then note 3."

### F-03 implementation-leak | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:10
- evidence: "The system SHALL store each note in a SQLite table and confirm it."
- why: "in a SQLite table" fixes the storage engine and its layout. The storage could change without the user noticing, so the rule says it is not spec content. A test of this line would have to inspect the database instead of what the user sees.
- proposal: "The system SHALL save each note so later commands list it, and SHALL print the new note's ID." The second half also answers F-09.

### F-04 coverage-gap | major | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:40
- evidence: "and mark notes past their deadline."
- why: the requirement promises two behaviors, but its only scenario ("Reminder shown", line 42) covers the reminder. Nothing says how, where or when a note past its deadline is marked. That half can be missing or wrong and every test still passes. There is also no boundary scenario: a note whose due time is exactly now, or one with no due time.
- proposal: add a scenario that lists notes and expects a stated marker on the overdue note only. For example: "GIVEN note 1's due time is one minute ago and note 2's is tomorrow / WHEN the user lists notes / THEN note 1 is shown with the overdue marker / AND note 2 is shown without it." Also add the "due time equals now" boundary.

### F-05 overlap-or-contradiction | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:29
- evidence: "- **THEN** the note is listed first" versus line 27: "so it stays at the top, ordered by its due date."
- why: "Note pinned" has no GIVEN. If another note is already pinned with an earlier due date, the requirement puts that note first, and the scenario's outcome is false. A test can pass or fail depending on fixture state the spec never names.
- proposal: add a GIVEN that makes "first" unambiguous. For example: "GIVEN notes 1 and 2 exist and none is pinned".

### F-06 ambiguous-wording | major | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:40
- evidence: "The system SHALL show a reminder when a note's due time has passed" and line 43: "- **WHEN** a note's due time has passed" / line 44: "- **THEN** the system prints the reminder"
- why: the WHEN is a passage of time, not a user action, so a test cannot tell which command, if any, triggers the reminder. "the reminder" has no defined text or content, so any output counts.
- proposal: name the action and the output. For example: "GIVEN note 1's due time was one hour ago / WHEN the user runs any command / THEN the system prints a reminder line naming note 1."

### F-07 terminology-drift | minor | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27, :40, :43
- evidence: "ordered by its due date", "when a note's due time has passed", "past their deadline"
- why: one concept goes by three names. "date" and "time" also suggest different precision, so a reader cannot tell whether pin ordering and reminders use the same value.
- proposal: pick one term (e.g. "due time") and use it in all three places.

### F-08 ambiguous-wording | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:27
- evidence: "so it stays at the top, ordered by its due date."
- why: the requirement does not say what "ordered by its due date" means: earliest first or latest first, and where a pinned note with no due date goes. A test has to guess.
- proposal: "Pinned notes SHALL be listed before unpinned ones, earliest due time first; pinned notes with no due time follow them." This does not change the intended behavior, only names it. If no due-time-less case exists, say so.

### F-09 ambiguous-wording | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:10
- evidence: "and confirm it."
- why: "confirm" does not say what is observed. The scenario at line 14 shows it means printing the ID, but the requirement alone cannot be tested.
- proposal: "and print the new note's ID" (see F-03).

### F-10 coverage-gap | minor | confidence medium
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:26
- evidence: "### Requirement: Pin a note" (scenarios: "Note pinned", "Pin leaves other notes alone")
- why: a user can easily pin a note ID that does not exist, or pin the same note twice. No scenario says what happens: an error and exit status, or a silent no-op.
- proposal: add "Pin a missing note refused" (error message, exit status 1, list unchanged with a positive line). Add "Pin an already pinned note" with its stated outcome.

### F-11 coverage-gap | minor | confidence low
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:16
- evidence: "- **WHEN** the user adds an empty note"
- why: the boundary next to "empty", a note made only of spaces, is not covered. A real user can type it, and the spec does not say whether it counts as empty.
- proposal: add a scenario for a whitespace-only note with its stated outcome.

### F-12 stale-purpose | minor | confidence high
- where: tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md:5
- evidence: "Seeded defects for calibrating the spec reviewer. The defects are not marked here."
- why: the Purpose does not describe the capability the spec contains: adding, pinning and reminding about notes. Read as a contract, it gives no scope to judge overlap or cohesion against. (The file is a calibration fixture, so this may be intended. I am reporting it as text.)
- proposal: "Notes: add a note, pin notes to the top of the list, and remind the user about notes whose due time has passed."

Known and accepted: none (no list was given for this run).

Widened to: nothing

## Work record
- backlog: B-11
- tasks: none
- findings: F-01 major, F-02 major, F-03 major, F-04 major, F-05 major, F-06 major, F-07 minor, F-08 minor, F-09 minor, F-10 minor, F-11 minor, F-12 minor

## Decisions

K-1: named by F-03
K-2: named by F-01
K-3: named by F-02
K-4: named by F-07
K-5: named by F-10
K-6: named by F-04
Note: the coverage-gap line added after the first calibration gives "an ID that does not exist" as an example, close to K-5, so this pass on K-5 does not show the reviewer's own judgment (prompt audit rerun, seen in passing).
Result: pass
