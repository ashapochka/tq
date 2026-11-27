## MODIFIED Requirements

### Requirement: Refuse unknown task IDs for rm and restore
The system SHALL refuse an `rm` or `restore` command that names a task that does not exist, with an error naming the missing ID and a non-zero exit status, and SHALL NOT change any task when any named task is missing. An ID of any length that names no task is refused this way, and the error names it as a number without leading zeros.

#### Scenario: Unknown ID refused by rm
- **WHEN** the user runs `tq rm 7`
- **THEN** the command prints an error saying there is no task #7 and exits with a non-zero status

#### Scenario: One unknown ID changes nothing for rm
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **WHEN** the user runs `tq rm 1 7`
- **THEN** the command prints an error saying there is no task #7 and exits with a non-zero status
- **AND** `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

#### Scenario: Unknown ID refused by restore
- **WHEN** the user runs `tq restore 7`
- **THEN** the command prints an error saying there is no task #7 and exits with a non-zero status

#### Scenario: No ID given to rm
- **WHEN** the user runs `tq rm`
- **THEN** the command prints a usage error and exits with a non-zero status

#### Scenario: One unknown ID changes nothing for restore
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore 1 7`
- **THEN** the command prints an error saying there is no task #7 and exits with a non-zero status
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: No ID given to restore
- **WHEN** the user runs `tq restore`
- **THEN** the command prints a usage error and exits with a non-zero status

#### Scenario: A very long ID is an unknown ID for rm
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq rm 1 99999999999999999999`
- **THEN** the command prints an error saying there is no task #99999999999999999999 and exits with a non-zero status
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: A very long ID is an unknown ID for restore
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore 1 99999999999999999999`
- **THEN** the command prints an error saying there is no task #99999999999999999999 and exits with a non-zero status
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: An ID of thousands of digits is an unknown ID for rm
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq rm` with the ID made of `1234567890` written 440 times (4400 digits)
- **THEN** the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
- **AND** `tq list` prints the line `#1  -  -  first`

### Requirement: At most 1000 task IDs per rm or restore command
The system SHALL accept up to 1000 task IDs in one `rm` or `restore` command, and SHALL refuse a command with more, before reading or changing any task, with an error saying that at most 1000 task IDs can be given at once and a non-zero exit status.

#### Scenario: More than 1000 IDs refused by rm
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq rm` with the 1001 IDs 1 to 1001
- **THEN** the command prints an error saying at most 1000 task IDs can be given at once and exits with a non-zero status
- **AND** `tq list` prints the line `#1  -  -  first`

#### Scenario: More than 1000 IDs refused by restore
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq restore` with the 1001 IDs 1 to 1001
- **THEN** the command prints an error saying at most 1000 task IDs can be given at once and exits with a non-zero status
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`
