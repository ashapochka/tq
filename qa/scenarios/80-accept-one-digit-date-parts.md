# One-digit year-first dates (accept-one-digit-date-parts)

Written in R-77 for the change accept-one-digit-date-parts (B-208): a year-first date takes a
month and a day of one or two digits, with each of its separators; a date that is not on the
calendar, or a three-digit part, is refused. The clock is pinned so the years and weekdays are
fixed. The accepted-forms text in the refusals is the change's own wording.

## QA-248 A year-first date with one-digit month and day, dotted, is accepted [due, add, list]
- origin: change accept-one-digit-date-parts, specs due-expressions (requirement "Additional numeric date and separator forms", scenario "Year-first date with a one-digit month and day"; the dotted form `2027.1.31`)
@clock 2026-11-24 09:00
$ tq add x --due 2027.1.31
added #1  x  (due Sun 31 Jan 2027 09:00)
$ tq list
#1  -  Sun 31 Jan 2027 09:00  x

## QA-249 A year-first date with a slash, one-digit parts and a one-digit hour is accepted [due, add, list]
- origin: change accept-one-digit-date-parts, specs due-expressions (requirement "Additional numeric date and separator forms", scenario "Year-first date with one-digit parts and a time after a space"; the slashed form `2027/1/31 9:00`)
@clock 2026-11-24 09:00
$ tq add x --due "2027/1/31 9:00"
added #1  x  (due Sun 31 Jan 2027 09:00)
$ tq list
#1  -  Sun 31 Jan 2027 09:00  x

## QA-250 A one-digit calendar date that does not exist is refused with the forms listed, and nothing is added [due, add, errors]
- origin: change accept-one-digit-date-parts, specs due-expressions (requirement "A date or time outside the calendar or the clock lists the accepted forms", scenario "One-digit date outside the calendar refused with the accepted forms"; `2027-2-30`)
@clock 2026-11-24 09:00
$ tq add x --due 2027-2-30
! tq: '2027-2-30' is not a real date and time. Use YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in the month, day and hour, not in the minute (for example 2026-11-25 09:00 or 2027.1.31 9:00), a day or date with an optional time (tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m, +2h, +1d, +1h30m, in 2 hours, or HH:MM.
[exit 1]
$ tq list
No tasks.

## QA-251 A year-first date with a three-digit part is refused with the forms listed, and nothing is added [due, add, errors]
- origin: change accept-one-digit-date-parts, specs due-expressions (requirement "A due expression in no accepted form is refused with the forms listed", scenario "Year-first date with a three-digit part is in no accepted form"; `2027-001-31`)
@clock 2026-11-24 09:00
$ tq add x --due 2027-001-31
! tq: Unrecognized due time '2027-001-31'. Use YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in the month, day and hour, not in the minute (for example 2026-11-25 09:00 or 2027.1.31 9:00), a day or date with an optional time (tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m, +2h, +1d, +1h30m, in 2 hours, or HH:MM.
[exit 1]
$ tq list
No tasks.
