# Clarified spec wording (clarify-spec-wording)

Written in R-71 for the change clarify-spec-wording (B-193): four behaviors its delta specs now
state in the wording a test reads, which no scenario in the pack pinned on the installed command.
The change edits wording and changes no behavior, so each expected line is what the spec promises,
checked against the spec text, not copied from the first output. The clock is pinned with `@clock`
where a date matters (README: `@clock YYYY-MM-DD HH:MM`), and the runner's default zone is UTC.
Nothing here waits on the real clock, so none of the scenarios is in the slow set. The lock in
QA-241 is 3 seconds, longer than the runner's own 2-second busy wait, so a command that waited
would print the busy line while the lock is still held.

## QA-238 feb 29 without a year is the next leap day, from a clock in 2026 or 2027 [due, add, when]
- origin: specs due-expressions (requirement "Month-name dates", scenario "Leap day without a year", added by clarify-spec-wording from F-02 of the whole-spec review of 2026-12-10, B-193). QA-018 writes leap days with their years on the real clock, so the year-less form is new
@clock 2026-11-24 09:00
$ tq add leap --due feb 29
added #1  leap  (due Tue 29 Feb 2028 09:00)
$ tq list
#1  -  Tue 29 Feb 2028 09:00  leap
@clock 2027-03-01 09:00
$ tq when feb 29
Tue 29 Feb 2028 09:00

## QA-239 A month-name date that is not on the calendar is refused, and nothing is added [due, add, errors]
- origin: specs due-expressions (requirement "Month-name dates", scenarios "Month-name date in a year without that day refused" and "Month-name date that never exists refused", added by clarify-spec-wording, B-193); README ("A date or time that is not on the calendar ... is refused"). QA-018, QA-024 and QA-025 refuse numeric dates only (2100-02-29, 2099-04-31, 2026-13-45)
@clock 2026-11-24 09:00
$ tq add leap --due feb 29 2027
! tq: 'feb 29 2027' is not a real date and time. <ANY>
[exit 1]
$ tq add leap --due feb 30
! tq: 'feb 30' is not a real date and time. <ANY>
[exit 1]
$ tq list
No tasks.

## QA-240 A slash date with a day above twelve is refused, and nothing is added [due, add, errors]
- origin: specs due-expressions (requirement "Reject ambiguous numeric dates", scenario "Day above twelve in a numeric date refused", added by clarify-spec-wording from F-01 of the whole-spec review of 2026-12-10, B-193); README (numeric dates without a leading year, which names `25/11`). QA-024 covers `3/4 10:00`, `03.04.2026` and `11-25`, but no slash date whose day is above twelve; the refusal line follows explain-numeric-date-refusal (B-196), with the clock pinned so the example's year is fixed
@clock 2026-11-24 09:00
$ tq add review --due 25/11 10:00
! tq: '25/11' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31.
[exit 1]
$ tq list
No tasks.

## QA-241 list --bin prints the bin's tasks and does not wait for a write lock held by another program [list, concurrency, rm]
- origin: specs task-list (requirement "Reading the tasks does not wait for a writer", scenario "Listing the bin view while another program writes", added by clarify-spec-wording from F-05 of the whole-spec review of 2026-12-10, B-193). QA-134 (30-storage) runs `list --bin` under a lock only on an empty bin ("Nothing in the bin."), and QA-204 and QA-205 cover the show and purge listings; none lists a task in the bin under a lock. The bin line `#1  -  <TIME>  first` is the one QA-232 (73-close-spec-review-findings-4) pins
@db new
$ tq add first
added #1  first
$ tq rm 1
removed #1  first  (restore with: tq restore 1)
@lock 3
$ tq list --bin
#1  -  <TIME>  first
[exit 0]
$ tq list
No tasks.
