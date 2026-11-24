## MODIFIED Requirements

### Requirement: Schedule a task with a relative offset
The system SHALL accept `--due +<n>m`, `+<n>h` and `+<n>d`, where `<n>` is a whole number, as an offset from the current time in minutes, hours and days. An offset of zero is read like any other time that is not in the future and is refused.

#### Scenario: Offset in hours
- **WHEN** the user runs `tq add call dentist --due +2h`
- **THEN** the task is created with a due time two hours after the current time

#### Scenario: Zero offset
- **WHEN** the user runs `tq add call dentist --due +0m`
- **THEN** no task is created
- **AND** the command prints an error saying the due time must be in the future and exits with a non-zero status
