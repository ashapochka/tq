## MODIFIED Requirements

### Requirement: One quick check for a shell prompt
The system SHALL run one check and exit with status 0 when it is run as `tq watch --once`, printing the reminders of that check and nothing else: no line on standard error when nothing is due. When the data location or the task database does not exist, `tq watch --once` SHALL create neither, print nothing and exit with status 0. When another program keeps the task database locked, it SHALL print nothing, remind no task, and exit with status 0 within one second; a later check reminds the tasks.

#### Scenario: A quick check with nothing due prints nothing
- **GIVEN** the user has added `tq add call mom`
- **WHEN** the user runs `tq watch --once`
- **THEN** standard output is empty
- **AND** standard error is empty
- **AND** the command exits with status 0

#### Scenario: A quick check creates no database
- **GIVEN** the data location does not exist yet
- **WHEN** the user runs `tq watch --once`
- **THEN** the command exits with status 0
- **AND** standard output is empty
- **AND** standard error is empty
- **AND** the data location still does not exist

#### Scenario: A quick check creates no task database in an existing data location
- **GIVEN** the data location exists and holds no task database
- **WHEN** the user runs `tq watch --once`
- **THEN** the command exits with status 0
- **AND** standard output and standard error are empty
- **AND** the data location still holds no task database

#### Scenario: A quick check on a busy database does not wait
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 10:00
- **AND** another program holds a write lock on the task database
- **WHEN** the user runs `tq watch --once`
- **THEN** standard output is empty
- **AND** the command exits with status 0 within one second
- **AND** after the lock is released, `tq watch --once` prints the line `due #1  call mom  (Tue 24 Nov 09:00)`

### Requirement: A watch cut off by a closed pipe has counted its reminders
When the program reading the output of `watch` goes away, the system SHALL count every task of the check it was printing as reminded; the command ends as program-help's "A closed output pipe ends quietly" says, with nothing written to standard error and exit status 141.

#### Scenario: Reader of watch output goes away
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq watch --once` and the program reading its output has already closed the pipe
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141
- **AND** a second `tq watch --once` exits with status 0 and prints nothing
