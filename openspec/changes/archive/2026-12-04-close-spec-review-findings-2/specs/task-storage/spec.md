## MODIFIED Requirements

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

## ADDED Requirements

### Requirement: A changing command waits up to five seconds for a writer
The system SHALL make a command that changes tasks wait up to five seconds for another program's write lock on the task database, and then do its work. Past five seconds, failure-reporting's scenario "Database busy for too long" applies. A `watch` check does not wait: it is skipped as task-reminders says.

#### Scenario: Database busy for a moment
- **GIVEN** another program holds a write lock on the task database and releases it after about one second
- **WHEN** the user runs `tq add call dentist`
- **THEN** the command prints `added #1  call dentist` and exits with status 0
