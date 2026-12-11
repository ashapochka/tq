## MODIFIED Requirements

### Requirement: A watch cut off by a closed pipe has counted its reminders
When the program reading the output of `watch` goes away, the system SHALL count every task of the check it was printing as reminded and end quietly with exit status 141, writing nothing to standard error but the start line a running `watch` printed when it started (`watch --once` prints none). A running `watch` finds that the reader is gone only when it next writes: it ends at its next reminder.

#### Scenario: Reader of watch output goes away
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq watch --once` and the program reading its output has already closed the pipe
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141
- **AND** a second `tq watch --once` exits with status 0 and prints nothing

#### Scenario: Reader goes away from a check of two tasks
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the user has added `tq add pay rent --due today 09:00`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq watch --once` and the program reading its output has already closed the pipe
- **THEN** the command exits with status 141
- **AND** a second `tq watch --once` exits with status 0 and prints nothing

#### Scenario: Reader of a running watch goes away
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the user has added `tq add pay rent --due today 09:01`
- **AND** the local time is now 08:59
- **WHEN** the user runs `tq watch` and the program reading its output closes the pipe after the first reminder line
- **THEN** the command exits with status 141 at the 09:01 check, its next reminder
- **AND** standard error holds only the line `Watching for due tasks every 30 seconds. Press Ctrl-C to stop.`
- **AND** a second `tq watch --once` exits with status 0 and prints nothing
