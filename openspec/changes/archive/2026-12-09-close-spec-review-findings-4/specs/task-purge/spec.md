## MODIFIED Requirements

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
