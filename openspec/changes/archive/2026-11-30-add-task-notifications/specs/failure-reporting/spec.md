## MODIFIED Requirements

### Requirement: Storage failures are reported in one line
The system SHALL report a failure to create, open, read or write the data location or the task database as one line on standard error that starts with `tq: `, names the folder or file concerned and says what the user can do about it, SHALL exit with a non-zero status, SHALL print no program traceback, and SHALL leave the stored tasks and the database file as they were. A `watch` check on a busy database is the one exception: it reports nothing, as task-reminders says.

#### Scenario: Data location cannot be written
- **GIVEN** the data location exists and holds a task database, but the user may not write to it
- **WHEN** the user runs `tq list`
- **THEN** the command prints one line starting `tq: ` that names the data location, says the task data there cannot be written, and asks the user to check that they may write to it
- **AND** exits with a non-zero status

#### Scenario: Data location cannot be created
- **GIVEN** the data location does not exist and the folder that would contain it may not be written
- **WHEN** the user runs `tq add first task`
- **THEN** the command prints one line starting `tq: ` that names the data location, says it cannot be created, and suggests creating it or setting `XDG_DATA_HOME` to a folder the user owns
- **AND** exits with a non-zero status

#### Scenario: File is not a task database
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq list`
- **THEN** the command prints one line starting `tq: ` that names the file, says it is not a tq task database, and suggests moving it aside to start a new one
- **AND** exits with a non-zero status
- **AND** the file's content is unchanged

#### Scenario: Database busy for too long
- **GIVEN** another program holds a write lock on the task database and keeps it for longer than five seconds
- **WHEN** the user runs `tq add call dentist`
- **THEN** the command prints one line starting `tq: ` that names the file, says the task database is busy, and asks the user to try again
- **AND** exits with a non-zero status
- **AND** after the lock is released, `tq list` shows no task "call dentist"

## ADDED Requirements

### Requirement: A watch cut off by a closed pipe has counted its reminders
The system SHALL stop a `watch` whose output reader goes away as every command stops then, without writing anything to standard error and with exit status 141, and SHALL count every task of the check it was printing as reminded.

#### Scenario: Reader of watch output goes away
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call mom --due today 09:00`
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq watch --once` and the program reading its output has already closed the pipe
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141
- **AND** a second `tq watch --once` exits with status 0 and prints nothing
