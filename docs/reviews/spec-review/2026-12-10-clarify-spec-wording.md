# Spec review: clarify-spec-wording, 2026-12-10

- run: `[clarify-spec-wording] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/clarify-spec-wording/specs/due-expressions/spec.md`, `openspec/changes/clarify-spec-wording/specs/task-list/spec.md`, `openspec/changes/clarify-spec-wording/specs/task-purge/spec.md`, `openspec/changes/clarify-spec-wording/specs/task-rescheduling/spec.md`, and the main specs of the same four capabilities
- candidates: negative-only-outcome (none), implementation-term (none), terminology (none), sizes (4 delta specs), archives-since-last-review (1 archive since the last review)

## Report

I reviewed the four delta specs of `clarify-spec-wording` in full:
- due-expressions: "Month-name dates" and "Reject ambiguous numeric dates"
- task-list: "Reading the tasks does not wait for a writer"
- task-purge: "Purge of the whole bin erases only what it listed"
- task-rescheduling: "Reschedule tasks with --due" and "A new due time is read as add reads it"

I checked them against the four main specs and the project's spec-writing rules. The script found no candidates, and I agree: there is no vacuous scenario, no implementation leak and no terminology drift. Each new scenario (Leap day without a year, Day above twelve in a numeric date refused, Listing the bin view while another program writes) has a positive outcome a test can check. Most of the rewording reads more clearly than before. The one weak spot is the new "Month-name dates" rule, "the earliest year in which that day exists". It has no answer for a day that never exists, has no scenario for an explicit year that lacks the day, and disagrees with "Default time for date-only input" on 29 February after 09:00. One more minor gap is in purge.

### F-01 overlap-or-contradiction | minor | confidence medium
- where: openspec/changes/clarify-spec-wording/specs/due-expressions/spec.md:4, against openspec/specs/due-expressions/spec.md:102
- evidence: "Without a year it SHALL use the earliest year in which that day exists and the due time is in the future, so that `feb 29` is the next leap day." against "SHALL read ... a month and day without a year as the same date next year"
- why: Suppose the local date is 29 February 2028, it is 10:00, and the user runs `tq add x --due feb 29`. "Month-name dates" gives 29 February 2032, the next year in which the day exists. "Default time for date-only input" says "the same date next year", and 29 February 2029 does not exist. A test writer cannot tell which requirement holds, and no scenario settles it.
- proposal: Make "Default time for date-only input" defer to "Month-name dates" for a month and day without a year, for example: "a month and day without a year as the next year in which that date exists ("Month-name dates")". Add a scenario for `feb 29` given on 29 February 2028 at 10:00.

### F-02 coverage-gap | minor | confidence medium
- where: openspec/changes/clarify-spec-wording/specs/due-expressions/spec.md:4
- evidence: "an optional four-digit year, as the date part of a due time. Without a year it SHALL use the earliest year in which that day exists"
- why: The new rule names a failure case that no scenario covers. If the day exists in no year (`feb 30`, `apr 31`), the rule has no year to choose. If the user gives a year that lacks the day (`feb 29 2027`), nothing says what happens. Both are plausible typos. The calendar requirement ("a day past the end of its month") probably covers them, but its scenarios use only the ISO form (`2026-02-30 10:00`), so a test writer cannot tell whether a month-name date gets the "not a real date and time" error or the "no accepted form" error.
- proposal: In "Month-name dates", say that a day that does not exist in the given year, or in any year, is refused as "A date or time outside the calendar or the clock lists the accepted forms" says. Add scenarios for `tq add x --due feb 29 2027` and `tq add x --due feb 30`, each with the error start `tq: '<value>' is not a real date and time.` and exit status 1.

### F-03 coverage-gap | minor | confidence low
- where: openspec/changes/clarify-spec-wording/specs/task-purge/spec.md:4
- evidence: "nothing when one of them has left the bin before it erases them"
- why: A task can leave the bin by being restored, which is covered by "A task restored while purge of the whole bin asks keeps the bin". It can also leave by being erased by a second `tq purge --yes 1` in another terminal while the first `tq purge --all` waits for its answer. Nothing says what that first purge prints then: the not-in-bin hint, `tq: There is no task #1.`, or something else. Two terminals racing are uncommon, but this spec already treats that race as a real case.
- proposal: Name the error for a task erased while the question waits, or say that the restore scenario's message applies. Add a scenario: `tq purge --all` at a terminal, `tq purge --yes 1` in another terminal before the answer, then the answer `y`.

Known and accepted
- none: the accepted list has no entries.

Widened to:
- STRUCTURE.md, a search for the map keys "spec-authoring rules" and "spec-review reports" (to find the spec-authoring rules file and the files I must not read)

## Work record
- backlog: B-193
- tasks: none
- findings: F-01 minor, F-02 minor, F-03 minor

## Decisions

Triaged by the Lead (`change-lifecycle`, findings policy; a run the user picked, L-73):

F-01: accepted, fixed in clarify-spec-wording
F-02: accepted, fixed in clarify-spec-wording
F-03: accepted, fixed in clarify-spec-wording
