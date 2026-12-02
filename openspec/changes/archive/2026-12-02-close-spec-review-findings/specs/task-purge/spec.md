## MODIFIED Requirements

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

### Requirement: Refuse unknown task IDs and bad command lines for purge
The system SHALL refuse a `purge` command that names a task that does not exist, with an error naming the missing ID and exit status 1, and SHALL NOT erase any task when any named task is missing. An ID of any length that names no task is refused this way, and the error names it as a number without leading zeros. Text that is not a task ID, no ID and no `--all`, IDs with `--all`, and an option not written in full are usage errors (status 2).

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
- **THEN** the command prints the usage error `give task IDs, or --all for every task in the bin` and exits with status 2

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
- **THEN** the command prints the usage error `give task IDs or --all, not both` and exits with status 2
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

## ADDED Requirements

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
