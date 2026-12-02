# Command handlers after the split

Written in R-09 for split-cli-service-store (a refactor: the command handlers, the service
and the store changes moved into new modules; no behavior may change). Each scenario
exercises one handler or one path that now lives in its own module.

## QA-057 Help for every command prints usage, exits 0 and changes nothing [args, add, list, done, rm, restore, when]
- origin: R-09, split-cli-service-store (dispatch table and handlers moved); argparse help is not in a spec, so only the usage line and the exit status are asserted
$ tq add keep me
added #1  keep me
$ tq add --help
usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
...
$ tq when --help
usage: tq when [-h] words [words ...]
...
$ tq list --help
usage: tq list [-h] [--done | --bin]
...
$ tq done 1 --help
usage: tq done [-h] ID [ID ...]
...
$ tq rm 1 --help
usage: tq rm [-h] ID [ID ...]
...
$ tq restore 1 -h
usage: tq restore [-h] ID [ID ...]
...
$ tq list
#1  -  -  keep me

## QA-058 Every changing command reports a corrupt database once, and when needs no database [storage, errors, done, rm, restore, list, add, when]
- origin: R-09, split-cli-service-store (done, rm and restore now reach the store through its changes object); specs failure-reporting (file is not a task database). Extends QA-045, which covers done, list, add and list --bin.
@db corrupt
$ tq rm 1 2
! tq: <ANY>tq.db is not a tq task database.<ANY>
[exit 1]
$ tq restore 1
! tq: <ANY>tq.db is not a tq task database.<ANY>
[exit 1]
$ tq done 1 2 3
! tq: <ANY>tq.db is not a tq task database.<ANY>
[exit 1]
$ tq list --done
! tq: <ANY>tq.db is not a tq task database.<ANY>
[exit 1]
@stdin buy milk
$ tq add
! Title: <ANY>
! tq: <ANY>tq.db is not a tq task database.<ANY>
[exit 1]
$ tq when 2099-01-02 14:00
Fri 2 Jan 2099 14:00

## QA-059 Repeated done, rm and restore say so, one line per ID in the order given [done, rm, restore, list]
- origin: R-09, split-cli-service-store; README (repeating a command is harmless and says so), specs task-completion and task-removal
$ tq add a
added #1  a
$ tq add b
added #2  b
$ tq add c
added #3  c
$ tq done 1
done #1  a
$ tq done 1 2 3
#1 is already done
done #2  b
done #3  c
$ tq rm 3
removed #3  c  (restore with: tq restore 3)
$ tq rm 3
#3 is already in the bin
$ tq restore 3 1
restored #3  c
#1 is not in the bin
$ tq done 3 1
#3 is already done
#1 is already done
$ tq list
No tasks.
$ tq list --done
#3  -  <TIME>  c
#2  -  <TIME>  b
#1  -  <TIME>  a
$ tq list --bin
Nothing in the bin.

## QA-060 Unknown IDs are named, whichever position and command, and nothing changes [done, rm, restore, errors, list]
- origin: R-09, split-cli-service-store; specs task-completion and task-removal (unknown ID changes nothing and names it)
$ tq add a
added #1  a
$ tq add b
added #2  b
$ tq rm 4 1
! tq: There is no task #4.<ANY>
[exit 1]
$ tq done 1 5 2
! tq: There is no task #5.<ANY>
[exit 1]
$ tq restore 1 6
! tq: There is no task #6.<ANY>
[exit 1]
$ tq list
#1  -  -  a
#2  -  -  b
$ tq list --done
No done tasks.
$ tq list --bin
Nothing in the bin.

## QA-061 when and add give the same error when due words swallow other words; only add names the -- separator [when, add, due, errors]
- origin: R-09, split-cli-service-store (check_due_text moved to service/due_text.py and is used by two handlers in capture.py); specs due-preview (same errors as add), task-capture (due value spanning several words); expectation changed by settle-add-and-due-behavior (when no longer gets add's title advice)
$ tq when tomorrow 9am call dentist
! tq: Unrecognized due time 'tomorrow 9am call dentist'. <ANY> Only 'tomorrow 9am' reads as a due time.
[exit 1]
$ tq add --due tomorrow 9am call dentist
! tq: Unrecognized due time 'tomorrow 9am call dentist'. <ANY>--<ANY>
[exit 1]
$ tq add call dentist --due tomorrow 9am call
! tq: Unrecognized due time 'tomorrow 9am call'. <ANY>--<ANY>
[exit 1]
$ tq when 2099-01-02 call
! tq: Unrecognized due time '2099-01-02 call'. <ANY> Only '2099-01-02' reads as a due time.
[exit 1]
$ tq add --due 2099-01-02 -- call dentist
added #1  call dentist  (due Fri 2 Jan 2099 09:00)
$ tq list
#1  -  Fri 2 Jan 2099 09:00  call dentist
