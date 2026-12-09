# Spec review: close-spec-review-findings-4, 2026-12-08

- run: `[close-spec-review-findings-4] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/close-spec-review-findings-4/specs/task-show/spec.md`, `openspec/changes/close-spec-review-findings-4/specs/task-duplication/spec.md`, `openspec/changes/close-spec-review-findings-4/specs/task-rescheduling/spec.md`, `openspec/changes/close-spec-review-findings-4/specs/task-purge/spec.md`, `openspec/specs/task-show/spec.md`, `openspec/specs/task-duplication/spec.md`, `openspec/specs/task-rescheduling/spec.md`, `openspec/specs/task-purge/spec.md`
- candidates: negative-only-outcome 1, implementation-term 1, terminology 1, sizes 4, archives-since-last-review 1

## Report

Scope: the four delta specs of `close-spec-review-findings-4` (task-show, task-duplication, task-rescheduling, task-purge), each read in full. I checked them against the Purpose and requirement headings of the four main specs, and in full against the main requirements they modify. Verdict: the deltas do what the proposal says. F-01, F-02, F-04, F-05, F-07, F-08 and F-12 of the 2026-12-08 review are closed by scenarios that a test can decide. Each modified requirement keeps all of its existing scenarios under the same names. The candidate script's empty heuristics hold up on reading. Four minor findings remain. Two are about wording: one in the new "followed by other words" sentence, which is shared by two specs, and one in the new repeated-ID sentence. One is a gap in a modified requirement that was already there before this change. One is a Purpose that lists less than its spec holds. Nothing is blocker or major.

### F-01 terminology-drift | minor | confidence medium
- where: openspec/changes/close-spec-review-findings-4/specs/task-duplication/spec.md:76 and openspec/changes/close-spec-review-findings-4/specs/task-rescheduling/spec.md:4
- evidence: "A due time followed by other words gets due-expressions' error, ending with `Only '<words>' reads as a due time.` and no advice about a title."
- why: task-capture states the same case and error as "A due expression in no accepted form whose leading words read as a due time SHALL get due-expressions' error, ending with a sentence naming the longest such run of words" (openspec/specs/task-capture/spec.md:68). The two deltas name it differently: "a due time followed by other words". In these specs "due time" means the value a task gets and "due expression" means the words the user types. The deltas also never say what `<words>` is. task-capture defines it as the longest leading run that reads as a due time. Without that, a test writer has only the one example (`fri 5pm`) to go on. It cannot decide what `--due tomorrow 9am 9am` or `--due fri call 5pm` should name.
- proposal: In both requirements, reuse task-capture's wording: "A due expression in no accepted form whose leading words read as a due time SHALL get due-expressions' error, ending with `Only '<words>' reads as a due time.`, `<words>` being the longest such run of words, and with no advice about a title (as `when` in due-preview)."

### F-02 ambiguous-wording | minor | confidence medium
- where: openspec/changes/close-spec-review-findings-4/specs/task-rescheduling/spec.md:4
- evidence: "A passed default time's example of a time is `tq`, every ID as a number as given, repeats included, `--due`, the due words and `17:00`."
- why: "as a number as given" can be read two ways. One reading is that IDs are kept as typed, so `02` stays `02`. The other is that each ID is written as a bare number in the order given. Only the scenario makes clear that `tq "#2" 02 01` becomes `tq 2 2 1`. The main spec said "in the order given". That was the order rule, and the delta replaced it with this phrase. The task-duplication delta does not have the problem: it says "the ID as a number".
- proposal: "`tq`, every ID as a number without `#` or leading zeros, in the order given, a repeated ID as often as it was given, then `--due`, the due words and `17:00`."

### F-03 coverage-gap | minor | confidence medium
- where: openspec/changes/close-spec-review-findings-4/specs/task-show/spec.md:41
- evidence: "` (overdue)` SHALL be shown only for an active task."
- why: The scenarios check this SHALL for a done task past its due time ("A done task past its due time is not shown overdue"). No scenario covers a task in the bin past its due time, and a user can easily hit that: remove a task that has a due time, then look at it after the time has passed. The output could be `(in the bin)`, `(overdue)` or both, and no test decides which. The gap was already in the main spec. It is reported here because this change rewrites the requirement.
- proposal: Add the scenario "A task in the bin past its due time is not shown overdue". GIVEN Tuesday 24 November 2026 at 08:00, `tq add stand-up --due today 09:00`, `tq rm 1`, and the time is now 10:00. WHEN `tq 1`. THEN it prints the line `#1  -  Tue 24 Nov 09:00 (in the bin)  stand-up`.

### F-04 stale-purpose | minor | confidence low
- where: openspec/specs/task-show/spec.md:5 (the Purpose of the capability this change modifies)
- evidence: "Defines the task ID form `tq <ID>...`: showing tasks by ID whatever their state, its limit of 1000 IDs with or without `--due` (rescheduling is task-rescheduling), and the hint when a command name follows the IDs."
- why: The Purpose reads as a complete list after the colon. It names `--due` only for the ID limit. Yet the modified requirement "An unknown ID in the task ID form is named without leading zeros" covers unknown IDs "with or without `--due`", and this change adds another `--due` scenario to it. The Purpose also leaves out "Showing tasks does not wait for a writer". A reader looking for the unknown-ID error of `tq 7 --due ...` would go to task-rescheduling, not here.
- proposal: Extend the list: "..., its limit of 1000 IDs and its unknown-ID error, with or without `--due` (rescheduling is task-rescheduling), showing without waiting for a writer, and the hint when a command name follows the IDs." This needs a main-spec Purpose edit, which a delta cannot carry. It can be done at archive or in a later change.

## Known and accepted
None: the accepted list has no entries.

Widened to:
- openspec/specs/task-capture/spec.md:67-96 and openspec/specs/due-expressions/spec.md (requirement headings, lines 354-361), to find how the "Only '<words>' reads as a due time." error and the title advice are already defined (F-01).
- openspec/specs/due-preview/spec.md:24,34 (search hit), the existing "no advice about a title" wording for `when` (F-01).
- openspec/specs/task-show/spec.md, search for "overdue", to confirm F-03 is not covered elsewhere.
- openspec/specs/task-show/spec.md and task-rescheduling/spec.md, scenario-name search for unknown-ID scenarios, to check for overlap between task-show's `--due` unknown-ID scenarios and task-rescheduling's "Only active tasks are rescheduled". They agree, the redundancy already existed, and nothing is reported.

## Work record
- backlog: B-169
- tasks: none
- findings: F-01 minor, F-02 minor, F-03 minor, F-04 minor

## Decisions

- F-01: accepted, fixed in close-spec-review-findings-4
- F-02: accepted, fixed in close-spec-review-findings-4
- F-03: accepted, fixed in close-spec-review-findings-4
- F-04: accepted, fixed in close-spec-review-findings-4 (task-show's Purpose, edited at archive)
