## MODIFIED Requirements

### Requirement: Preview a due expression
The system SHALL provide a `when` command that takes the same words as the `--due` value, prints the weekday, date and time they resolve to in local time, adding the year only when it is not the current year, and SHALL NOT create or change any task.

#### Scenario: Preview of a valid expression
- **GIVEN** the local date is Tuesday 24 November 2026 and the time is 08:00
- **WHEN** the user runs `tq when fri 5pm`
- **THEN** the command prints `Fri 27 Nov 17:00` and exits with status 0
- **AND** no task is created

#### Scenario: Preview shows the year when it is not the current year
- **GIVEN** the local date is Tuesday 24 November 2026 and the time is 08:00
- **WHEN** the user runs `tq when 2027-03-05 14:00`
- **THEN** the command prints `Fri 5 Mar 2027 14:00` and exits with status 0
