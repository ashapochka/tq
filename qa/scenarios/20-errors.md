# Errors and usage

Mistakes a user makes: each should be one clear line, a non-zero exit status, and no
change to the stored tasks. Written in R-01 from the specs and the README.

## QA-024 Refused due times print one line and add nothing [due, add, errors]
- origin: R-01, charter "Fat-finger day"; specs task-capture (past, zero offset, unrecognized, impossible, ambiguous, bare hour, swallowed title); the refusal lines of the numeric dates follow explain-numeric-date-refusal (B-196), with the clock pinned so the example's year is fixed
@clock 2026-11-24 09:00
$ tq add report --due 2020-01-01 09:00
! tq: The due time 2020-01-01 09:00 is in the past or now. It must be in the future.
[exit 1]
$ tq add call --due +0m
! tq: The due time <ANY> is in the past or now. It must be in the future.
[exit 1]
$ tq add report --due blah blah
! tq: Unrecognized due time 'blah blah'. Use YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in the month, day and hour, not in the minute (for example 2026-11-25 09:00 or 2027.1.31 9:00), a day or date with an optional time (tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m, +2h, +1d, +1h30m, in 2 hours, or HH:MM.
[exit 1]
$ tq add call --due 9
! tq: Unrecognized due time '9'. Use <ANY>
[exit 1]
$ tq add report --due 2026-13-45 25:99
! tq: '2026-13-45 25:99' is not a real date and time. Use YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in the month, day and hour, not in the minute (for example 2026-11-25 09:00 or 2027.1.31 9:00), a day or date with an optional time (tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m, +2h, +1d, +1h30m, in 2 hours, or HH:MM.
[exit 1]
$ tq add report --due 3/4 10:00
! tq: '3/4' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31.
[exit 1]
$ tq add report --due 03.04.2026
! tq: '03.04.2026' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31.
[exit 1]
$ tq add report --due 11-25
! tq: '11-25' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31.
[exit 1]
$ tq add --due tomorrow 9am call dentist
! tq: Unrecognized due time 'tomorrow 9am call dentist'. <ANY> If the rest is your title, put the title first, or write -- after the due time.
[exit 1]
$ tq add report --due 24:00
! tq: '24:00' is not a real date and time. Use YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in the month, day and hour, not in the minute (for example 2026-11-25 09:00 or 2027.1.31 9:00), a day or date with an optional time (tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m, +2h, +1d, +1h30m, in 2 hours, or HH:MM.
[exit 1]
$ tq add report --due lundi
! tq: Unrecognized due time 'lundi'. <ANY>
[exit 1]
$ tq add report --due
! usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
! tq add: error: argument --due: expected at least one argument
[exit 2]
$ tq list
No tasks.

## QA-025 when refuses exactly what add refuses, and adds nothing [when, errors]
- origin: R-01; specs due-preview (same errors as add); the refusal line follows explain-numeric-date-refusal (B-196), with the clock pinned so the example's year is fixed
@clock 2026-11-24 09:00
$ tq when 3/4 10:00
! tq: '3/4' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31.
[exit 1]
$ tq when 2020-01-01 09:00
! tq: The due time 2020-01-01 09:00 is in the past or now. It must be in the future.
[exit 1]
$ tq when blah blah
! tq: Unrecognized due time 'blah blah'. <ANY>
[exit 1]
$ tq when 2099-02-29
! tq: '2099-02-29' is not a real date and time. Use YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in the month, day and hour, not in the minute (for example 2026-11-25 09:00 or 2027.1.31 9:00), a day or date with an optional time (tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m, +2h, +1d, +1h30m, in 2 hours, or HH:MM.
[exit 1]
$ tq when
! usage: tq when [-h] words [words ...]
! tq when: error: the following arguments are required: words
[exit 2]
$ tq list
No tasks.

## QA-026 Refused priorities list the accepted values and add nothing [priority, errors]
- origin: R-01, corner-case class "Priorities"; specs task-priority (reject an invalid priority)
$ tq add call dentist -p urgent
! tq: Unknown priority 'urgent'. Use high, medium or low (or h, m, l, or 1, 2, 3).
[exit 1]
$ tq add call dentist -p 4
! tq: Unknown priority '4'. Use high, medium or low (or h, m, l, or 1, 2, 3).
[exit 1]
$ tq add call dentist -p 0
! tq: Unknown priority '0'. Use high, medium or low (or h, m, l, or 1, 2, 3).
[exit 1]
$ tq add call dentist -p hi
! tq: Unknown priority 'hi'. Use high, medium or low (or h, m, l, or 1, 2, 3).
[exit 1]
$ tq add -pp call dentist
! usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
! tq add: error: unrecognized arguments: -pp
! tq add: if '-pp' is part of the title, write -- before the title words.
! tq add: for a priority, write -p high (with a space).
[exit 2]
$ tq add call dentist -p
! usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
! tq add: error: argument -p/--priority: expected one argument
! tq add: for a priority, write -p high (with a space).
[exit 2]
$ tq list
No tasks.

## QA-027 Empty titles are refused, typed or at the prompt [add, errors]
- origin: R-01, corner-case class "Titles"; specs task-capture (reject an empty title, prompt answered with an empty line)
$ tq add "   "
! tq: A title is required.
[exit 1]
$ tq add ""
! tq: A title is required.
[exit 1]
@stdin
$ tq add
! Title: <ANY>
! tq: A title is required.
[exit 1]
@stdin \nsecond line is not read
$ tq add --due 2099-01-02 09:00
! Title: <ANY>
! tq: A title is required.
[exit 1]
$ tq add --
! Title: <ANY>
! tq: A title is required.
[exit 1]
$ tq list
No tasks.

## QA-028 Usage mistakes are refused with a usage line [args, errors, list]
- origin: R-01, charter "Fat-finger day"; specs task-list (only a view option), task-completion and task-removal (no ID given); R-23, program-help (the command list names undo and purge); R-24, program-help (the command list names watch, add-task-notifications); R-32, program-help (the command list names dup and the task ID form, reschedule-and-duplicate; the two new lines are pinned as the program prints them); R-85, program-help (requirement "The command list names the calendar command": the calendar line is the spec's exact text)
$ tq add buy milk
added #1  buy milk
$ tq frob
! tq: unknown command 'frob'. Try 'tq --help'.
[exit 2]
$ tq ADD x
! tq: unknown command 'ADD'. Try 'tq --help'.
[exit 2]
$ tq
! usage: tq <command> [options]
! 
! A minimalist task tracker.
! 
! options:
!   -h, --help  show this help message and exit
!   --version   show the installed version and exit
! 
! commands:
!   add      add a task (see 'tq add --help')
!   dup      add a copy of a task, with a new due time if given (--due)
!   list     show the active tasks, most urgent first (--done, --bin for the others)
!   ID       show tasks by ID; with --due, give them a new due time (see 'tq 1 --help')
!   done     mark tasks done; they leave the list and are kept
!   undo     put done tasks back on the list
!   rm       move tasks to the bin; nothing is erased
!   restore  take tasks out of the bin
!   purge    erase tasks in the bin for good; asks first
!   when     show how a due time would be read, without adding a task
!   watch    remind you of tasks as they come due (--once for a shell prompt)
!   calendar connect a Google calendar for your tasks, or disconnect it
[exit 2]
$ tq list soon
! usage: tq list [-h] [--done | --bin]
! tq list: error: unrecognized arguments: soon
[exit 2]
$ tq list --done --bin
! usage: tq list [-h] [--done | --bin]
! tq list: error: argument --bin: not allowed with argument --done
[exit 2]
$ tq list -d
! usage: tq list [-h] [--done | --bin]
! tq list: error: unrecognized arguments: -d
[exit 2]
$ tq done
! usage: tq done [-h] ID [ID ...]
! tq done: error: the following arguments are required: ID
[exit 2]
$ tq rm
! usage: tq rm [-h] ID [ID ...]
! tq rm: error: the following arguments are required: ID
[exit 2]
$ tq restore
! usage: tq restore [-h] ID [ID ...]
! tq restore: error: the following arguments are required: ID
[exit 2]
$ tq list
#1  -  -  buy milk

## QA-029 Malformed IDs are usage errors and change nothing [args, errors, done, rm]
- origin: R-01, corner-case class "IDs"; specs task-completion (text that is not an ID)
$ tq add buy milk
added #1  buy milk
$ tq done -1
! usage: tq done [-h] ID [ID ...]
! tq done: error: argument ID: '-1' is not a task ID. Write the number, like 3 or #3.
[exit 2]
$ tq done ##1
! usage: tq done [-h] ID [ID ...]
! tq done: error: argument ID: '##1' is not a task ID. Write the number, like 3 or #3.
[exit 2]
$ tq done 1.0
! usage: tq done [-h] ID [ID ...]
! tq done: error: argument ID: '1.0' is not a task ID. Write the number, like 3 or #3.
[exit 2]
$ tq rm 1 x
! usage: tq rm [-h] ID [ID ...]
! tq rm: error: argument ID: 'x' is not a task ID. Write the number, like 3 or #3.
[exit 2]
$ tq done 0
! tq: There is no task #0.
[exit 1]
$ tq list
#1  -  -  buy milk

## QA-030 One unknown or binned ID makes rm, restore and done change nothing [rm, restore, done, errors]
- origin: R-01, corner-case class "State combinations"; specs task-removal and task-completion (all or none)
$ tq add first
added #1  first
$ tq add second
added #2  second
$ tq rm 1 7
! tq: There is no task #7.
[exit 1]
$ tq list
#1  -  -  first
#2  -  -  second
$ tq rm 2
removed #2  second  (restore with: tq restore 2)
$ tq restore 2 9
! tq: There is no task #9.
[exit 1]
$ tq done 1 2
! tq: Task #2 is in the bin; restore it first with: tq restore 2
[exit 1]
$ tq list
#1  -  -  first
$ tq list --done
No done tasks.
$ tq list --bin
#2  -  <TIME>  second
$ tq restore 7
! tq: There is no task #7.
[exit 1]

## QA-031 A task ID beyond 64 bits is refused with one line [args, errors, done, rm, restore]
- origin: R-01, corner-case class "IDs" (huge); defect D-01, verified in R-03
$ tq add first
added #1  first
$ tq done 99999999999999999999
! tq: There is no task #99999999999999999999.
[exit 1]
$ tq rm 1 99999999999999999999
! tq: There is no task #99999999999999999999.
[exit 1]
$ tq restore 9223372036854775808
! tq: There is no task #9223372036854775808.
[exit 1]
$ tq list
#1  -  -  first

## QA-032 The largest 64-bit ID is an ordinary unknown ID [args, errors, done]
- origin: R-01, corner-case class "IDs" (boundary next to D-01)
$ tq done 9223372036854775807
! tq: There is no task #9223372036854775807.
[exit 1]

## QA-033 The day before 31 Dec 9999 can be previewed, and that day is too far [due, when, errors]
- origin: R-01, corner-case class "Due times" (far future); defect D-04; expectation changed by settle-add-and-due-behavior (the user chose an honest message over accepting the last day)
$ tq when 9999-12-30 09:00
Thu 30 Dec 9999 09:00
$ tq when 9999-12-31 23:59
! tq: '9999-12-31 23:59' is too far in the future; tq accepts due times before 31 Dec 9999.
[exit 1]

## QA-034 A due value that starts with a dash is reported as an unrecognized due time [due, when, errors]
- origin: R-01, corner-case class "Due times" (negative offset); defect D-05
$ tq when -1h
! tq: Unrecognized due time '-1h'. Use <ANY>
[exit 1]
$ tq add call --due -1h
! tq: Unrecognized due time '-1h'. Use <ANY>
[exit 1]
$ tq list
No tasks.

## QA-035 list refuses an abbreviated view option [list, args, errors]
- origin: R-01, specs task-list (accepts only --done or --bin); defect D-06
$ tq add buy milk
added #1  buy milk
$ tq list --don
! usage: tq list [-h] [--done | --bin]
! tq list: error: unrecognized arguments: --don
[exit 2]
