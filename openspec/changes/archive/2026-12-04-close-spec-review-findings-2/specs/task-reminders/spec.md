## MODIFIED Requirements

### Requirement: Each task is reminded once
The system SHALL remind each task once at most for each due time it is given ("A rescheduled task is reminded at its new due time"), whichever `watch` command or check reminds it. A check SHALL remind every task that came due at or before the time of the check and was not reminded yet, the earliest due time first and, for equal due times, the lowest ID first. When two checks run at the same time, each task SHALL be reminded by only one of them.

#### Scenario: A reminded task is not reminded again
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 10:00
- **AND** the user has run `tq watch --once`
- **WHEN** the user runs `tq watch --once`
- **THEN** standard output is empty
- **AND** the command exits with status 0
- **AND** the first `tq watch --once` printed the line `due #1  call mom  (Tue 24 Nov 09:00)`

#### Scenario: Overdue tasks are reminded at the first check, earliest first
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 10:00`, then `tq add pay rent --due today 09:00`
- **AND** the local time is now 11:00
- **WHEN** the user runs `tq watch --once`
- **THEN** the command prints the line `due #2  pay rent  (Tue 24 Nov 09:00)` and then the line `due #1  call mom  (Tue 24 Nov 10:00)`

#### Scenario: Tasks due at the same time are reminded lowest ID first
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`, then `tq add pay rent --due today 09:00`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq watch --once`
- **THEN** the command prints the line `due #1  call mom  (Tue 24 Nov 09:00)` and then the line `due #2  pay rent  (Tue 24 Nov 09:00)`

#### Scenario: Two checks at the same time remind a task once
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 10:00
- **WHEN** two `tq watch --once` commands start before either has finished
- **THEN** the task's `due` line appears in the output of exactly one of them
- **AND** both commands exit with status 0

#### Scenario: Reminded at exactly its due time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 09:00
- **WHEN** the user runs `tq watch --once`
- **THEN** the command prints the line `due #1  call mom  (Tue 24 Nov 09:00)`
- **AND** the command exits with status 0
