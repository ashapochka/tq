## MODIFIED Requirements

### Requirement: A new due time is read as add reads it
The system SHALL read the words after the last `--due` as `add` reads its `--due` option, with the same refusals, changing nothing on a refusal; `none`, in any letter case, SHALL remove the due time. When a day's default time has passed, the example of a time SHALL be this command: `tq`, every ID as a number without `#` or leading zeros, in the order given, repeats included, `--due`, the words of the due expression and `17:00`. The priority, title and other times stay as they were.

#### Scenario: Remove a due time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call --due today 09:00`
- **WHEN** the user runs `tq 1 --due None`
- **THEN** the command prints the line `rescheduled #1  call  (no due time)`
- **AND** `tq list` prints the line `#1  -  -  call`

#### Scenario: A repeated due option keeps the last value in the ID form
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call`
- **WHEN** the user runs `tq 1 --due blah --due +1h`
- **THEN** the command prints the line `rescheduled #1  call  (due Tue 24 Nov 09:00)`

#### Scenario: Reschedule to a time that has passed refused
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call --due today 09:00`
- **WHEN** the user runs `tq 1 --due "2020-01-01 09:00"`
- **THEN** the command prints an error saying the due time is in the past and exits with status 1
- **AND** `tq list` prints the line `#1  -  Tue 24 Nov 09:00  call`

#### Scenario: Reschedule to an unrecognized time refused
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call --due today 09:00`
- **WHEN** the user runs `tq 1 --due blah`
- **THEN** the command prints an error listing the accepted forms and exits with status 1
- **AND** `tq list` prints the line `#1  -  Tue 24 Nov 09:00  call`

#### Scenario: Reschedule to a day whose default time has passed
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 10:00
- **AND** the user has added `tq add first`, then `tq add second`
- **WHEN** the user runs `tq "#2" 02 01 --due today`
- **THEN** standard error is the line `tq: Today at 09:00 has already passed. Give a time, for example: tq 2 2 1 --due today 17:00.`
- **AND** the command exits with status 1

## ADDED Requirements

### Requirement: Rescheduling gives no title advice for words after a due time
The system SHALL refuse a reschedule whose due expression is in no accepted form but whose leading words read as a due time with due-expressions' error, ending with `Only '<words>' reads as a due time.` for the longest such run of words, and SHALL give no advice about a title, as `when` does (due-preview): the task ID form takes no title.

#### Scenario: Reschedule to a due time followed by other words
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call --due today 09:00`
- **WHEN** the user runs `tq 1 --due fri 5pm call`
- **THEN** the command prints an error listing the accepted forms that ends with `Only 'fri 5pm' reads as a due time.`
- **AND** the command exits with status 1
- **AND** `tq list` prints the line `#1  -  Tue 24 Nov 09:00  call`
