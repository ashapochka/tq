# task-priority Specification

## Purpose

Lets a user say how important a task is at the moment they add it, with a single short option, and keeps that priority with the task so the task list can order by it.

## Requirements

### Requirement: Set a priority when adding a task
The system SHALL accept `-p` or `--priority` on `add` with one value, given as a name (`high`, `medium`, `low`), a one-letter alias (`h`, `m`, `l`) or a number (`1`, `2`, `3`, where 1 is the most urgent), ignoring letter case.

#### Scenario: Priority given by name
- **WHEN** the user runs `tq add call dentist --priority high`
- **THEN** a task titled "call dentist" is created with high priority

#### Scenario: Priority given by letter
- **WHEN** the user runs `tq add call dentist -p L`
- **THEN** the task is created with low priority

#### Scenario: Priority given by number
- **WHEN** the user runs `tq add call dentist -p 1`
- **THEN** the task is created with high priority

#### Scenario: Priority name in mixed case
- **WHEN** the user runs `tq add call dentist -p Medium`
- **THEN** the task is created with medium priority

### Requirement: Default priority is medium
The system SHALL give a task medium priority when no priority option is provided.

#### Scenario: No priority option
- **WHEN** the user runs `tq add buy milk`
- **THEN** the task is created with medium priority

### Requirement: Reject an invalid priority
The system SHALL reject a priority value that is not one of the accepted names, aliases or numbers with an error naming the value in single quotes and listing the accepted values, exit status 1, and SHALL NOT write anything to storage. `-p` or `--priority` without a value SHALL be a usage error, exit status 2, whose last line is `tq add: for a priority, write -p high (with a space).` A word right after `-p` or `--priority` starting with a dash, but not a dash and a digit, is not its value.

#### Scenario: Unknown priority name
- **WHEN** the user runs `tq add call dentist -p urgent`
- **THEN** no task is created
- **AND** the command prints the error `tq: Unknown priority 'urgent'. Use high, medium or low (or h, m, l, or 1, 2, 3).` and exits with status 1

#### Scenario: Priority number out of range
- **WHEN** the user runs `tq add call dentist -p 4`
- **THEN** no task is created
- **AND** the command prints the error `tq: Unknown priority '4'. Use high, medium or low (or h, m, l, or 1, 2, 3).` and exits with status 1

#### Scenario: Unknown priority with an apostrophe quoted like any other
- **WHEN** the user runs `tq add call dentist -p "don't"`
- **THEN** no task is created
- **AND** the command prints the error `tq: Unknown priority 'don't'. Use high, medium or low (or h, m, l, or 1, 2, 3).` and exits with status 1

#### Scenario: Priority option without a value
- **WHEN** the user runs `tq add call dentist -p`
- **THEN** no task is created
- **AND** the command prints a usage error whose last line is `tq add: for a priority, write -p high (with a space).`
- **AND** the command exits with status 2

#### Scenario: Dash word after the priority option
- **WHEN** the user runs each of `tq add call -p -hot` and `tq add call --priority -hot`
- **THEN** each prints a usage error whose last line is `tq add: for a priority, write -p high (with a space).`
- **AND** each exits with status 2
- **AND** `tq list` prints `No tasks.`

### Requirement: Priority may be combined with other options in any order
The system SHALL accept the priority option before or after the title words and together with `--due`, without changing the title.

#### Scenario: Priority before the title
- **WHEN** the user runs `tq add -p h call dentist`
- **THEN** a task titled "call dentist" is created with high priority

#### Scenario: Priority and due time together
- **WHEN** the user runs `tq add call dentist -p high --due +2h`
- **THEN** the task is created with high priority and a due time two hours from now

### Requirement: Confirmation shows a non-default priority
The system SHALL write, in `add`'s confirmation line, right after the title, two spaces and the priority name in square brackets, such as `  [high]`, when the priority is not medium, and SHALL leave it out when it is medium. This is the one place that says how the confirmation shows the priority.

#### Scenario: High priority shown
- **WHEN** the user runs `tq add call dentist -p high`
- **THEN** the confirmation line contains `[high]`

#### Scenario: Medium priority not shown
- **WHEN** the user runs `tq add buy milk`
- **THEN** the confirmation line shows the new task's ID and the title `buy milk`
- **AND** the confirmation line contains none of `[high]`, `[medium]` and `[low]`

### Requirement: Existing data survives the upgrade
The system SHALL open a task database created before priorities existed without losing any task, SHALL treat each of its tasks as medium priority, and SHALL keep accepting new tasks.

#### Scenario: Database from before priorities
- **GIVEN** a task database created before priorities existed that contains two tasks
- **WHEN** the user runs `tq add call dentist -p high`
- **THEN** the two earlier tasks are still stored, each with medium priority
- **AND** the new task is stored with high priority

#### Scenario: Upgrade interrupted
- **GIVEN** a task database created before priorities existed that contains two tasks
- **WHEN** `tq add call dentist -p high` is interrupted while it opens that database for the first time
- **AND** the user then runs `tq add buy milk`
- **THEN** `tq list` shows the two earlier tasks and `buy milk`, each with priority `-`

### Requirement: A repeated priority option keeps the last value
The system SHALL use the value of the last `-p` or `--priority` option when `add` is given more than one; an earlier value is not checked.

#### Scenario: Second priority option wins
- **GIVEN** no task has been added yet
- **WHEN** the user runs `tq add report -p high -p low`
- **THEN** a task titled "report" is created with the priority low
- **AND** the command prints the line `added #1  report  [low]`

#### Scenario: Invalid first priority option is not checked
- **GIVEN** no task has been added yet
- **WHEN** the user runs `tq add report -p urgent -p high`
- **THEN** the command prints the line `added #1  report  [high]`

### Requirement: A priority number may have leading zeros
The system SHALL read a priority number written with leading zeros, such as `01` or `003`, as that number. `0`, `00` and any other number outside 1 to 3 SHALL stay refused, as "Reject an invalid priority" says.

#### Scenario: Priority number with a leading zero
- **WHEN** the user runs `tq add call -p 01`
- **THEN** the command prints the line `added #1  call  [high]`

#### Scenario: Zero priority refused
- **WHEN** the user runs `tq add call -p 00`
- **THEN** the command prints an error listing the accepted priority values and exits with status 1
- **AND** `tq list` prints `No tasks.`
