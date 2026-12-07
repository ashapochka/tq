# Spec-review findings 3 (close-spec-review-findings-3)

Written in R-52 for the change close-spec-review-findings-3 (B-154): the behaviors that its delta
specs state and no scenario yet pinned on the installed command. Each expected line is what the
delta specs promise, checked against the spec wording, not copied from the first output. The
runner's clock cannot be set to a given time (only moved forward with `@advance`), so the
exact-time case of due-expressions "Time of day equal to now" is not written here (see R-52's
entry).

## QA-219 Help words after the separator of add are a title [add, args, list]
- origin: close-spec-review-findings-3 (program-help "Help words after the separator of add are a title", F-01 of the whole-spec review of 2026-12-07; B-154). QA-067 and QA-068 cover a dash title word after `--`, not `-h` or `--help`
$ tq add -- -h
added #1  -h
$ tq add -- --help
added #2  --help
$ tq list
#1  -  -  -h
#2  -  -  --help

## QA-220 A due expression with title words on both sides is refused, and nothing is stored [add, due, errors, list]
- origin: close-spec-review-findings-3 (task-capture "Title words on both sides of the due expression", F-04 of the whole-spec review of 2026-12-07; B-154). QA-061 covers the title words after a due expression, and `when`; the words on both sides are new
$ tq add call --due fri 5pm dentist
! tq: <ANY>Only 'fri 5pm' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.
[exit 1]
$ tq list
No tasks.

## QA-221 A data location that cannot be entered is refused by add before the title prompt [add, errors, storage]
- origin: close-spec-review-findings-3 (task-capture "Data location that cannot be entered refused before the title prompt", F-06 of the whole-spec review of 2026-12-07; B-154). QA-178 gives the same line for add with a title; this one has no title words, so the prompt must not appear
@db new
@noenter
@stdin buy milk
$ tq add
! tq: Cannot open the data location <ANY>: permission denied. Check that you may open that folder and read and write the files in it.
[exit 1]

## QA-222 Several unknown IDs given to the bare ID form are named in one line, with and without --due [args, errors, due, list]
- origin: close-spec-review-findings-3 (task-show "Several unknown IDs refused by the ID form" and its twin "with --due", F-03 of the whole-spec review of 2026-12-07; B-154). QA-208 covers the one-line form for done, undo, rm, restore and purge, not the bare ID form
$ tq add call
added #1  call
$ tq 8 7 8
! tq: There is no task #8. There is no task #7.
[exit 1]
$ tq 8 7 8 --due +1h
! tq: There is no task #8. There is no task #7.
[exit 1]
$ tq list
#1  -  -  call

## QA-223 A task ID given 1001 times counts towards the limit of the bare ID form [args, errors, due, list]
- origin: close-spec-review-findings-3 (task-show "Repeated IDs count towards the limit for the ID form", F-05 of the whole-spec review of 2026-12-07; B-154). QA-079 covers 1001 distinct IDs for done, rm and restore; this is the bare ID form with one ID given 1001 times
$ tq add call
added #1  call
$ tq 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1
! tq: At most 1000 task IDs can be given at once; 1001 were given.
[exit 1]
$ tq list
#1  -  -  call

## QA-224 A task whose due time was removed is not reminded by a quick check [watch, due, list]
- origin: close-spec-review-findings-3 (task-reminders "A task whose due time was removed is not reminded", F-07 of the whole-spec review of 2026-12-07; B-154). The clock is moved two hours ahead after the due time is removed, so the task would be due at the check if it still had its due time; QA-174 and QA-191 show a quick check reminding a task after `@advance`
@db new
$ tq add call mom --due +1h
added #1  call mom  (due <TIME>)
$ tq 1 --due none
rescheduled #1  call mom  (no due time)
@advance 7200
$ tq watch --once
$ tq list
#1  -  -  call mom

## QA-225 A quick check creates no data location, and plain watch tries to create it [watch, storage, errors]
- origin: close-spec-review-findings-3 (task-storage "Plain watch creates the task database", F-08 of the whole-spec review of 2026-12-07; B-154, and the Lead's assumption that plain watch creates the data location as every command that uses the tasks does). On a writable folder the creation cannot be seen from the commands, so a read-only data home shows it: a quick check creates nothing and is silent, and plain watch reports the creation that fails. QA-121 covers the quick check on a writable folder; QA-126 covers Ctrl-C on a new data location
@readonly
$ tq watch --once
$ tq watch
! tq: Cannot create the data location <ANY>: you may not write to the folder that would contain it. Create it yourself or set XDG_DATA_HOME to a folder you own.
[exit 1]
