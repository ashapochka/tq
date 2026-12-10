## MODIFIED Requirements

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
