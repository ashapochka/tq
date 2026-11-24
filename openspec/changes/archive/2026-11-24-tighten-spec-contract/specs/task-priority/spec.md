## MODIFIED Requirements

### Requirement: Confirmation shows a non-default priority
The system SHALL include the priority name in square brackets, such as `[high]`, in the confirmation line when it is not medium, and SHALL leave it out when it is medium.

#### Scenario: High priority shown
- **WHEN** the user runs `tq add call dentist -p high`
- **THEN** the confirmation line contains `[high]`

#### Scenario: Medium priority not shown
- **WHEN** the user runs `tq add buy milk`
- **THEN** the confirmation line shows the new task's ID and the title `buy milk`
- **AND** the confirmation line contains none of `[high]`, `[medium]` and `[low]`

### Requirement: Existing data survives the upgrade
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
