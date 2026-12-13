# Regrouped spec requirements (regroup-spec-requirements)

Written in R-70 for the change regroup-spec-requirements: the behaviors its delta specs state
that no scenario pinned on the installed command. The change moves text between specs and
changes no behavior, so the expected lines are what the delta specs promise, checked against
the spec wording. The quick check on a data location that exists without a task database
(task-reminders, "A quick check creates no database") is not written here: the runner has no
directive that makes such a data location (see R-70's entry).

## QA-236 An unknown TZ is warned about before a due-time error, which still exits 1 [when, due, errors]
- origin: specs due-expressions (requirement "An unknown time zone is reported", scenario "Unknown time zone warned about before an error", added by regroup-spec-requirements from the spec review); the warning moved there from failure-reporting (B-132). QA-070 covers the warning before a task error; this one is before a due-time error
@env TZ=Nowhere/Land
$ tq when blah
! tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; times are read and shown in UTC.
! tq: Unrecognized due time 'blah'. <ANY>
[exit 1]

## QA-237 The short help of the task ID form prints its usage and no task line [args, add, list]
- origin: specs task-show (requirement "Show tasks by ID", scenario "Short help for the task ID form", added by regroup-spec-requirements from F-03 of the whole-spec review of 2026-12-10). The whole help text is pinned, so a task line anywhere in it fails the scenario (unlisted lines fail); a change of the help wording needs this scenario updated. 60-handlers runs `tq restore 1 -h`, which is a command's help, not the ID form's
@db new
$ tq add buy milk
added #1  buy milk
$ tq 1 -h
usage: tq ID [ID ...] [--due WORD [WORD ...]]
<BLANK>
Show tasks by ID, or give them a new due time with --due.
<BLANK>
positional arguments:
  ID                    the task IDs, as '3' or '#3' (the second needs quotes
                        in most shells)
<BLANK>
options:
  -h, --help            show this help message and exit
  --due WORD [WORD ...]
                        the new due time; all following words up to the next
                        option are read: YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM,
                        leading zeros optional in the month, day and hour, not
                        in the minute (for example 2026-11-25 09:00 or
                        2027.1.31 9:00), a day or date with an optional time
                        (tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m,
                        +2h, +1d, +1h30m, in 2 hours, or HH:MM; or none to
                        remove the due time
[exit 0]
$ tq list
#1  -  -  buy milk
