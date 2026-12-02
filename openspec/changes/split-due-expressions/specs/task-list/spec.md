## MODIFIED Requirements

### Requirement: Show due times in local time
The system SHALL write each due time as due-expressions says ("How a due time is written"), in the local time zone at the moment `list` runs.

#### Scenario: Due time in the local time zone
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time zone is UTC+03:00
- **AND** the user has added `tq add review --due "2026-11-25 09:00"`
- **WHEN** the user runs `tq list`
- **THEN** the due column of the task reads `Wed 25 Nov 09:00`

#### Scenario: Year shown when it is not the current year
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the user has added `tq add visa --due "2027-03-05 14:00"`
- **WHEN** the user runs `tq list`
- **THEN** the due column of the task reads `Fri 5 Mar 2027 14:00`

#### Scenario: Due time keeps its meaning when the time zone changes
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time zone is UTC+03:00
- **AND** the user has added `tq add review --due "2026-11-25 09:00"`
- **WHEN** the local time zone changes to UTC+01:00
- **AND** the user runs `tq list`
- **THEN** the due column of the task reads `Wed 25 Nov 07:00`
