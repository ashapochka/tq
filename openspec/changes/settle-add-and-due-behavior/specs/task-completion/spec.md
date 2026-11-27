## MODIFIED Requirements

### Requirement: Refuse unknown task IDs and change nothing
The system SHALL refuse a `done` command that names a task that does not exist, with an error naming the missing ID and a non-zero exit status, and SHALL NOT mark any task when any named task is missing. An ID of any length that names no task is refused this way, and the error names it as a number without leading zeros.

#### Scenario: Unknown ID refused
- **WHEN** the user runs `tq done 7`
- **THEN** the command prints an error saying there is no task #7 and exits with a non-zero status

#### Scenario: One unknown ID changes nothing
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **WHEN** the user runs `tq done 1 7`
- **THEN** the command prints an error saying there is no task #7 and exits with a non-zero status
- **AND** `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

#### Scenario: Text that is not an ID refused
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq done milk`
- **THEN** the command prints a usage error and exits with a non-zero status
- **AND** `tq list` prints the line `#1  -  -  buy milk`

#### Scenario: No ID given
- **WHEN** the user runs `tq done`
- **THEN** the command prints a usage error and exits with a non-zero status

#### Scenario: A very long ID is an unknown ID for done
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq done 1 99999999999999999999`
- **THEN** the command prints an error saying there is no task #99999999999999999999 and exits with a non-zero status
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: An ID of thousands of digits is an unknown ID for done
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq done` with the ID made of `1234567890` written 440 times (4400 digits)
- **THEN** the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: An ID with leading zeros is named without them
- **WHEN** the user runs `tq done 007`
- **THEN** the command prints `tq: There is no task #7.` and exits with status 1
