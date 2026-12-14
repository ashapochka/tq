# Seed scenarios

One baseline scenario per area, written by hand when the QA tooling was built. The QA
engineer extends them with realistic sessions and corner cases in other files.

## QA-001 An empty database lists nothing [smoke, list]
- origin: seed
$ tq list
No tasks.

## QA-002 Add and list a task [smoke, add, list]
- origin: seed
$ tq add buy milk
added #1  buy milk
$ tq list
#1  -  -  buy milk

## QA-003 The help lists every command [smoke, args]
- origin: seed; expectation extended by settle-add-and-due-behavior (program-help: the help lists --version) and by reopen-and-purge (program-help: the list names undo and purge) and by add-task-notifications (program-help: the list names watch) and by reschedule-and-duplicate (R-32; program-help: the list names dup and the task ID form; the wording of the two new lines is not in a spec, so it is pinned as the program prints it) and by connect-google-calendar (R-85; program-help, requirement "The command list names the calendar command": the calendar line is the spec's exact text, and it comes last, as the program prints it)
$ tq --help
usage: tq <command> [options]
<BLANK>
A minimalist task tracker.
<BLANK>
options:
  -h, --help  show this help message and exit
  --version   show the installed version and exit
<BLANK>
commands:
  add      add a task (see 'tq add --help')
  dup      add a copy of a task, with a new due time if given (--due)
  list     show the active tasks, most urgent first (--done, --bin for the others)
  ID       show tasks by ID; with --due, give them a new due time (see 'tq 1 --help')
  done     mark tasks done; they leave the list and are kept
  undo     put done tasks back on the list
  rm       move tasks to the bin; nothing is erased
  restore  take tasks out of the bin
  purge    erase tasks in the bin for good; asks first
  when     show how a due time would be read, without adding a task
  watch    remind you of tasks as they come due (--once for a shell prompt)
  calendar connect a Google calendar for your tasks, or disconnect it

## QA-004 Priority is shown and ordered [priority, add, list]
- origin: seed
$ tq add errand -p low
added #1  errand  [low]
$ tq add report -p high
added #2  report  [high]
$ tq list
#2  high  -  report
#1  low   -  errand

## QA-005 A due time in a later year shows its year [due, add, when]
- origin: seed
$ tq add visa --due 2099-01-01 09:00
added #1  visa  (due Thu 1 Jan 2099 09:00)
$ tq when 2099-01-01 09:00
Thu 1 Jan 2099 09:00

## QA-006 Done tasks leave the list and keep a record [done, list]
- origin: seed
$ tq add buy milk
added #1  buy milk
$ tq done 1
done #1  buy milk
$ tq list
No tasks.
$ tq list --done
#1  -  <TIME>  buy milk

## QA-007 Remove and restore round trip [rm, restore, list]
- origin: seed
$ tq add call dentist
added #1  call dentist
$ tq rm 1
removed #1  call dentist  (restore with: tq restore 1)
$ tq list --bin
#1  -  <TIME>  call dentist
$ tq restore 1
restored #1  call dentist
$ tq list
#1  -  -  call dentist

## QA-008 An unknown ID is refused and changes nothing [errors, done]
- origin: seed
$ tq add first
added #1  first
$ tq done 1 7
! tq: There is no task #7.
[exit 1]
$ tq list
#1  -  -  first

## QA-009 Text that is not an ID is a usage error [args, errors]
- origin: seed
$ tq done milk
! usage: tq done [-h] ID [ID ...]
! tq done: error: argument ID: 'milk' is not a task ID. Write the number, like 3 or #3.
[exit 2]

## QA-010 A version 2 database is upgraded on first use [upgrade, storage]
- origin: seed
@db v2
$ tq list
...
$ tq done 1
done #1  earlier task one

## QA-011 A version 1 database is upgraded on first use [upgrade, storage]
- origin: seed
@db v1
$ tq list
...
$ tq add after the upgrade -p high
added #3  after the upgrade  [high]

## QA-012 Several commands at once all succeed [concurrency, done]
- origin: seed
$ tq add one
added #1  one
$ tq add two
added #2  two
$ tq add three
added #3  three
$ tq add four
added #4  four
@parallel 4
$ tq done 1
$ tq done 2
$ tq done 3
$ tq done 4
$ tq list
No tasks.
