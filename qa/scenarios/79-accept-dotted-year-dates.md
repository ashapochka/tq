# Dotted year-first dates (accept-dotted-year-dates)

Written in R-76 for the change accept-dotted-year-dates (B-198): the dotted year-first form
`YYYY.MM.DD` is accepted, and a trailing dot is refused with the forms listed. The clock is
pinned so the years and weekdays are fixed.

## QA-246 A dotted year-first date is accepted with a time, and read as 09:00 without one [due, add, when, list]
- origin: change accept-dotted-year-dates, specs due-expressions (requirement "Additional numeric date and separator forms", scenarios "Dot separated year-first date" and "Dot separated year-first date without a time")
@clock 2026-11-24 09:00
$ tq add visa --due 2027.03.05 14:00
added #1  visa  (due Fri 5 Mar 2027 14:00)
$ tq when 2027.01.31
Sun 31 Jan 2027 09:00
$ tq list
#1  -  Fri 5 Mar 2027 14:00  visa

## QA-247 A dotted year-first date with a trailing dot is refused, and nothing is added [due, add, errors]
- origin: change accept-dotted-year-dates, specs due-expressions (requirement "A due expression in no accepted form is refused with the forms listed", scenario "Year-first date with a trailing dot is in no accepted form"); the refusal names the accepted forms, as the change's text states
@clock 2026-11-24 09:00
$ tq add x --due 2027.01.31.
! tq: Unrecognized due time '2027.01.31.'. Use YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in the month, day and hour, not in the minute (for example 2026-11-25 09:00 or 2027.1.31 9:00), a day or date with an optional time (tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m, +2h, +1d, +1h30m, in 2 hours, or HH:MM.
[exit 1]
$ tq list
No tasks.
