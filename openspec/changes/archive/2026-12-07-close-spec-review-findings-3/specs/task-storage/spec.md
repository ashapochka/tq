## MODIFIED Requirements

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
