## REMOVED Requirements

### Requirement: Stored tasks survive interrupts and crashes
**Reason**: Its clause "on the first run the system SHALL create the data location" and the scenario "First run" move to the new requirement "Which commands create the data location", which says which commands create it (F-02 of the spec review of 2026-12-02). The rest returns unchanged as "A stored task survives interrupts and crashes".
**Migration**: None: the behavior is unchanged.

## ADDED Requirements

### Requirement: A stored task survives interrupts and crashes
The system SHALL persist each task so that an interrupted or crashing command leaves either the complete task or no trace of it, never a partial record. Two `add` commands run at the same time SHALL both store their task, each with its own ID.

#### Scenario: Command interrupted during add
- **WHEN** `tq add` is interrupted at any point before it prints its confirmation
- **THEN** the task database contains either the complete new task or no new task
- **AND** later `tq add` commands still work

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
