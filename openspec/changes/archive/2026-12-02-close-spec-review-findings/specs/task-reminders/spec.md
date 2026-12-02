## ADDED Requirements

### Requirement: A watch cut off by a closed pipe has counted its reminders
When the program reading the output of `watch` goes away, the system SHALL count every task of the check it was printing as reminded; the command ends as failure-reporting's "A closed output pipe ends quietly" says, with nothing written to standard error and exit status 141.

#### Scenario: Reader of watch output goes away
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq watch --once` and the program reading its output has already closed the pipe
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141
- **AND** a second `tq watch --once` exits with status 0 and prints nothing
