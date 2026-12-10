# task-rescheduling Specification

## Purpose

Lets a user give active tasks a new due time, or none, with `tq <ID>... --due`.

## Requirements

### Requirement: Reschedule tasks with --due
The system SHALL, when the task ID form (task-show) has `--due` and a due expression or `none`, give each named task the due time it reads as, or none, all or nothing, print one line per task in the order first given, a repeated ID once, and exit with status 0. The line is `rescheduled #<id>  <title>`, then `  [<priority>]` for a priority other than medium, then `  (due <due time>)`, or `  (no due time)` once removed. `--due` alone SHALL be a usage error, exit status 2.

#### Scenario: Reschedule a task
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call dentist --due today 09:00`
- **WHEN** the user runs `tq 1 --due tomorrow 10:00`
- **THEN** the command prints the line `rescheduled #1  call dentist  (due Wed 25 Nov 10:00)`
- **AND** the command exits with status 0
- **AND** `tq list` prints the line `#1  -  Wed 25 Nov 10:00  call dentist`

#### Scenario: Reschedule several tasks at once
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`, then `tq add second -p high`
- **WHEN** the user runs `tq 1 2 1 --due +2h`
- **THEN** standard output is the line `rescheduled #1  first  (due Tue 24 Nov 10:00)` followed by the line `rescheduled #2  second  [high]  (due Tue 24 Nov 10:00)`

#### Scenario: Due option without a value refused by the ID form
- **GIVEN** the user has added `tq add call`
- **WHEN** the user runs `tq 1 --due`
- **THEN** the command prints a usage error and exits with status 2
- **AND** `tq list` prints exactly the line `#1  -  -  call`

### Requirement: A new due time is read as add reads it
The system SHALL read the words after the last `--due` as `add` reads its `--due` option, with the same refusals, changing nothing on a refusal; `none`, in any letter case, SHALL remove the due time. When a day's default time has passed, the example of a time SHALL be this command: `tq`, every ID as a number without `#` or leading zeros, in the order given, repeats included, `--due`, the words of the due expression and `17:00`. The priority and title stay as they were.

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

### Requirement: Only active tasks are rescheduled
The system SHALL refuse to reschedule when any named task is unknown, in the bin or done, change nothing, and exit with status 1. The checks run in that order; the first that fails names its tasks in the order given: unknown ones as task-show says, those in the bin with `done`'s hint (task-completion), and done ones as `tq: Task #<id> is done; put it back on the list first with: tq undo <id>`, or `tq: Tasks #1, #2 and #3 are done; put them back on the list first with: tq undo 1 2 3`.

#### Scenario: Reschedule of a done task refused
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq done 2`
- **WHEN** the user runs `tq 1 2 --due +1h`
- **THEN** standard error is the line `tq: Task #2 is done; put it back on the list first with: tq undo 2`
- **AND** the command exits with status 1
- **AND** `tq list` prints exactly the line `#1  -  -  first`

#### Scenario: Reschedule of several done tasks refused
- **GIVEN** the user has added `tq add first`, then `tq add second`, then `tq add third`
- **AND** the user has run `tq done 1 2 3`
- **WHEN** the user runs `tq 3 1 2 --due +1h`
- **THEN** standard error is the line `tq: Tasks #3, #1 and #2 are done; put them back on the list first with: tq undo 3 1 2`
- **AND** the command exits with status 1

#### Scenario: Reschedule of a task in the bin refused
- **GIVEN** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq 1 --due +1h`
- **THEN** standard error is the line `tq: Task #1 is in the bin; restore it first with: tq restore 1`
- **AND** the command exits with status 1
- **AND** `tq list --bin` prints a line starting `#1`

#### Scenario: Unknown ID refused by reschedule before a done task
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq done 2`
- **WHEN** the user runs `tq 1 7 2 --due +1h`
- **THEN** standard error is the line `tq: There is no task #7.`
- **AND** the command exits with status 1
- **AND** `tq list` prints exactly the line `#1  -  -  first`

#### Scenario: Task in the bin refused by reschedule before a done task
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1`
- **AND** the user has run `tq done 2`
- **WHEN** the user runs `tq 2 1 --due +1h`
- **THEN** standard error is the line `tq: Task #1 is in the bin; restore it first with: tq restore 1`
- **AND** the command exits with status 1
- **AND** `tq list` prints `No tasks.`
- **AND** `tq list --bin` prints a line starting `#1`

#### Scenario: Unknown ID refused by reschedule before a task in the bin
- **GIVEN** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq 1 7 --due +1h`
- **THEN** standard error is the line `tq: There is no task #7.`
- **AND** the command exits with status 1
- **AND** `tq list --bin` prints a line starting `#1`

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
