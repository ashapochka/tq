# Listing: overdue marking and the order of equal tasks

Written in R-27 for slim-test-layers, which cut end-to-end list tests whose checks the
in-process tests keep. These two check the installed command on the real clock and with
the real database: the overdue marking needs a due time to pass while the command runs,
which only a waiting scenario can show. QA-153 waits about 65 seconds in two `@lock` steps
(40 and 25) on `tq when` (which opens no database); each lock is shorter than the runner's
60-second cap on one command, and the wait is for the command after the locked one. A `+1m`
due time passes at most 60 seconds after its `add`, so the 65 seconds leave a margin of about
5 seconds. Every listing in QA-153 has one row, so no padding depends on the width of `<TIME>`.
QA-153 is in the slow set (tag `real-clock`, ADR-28): its point is the marking on the real
clock, so it does not use `@advance`, and it runs when a change touches the files that read
the clock or mark overdue, with `--slow`, `--all` or by ID.

## QA-153 A task is marked overdue once its due time has passed, a done task never is [list, due, add, done, real-clock]
- origin: R-27, slim-test-layers (task-list "Mark overdue tasks": a task whose due time is now or earlier gets `(overdue)`; "Done view is never marked overdue"; "Done and removed tasks are not listed"). The in-process tests use an injected clock, so this is the one check of the marking on the real clock. Rewritten in R-28: each listing has one row, so no padding depends on the width of `<TIME>` (the day-number cause of B-92 and QA-017)
$ tq add past plus one --due +1m
added #1  past plus one  (due <TIME>)
@lock 40
$ tq when 2099-01-01 09:00
Thu 1 Jan 2099 09:00
@lock 25
$ tq when 2099-01-01 09:00
Thu 1 Jan 2099 09:00
$ tq list
#1  -  <TIME> (overdue)  past plus one
$ tq done 1
done #1  past plus one
$ tq list --done
#1  -  <TIME>  past plus one
$ tq list
No tasks.
$ tq add far future --due 2099-01-01 09:00
added #2  far future  (due Thu 1 Jan 2099 09:00)
$ tq list
#2  -  Thu 1 Jan 2099 09:00  far future

## QA-154 Equal priority and due time are listed by ID, and the earlier due time comes first [list, priority, due]
- origin: R-27, slim-test-layers (task-list "Same priority and due time ordered by ID" and "Soonest due time first within a priority"; the cut end-to-end ordering test was kept only in-process)
$ tq add tie second -p high --due 2099-01-01 09:00
added #1  tie second  [high]  (due Thu 1 Jan 2099 09:00)
$ tq add tie first -p high --due 2099-01-01 09:00
added #2  tie first  [high]  (due Thu 1 Jan 2099 09:00)
$ tq add ahead -p high --due 2099-01-01 08:00
added #3  ahead  [high]  (due Thu 1 Jan 2099 08:00)
$ tq list
#3  high  Thu 1 Jan 2099 08:00  ahead
#1  high  Thu 1 Jan 2099 09:00  tie second
#2  high  Thu 1 Jan 2099 09:00  tie first
