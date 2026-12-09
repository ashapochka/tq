# Exact clock (qa-exact-clock)

Written in R-64 for the change qa-exact-clock (B-134): the three rules that need a time of day,
which R-46 and the two change folders before it left unwritten because the runner's clock could
only move forward. They pin the clock with `@clock` (README: `@clock YYYY-MM-DD HH:MM`) to
Tuesday 24 November 2026, a day that is not today's. The runner's default zone is UTC, so the
times shown are the times written. Each expected line is what the specs promise, checked against
the spec wording, not copied from the first output. Nothing here waits on the real clock, so the
scenarios are not in the slow set. No check runs at a time that is not pinned, so the scenarios
hold at any time of day.

## QA-233 today as a due time is 09:00 at 08:59 and refused at exactly 09:00 [add, when, due, errors, list]
- origin: B-134 (qa-exact-clock, R-64); specs due-expressions ("Default time for date-only input", "Today with the default time already passed" and "Today at exactly the default time"; "Time of day equal to now"; "A due time must be in the future", for the explicit `today 09:00`), due-preview ("Preview of today after the default time") and task-capture ("The example of a time is a whole add command"). The 08:59 reading is the rule "09:00 has already passed or is now" one minute earlier. QA-075 covers the refusal only at midnight, so this is new
@clock 2026-11-24 08:59
$ tq when today
Tue 24 Nov 09:00
$ tq add review --due today
added #1  review  (due Tue 24 Nov 09:00)
$ tq list
#1  -  Tue 24 Nov 09:00  review
@clock 2026-11-24 09:00
$ tq when today
! tq: Today at 09:00 has already passed. Give a time, for example: tq when today 17:00.
[exit 1]
$ tq add review --due today
! tq: Today at 09:00 has already passed. Give a time, for example: tq add review --due today 17:00.
[exit 1]
$ tq when today 09:00
! tq: The due time <ANY> is in the past or now. It must be in the future.
[exit 1]
$ tq when today 17:00
Tue 24 Nov 17:00
$ tq when 09:00
Wed 25 Nov 09:00

## QA-234 midnight read at 08:00 is tomorrow at 00:00 [when, add, list, due]
- origin: B-134 (qa-exact-clock, R-64); specs due-expressions ("Midnight as a word": at 08:00, `--due midnight` is tomorrow at 00:00) and due-preview ("Preview of a valid expression", for the display). QA-218 writes the same rule with the day unpinned, so this one adds the exact date
@clock 2026-11-24 08:00
$ tq when midnight
Wed 25 Nov 00:00
$ tq when tomorrow 00:00
Wed 25 Nov 00:00
$ tq add backup --due midnight
added #1  backup  (due Wed 25 Nov 00:00)
$ tq list
#1  -  Wed 25 Nov 00:00  backup

## QA-235 watch --once reminds a task at exactly its due time, and only once [watch, due, add]
- origin: B-134 (qa-exact-clock, R-64); specs task-reminders ("Reminded at exactly its due time": a check at the due time prints the reminder; "A check SHALL remind every task that came due at or before the time of the check"; "A reminded task is not reminded again"). The check one minute before the due time prints nothing, the other half of the boundary. QA-120 covers the nothing-due case only
@clock 2026-11-24 08:00
$ tq add call mom --due "2026-11-24 09:00"
added #1  call mom  (due Tue 24 Nov 09:00)
@clock 2026-11-24 08:59
$ tq watch --once
@clock 2026-11-24 09:00
$ tq watch --once
due #1  call mom  (Tue 24 Nov 09:00)
$ tq watch --once
