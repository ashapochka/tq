## MODIFIED Requirements

### Requirement: Show tasks by ID
The system SHALL read a command whose first word is a task ID, `3` or `#3`, as the task ID form: task IDs, then optionally `--due` (task-rescheduling). Without `--due`, it SHALL print the named tasks on standard output, one line per task in the order first given, a repeated ID once, change nothing, and exit with status 0. Its only options SHALL be `--due`, besides `--help` and `-h` as program-help says; any other word after the IDs is a usage error, exit status 2.

#### Scenario: Show a task by its ID
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call dentist -p high --due today 09:00`
- **WHEN** the user runs each of `tq 1` and `tq "#1"`
- **THEN** each prints the line `#1  high  Tue 24 Nov 09:00  call dentist`
- **AND** each exits with status 0

#### Scenario: Shown in the order given, a repeated ID once
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **WHEN** the user runs `tq 2 1 2`
- **THEN** standard output is the line `#2  -  -  second` followed by the line `#1  -  -  first`
- **AND** the command exits with status 0

#### Scenario: Unknown ID refused by the ID form
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq 1 7`
- **THEN** standard error is the line `tq: There is no task #7.`
- **AND** standard output is empty
- **AND** the command exits with status 1

#### Scenario: A word that is not an ID refused by the ID form
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs each of `tq 1 x` and `tq 1 -p high`
- **THEN** each prints a usage error and exits with status 2
- **AND** `tq list` prints exactly the line `#1  -  -  buy milk`

#### Scenario: Help for the task ID form
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq 1 --help`
- **THEN** standard output starts with `usage: tq ID [ID ...] [--due WORD [WORD ...]]`
- **AND** standard output holds no line with `buy milk`
- **AND** the command exits with status 0

#### Scenario: Short help for the task ID form
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq 1 -h`
- **THEN** standard output starts with `usage: tq ID [ID ...] [--due WORD [WORD ...]]`
- **AND** standard output holds no line with `buy milk`
- **AND** the command exits with status 0
