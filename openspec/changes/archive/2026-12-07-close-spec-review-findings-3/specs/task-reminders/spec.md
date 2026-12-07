## MODIFIED Requirements

### Requirement: A rescheduled task is reminded at its new due time
The system SHALL treat a task given a new due time with `--due` (task-rescheduling, "Reschedule tasks with --due") as not reminded, so that it is reminded once when its new due time comes, even if it was reminded before. A task whose due time is removed is not reminded.

#### Scenario: A rescheduled task is reminded again
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 10:00
- **AND** the user has run `tq watch --once`, then `tq 1 --due today 11:00`
- **AND** the local time is now 11:30
- **WHEN** the user runs `tq watch --once`
- **THEN** the command prints the line `due #1  call mom  (Tue 24 Nov 11:00)`
- **AND** the first `tq watch --once` printed the line `due #1  call mom  (Tue 24 Nov 09:00)`

#### Scenario: A rescheduled task is not reminded before its new due time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the user has run `tq 1 --due today 11:00`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq watch --once`
- **THEN** standard output is empty
- **AND** the command exits with status 0
- **AND** `tq list` prints the line `#1  -  Tue 24 Nov 11:00  call mom`

#### Scenario: A task whose due time was removed is not reminded
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due 09:00`
- **AND** the local time is now 10:00
- **AND** the user has run `tq 1 --due none`
- **WHEN** the user runs `tq watch --once`
- **THEN** standard output is empty
- **AND** the command exits with status 0
- **AND** `tq list` prints the line `#1  -  -  call mom`
