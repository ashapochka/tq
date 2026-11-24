## MODIFIED Requirements

### Requirement: List the stored tasks
The system SHALL provide a `list` command that prints one line per stored task and exits with status 0. Each line has four columns separated by two spaces: the task's ID written `#<id>`, its priority (`high`, `low`, or `-` for medium), its due time or `-` when it has none, and its title in full.

#### Scenario: Task with every field
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add call dentist -p high --due tomorrow 9am`
- **WHEN** the user runs `tq list`
- **THEN** the command prints the line `#1  high  Wed 25 Nov 09:00  call dentist`
- **AND** the command exits with status 0

#### Scenario: Task with medium priority and no due time
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list`
- **THEN** the command prints the line `#1  -  -  buy milk`

#### Scenario: Title with punctuation printed in full
- **GIVEN** the user has added the task titled "call mom & dad (urgent!)"
- **WHEN** the user runs `tq list`
- **THEN** the command prints the line `#1  -  -  call mom & dad (urgent!)`

### Requirement: Show due times in local time
The system SHALL write each due time in the local time zone as weekday, day, month and time, adding the year only when it is not the current year, as the confirmation after `add` does.

#### Scenario: Due time in the local time zone
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time zone is UTC+03:00
- **AND** the user has added `tq add review --due "2026-11-25 09:00"`
- **WHEN** the user runs `tq list`
- **THEN** the due column of the task reads `Wed 25 Nov 09:00`

#### Scenario: Year shown when it is not the current year
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add visa --due "2027-03-05 14:00"`
- **WHEN** the user runs `tq list`
- **THEN** the due column of the task reads `Fri 5 Mar 2027 14:00`

### Requirement: Mark overdue tasks
The system SHALL follow the due time of a task with ` (overdue)` when that time is now or earlier, and SHALL NOT mark a task whose due time is in the future or that has no due time.

#### Scenario: Past due time marked overdue
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add stand-up --due 09:00` at 08:00
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq list`
- **THEN** the command prints the line `#1  -  Tue 24 Nov 09:00 (overdue)  stand-up`

#### Scenario: Due time exactly now marked overdue
- **GIVEN** the user has added `tq add call --due +1h` at 08:00
- **AND** the local time is now 09:00
- **WHEN** the user runs `tq list`
- **THEN** the due column of the task ends with `(overdue)`

#### Scenario: Future due time not marked
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add review --due tomorrow 9am`
- **WHEN** the user runs `tq list`
- **THEN** the command prints the line `#1  -  Wed 25 Nov 09:00  review`
- **AND** the output does not contain `overdue`

#### Scenario: Task without a due time never overdue
- **GIVEN** the user has added `tq add buy milk`
- **AND** the local time is now a week later
- **WHEN** the user runs `tq list`
- **THEN** the command prints the line `#1  -  -  buy milk`
- **AND** the output does not contain `overdue`
