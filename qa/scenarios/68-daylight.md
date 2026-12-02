# Daylight-saving overlap

Written in R-35 for split-due-expressions: a local time that the clocks repeat when they
move back. The due time is the first instant, the one before the change. The date is far
in the future, as the spec's 2027 example would stop showing its year in 2027 (a year is
shown only when it is not the current year) and the clock cannot be controlled.

## QA-206 A due time repeated by a daylight-saving change is its first instant [due, add, list]
- origin: R-35, change split-due-expressions (due-expressions: "A time repeated by a daylight-saving change means its first instant", scenario "Due time in the daylight-saving overlap"); Berlin on Sun 25 Oct 2099 (the clocks go back from 03:00 to 02:00, so 02:30 happens twice); the spec's 31 Oct 2027 is the same rule on a date that would lose its year in 2027
@env TZ=Europe/Berlin
$ tq add call --due 2099-10-25 02:30
added #1  call  (due Sun 25 Oct 2099 02:30)
@env TZ=UTC
$ tq list
#1  -  Sun 25 Oct 2099 00:30  call
