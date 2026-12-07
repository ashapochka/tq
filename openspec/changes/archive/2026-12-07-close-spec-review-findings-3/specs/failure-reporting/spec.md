## MODIFIED Requirements

### Requirement: Storage failures are reported in one line
The system SHALL report a failure to create, open, read or write the data location or the task database as one line on standard error that starts with `tq: `, names the folder or file concerned and says what the user can do about it, SHALL exit with status 1, SHALL print no program traceback, and SHALL leave the stored tasks and the database file as they were. A `watch` check on a busy database is the one exception: it reports nothing, as task-reminders says.

#### Scenario: Data location cannot be written
- **GIVEN** the data location exists and holds a task database, but the user may not write to it
- **AND** the user may still enter the data location and read the files in it
- **WHEN** the user runs `tq list`
- **THEN** the command prints one line starting `tq: ` that names the data location, says the task data there cannot be written, and asks the user to check that they may write to it
- **AND** exits with status 1

#### Scenario: Data location cannot be created
- **GIVEN** the data location does not exist and the folder that would contain it may not be written
- **WHEN** the user runs `tq add first task`
- **THEN** the command prints one line starting `tq: ` that names the data location, says it cannot be created, and suggests creating it or setting `XDG_DATA_HOME` to a folder the user owns
- **AND** exits with status 1

#### Scenario: File is not a task database
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq list`
- **THEN** the command prints one line starting `tq: ` that names the file, says it is not a tq task database, and suggests moving it aside to start a new one
- **AND** exits with status 1
- **AND** the file's content is unchanged

#### Scenario: Database busy for too long
- **GIVEN** another program holds a write lock on the task database and keeps it for longer than five seconds
- **WHEN** the user runs `tq add call dentist`
- **THEN** the command prints one line starting `tq: ` that names the file, says the task database is busy, and asks the user to try again
- **AND** exits with status 1
- **AND** after the lock is released, `tq list` shows no task "call dentist"

### Requirement: A data location under /mnt is refused
For every command that reads or changes the tasks, `watch` included, the system SHALL refuse a data location that is `/mnt` or inside it, as written or through symbolic links, with one `tq: ` line on standard error that names the data location (and, through a link, the folder it leads to) and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem, exit status 1, and nothing created there. A mistake typed to `add` SHALL be reported first.

#### Scenario: Data location on a Windows mount refused
- **GIVEN** the data location is under `/mnt`
- **WHEN** the user runs `tq add first task`
- **THEN** the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
- **AND** exits with status 1
- **AND** no task is created
- **AND** nothing is created at that location

#### Scenario: Listing from a Windows mount refused
- **GIVEN** the data location is under `/mnt`
- **WHEN** the user runs `tq list`
- **THEN** the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
- **AND** exits with status 1
- **AND** nothing is created at that location

#### Scenario: Data location linked to a Windows mount refused
- **GIVEN** the data location is a symbolic link to a folder under `/mnt`
- **WHEN** the user runs `tq list`
- **THEN** the command prints on standard error one line starting `tq: ` that names the data location and the folder under `/mnt` it leads to, and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
- **AND** exits with status 1
- **AND** nothing is created at the folder the link points to

#### Scenario: Empty title reported although the data location is on a Windows mount
- **GIVEN** the data location is under `/mnt`
- **WHEN** the user runs `tq add "   "`
- **THEN** the command prints `tq: A title is required.` on standard error
- **AND** exits with status 1
- **AND** nothing is created at that location

#### Scenario: Completing a task on a Windows mount refused
- **GIVEN** the data location is under `/mnt`
- **WHEN** the user runs `tq done 1`
- **THEN** the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
- **AND** exits with status 1
- **AND** nothing is created at that location

#### Scenario: Quick check on a Windows mount refused
- **GIVEN** the data location is under `/mnt`
- **WHEN** the user runs `tq watch --once`
- **THEN** the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
- **AND** exits with status 1
- **AND** nothing is created at that location
