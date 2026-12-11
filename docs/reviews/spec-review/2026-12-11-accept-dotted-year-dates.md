# Spec review: accept-dotted-year-dates, 2026-12-11

- run: `[accept-dotted-year-dates] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/accept-dotted-year-dates/specs/due-expressions/spec.md`, `openspec/specs/due-expressions/spec.md`
- candidates: negative-only-outcome 1, implementation-term 1, terminology 1, sizes 1, archives-since-last-review 1

## Report

I reviewed the delta of `accept-dotted-year-dates` (`/home/asher/prj/tq/openspec/changes/accept-dotted-year-dates/specs/due-expressions/spec.md`). It makes one MODIFIED change, adding `YYYY.MM.DD` to "Additional numeric date and separator forms". It also REMOVES "A due expression in no accepted form is refused" and ADDS "... refused with the forms listed" in its place. I read it against the main spec's Purpose and headings. I read these main-spec requirements in full because they overlap the delta: "Additional numeric date and separator forms", "Forgiving input shape", "Refuse numeric dates that do not start with a four-digit year", "A date or time outside the calendar or the clock lists the accepted forms" and the removed requirement.

Verdict: the delta is sound. Every scenario has a positive, observable outcome. I found no implementation leak and no contradiction that tests would break on. The Purpose still fits. The main weakness is coverage. Two new SHALL clauses ("with spaces after its dots" and "with the same separator between its parts") are never exercised on their own. And the exact input this change reverses, a date-only `2027.01.31`, has no scenario showing it is now accepted.

### F-01 coverage-gap | major | confidence high
- where: openspec/changes/accept-dotted-year-dates/specs/due-expressions/spec.md:40, :53-57
- evidence: "or with spaces after its dots, such as `2027. 01. 31.`, is in no accepted form." and "- **WHEN** the user runs `tq add review --due 2027. 01. 31.`"
- why: The only input for the spaces rule also ends with a trailing dot, which the trailing-dot clause already refuses. Code that ignored spaces after dots, or collapsed them under "Forgiving input shape" ("SHALL ignore ... extra whitespace"), would still refuse `2027. 01. 31.` because of the trailing dot. So the scenario passes whether or not the spaces rule is built. `2027. 01. 31` (spaces, no trailing dot) is the input that would decide it, and no scenario uses it.
- proposal: Change the spaces scenario's input to one with no trailing dot, such as `tq add review --due 2027. 01. 31`, expecting an error that starts `tq: Unrecognized due time '2027. 01. 31'.`. Or add that as a second scenario next to the existing one.

### F-02 coverage-gap | major | confidence medium
- where: openspec/changes/accept-dotted-year-dates/specs/due-expressions/spec.md:4
- evidence: "with the same separator between its parts"
- why: This SHALL clause has no scenario. A user can mix separators, for example `2027.03-05 14:00` or `2027/03.05`. The spec does not say what happens: accepted, refused as "Unrecognized due time" with the forms listed, or refused under "Refuse numeric dates that do not start with a four-digit year". Code that accepts mixed separators passes every scenario in the delta.
- proposal: Add a scenario under the ADDED refusal requirement (or this one), e.g. "Year-first date with mixed separators is in no accepted form": WHEN `tq add review --due "2027.03-05 14:00"`, THEN no task is created, the error starts `tq: Unrecognized due time '2027.03-05 14:00'.` and lists the accepted forms, and the command exits with status 1. Also add one sentence to the ADDED requirement naming this case, as it already does for the trailing dot.

### F-03 coverage-gap | minor | confidence medium
- where: openspec/changes/accept-dotted-year-dates/specs/due-expressions/spec.md:21-29
- evidence: "- **WHEN** the user runs `tq add visa --due \"2027.03.05 14:00\"`"
- why: The removed scenario "Year-first date with dots is in no accepted form" used the date-only input `2027.01.31`. That is the case this change reverses (B-198). Every new acceptance scenario has a time, so nothing shows that a dotted date alone is accepted with the default time. If dotted dates were accepted only with a time, all scenarios would still pass while the reported input stayed refused.
- proposal: Add "Dot separated year-first date without a time": GIVEN the local date is Tuesday 24 November 2026, WHEN the user runs `tq add review --due 2027.01.31`, THEN the task is created with a due time of 31 January 2027 at the default time (the time "Default time for date-only input" gives).

### F-04 overlap-or-contradiction | minor | confidence low
- where: openspec/changes/accept-dotted-year-dates/specs/due-expressions/spec.md:40; openspec/specs/due-expressions/spec.md:266
- evidence: "or with spaces after its dots, such as `2027. 01. 31.`, is in no accepted form" vs "The system SHALL ignore letter case, extra whitespace and the filler word `at` in a due expression"
- why: Both requirements cover whitespace in a due expression. "Extra whitespace" could be read as including a space after a dot, which would make `2027. 01. 31` equal to `2027.01.31` and so accepted. The new clause says it is refused. Nothing says which requirement wins, and F-01 means no test decides it. This is a hypothesis about how readers will take "extra whitespace"; the other likely reading (runs of spaces between words) does not conflict.
- proposal: In the ADDED requirement, say that the spaces are not ignored, e.g. "a space after a dot of a year-first date is not extra whitespace". Or narrow "Forgiving input shape" to "extra whitespace between words".

### F-05 terminology-drift | minor | confidence medium
- where: openspec/changes/accept-dotted-year-dates/specs/due-expressions/spec.md:26; openspec/specs/due-expressions/spec.md:291
- evidence: "#### Scenario: Dotted date joined to its time by T" vs "#### Scenario: Dotted date with unknown order"
- why: After this change, "dotted date" names two things. In the delta it is an accepted year-first date (`2027.03.05`). In the main spec it is a refused day-first date (`03.04.2026`). Elsewhere the delta writes "Dot separated year-first date" and "year-first date with dots". A reader looking for "dotted date" finds one accepted case and one refused case under the same name.
- proposal: Rename the delta scenario to "Dot separated year-first date joined to its time by T", matching "Dot separated year-first date", and keep "dotted date" for the main spec's refused day-first case only.

Known and accepted
- none: the accepted list (`openspec/spec-review-accepted.md`) has no entries.

Widened to: nothing

## Work record
- backlog: B-198
- tasks: none
- findings: F-01 major, F-02 major, F-03 minor, F-04 minor, F-05 minor

## Decisions

F-01: accepted, fixed in accept-dotted-year-dates
F-02: accepted, fixed in accept-dotted-year-dates
F-03: accepted, fixed in accept-dotted-year-dates
F-04: accepted, fixed in accept-dotted-year-dates
F-05: accepted, fixed in accept-dotted-year-dates
