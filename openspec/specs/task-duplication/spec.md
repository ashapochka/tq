# task-duplication Specification

## Purpose

Lets a user add a copy of any task, with the same title and priority and a due time of its own, with `tq dup <ID>`.

## Requirements

### Requirement: Duplicate a task
The system SHALL provide `dup`, which takes one task ID, `3` or `#3`, and adds a new active task with that task's title and priority, whatever its state; that task stays as it was. It SHALL print the line `add` prints for a new task and exit with status 0. An ID of any length that names no task SHALL be refused with `tq: There is no task #<number>.`, without leading zeros, exit status 1. Any other option than `--due` and `--help` (program-help), or other word, is a usage error, exit status 2.

#### Scenario: Duplicate a task with a new due time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call dentist -p high --due today 09:00`
- **WHEN** the user runs `tq dup 1 --due tomorrow 09:00`
- **THEN** the command prints the line `added #2  call dentist  [high]  (due Wed 25 Nov 09:00)`
- **AND** the command exits with status 0
- **AND** `tq list` prints the lines `#1  high  Tue 24 Nov 09:00  call dentist` and `#2  high  Wed 25 Nov 09:00  call dentist`

#### Scenario: Duplicate a done task
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add water plants`
- **AND** the user has run `tq done 1`
- **WHEN** the user runs `tq dup 1 --due +1d`
- **THEN** the command prints the line `added #2  water plants  (due Wed 25 Nov 08:00)`
- **AND** `tq list --done` prints the line `#1  -  Tue 24 Nov 08:00  water plants`
- **AND** `tq list` prints exactly the line `#2  -  Wed 25 Nov 08:00  water plants`

#### Scenario: Duplicate a task in the bin
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add water plants`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq dup 1`
- **THEN** the command prints the line `added #2  water plants`
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  water plants`
- **AND** `tq list` prints exactly the line `#2  -  -  water plants`

#### Scenario: Unknown ID refused by dup
- **WHEN** the user runs `tq dup 7`
- **THEN** standard error is the line `tq: There is no task #7.`
- **AND** the command exits with status 1
- **AND** `tq list` prints `No tasks.`

#### Scenario: ID 0 is an unknown ID for dup
- **WHEN** the user runs `tq dup 0`
- **THEN** the command prints `tq: There is no task #0.` and exits with status 1
- **AND** `tq list` prints `No tasks.`

#### Scenario: An ID with leading zeros is named without them by dup
- **WHEN** the user runs `tq dup 007`
- **THEN** the command prints `tq: There is no task #7.` and exits with status 1
- **AND** `tq list` prints `No tasks.`

#### Scenario: A very long ID is an unknown ID for dup
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq dup 99999999999999999999`
- **THEN** the command prints an error saying there is no task #99999999999999999999 and exits with status 1
- **AND** `tq list` prints exactly the line `#1  -  -  first`

#### Scenario: An ID of thousands of digits is an unknown ID for dup
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq dup` with the ID made of `1234567890` written 440 times (4400 digits)
- **THEN** the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
- **AND** `tq list` prints exactly the line `#1  -  -  first`

#### Scenario: Dup command line refused
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs each of `tq dup`, `tq dup 1 2`, `tq dup x`, `tq dup 1 -p low` and `tq dup 1 --due`
- **THEN** each prints a usage error and exits with status 2
- **AND** `tq list` prints exactly the line `#1  -  -  buy milk`

#### Scenario: Help for the dup command stores nothing
- **WHEN** the user runs `tq dup --help`
- **THEN** standard output starts with `usage: tq dup`
- **AND** the command exits with status 0
- **AND** `tq list` prints `No tasks.`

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

#### Scenario: A repeated due option keeps the last value in dup
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **WHEN** the user runs `tq dup 1 --due blah --due +1h`
- **THEN** the command prints the line `added #2  first  (due Tue 24 Nov 09:00)`
- **AND** the command exits with status 0

#### Scenario: The example of a time names the ID as a number in dup
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 10:00
- **AND** the user has added `tq add buy milk`
- **WHEN** the user runs `tq dup "#01" --due today`
- **THEN** standard error is the line `tq: Today at 09:00 has already passed. Give a time, for example: tq dup 1 --due today 17:00.`
- **AND** the command exits with status 1
- **AND** `tq list` prints exactly the line `#1  -  -  buy milk`

### Requirement: Dup gives no title advice for words after a due time
The system SHALL refuse a `dup` whose due expression is in no accepted form but whose leading words read as a due time with due-expressions' error, ending with `Only '<words>' reads as a due time.` for the longest such run of words, and SHALL give no advice about a title, as `when` does (due-preview): `dup` takes no title.

#### Scenario: Dup to a due time followed by other words
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **WHEN** the user runs `tq dup 1 --due fri 5pm call`
- **THEN** the command prints an error listing the accepted forms that ends with `Only 'fri 5pm' reads as a due time.`
- **AND** the command exits with status 1
- **AND** `tq list` prints exactly the line `#1  -  -  buy milk`
