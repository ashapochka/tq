## MODIFIED Requirements

### Requirement: Align the columns
The system SHALL pad the ID, priority and due columns to the width of their widest entry so that every title starts in the same place, without adding spaces after the title.

#### Scenario: Titles line up
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add a -p high --due fri 5pm`, then `tq add b`, then `tq add c -p low --due "2027-03-05 14:00"`
- **WHEN** the user runs `tq list`
- **THEN** every title starts in the same column
- **AND** no line ends with a space

### Requirement: Show the done tasks
The system SHALL print, for `list --done`, one line per done task that is not in the bin, in the same four columns as `list` but with the completion time, written like a due time, in place of the due time, most recently completed first and then highest ID first, and SHALL print `No done tasks.` when there are none.

#### Scenario: Done view shows the completion time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add call dentist -p high`
- **AND** the local time is now 10:00
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq list --done`
- **THEN** the command prints the line `#1  high  Tue 24 Nov 10:00  call dentist`

#### Scenario: Done view lists the latest first
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the local time is now 09:00
- **AND** the user has run `tq done 1`
- **AND** the local time is now 10:00
- **AND** the user has run `tq done 2`
- **WHEN** the user runs `tq list --done`
- **THEN** the tasks are listed in the order "second", "first"

#### Scenario: Done view lists the highest ID first among tasks done at once
- **GIVEN** the user has added `tq add first`, then `tq add second`, then `tq add third`
- **AND** the user has run `tq done 1 3 2`
- **WHEN** the user runs `tq list --done`
- **THEN** the tasks are listed in the order "third", "second", "first"

#### Scenario: Done view titles line up
- **GIVEN** the user has added `tq add a -p high`, then `tq add b`, then `tq add c -p low`
- **AND** the user has run `tq done 1 2 3`
- **WHEN** the user runs `tq list --done`
- **THEN** every title starts in the same column
- **AND** no line ends with a space

#### Scenario: Done view is never marked overdue
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add stand-up --due 09:00`
- **AND** the local time is now 10:00
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq list --done`
- **THEN** the command prints the line `#1  -  Tue 24 Nov 10:00  stand-up`
- **AND** the output does not contain `overdue`

#### Scenario: Nothing done yet
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list --done`
- **THEN** the command prints `No done tasks.`
- **AND** the command exits with status 0

#### Scenario: Removed done task not in the done view
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq done 1`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq list --done`
- **THEN** the command prints `No done tasks.`

### Requirement: Show the bin
The system SHALL print, for `list --bin`, one line per removed task, in the same four columns as `list` but with the removal time, written like a due time, in place of the due time and followed by ` (done)` for a task that was also done, most recently removed first and then highest ID first, and SHALL print `Nothing in the bin.` when it is empty.

#### Scenario: Bin view shows the removal time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add buy milk`
- **AND** the local time is now 10:00
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq list --bin`
- **THEN** the command prints the line `#1  -  Tue 24 Nov 10:00  buy milk`

#### Scenario: Bin view marks a done task
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq done 1`
- **AND** the local time is now 10:00
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq list --bin`
- **THEN** the command prints the line `#1  -  Tue 24 Nov 10:00 (done)  buy milk`

#### Scenario: Bin view lists the latest removal first
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the local time is now 09:00
- **AND** the user has run `tq rm 1`
- **AND** the local time is now 10:00
- **AND** the user has run `tq rm 2`
- **WHEN** the user runs `tq list --bin`
- **THEN** the tasks are listed in the order "second", "first"

#### Scenario: Bin view lists the highest ID first among tasks removed at once
- **GIVEN** the user has added `tq add first`, then `tq add second`, then `tq add third`
- **AND** the user has run `tq rm 1 3 2`
- **WHEN** the user runs `tq list --bin`
- **THEN** the tasks are listed in the order "third", "second", "first"

#### Scenario: Empty bin
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list --bin`
- **THEN** the command prints `Nothing in the bin.`
- **AND** the command exits with status 0
