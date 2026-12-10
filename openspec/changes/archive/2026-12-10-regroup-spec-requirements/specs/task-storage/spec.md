## ADDED Requirements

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

#### Scenario: Upgrade interrupted
- **GIVEN** a task database created before priorities existed that contains two tasks
- **WHEN** `tq add call dentist -p high` is interrupted while it opens that database for the first time
- **AND** the user then runs `tq add buy milk`
- **THEN** `tq list` shows the two earlier tasks and `buy milk`, each with priority `-`
