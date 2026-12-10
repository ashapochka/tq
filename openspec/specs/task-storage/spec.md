# task-storage Specification

## Purpose

Says where `tq` keeps the tasks, which commands create the data location, that a stored task survives an interrupt or a crash, that a changing command waits up to five seconds for another program's write lock, and that a database from an earlier version keeps every task, with the right state and priority.

## Requirements

### Requirement: Tasks are kept in the data location
The data location SHALL be the folder `tq` in the folder that `XDG_DATA_HOME` names, when that variable holds an absolute path, and otherwise the folder `.local/share/tq` in the user's home folder (when `XDG_DATA_HOME` is not set, empty or a relative path). The system SHALL keep the tasks in the task database, the file `tq.db` in the data location. A task database file that exists but is empty SHALL be used as a new task database.

#### Scenario: Tasks kept in the folder XDG_DATA_HOME names
- **GIVEN** `XDG_DATA_HOME` is set to an absolute path of an empty folder
- **WHEN** the user runs `tq add first task`
- **THEN** the file `tq/tq.db` exists in that folder
- **AND** `tq list` prints the line `#1  -  -  first task`

#### Scenario: Unset XDG_DATA_HOME uses the home folder
- **GIVEN** `XDG_DATA_HOME` is not set
- **AND** the home folder holds no `.local` folder
- **WHEN** the user runs `tq add first task`
- **THEN** the file `.local/share/tq/tq.db` exists in the home folder
- **AND** `tq list` prints the line `#1  -  -  first task`

#### Scenario: Empty XDG_DATA_HOME ignored
- **GIVEN** `XDG_DATA_HOME` is set to the empty value
- **AND** the home folder holds no `.local` folder
- **WHEN** the user runs `tq add first task`
- **THEN** the file `.local/share/tq/tq.db` exists in the home folder
- **AND** `tq list` prints the line `#1  -  -  first task`

#### Scenario: Relative XDG_DATA_HOME ignored
- **GIVEN** `XDG_DATA_HOME` is set to the relative path `data`
- **AND** the home folder holds no `.local` folder
- **WHEN** the user runs `tq add first task`
- **THEN** the file `.local/share/tq/tq.db` exists in the home folder
- **AND** no folder `data` is created in the current folder
- **AND** `tq list` prints the line `#1  -  -  first task`

#### Scenario: Empty database file used as a new database
- **GIVEN** the task database file exists and is empty
- **WHEN** the user runs `tq add first task`
- **THEN** the command prints `added #1  first task` and exits with status 0
- **AND** `tq list` prints the line `#1  -  -  first task`

### Requirement: A stored task survives interrupts and crashes
The system SHALL persist each task so that an interrupted or crashing command leaves either the complete task or no trace of it, never a partial record. Two `add` commands run at the same time SHALL both store their task, each with its own ID.

#### Scenario: Command interrupted during add
- **GIVEN** one task "first" is stored
- **WHEN** `tq add second` is killed while it writes the task, before it has finished
- **THEN** `tq list` prints either only the line `#1  -  -  first`, or that line and the line `#2  -  -  second`
- **AND** a following `tq add third` prints a line starting `added #` and exits with status 0

#### Scenario: Two terminals add at the same time
- **WHEN** two `tq add` commands run at the same moment in different terminals
- **THEN** both tasks are stored with different IDs
- **AND** neither command fails because of the other

### Requirement: Which commands create the data location
Unless failure-reporting refuses it first, a command that reads or changes the tasks SHALL create the data location and the task database when they do not exist yet. `watch --once` creates nothing (task-reminders). A usage error and a mistake typed to `add` (failure-reporting) are reported and SHALL create nothing, and so SHALL `when` and `--help`, which do not use the tasks.

#### Scenario: First run
- **GIVEN** the data location does not exist yet
- **WHEN** the user runs `tq add first task`
- **THEN** the data location is created and the task is stored

#### Scenario: Listing on the first run creates the data location
- **GIVEN** the data location does not exist yet
- **WHEN** the user runs `tq list`
- **THEN** the command prints `No tasks.` and exits with status 0
- **AND** the task database exists in the data location

#### Scenario: Due preview and help create no data location
- **GIVEN** the data location does not exist yet
- **WHEN** the user runs each of `tq when tomorrow 9am` and `tq --help`
- **THEN** `tq when tomorrow 9am` prints a due time and `tq --help` prints the usage, and each exits with status 0
- **AND** the data location still does not exist

#### Scenario: A mistake typed to add on the first run creates no data location
- **GIVEN** the data location does not exist yet
- **WHEN** the user runs each of `tq add "   "` and `tq add report --pri high`
- **THEN** the first prints `tq: A title is required.` and exits with status 1, and the second prints a usage error naming `--pri` and exits with status 2
- **AND** the data location still does not exist

#### Scenario: Plain watch creates the task database
- **GIVEN** the data location does not exist yet
- **WHEN** the user runs `tq watch` for 1 minute and then presses Ctrl-C
- **THEN** the command exits with status 0
- **AND** the task database exists in the data location

### Requirement: A changing command waits up to five seconds for a writer
The system SHALL make a command that changes tasks wait up to five seconds for another program's write lock on the task database, and then do its work. Past five seconds, failure-reporting's scenario "Database busy for too long" applies. A `watch` check does not wait: it is skipped as task-reminders says.

#### Scenario: Database busy for a moment
- **GIVEN** another program holds a write lock on the task database and releases it after about one second
- **WHEN** the user runs `tq add call dentist`
- **THEN** the command prints `added #1  call dentist` and exits with status 0

### Requirement: Tasks from before completion and removal existed stay active
The system SHALL open a task database created before completion and removal existed without losing any task, SHALL treat each of its tasks as active, and SHALL keep accepting new commands.

#### Scenario: Database from before completion
- **GIVEN** a task database created before completion and removal existed that contains two tasks
- **WHEN** the user runs `tq list`
- **THEN** the command prints a line for each of the two earlier tasks
- **AND** `tq done 1` marks the first task done

#### Scenario: Completion upgrade interrupted
- **GIVEN** a task database created before completion and removal existed that contains two tasks
- **WHEN** `tq list` is interrupted while it opens that database for the first time
- **AND** the user then runs `tq list`
- **THEN** the command prints a line for each of the two earlier tasks

### Requirement: Tasks from before priorities existed survive the upgrade
The system SHALL open a task database created before priorities existed without losing any task, SHALL treat each of its tasks as medium priority, and SHALL keep accepting new tasks.

#### Scenario: Database from before priorities
- **GIVEN** a task database created before priorities existed that contains two tasks
- **WHEN** the user runs `tq add call dentist -p high`
- **THEN** the two earlier tasks are still stored, each with medium priority
- **AND** the new task is stored with high priority

#### Scenario: Priority upgrade interrupted
- **GIVEN** a task database created before priorities existed that contains two tasks
- **WHEN** `tq add call dentist -p high` is interrupted while it opens that database for the first time
- **AND** the user then runs `tq add buy milk`
- **THEN** `tq list` shows the two earlier tasks and `buy milk`, each with priority `-`
