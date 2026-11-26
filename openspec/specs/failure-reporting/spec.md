# failure-reporting Specification

## Purpose

Says how `tq` fails when its surroundings let it down: when the data location or the task database cannot be used, `tq` ends with one clear line on standard error and a non-zero exit status, never a program traceback, and changes nothing; when the program reading its output goes away, `tq` ends silently, having done the command's work.

## Requirements

### Requirement: Storage failures are reported in one line
The system SHALL report a failure to create, open, read or write the data location or the task database as one line on standard error that starts with `tq: `, names the folder or file concerned and says what the user can do about it, SHALL exit with a non-zero status, SHALL print no program traceback, and SHALL leave the stored tasks and the database file as they were.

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

### Requirement: A closed output pipe ends quietly
The system SHALL stop without writing anything to standard error, and with exit status 141, when the program reading its output stops reading before the output is complete. A `done`, `rm` or `restore` command whose output is cut off this way has still applied its change to every task it names.

#### Scenario: Reader of the list goes away
- **GIVEN** 20 000 active tasks, more than a pipe can hold
- **WHEN** the user runs `tq list` and the program reading its output closes the pipe after the first line
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141

#### Scenario: Reader of done output goes away
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **WHEN** the user runs `tq done 1 2` and the program reading its output has already closed the pipe
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141
- **AND** `tq list --done` lists the tasks "first" and "second"
