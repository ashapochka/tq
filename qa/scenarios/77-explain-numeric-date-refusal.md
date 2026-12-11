# Explained numeric date refusal (explain-numeric-date-refusal)

Written in R-72 for the change explain-numeric-date-refusal (B-196): a refused numeric date gets one
error that states tq's rule and an example, instead of "could be day-month or month-day". Two of its
delta-spec scenarios, the example moving to the next year on 31 January and a two-digit year first,
were not pinned on the installed command before. The clock is pinned with `@clock` (README:
`@clock YYYY-MM-DD HH:MM`), so the example's year does not age, and the runner's default zone is UTC.
Nothing here waits on the real clock, so none of the scenarios is in the slow set.

## QA-242 On 31 January the refusal example is the next year's 31 January [due, add, errors]
- origin: specs due-expressions (requirement "Refuse numeric dates that do not start with a four-digit year", scenario "Refusal example moves to the next year on 31 January", added by explain-numeric-date-refusal, B-196)
@clock 2027-01-31 09:00
$ tq add review --due 3/4
! tq: '3/4' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2028-01-31 or jan 31.
[exit 1]
$ tq list
No tasks.

## QA-243 A date that starts with a two-digit year is refused, and nothing is added [due, add, errors]
- origin: specs due-expressions (requirement "Refuse numeric dates that do not start with a four-digit year", scenario "Two-digit year first refused", added by explain-numeric-date-refusal, B-196)
@clock 2026-11-24 09:00
$ tq add review --due 26-11-25
! tq: '26-11-25' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31.
[exit 1]
$ tq list
No tasks.
