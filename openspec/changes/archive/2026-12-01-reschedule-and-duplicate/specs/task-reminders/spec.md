## MODIFIED Requirements

### Requirement: Each task is reminded once
The system SHALL remind each task once at most for each due time it is given ("A rescheduled task is reminded at its new due time"), whichever `watch` command or check reminds it. A check SHALL remind every task that came due before it and was not reminded yet, the earliest due time first and, for equal due times, the lowest ID first. When two checks run at the same time, each task SHALL be reminded by only one of them.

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

## ADDED Requirements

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
