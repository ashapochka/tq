# Watch with a closed reader and the ID form (place-show-and-watch-scenarios)

Written in R-73 for the change place-show-and-watch-scenarios (B-194, B-195): two behaviors the
delta specs state that no pack scenario pinned on the installed command with this setup. The
clock is pinned with `@clock` (README: `@clock YYYY-MM-DD HH:MM`), so the tasks are due at the
time the scenario runs, and the runner's default zone is UTC. Nothing here waits on the real
clock, so none of the scenarios is in the slow set.

## QA-244 A quick check of two due tasks whose output is closed stops quietly, and counts both as given [watch, errors]
- origin: specs task-reminders (requirement "A watch cut off by a closed pipe has counted its reminders", scenario "Reader goes away from a check of two tasks", modified by place-show-and-watch-scenarios, B-195). Both tasks are due at 09:00 on the pinned day; the check at 10:00 finds both
@clock 2026-11-24 08:00
$ tq add call mom --due today 09:00
added #1  call mom  (due Tue 24 Nov 09:00)
$ tq add pay rent --due today 09:00
added #2  pay rent  (due Tue 24 Nov 09:00)
@clock 2026-11-24 10:00
@stdout-closed
$ tq watch --once
[exit 141]
$ tq watch --once

## QA-245 The task ID form with a known and an unknown ID refuses the whole command and shows nothing [args, errors, list]
- origin: specs task-show (requirement "Show tasks by ID", scenario "Unknown ID refused by the ID form"; requirement "An unknown ID in the task ID form is named without leading zeros"; B-194). QA-189 refuses `tq 1 7` too, but there task #1 is done and three tasks exist; here the known task is active and it is the only task
$ tq add buy milk
added #1  buy milk
$ tq 1 7
! tq: There is no task #7.
[exit 1]
$ tq list
#1  -  -  buy milk
