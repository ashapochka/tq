# Spec-review gaps (close-spec-review-findings)

Written in R-38 for the change close-spec-review-findings: the behaviors that its delta specs
state and no scenario yet pinned (the whole-spec review of 2026-12-02, findings F-01, F-04,
F-05 and F-02). Each expected line is what the delta specs promise, checked against the
runner's first output.

## QA-207 A past date without a time of day is refused, and nothing is stored [due, add, when, errors]
- origin: R-38, close-spec-review-findings (due-expressions "Past date without a time of day", F-01 of the spec review of 2026-12-02; date-only input reads 09:00). QA-024 and QA-025 cover the explicit-time form
$ tq add write report --due 2020-01-01
! tq: The due time 2020-01-01 09:00 is in the past or now. It must be in the future.
[exit 1]
$ tq when 2020-01-01
! tq: The due time 2020-01-01 09:00 is in the past or now. It must be in the future.
[exit 1]
$ tq list
No tasks.

## QA-208 Several unknown IDs are named in one line, each once, in the order first given [errors, args, done, undo, rm, restore, purge]
- origin: R-38, close-spec-review-findings (task-completion, task-removal and task-purge: one error names every unknown ID, each once, in the order first given; F-04 of the spec review of 2026-12-02). QA-060 and QA-098 cover one unknown ID per line
$ tq add buy milk
added #1  buy milk
$ tq done 1
done #1  buy milk
$ tq done 8 7 8
! tq: There is no task #8. There is no task #7.
[exit 1]
$ tq done 7 8 7
! tq: There is no task #7. There is no task #8.
[exit 1]
$ tq undo 8 7 8
! tq: There is no task #8. There is no task #7.
[exit 1]
$ tq rm 8 7 8
! tq: There is no task #8. There is no task #7.
[exit 1]
$ tq restore 8 7 8
! tq: There is no task #8. There is no task #7.
[exit 1]
$ tq purge --yes 8 7 8
! tq: There is no task #8. There is no task #7.
[exit 1]
$ tq list
No tasks.
$ tq list --done
#1  -  <TIME>  buy milk

## QA-209 Unknown IDs are refused before the tasks in the bin, and purge checks them before the tasks not in the bin [errors, done, undo, purge]
- origin: R-38, close-spec-review-findings (task-completion: unknown IDs are checked before tasks in the bin; task-purge: unknown IDs are checked before tasks not in the bin; F-04 and F-05 of the spec review of 2026-12-02). QA-030 and QA-105 cover the bin and not-in-bin refusals with every ID known
$ tq add buy milk
added #1  buy milk
$ tq add second
added #2  second
$ tq done 1
done #1  buy milk
$ tq rm 2
removed #2  second  (restore with: tq restore 2)
$ tq done 2 7
! tq: There is no task #7.
[exit 1]
$ tq undo 2 7
! tq: There is no task #7.
[exit 1]
$ tq purge --yes 1 7
! tq: There is no task #7.
[exit 1]
$ tq list --bin
#2  -  <TIME>  second
$ tq list --done
#1  -  <TIME>  buy milk

## QA-210 A refusal for unknown IDs prints nothing on standard output [errors, rm, list]
- origin: R-38, close-spec-review-findings (task-removal: "A refusal for unknown IDs prints nothing on standard output", F-04 of the spec review of 2026-12-02)
$ tq add buy milk
added #1  buy milk
$ tq rm 1
removed #1  buy milk  (restore with: tq restore 1)
$ tq rm 1 7
! tq: There is no task #7.
[exit 1]
$ tq list --bin
#1  -  <TIME>  buy milk
$ tq list
No tasks.

## QA-211 list and add refuse an unknown or conflicting option with status 2, and change nothing [args, errors, list, add]
- origin: R-38, close-spec-review-findings (task-list and task-capture: usage errors say status 2, F-05 of the spec review of 2026-12-02). QA-028 and QA-068 pin the same statuses for other forms; `--bogus` is the unknown-option form the spec names
$ tq add buy milk
added #1  buy milk
$ tq list --bogus
! usage: tq list [-h] [--done | --bin]
! tq list: error: unrecognized arguments: --bogus
[exit 2]
$ tq list --done --bin
! usage: tq list [-h] [--done | --bin]
! tq list: error: argument --bin: not allowed with argument --done
[exit 2]
$ tq add --urgent call
! usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
! tq add: error: unrecognized arguments: --urgent
[exit 2]
$ tq list
#1  -  -  buy milk

## QA-212 A command that uses no tasks, and a mistake typed to add, create no data location [storage, errors, when, args, add]
- origin: R-38, close-spec-review-findings (task-storage "Which commands create the data location": `when` and `--help` create nothing, and a mistake typed to add on the first run creates nothing; F-02 of the spec review of 2026-12-02). The read-only data home makes a creation attempt fail, so the lines after `tq list` show that the attempt is made there and not in the other commands. QA-044 covers `add` and `list` in the same folder
@readonly
$ tq when tomorrow 9am
<TIME>
[exit 0]
$ tq --help
usage: tq <command> [options]
...
[exit 0]
$ tq add "   "
! tq: A title is required.
[exit 1]
$ tq add report --pri high
! usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
! tq add: error: unrecognized arguments: --pri
[exit 2]
$ tq list
! tq: Cannot create the data location <ANY>: you may not write to the folder that would contain it. Create it yourself or set XDG_DATA_HOME to a folder you own.
[exit 1]
