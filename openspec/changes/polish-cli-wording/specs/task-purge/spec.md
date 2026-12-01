## MODIFIED Requirements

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

### Requirement: Purge erases nothing unless the user agrees
The system SHALL erase nothing when the user answers the question with anything other than `y` or `yes` (in any letter case, with spaces around it), with an empty line, or with the end of input: it SHALL then print the error `Nothing erased.` and exit with status 1. When interrupted at the question it SHALL erase nothing and exit with status 130.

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

## ADDED Requirements

### Requirement: One hint names every task not in the bin
When `purge` refuses tasks that are not in the bin, the system SHALL print one line that names every such task, in the order given, with one `rm` command for all of them: `tq: Task #1 is not in the bin; remove it first with: tq rm 1` for one task, and `tq: Tasks #1 and #2 are not in the bin; remove them first with: tq rm 1 2` for more, with the task names joined as for the bin hint of `done` and `undo`.

#### Scenario: Several tasks not in the bin refused by purge
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **WHEN** the user runs `tq purge --yes 2 1`
- **THEN** the command prints `tq: Tasks #2 and #1 are not in the bin; remove them first with: tq rm 2 1` and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`
