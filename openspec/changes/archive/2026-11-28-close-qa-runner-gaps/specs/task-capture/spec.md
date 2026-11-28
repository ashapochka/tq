## REMOVED Requirements

### Requirement: Durable and atomic storage
**Reason**: The requirement held two rules. Durability stays in task-capture under a new name, with its three scenarios unchanged. The refusal of a data location under `/mnt` applies to every command, not only to capturing a task, so it moves to failure-reporting ("A data location under /mnt is refused"), with its scenario "Data location on a Windows mount refused".
**Migration**: None for users: `tq` behaves as before. The scenarios "Command interrupted during add", "Two terminals add at the same time" and "First run" keep their names under "Stored tasks survive interrupts and crashes".

## ADDED Requirements

### Requirement: Stored tasks survive interrupts and crashes
The system SHALL persist each task so that an interrupted or crashing command leaves either the complete task or no trace of it, never a partial record. Two `add` commands run at the same time SHALL both store their task, each with its own ID, and on the first run the system SHALL create the data location.

#### Scenario: Command interrupted during add
- **WHEN** `tq add` is interrupted at any point before it prints its confirmation
- **THEN** storage contains either the complete new task or no new task
- **AND** later `tq add` commands still work

#### Scenario: Two terminals add at the same time
- **WHEN** two `tq add` commands run at the same moment in different terminals
- **THEN** both tasks are stored with different IDs
- **AND** neither command fails because of the other

#### Scenario: First run
- **GIVEN** the data location does not exist yet
- **WHEN** the user runs `tq add first task`
- **THEN** the data location is created and the task is stored
