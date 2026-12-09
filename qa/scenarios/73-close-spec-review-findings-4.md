# Spec-review findings 4 (close-spec-review-findings-4)

Written in R-62 for the change close-spec-review-findings-4 (B-169): the behaviors that its delta
specs state and no scenario yet pinned on the installed command, one scenario per gap. Each
expected line is what the delta specs promise, checked against the spec wording, not copied from
the first output. The 4400-digit IDs are written with `<DIGITS:4400>` (a 1 and then zeros, 4400
digits in all), the runner's own form for a long ID, rather than the `1234567890` repeat: the
length is what the spec names. The runner's clock cannot be set to a given time (only moved
forward with `@advance`), so the scenarios here hold at any time of day: the one case that needs
a day whose 09:00 has passed (`tq dup "#01" --due today`, and its reschedule twin) is not written,
see R-62's entry.

## QA-226 The bare ID form refuses an ID of 4400 digits, alone and with --due [args, errors, due, list]
- origin: R-62, close-spec-review-findings-4 (task-show "An ID of thousands of digits is an unknown ID for the ID form" and its twin "with --due", F-01; B-169). QA-051 covers that length for done, QA-171 for undo, QA-172 and QA-173 for purge; the bare ID form is new here
@db new
$ tq add first
added #1  first
$ tq <DIGITS:4400>
! tq: There is no task #<DIGITS:4400>.
[exit 1]
$ tq <DIGITS:4400> --due +1h
! tq: There is no task #<DIGITS:4400>.
[exit 1]
$ tq list
#1  -  -  first

## QA-227 dup refuses ID 0, leading zeros, a 20-digit ID and an ID of 4400 digits, and adds nothing [args, errors, add, list]
- origin: R-62, close-spec-review-findings-4 (task-duplication "ID 0 is an unknown ID for dup", "An ID with leading zeros is named without them by dup", "A very long ID is an unknown ID for dup" and "An ID of thousands of digits is an unknown ID for dup"; F-02; B-169). QA-192 covers `dup 99`, and the bare ID form and purge cover the other lengths elsewhere; dup's own lines are new here
@db new
$ tq add first
added #1  first
$ tq dup 0
! tq: There is no task #0.
[exit 1]
$ tq dup 007
! tq: There is no task #7.
[exit 1]
$ tq dup 99999999999999999999
! tq: There is no task #99999999999999999999.
[exit 1]
$ tq dup <DIGITS:4400>
! tq: There is no task #<DIGITS:4400>.
[exit 1]
$ tq list
#1  -  -  first

## QA-228 A due time with other words after it is refused by the ID form and by dup, with no title advice [due, args, errors, list]
- origin: R-62, close-spec-review-findings-4 (task-rescheduling "Rescheduling gives no title advice for words after a due time", scenario "Reschedule to a due time followed by other words"; task-duplication "Dup gives no title advice for words after a due time", scenario "Dup to a due time followed by other words"; F-03; B-169). QA-220 covers the same words after `add`, and QA-061 covers `when` and `add`; the ID form and dup are new here
@db new
$ tq add buy milk
added #1  buy milk
$ tq 1 --due fri 5pm call
! tq: <ANY>Only 'fri 5pm' reads as a due time.
[exit 1]
$ tq dup 1 --due fri 5pm call
! tq: <ANY>Only 'fri 5pm' reads as a due time.
[exit 1]
$ tq list
#1  -  -  buy milk

## QA-229 A repeated --due in dup keeps the last value [add, due, args, errors]
- origin: R-62, close-spec-review-findings-4 (task-duplication "A repeated due option keeps the last value in dup"; F-04; B-169). QA-064 covers a repeated `--due` for `add`; this is dup's own line, and the copy's time is shown as a displayed time, since the runner's clock cannot be set
@db new
$ tq add first
added #1  first
$ tq dup 1 --due blah --due +1h
added #2  first  (due <TIME>)
[exit 0]

## QA-230 A task in the bin past its due time is shown without the overdue mark [list, due, rm, args]
- origin: R-62, close-spec-review-findings-4 (task-show "A task in the bin past its due time is not shown overdue", found in the change's spec review; B-169). QA-153 shows the overdue mark on the real clock for active tasks, and QA-189 shows the in-bin mark for a task in the future; the in-bin mark past the due time is new here. The clock is moved two hours ahead (`@advance`), so the task is past its due time
@db new
$ tq add stand-up --due +1h
added #1  stand-up  (due <TIME>)
$ tq rm 1
removed #1  stand-up  (restore with: tq restore 1)
@advance 7200
$ tq 1
#1  -  <TIME> (in the bin)  stand-up
[exit 0]

## QA-231 purge with no ID, or with --all and an ID, refused as a usage error without --yes [purge, args, errors, list]
- origin: R-62, close-spec-review-findings-4 (task-purge "Refuse unknown task IDs and bad command lines for purge", the two usage errors quoted as whole lines; F-05; B-169). QA-099 pins the same two messages with `--yes` and `--all 1` after it; the forms here are the bare command and `1 --all` without `--yes`, which must give the usage error before any question
@db new
$ tq add buy milk
added #1  buy milk
$ tq rm 1
removed #1  buy milk  (restore with: tq restore 1)
$ tq purge
! usage: <ANY>
! tq purge: error: give task IDs, or --all for every task in the bin
[exit 2]
$ tq purge 1 --all
! usage: <ANY>
! tq purge: error: give task IDs or --all, not both
[exit 2]
$ tq list --bin
#1  -  <TIME>  buy milk

## QA-232 purge refuses an unknown ID, a task not in the bin, and an empty bin without waiting for a write lock [purge, args, errors, concurrency]
- origin: R-62, close-spec-review-findings-4 (task-purge "Purge refuses an unknown ID while another program writes", "Purge refuses a task not in the bin while another program writes" and "Purge of an empty bin while another program writes", F-07; B-169). QA-205 covers the listing and the question under a lock, QA-165 the refusals at a terminal without one. Each refusal must come at once: a command that waited would print the busy line after the runner's 2-second wait, while the lock is still held (`@lock` in qa/README.md; the runner's own install waits 2 seconds)
@db new
$ tq add buy milk
added #1  buy milk
@lock 3
$ tq purge --yes 7
! tq: There is no task #7.
[exit 1]
@lock 3
$ tq purge --yes 1
! tq: Task #1 is not in the bin; remove it first with: tq rm 1
[exit 1]
@lock 3
$ tq purge --all
Nothing in the bin.
[exit 0]
$ tq list
#1  -  -  buy milk
