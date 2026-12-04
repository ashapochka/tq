## MODIFIED Requirements

### Requirement: A copy's due time is read as add reads it
The system SHALL give the copy the due time that follows the last `--due`, read as `add` reads its `--due` option, with the same refusals, and SHALL store nothing on a refusal. The example of a time in the message for a day whose default time has passed SHALL be the same command: `tq dup`, the ID as a number, `--due`, the words of the due expression and `17:00`. The word `none`, in any letter case, or no `--due` at all, SHALL give the copy no due time.

#### Scenario: Duplicate a task without a due time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk --due today 09:00`
- **WHEN** the user runs `tq dup "#1"`
- **THEN** the command prints the line `added #2  buy milk`
- **AND** `tq dup 1 --due NONE` prints the line `added #3  buy milk`

#### Scenario: Dup to a time that has passed refused
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **WHEN** the user runs `tq dup 1 --due "2020-01-01 09:00"`
- **THEN** the command prints an error saying the due time is in the past and exits with status 1
- **AND** `tq list` prints exactly the line `#1  -  -  buy milk`

#### Scenario: Dup to an unrecognized time refused
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq dup 1 --due blah`
- **THEN** the command prints an error listing the accepted forms and exits with status 1
- **AND** `tq list` prints exactly the line `#1  -  -  buy milk`

#### Scenario: Dup to a day whose default time has passed
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 10:00
- **AND** the user has added `tq add buy milk`
- **WHEN** the user runs `tq dup 1 --due today`
- **THEN** standard error is the line `tq: Today at 09:00 has already passed. Give a time, for example: tq dup 1 --due today 17:00.`
- **AND** the command exits with status 1
- **AND** `tq list` prints exactly the line `#1  -  -  buy milk`
