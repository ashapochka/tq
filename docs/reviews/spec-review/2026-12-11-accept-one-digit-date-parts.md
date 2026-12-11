# Spec review: accept-one-digit-date-parts, 2026-12-11

- run: `[accept-one-digit-date-parts] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/accept-one-digit-date-parts/specs/due-expressions/spec.md`, `openspec/specs/due-expressions/spec.md`
- candidates: negative-only-outcome 1, implementation-term 1, terminology 1, sizes 1, archives-since-last-review 1

## Report

Scope: I read all of the delta spec of `accept-one-digit-date-parts` (`/home/asher/prj/tq/openspec/changes/accept-one-digit-date-parts/specs/due-expressions/spec.md`, 3 modified requirements, 19 scenarios). For the main spec `/home/asher/prj/tq/openspec/specs/due-expressions/spec.md` I read the Purpose, every requirement heading, and these neighbouring requirements in full: the three this change modifies, "Forgiving input shape" and "Refuse numeric dates that do not start with a four-digit year". The script found nothing that needs dismissing. The Purpose still fits. I found no implementation leaks, vacuous scenarios or drift in terms, and no contradiction with the four-digit-year refusal. Every modified block keeps its old scenarios under the same names.

Verdict: the delta is sound with two gaps. The error text now promises "leading zeros optional" more widely than the requirement accepts. And the newly named "day 0" case has no scenario.

### F-01 overlap-or-contradiction | major | confidence medium
- where: openspec/changes/accept-one-digit-date-parts/specs/due-expressions/spec.md:112 and :4
- evidence: ":112 `YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional (for example 2026-11-25 09:00 or 2027.1.31 9:00)`" against ":4 the month and the day of a year-first date written with one or two digits each, ... and an hour written with one digit."
- why: The error text says leading zeros are optional across the whole form `YYYY-MM-DD HH:MM`, minutes included. The requirement makes them optional only for the month, the day and the hour. Nothing in either spec says what happens to a one-digit minute. A user who reads the error and types `tq add call --due "2027-03-05 9:5"` (meaning 09:05) gets a result no scenario fixes. The implementation could accept it, or refuse it as "Unrecognized due time" even though the message just listed it as allowed. Either way, a test cannot tell whether the help text is true. (The year has the same issue in theory, but a short year already hits the four-digit-year refusal, so only the minute matters in practice.)
- proposal: Pick one: (a) narrow the error text, for example "leading zeros optional in the month, day and hour", and add to "A due expression in no accepted form is refused with the forms listed" the sentence "a minute of one digit is in no accepted form", with a scenario such as `tq add call --due "2027-03-05 9:5"` → starts `tq: Unrecognized due time '2027-03-05 9:5'.`; or (b) add "and a minute written with one digit" to the first requirement, with a scenario `2027-03-05 9:5` → 5 March 2027 at 09:05. Which one is a contract choice for the user.

### F-02 coverage-gap | minor | confidence high
- where: openspec/changes/accept-one-digit-date-parts/specs/due-expressions/spec.md:52
- evidence: "a month 0 or past 12, a day 0 or past the end of its month"
- why: This change adds "a month 0" and "a day 0" to the SHALL clause. The new scenario "One-digit date outside the calendar refused with the accepted forms" tests month 0 (`2027-0-5`) but has no day-0 case. A user who types `2027-1-0` or `2027-01-00` could get "Unrecognized due time" or even a date that rolls over, and no test would catch it.
- proposal: Add `tq add call --due 2027-1-0` to the WHEN list of "One-digit date outside the calendar refused with the accepted forms", with `<value>` being `2027-1-0`, so the scenario stays one Gherkin scenario.

Known and accepted
- none (the accepted list has no entries)

Widened to: nothing

## Work record
- backlog: B-208
- tasks: none
- findings: F-01 major, F-02 minor

## Decisions

F-01: accepted, fixed in accept-one-digit-date-parts (the user's wording kept; the scenario "Time with a one-digit minute is in no accepted form" fixes the minute's scope; the narrower wording is a decision made for the user at G2)
F-02: accepted, fixed in accept-one-digit-date-parts
