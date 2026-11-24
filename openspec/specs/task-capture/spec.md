# task-capture Specification

## Purpose

Lets a user capture a task from the command line, optionally scheduled for a due time, with minimal typing and with stored data that survives crashes and interrupts.

## Requirements

### Requirement: Add a task from the command line
The system SHALL provide an `add` command that creates a task whose title is the words given after the command, joined by single spaces, without requiring the title to be quoted.

#### Scenario: Title given as separate words
- **WHEN** the user runs `tq add write report`
- **THEN** a task titled "write report" is created
- **AND** the command prints the new task's ID and title and exits with status 0

#### Scenario: Title given as a single quoted argument
- **WHEN** the user runs `tq add "don't forget milk"`
- **THEN** a task titled "don't forget milk" is created

#### Scenario: Task without a due time
- **WHEN** the user runs `tq add buy milk` with no `--due` option
- **THEN** the task is created with no due time
- **AND** the confirmation shows no due time

### Requirement: Prompt for a missing title
The system SHALL prompt for the title when `add` is run with no title words, and SHALL read the entered line as the title without any shell interpretation.

#### Scenario: Title entered at the prompt
- **WHEN** the user runs `tq add` with no title words and enters `call mom & dad` at the "Title:" prompt
- **THEN** a task titled "call mom & dad" is created

#### Scenario: Prompt answered with an empty line
- **WHEN** the user runs `tq add` and submits an empty or whitespace-only line at the prompt
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with a non-zero status

### Requirement: Reject an empty title
The system SHALL reject a task whose title is empty after trimming whitespace, and SHALL NOT write anything to storage in that case.

#### Scenario: Only options given
- **WHEN** the user runs `tq add --due +1h` with no title words and enters an empty line at the prompt
- **THEN** no task is created
- **AND** the command exits with a non-zero status

### Requirement: Schedule a task with an absolute date and time
The system SHALL accept `--due "YYYY-MM-DD HH:MM"` as a local date and time and SHALL store it as the task's due time.

#### Scenario: Future absolute due time
- **WHEN** the user runs `tq add write report --due "2026-11-25 09:00"` and that local time is in the future
- **THEN** the task is created with a due time of 2026-11-25 09:00 local time
- **AND** the confirmation shows that due time in local time

### Requirement: Schedule a task with a relative offset
The system SHALL accept `--due +<n>m`, `+<n>h` and `+<n>d`, where `<n>` is a positive integer, as an offset from the current time in minutes, hours and days.

#### Scenario: Offset in hours
- **WHEN** the user runs `tq add call dentist --due +2h`
- **THEN** the task is created with a due time two hours after the current time

#### Scenario: Zero offset
- **WHEN** the user runs `tq add call dentist --due +0m`
- **THEN** no task is created
- **AND** the command prints an error saying the due time must be in the future and exits with a non-zero status

### Requirement: Schedule a task with a time of day
The system SHALL accept `--due HH:MM` (24-hour, local time) and SHALL resolve it to the next occurrence of that time: today if it is still in the future, otherwise tomorrow.

#### Scenario: Time of day later today
- **GIVEN** the local time is 08:00
- **WHEN** the user runs `tq add stand-up --due 09:00`
- **THEN** the task is created with a due time of today at 09:00

#### Scenario: Time of day already passed today
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add stand-up --due 09:00`
- **THEN** the task is created with a due time of tomorrow at 09:00
- **AND** the command does not report an error

### Requirement: Reject a due time in the past
The system SHALL reject an explicit date and time that is not in the future, and SHALL NOT write anything to storage in that case.

#### Scenario: Explicit past date
- **WHEN** the user runs `tq add write report --due "2020-01-01 09:00"`
- **THEN** no task is created
- **AND** the command prints an error saying the due time is in the past and exits with a non-zero status

### Requirement: Reject unrecognized due formats
The system SHALL reject a `--due` value that matches none of the accepted forms, with an error that lists the accepted forms, and SHALL NOT write anything to storage.

#### Scenario: Free-text due time
- **WHEN** the user runs `tq add write report --due "tomorrow at 9"`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted due formats and exits with a non-zero status

#### Scenario: Impossible calendar value
- **WHEN** the user runs `tq add write report --due "2026-13-45 25:99"`
- **THEN** no task is created
- **AND** the command exits with a non-zero status

### Requirement: Task identifiers are never reused
The system SHALL assign each task an integer ID that is greater than every ID previously assigned, including IDs of tasks that no longer exist.

#### Scenario: Sequential IDs
- **WHEN** the user adds two tasks one after the other
- **THEN** the first is assigned an ID and the second is assigned a strictly larger ID

### Requirement: Display times in local time
The system SHALL show due times to the user in the user's local time zone, and SHALL store them in a form that does not change meaning if the local time zone or daylight-saving offset changes.

#### Scenario: Confirmation uses local time
- **WHEN** a task is added with a due time
- **THEN** the confirmation shows the due time in the local time zone

### Requirement: Durable and atomic storage
The system SHALL persist each task so that an interrupted or crashing command leaves either the complete task or no trace of it, never a partial record, and SHALL keep the data on the Linux filesystem rather than a Windows-mounted path.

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
