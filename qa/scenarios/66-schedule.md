# Show, reschedule and duplicate (reschedule-and-duplicate)

Written in R-32 for the change reschedule-and-duplicate: the four behaviors it adds that the pack did
not yet cover, one scenario each. Far-future due times (2099) keep the expected lines
independent of the clock; the reminder scenario uses relative times and waits, as the watch
scenarios do.

## QA-189 A task ID as the first word shows the task in any state, with its marks [args, list, done, rm, errors]
- origin: R-32, reschedule-and-duplicate (task-show: "Show tasks by ID", "A shown task's line marks its state", "Unknown ID refused by the ID form", "A word that is not an ID refused by the ID form")
$ tq add first
added #1  first
$ tq add second
added #2  second
$ tq add third --due 2099-06-01 09:00
added #3  third  (due Mon 1 Jun 2099 09:00)
$ tq done 1
done #1  first
$ tq rm 2
removed #2  second  (restore with: tq restore 2)
$ tq done 3
done #3  third
$ tq rm 3
removed #3  third  (restore with: tq restore 3)
$ tq 1
#1  -  - (done)  first
$ tq 2
#2  -  - (in the bin)  second
$ tq 3
#3  -  Mon 1 Jun 2099 09:00 (done, in the bin)  third
$ tq 2 1 2
#2  -  - (in the bin)  second
#1  -  - (done)        first
$ tq 1 2 3
#1  -  - (done)                                 first
#2  -  - (in the bin)                           second
#3  -  Mon 1 Jun 2099 09:00 (done, in the bin)  third
$ tq 1 7
! tq: There is no task #7.
[exit 1]
$ tq 1 x
! usage: tq ID [ID ...] [--due WORD [WORD ...]]
! tq: error: argument ID: 'x' is not a task ID. Write the number, like 3 or #3.
[exit 2]
$ tq 1 -p high
! usage: tq ID [ID ...] [--due WORD [WORD ...]]
! tq: error: unrecognized arguments: -p high
[exit 2]
$ tq list
No tasks.

## QA-190 Reschedule gives active tasks a new due time or none, and refuses the rest, changing nothing [due, add, done, rm, args, errors, list]
- origin: R-32, reschedule-and-duplicate (task-rescheduling: "Reschedule tasks with --due", "A new due time is read as add reads it", "Only active tasks are rescheduled"; task-show, "A word that is not an ID" for `--due` alone). The wording of the past and unrecognized refusals is not in the spec, so only their key words are pinned. The refusal of `--due today` after 09:00 depends on the clock and is not in this scenario
$ tq add call dentist -p high --due 2099-06-01 09:00
added #1  call dentist  [high]  (due Mon 1 Jun 2099 09:00)
$ tq add second
added #2  second
$ tq 1 --due 2099-06-02 10:00
rescheduled #1  call dentist  [high]  (due Tue 2 Jun 2099 10:00)
$ tq list
#1  high  Tue 2 Jun 2099 10:00  call dentist
#2  -     -                     second
$ tq 1 2 1 --due 2099-06-03 10:00
rescheduled #1  call dentist  [high]  (due Wed 3 Jun 2099 10:00)
rescheduled #2  second  (due Wed 3 Jun 2099 10:00)
$ tq 2 --due NONE
rescheduled #2  second  (no due time)
$ tq 1 --due None
rescheduled #1  call dentist  [high]  (no due time)
$ tq list
#1  high  -  call dentist
#2  -     -  second
$ tq 1 --due
! usage: tq ID [ID ...] [--due WORD [WORD ...]]
! tq: error: argument --due: expected at least one argument
[exit 2]
$ tq 1 --due "2020-01-01 09:00"
! tq: <ANY>in the past<ANY>
[exit 1]
$ tq 1 --due blah
! tq: <ANY>blah<ANY>
[exit 1]
$ tq list
#1  high  -  call dentist
#2  -     -  second
$ tq add water plants
added #3  water plants
$ tq done 2 3
done #2  second
done #3  water plants
$ tq 3 2 --due 2099-06-02 10:00
! tq: Tasks #3 and #2 are done; put them back on the list first with: tq undo 3 2
[exit 1]
$ tq 3 --due 2099-06-02 10:00
! tq: Task #3 is done; put it back on the list first with: tq undo 3
[exit 1]
$ tq rm 1
removed #1  call dentist  (restore with: tq restore 1)
$ tq 1 --due 2099-06-02 10:00
! tq: Task #1 is in the bin; restore it first with: tq restore 1
[exit 1]
$ tq 7 --due 2099-06-02 10:00
! tq: There is no task #7.
[exit 1]
$ tq list --bin
#1  <ANY>  call dentist
$ tq list
No tasks.

## QA-191 A task reminded before a reschedule is reminded again at its new due time, and not before [watch, due]
- origin: R-32, reschedule-and-duplicate (task-reminders, "A rescheduled task is reminded at its new due time", "A rescheduled task is not reminded before its new due time" and "Each task is reminded once" (modified)). Waits about three minutes: 62 seconds for the first reminder; then the reschedule to two minutes ahead, checked at once (the task is not due yet: its due time is more than a minute away); then a 124-second wait. The reschedule is two minutes ahead, not one, so the check straight after it cannot fall on the due minute
$ tq add call mom --due +1m
added #1  call mom  (due <TIME>)
@lock 62
$ tq when 2099-01-01 09:00
Thu 1 Jan 2099 09:00
$ tq watch --once
due #1  call mom  (<TIME>)
$ tq 1 --due +2m
rescheduled #1  call mom  (due <TIME>)
$ tq watch --once
@lock 124
$ tq when 2099-01-01 09:00
Thu 1 Jan 2099 09:00
$ tq watch --once
due #1  call mom  (<TIME>)
$ tq watch --once

## QA-192 Dup copies a task in any state as a new active task, with a due time only if given [add, done, rm, due, args, errors, list]
- origin: R-32, reschedule-and-duplicate (task-duplication: "Duplicate a task", "Duplicate a done task", "Duplicate a task in the bin", "Unknown ID refused by dup", "Dup command line refused", "A copy's due time is read as add reads it"). The wording of the past and unrecognized refusals is not in the spec, so only their key words are pinned
$ tq add call dentist -p high --due 2099-06-01 09:00
added #1  call dentist  [high]  (due Mon 1 Jun 2099 09:00)
$ tq dup 1 --due 2099-06-02 09:00
added #2  call dentist  [high]  (due Tue 2 Jun 2099 09:00)
$ tq add water plants
added #3  water plants
$ tq done 3
done #3  water plants
$ tq dup 3 --due 2099-06-03 08:00
added #4  water plants  (due Wed 3 Jun 2099 08:00)
$ tq list --done
#3  -  <TIME>  water plants
$ tq rm 3
removed #3  water plants  (restore with: tq restore 3)
$ tq dup 3
added #5  water plants
$ tq dup 3 --due NONE
added #6  water plants
$ tq dup "#1"
added #7  call dentist  [high]
$ tq dup 99
! tq: There is no task #99.
[exit 1]
$ tq dup
! usage: tq dup [-h] [--due WORD [WORD ...]] ID
! tq dup: error: <ANY>
[exit 2]
$ tq dup 1 2
! usage: tq dup [-h] [--due WORD [WORD ...]] ID
! tq dup: error: <ANY>
[exit 2]
$ tq dup x
! usage: tq dup [-h] [--due WORD [WORD ...]] ID
! tq dup: error: <ANY>
[exit 2]
$ tq dup 1 -p low
! usage: tq dup [-h] [--due WORD [WORD ...]] ID
! tq dup: error: <ANY>
[exit 2]
$ tq dup 1 --due
! usage: tq dup [-h] [--due WORD [WORD ...]] ID
! tq dup: error: <ANY>
[exit 2]
$ tq dup 1 --due "2020-01-01 09:00"
! tq: <ANY>in the past<ANY>
[exit 1]
$ tq dup 1 --due blah
! tq: <ANY>blah<ANY>
[exit 1]
$ tq list
#1  high  Mon 1 Jun 2099 09:00  call dentist
#2  high  Tue 2 Jun 2099 09:00  call dentist
#7  high  -                     call dentist
#4  -     Wed 3 Jun 2099 08:00  water plants
#5  -     -                     water plants
#6  -     -                     water plants
