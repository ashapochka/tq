## MODIFIED Requirements

### Requirement: Refuse unknown task IDs and bad command lines for purge
The system SHALL refuse a `purge` command that names a task that does not exist, with an error naming the missing ID and a non-zero exit status, and SHALL NOT erase any task when any named task is missing. An ID of any length that names no task is refused this way, and the error names it as a number without leading zeros. Text that is not a task ID, no ID and no `--all`, IDs with `--all`, and an option not written in full are usage errors (status 2).

#### Scenario: Unknown ID refused by purge
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --yes 1 7`
- **THEN** the command prints an error saying there is no task #7 and exits with a non-zero status
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: A very long ID is an unknown ID for purge
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --yes 1 99999999999999999999`
- **THEN** the command prints an error saying there is no task #99999999999999999999 and exits with a non-zero status
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: An ID with leading zeros is named without them by purge
- **WHEN** the user runs `tq purge --yes 007`
- **THEN** the command prints `tq: There is no task #7.` and exits with status 1

#### Scenario: ID 0 is an unknown ID for purge
- **WHEN** the user runs `tq purge --yes 0`
- **THEN** the command prints `tq: There is no task #0.` and exits with status 1

#### Scenario: An ID of thousands of digits is an unknown ID for purge
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --yes` with the ID made of `1234567890` written 440 times (4400 digits)
- **THEN** the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

#### Scenario: Text that is not an ID refused by purge
- **WHEN** the user runs `tq purge --yes milk`
- **THEN** the command prints the usage error `tq purge: error: argument ID: 'milk' is not a task ID. Write the number, like 3 or #3.` and exits with status 2

#### Scenario: No ID given to purge
- **WHEN** the user runs `tq purge --yes`
- **THEN** the command prints the usage error `give task IDs, or --all for every task in the bin` and exits with status 2

#### Scenario: Abbreviated option refused by purge
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --ye 1`
- **THEN** the command prints the usage error `tq purge: error: unrecognized arguments: --ye` and exits with status 2
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

#### Scenario: IDs and all together refused by purge
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge --yes --all 1`
- **THEN** the command prints the usage error `give task IDs or --all, not both` and exits with status 2
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`
