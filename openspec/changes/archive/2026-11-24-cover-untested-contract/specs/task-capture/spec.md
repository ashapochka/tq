## RENAMED Requirements

- FROM: `### Requirement: Confirmation names the interpreted due date`
- TO: `### Requirement: Confirmation names the interpreted due time`

## MODIFIED Requirements

### Requirement: Confirmation names the interpreted due time
The system SHALL show the weekday and calendar date of the interpreted due time, together with the time of day, in the confirmation line, adding the year only when it is not the current year.

#### Scenario: Weekday and date shown
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add review --due fri 5pm`
- **THEN** the confirmation line shows the due time as `Fri 27 Nov 17:00`

#### Scenario: Confirmation shows the year when it is not the current year
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add visa --due "2027-03-05 14:00"`
- **THEN** the confirmation line shows the due time as `Fri 5 Mar 2027 14:00`

### Requirement: Display times in local time
The system SHALL show due times to the user in the user's local time zone, and SHALL store them in a form that does not change meaning if the local time zone or daylight-saving offset changes.

#### Scenario: Confirmation uses local time
- **WHEN** a task is added with a due time
- **THEN** the confirmation shows the due time in the local time zone

#### Scenario: Due time keeps its meaning when the time zone changes
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time zone is UTC+03:00
- **AND** the user has added `tq add review --due "2026-11-25 09:00"`
- **WHEN** the local time zone changes to UTC+01:00
- **AND** the user runs `tq list`
- **THEN** the due column of the task reads `Wed 25 Nov 07:00`

### Requirement: Durable and atomic storage
The system SHALL persist each task so that an interrupted or crashing command leaves either the complete task or no trace of it, never a partial record, and SHALL refuse to use a data location under `/mnt`, where WSL mounts Windows drives and file locking is unreliable.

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

#### Scenario: Data location on a Windows mount refused
- **GIVEN** the data location is under `/mnt/c`
- **WHEN** the user runs `tq add first task`
- **THEN** the command prints an error telling the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem and exits with a non-zero status
- **AND** no task is created
- **AND** nothing is created at that location
