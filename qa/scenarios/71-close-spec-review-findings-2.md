# Spec-review findings 2 (close-spec-review-findings-2)

Written in R-46 for the change close-spec-review-findings-2 (B-131): the behaviors that its delta
specs state and no scenario yet pinned on the installed command. Each expected line is what the
delta specs promise, checked against the spec wording, not copied from the first output. The
runner's clock cannot be set to a given time (only moved forward with `@advance`), so the
scenarios here hold at any time of day: the exact-time cases of the change (09:00 refused for
today, 08:00 for midnight, a check at exactly a due time) are not written, see R-46's entry.

## QA-213 A due option with no due words is a usage error with status 2, and stores nothing [add, due, args, errors, list]
- origin: R-46, close-spec-review-findings-2 (task-capture "Due option without a value refused by add", F-03 of the whole-spec review of 2026-12-04; B-131). QA-028 covers `tq add report --due` alone; the other two forms the spec names, with `-p high` and with `--`, are new here
$ tq add call --due
! usage: <ANY>
! tq add: error: argument --due: expected at least one argument
[exit 2]
$ tq add call --due -p high
! usage: <ANY>
! tq add: error: argument --due: expected at least one argument
[exit 2]
$ tq add --due -- call
! usage: <ANY>
! tq add: error: argument --due: expected at least one argument
[exit 2]
$ tq list
No tasks.

## QA-214 Task ID form: an unknown ID is named without leading zeros, with or without --due [args, errors, due]
- origin: R-46, close-spec-review-findings-2 (task-show "An unknown ID in the task ID form is named without leading zeros" and its four scenarios: "ID 0 is an unknown ID for the ID form", "An ID with leading zeros is named without them by the ID form" (with and without --due), "A very long unknown ID refused by the ID form"; F-04 and F-10; B-131). QA-074 covers the same with `done` and `rm`, not the bare ID form
$ tq add first
added #1  first
$ tq 0
! tq: There is no task #0.
[exit 1]
$ tq 007
! tq: There is no task #7.
[exit 1]
$ tq 99999999999999999999
! tq: There is no task #99999999999999999999.
[exit 1]
$ tq 007 --due +1h
! tq: There is no task #7.
[exit 1]
$ tq list
#1  -  -  first

## QA-215 Rescheduling names a task in the bin before a done task, and an unknown ID before both, and changes nothing [due, args, errors, rm, done, list]
- origin: R-46, close-spec-review-findings-2 (task-rescheduling "Task in the bin refused by reschedule before a done task" and "Only active tasks are rescheduled", whose checks run in the order unknown, bin, done; F-09; B-131). QA-190 covers the bin and done refusals with every ID known
$ tq add first
added #1  first
$ tq add second
added #2  second
$ tq rm 1
removed #1  first  (restore with: tq restore 1)
$ tq done 2
done #2  second
$ tq 2 1 --due +1h
! tq: Task #1 is in the bin; restore it first with: tq restore 1
[exit 1]
$ tq 1 7 --due +1h
! tq: There is no task #7.
[exit 1]
$ tq list
No tasks.
$ tq list --done
#2  -  <TIME>  second
$ tq list --bin
#1  -  <TIME>  first

## QA-216 A closed output pipe on dup still stores the copy [add, args, errors, list]
- origin: R-46, close-spec-review-findings-2 (failure-reporting "Reader of dup output goes away": a closed output pipe on `dup` exits 141, writes nothing on standard error, and has applied the change; F-02; B-131)
$ tq add first
added #1  first
@stdout-closed
$ tq dup 1
[exit 141]
$ tq list
#1  -  -  first
#2  -  -  first

## QA-217 A closed output pipe on a reschedule with --due still stores the new due time [due, args, errors, list]
- origin: R-46, close-spec-review-findings-2 (failure-reporting "Reader of reschedule output goes away": a closed output pipe on the task ID form with `--due` exits 141, writes nothing on standard error, and has applied the due time; F-02; B-131). The spec's own example runs at 08:00 with 09:00 as the result; the due time is checked here as a displayed time, since the clock is not set
$ tq add call
added #1  call
@stdout-closed
$ tq 1 --due +1h
[exit 141]
$ tq list
#1  -  <TIME>  call

## QA-218 midnight as a due word is the next midnight, tomorrow at 00:00 [due, when, add, list]
- origin: R-46, close-spec-review-findings-2 (due-expressions "Midnight as a word": `midnight` resolves to the next future occurrence like any other time of day, so at any time of day it is tomorrow at 00:00; F-12; B-131). The spec's example runs at 08:00. The day is not pinned here (the runner's clock cannot be set), only the time of day and that `midnight` and `tomorrow 00:00` give the same kind of display
$ tq when midnight
<ANY> 00:00
$ tq when tomorrow 00:00
<ANY> 00:00
$ tq add backup --due midnight
added #1  backup  (due <ANY> 00:00)
$ tq list
#1  -  <ANY> 00:00  backup
