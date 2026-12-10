# task-purge Specification

## Purpose

Lets a user erase tasks for good, so that something private or no longer wanted leaves tq: only tasks already in the bin can be erased, the user sees them and agrees first (or passes `--yes`), and nothing is erased by an answer that did not come from a terminal.

## Requirements

### Requirement: Erase tasks from the bin for good
The system SHALL provide a `purge` command that takes task IDs, written `3` or `#3`, or `--all` for every task in the bin. It SHALL first show, as a prompt (program-help), the tasks it would erase in the line format of `list --bin` and the question `Erase <n> task for good? [y/N]` (`tasks` for more than one). On `y` or `yes`, in any letter case and with spaces around it, it SHALL erase them, print `erased #<id>  <title>` per task, and exit with status 0. A repeated ID counts once.

#### Scenario: Purge after confirming
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge 1` at a terminal and answers `y`
- **THEN** the command prints the line `#1  -  Tue 24 Nov 08:00  buy milk`
- **AND** the command asks `Erase 1 task for good? [y/N]` on standard error
- **AND** the command prints the line `erased #1  buy milk`
- **AND** the command exits with status 0
- **AND** `tq list --bin` prints `Nothing in the bin.`

#### Scenario: Purge accepts yes in any letter case
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge 1` at a terminal and answers `Yes`
- **THEN** the command prints the line `erased #1  buy milk`
- **AND** `tq list --bin` prints `Nothing in the bin.`

#### Scenario: Purge accepts yes with spaces around it
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge 1` at a terminal and answers `  yes  `
- **THEN** the command prints the line `erased #1  buy milk`
- **AND** `tq list --bin` prints `Nothing in the bin.`

#### Scenario: Purge the whole bin
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add first`, then `tq add second`, then `tq add third`
- **AND** the local time is now 08:00
- **AND** the user has run `tq rm 1`
- **AND** the local time is now 09:00
- **AND** the user has run `tq rm 3`
- **WHEN** the user runs `tq purge --all` at a terminal and answers `y`
- **THEN** the command asks `Erase 2 tasks for good? [y/N]`
- **AND** the command prints the line `erased #3  third` and then the line `erased #1  first`
- **AND** `tq list --bin` prints `Nothing in the bin.`
- **AND** `tq list` prints the line `#2  -  -  second`

#### Scenario: A repeated ID is purged once
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --yes 1 1`
- **THEN** standard output holds exactly the line `erased #1  buy milk`
- **AND** the command exits with status 0

### Requirement: Purge keeps the order of its tasks
The system SHALL print the tasks of a `purge` command and its `erased` lines in the order the IDs were given, or for `--all` in the order `list --bin` shows them.

#### Scenario: Purge lists the tasks in the order the IDs were given
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1 2`
- **WHEN** the user runs `tq purge 2 1` at a terminal and answers `y`
- **THEN** the command prints the line `#2  -  Tue 24 Nov 08:00  second` and then the line `#1  -  Tue 24 Nov 08:00  first`
- **AND** the command prints the line `erased #2  second` and then the line `erased #1  first`

#### Scenario: Purge erases in the order the IDs were given
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1 2`
- **WHEN** the user runs `tq purge --yes 2 1`
- **THEN** the command prints the line `erased #2  second` and then the line `erased #1  first`

### Requirement: Purge with --yes erases without asking
The system SHALL erase the tasks of a `purge` command given `--yes` (or `-y`) without printing them or asking, and print only the `erased` lines.

#### Scenario: Purge without asking
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --yes 1`
- **THEN** standard output holds exactly the line `erased #1  buy milk`
- **AND** the command exits with status 0
- **AND** `tq list --bin` prints `Nothing in the bin.`

#### Scenario: Purge with the short form of yes
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge -y 1`
- **THEN** standard output holds exactly the line `erased #1  buy milk`
- **AND** `tq list --bin` prints `Nothing in the bin.`

#### Scenario: Purge the whole bin without asking
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 2`
- **WHEN** the user runs `tq purge --yes --all`
- **THEN** standard output holds exactly the line `erased #2  second`
- **AND** `tq list` prints the line `#1  -  -  first`

### Requirement: An erased task is gone for good
The system SHALL treat an erased task as one that no longer exists, for every command; its ID stays used, as task-capture's "Task identifiers are never reused" says.

#### Scenario: A purged task no longer exists
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **AND** the user has run `tq purge --yes 1`
- **WHEN** the user runs `tq restore 1`
- **THEN** the command prints `tq: There is no task #1.` and exits with status 1

#### Scenario: A purged task's ID is not given again
- **GIVEN** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **AND** the user has run `tq purge --yes 1`
- **WHEN** the user runs `tq add second`
- **THEN** the command prints a line starting `added #2  second`

### Requirement: Purge erases nothing unless the user agrees
The system SHALL erase nothing when the user answers the question with anything other than `y` or `yes` (in any letter case, with spaces around it), with an empty line, or with the end of input: it SHALL then print the error `tq: Nothing erased.` and exit with status 1. When interrupted at the question it SHALL erase nothing and exit with status 130.

#### Scenario: Purge declined
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge 1` at a terminal and answers `n`
- **THEN** the command prints `tq: Nothing erased.` and exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

#### Scenario: An empty answer declines purge
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge 1` at a terminal and answers with an empty line
- **THEN** the command prints `tq: Nothing erased.` and exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

#### Scenario: End of input declines purge
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge 1` at a terminal and ends the input without answering
- **THEN** the command prints `tq: Nothing erased.` and exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

#### Scenario: Purge interrupted at the question
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge 1` at a terminal and presses Ctrl-C at the question
- **THEN** the command exits with status 130
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

### Requirement: Purge asks only at a terminal
The system SHALL, when a `purge` command has something to erase, `--yes` is not given and standard input is not a terminal, ask nothing, erase nothing, print an error saying it asks before erasing and that `--yes` erases without asking, and exit with status 1. The command line, the ID limit, unknown IDs and tasks not in the bin are checked before standard input is.

#### Scenario: Purge without a terminal refused
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge 1` with standard input that is not a terminal
- **THEN** the command prints `tq: Nothing erased: purge asks before it erases, and standard input is not a terminal. Add --yes to erase without asking.` and exits with status 1
- **AND** the command prints nothing on standard output
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

#### Scenario: Unknown ID refused by purge before the terminal check
- **WHEN** the user runs `tq purge 7` with standard input that is not a terminal
- **THEN** the command prints `tq: There is no task #7.` and exits with status 1

#### Scenario: Task not in the bin refused by purge before the terminal check
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq purge 1` with standard input that is not a terminal
- **THEN** the command prints `tq: Task #1 is not in the bin; remove it first with: tq rm 1` and exits with status 1

### Requirement: Purge erases only tasks in the bin
The system SHALL refuse a `purge` command that names a task that is not in the bin, with an error that says to remove it first and exit status 1, and SHALL NOT erase any task when any named task is not in the bin, including a task taken out of the bin while the question waits for the answer. Unknown IDs are refused first, as "One error names every unknown ID, before tasks not in the bin" says.

#### Scenario: Purge of a task not in the bin refused
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq purge --yes 1`
- **THEN** the command prints `tq: Task #1 is not in the bin; remove it first with: tq rm 1` and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  buy milk`

#### Scenario: One task not in the bin changes nothing for purge
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --yes 1 2`
- **THEN** the command prints an error saying task #2 is not in the bin and to remove it first, and exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: A task restored while purge asks is not erased
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge 1` at a terminal, `tq restore 1` runs in another terminal before the answer, and the user answers `y`
- **THEN** the command prints `tq: Task #1 is not in the bin; remove it first with: tq rm 1` and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  buy milk`

### Requirement: Purge of the whole bin erases only what it listed
The system SHALL erase, for `purge --all`, only the tasks in the bin when it read them, which are those it lists when it asks: nothing when one of them has left the bin before it erases them, and never a task that reached the bin after it read them. With an empty bin it SHALL print `Nothing in the bin.`, ask nothing and exit with status 0, whether or not standard input is a terminal.

#### Scenario: A task restored while purge of the whole bin asks keeps the bin
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1 2`
- **WHEN** the user runs `tq purge --all` at a terminal, `tq restore 1` runs in another terminal before the answer, and the user answers `y`
- **THEN** the command prints `tq: Task #1 is not in the bin; remove it first with: tq rm 1` and exits with status 1
- **AND** `tq list --bin` prints the line `#2  -  Tue 24 Nov 08:00  second`

#### Scenario: A task erased while purge of the whole bin asks keeps the bin
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1 2`
- **WHEN** the user runs `tq purge --all` at a terminal, `tq purge --yes 1` runs in another terminal before the answer, and the user answers `y`
- **THEN** the command prints `tq: There is no task #1.` and exits with status 1
- **AND** `tq list --bin` prints the line `#2  -  Tue 24 Nov 08:00  second`

#### Scenario: A task removed while purge of the whole bin asks is kept
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --all` at a terminal, `tq rm 2` runs in another terminal before the answer, and the user answers `y`
- **THEN** the command prints the line `erased #1  first` and exits with status 0
- **AND** `tq list --bin` prints the line `#2  -  Tue 24 Nov 08:00  second`

#### Scenario: Purge of an empty bin
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq purge --all` at a terminal
- **THEN** the command prints `Nothing in the bin.` and exits with status 0
- **AND** the command asks nothing
- **AND** `tq list` prints the line `#1  -  -  buy milk`

#### Scenario: Purge of an empty bin without a terminal
- **WHEN** the user runs `tq purge --all` with standard input that is not a terminal
- **THEN** the command prints `Nothing in the bin.` and exits with status 0

### Requirement: Refuse unknown task IDs and bad command lines for purge
The system SHALL refuse a `purge` that names a task that does not exist, with an error naming the missing ID as a number without leading zeros, however long, and exit status 1, erasing nothing. These are usage errors (status 2): text that is not a task ID, an option not written in full, `tq purge: error: give task IDs, or --all for every task in the bin` for no ID and no `--all`, and `tq purge: error: give task IDs or --all, not both`.

#### Scenario: Unknown ID refused by purge
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --yes 1 7`
- **THEN** the command prints an error saying there is no task #7 and exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: A very long ID is an unknown ID for purge
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --yes 1 99999999999999999999`
- **THEN** the command prints an error saying there is no task #99999999999999999999 and exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: An ID with leading zeros is named without them by purge
- **WHEN** the user runs `tq purge --yes 007`
- **THEN** the command prints `tq: There is no task #7.` and exits with status 1

#### Scenario: ID 0 is an unknown ID for purge
- **WHEN** the user runs `tq purge --yes 0`
- **THEN** the command prints `tq: There is no task #0.` and exits with status 1

#### Scenario: An ID of thousands of digits is an unknown ID for purge
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --yes` with the ID made of `1234567890` written 440 times (4400 digits)
- **THEN** the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: Text that is not an ID refused by purge
- **WHEN** the user runs `tq purge --yes milk`
- **THEN** the command prints the usage error `tq purge: error: argument ID: 'milk' is not a task ID. Write the number, like 3 or #3.` and exits with status 2

#### Scenario: No ID given to purge
- **WHEN** the user runs `tq purge --yes`
- **THEN** the command prints the usage error `tq purge: error: give task IDs, or --all for every task in the bin` and exits with status 2

#### Scenario: Abbreviated option refused by purge
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --ye 1`
- **THEN** the command prints the usage error `tq purge: error: unrecognized arguments: --ye` and exits with status 2
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

#### Scenario: IDs and all together refused by purge
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --yes --all 1`
- **THEN** the command prints the usage error `tq purge: error: give task IDs or --all, not both` and exits with status 2
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

### Requirement: At most 1000 task IDs per purge command
The system SHALL accept up to 1000 task IDs in one `purge` command, and SHALL refuse a `purge` command with more, before reading or changing any task, with an error saying that at most 1000 task IDs can be given at once and exit status 1. A repeated ID counts towards the limit each time it is given.

#### Scenario: More than 1000 IDs refused by purge
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --yes` with the 1001 IDs 1 to 1001
- **THEN** the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: Exactly 1000 IDs accepted by purge
- **GIVEN** 1000 tasks in the bin with IDs 1 to 1000
- **WHEN** the user runs `tq purge --yes` with the 1000 IDs 1 to 1000
- **THEN** the command exits with status 0
- **AND** `tq list --bin` prints `Nothing in the bin.`

#### Scenario: Repeated IDs count towards the limit for purge
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --yes` with the ID 1 given 1001 times
- **THEN** the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

### Requirement: One hint names every task not in the bin
When `purge` refuses tasks that are not in the bin, the system SHALL print one line that names every such task, in the order given, with one `rm` command for all of them: `tq: Task #1 is not in the bin; remove it first with: tq rm 1` for one task, and `tq: Tasks #1 and #2 are not in the bin; remove them first with: tq rm 1 2` for more, with the task names joined as for the bin hint of `done` and `undo`.

#### Scenario: Several tasks not in the bin refused by purge
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **WHEN** the user runs `tq purge --yes 2 1`
- **THEN** the command prints `tq: Tasks #2 and #1 are not in the bin; remove them first with: tq rm 2 1` and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`

### Requirement: Purge lists its tasks without waiting for a writer
While another program holds a write lock on a task database that an earlier run of this version of `tq` has already opened (so it needs no upgrade), `purge` SHALL show its list and its question, refuse an unknown ID or a task not in the bin, and say `Nothing in the bin.`, without waiting for that lock; erasing waits for it as task-storage's "A changing command waits up to five seconds for a writer" says.

#### Scenario: Purge asks while another program writes
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **AND** another program holds a write lock on the task database and keeps it for longer than five seconds
- **WHEN** the user runs `tq purge 1` at a terminal while the lock is still held, and answers `n`
- **THEN** standard error starts with the line `#1  -  Tue 24 Nov 08:00  buy milk` and ends with the line `tq: Nothing erased.`
- **AND** the command exits with status 1 before the lock is released

#### Scenario: Purge agreed while another program writes waits for the lock
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **AND** another program holds a write lock on the task database and keeps it for longer than five seconds
- **WHEN** the user runs `tq purge 1` at a terminal while the lock is still held, and answers `y`
- **THEN** standard error ends with one line starting `tq: ` that names the file, says the task database is busy, and asks the user to try again
- **AND** the command exits with status 1
- **AND** after the lock is released, `tq list --bin` still shows task 1 "buy milk"

#### Scenario: Purge refuses an unknown ID while another program writes
- **GIVEN** the user has added `tq add buy milk`
- **AND** another program holds a write lock on the task database and keeps it for longer than five seconds
- **WHEN** the user runs `tq purge --yes 7` while the lock is still held
- **THEN** standard error is the line `tq: There is no task #7.`
- **AND** the command exits with status 1 before the lock is released

#### Scenario: Purge refuses a task not in the bin while another program writes
- **GIVEN** the user has added `tq add buy milk`
- **AND** another program holds a write lock on the task database and keeps it for longer than five seconds
- **WHEN** the user runs `tq purge --yes 1` while the lock is still held
- **THEN** standard error is the line `tq: Task #1 is not in the bin; remove it first with: tq rm 1`
- **AND** the command exits with status 1 before the lock is released

#### Scenario: Purge of an empty bin while another program writes
- **GIVEN** the user has added `tq add buy milk`
- **AND** another program holds a write lock on the task database and keeps it for longer than five seconds
- **WHEN** the user runs `tq purge --all` while the lock is still held
- **THEN** standard output is the line `Nothing in the bin.`
- **AND** the command exits with status 0 before the lock is released

### Requirement: One error names every unknown ID, before tasks not in the bin
When a `purge` command names tasks that do not exist, the system SHALL refuse it, printing nothing on standard output, with an error that names each missing ID once, in the order first given, in one line: `tq: There is no task #8. There is no task #7.` for `tq purge --yes 8 7 8`, as for `done` (task-completion). Unknown IDs SHALL be checked before tasks that are not in the bin: a command that names both is refused for the unknown IDs alone.

#### Scenario: Several unknown IDs refused by purge
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --yes 8 7 8`
- **THEN** standard error is the line `tq: There is no task #8. There is no task #7.`
- **AND** the command exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: Unknown ID refused by purge before a task not in the bin
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq purge --yes 1 7`
- **THEN** standard error is the line `tq: There is no task #7.`
- **AND** the command exits with status 1
