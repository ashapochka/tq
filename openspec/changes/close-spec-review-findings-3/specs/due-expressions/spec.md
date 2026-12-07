## MODIFIED Requirements

### Requirement: A time of day alone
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

#### Scenario: Time of day equal to now
- **GIVEN** the local time is 09:00
- **WHEN** the user runs `tq add stand-up --due 09:00`
- **THEN** the task is created with a due time of tomorrow at 09:00
