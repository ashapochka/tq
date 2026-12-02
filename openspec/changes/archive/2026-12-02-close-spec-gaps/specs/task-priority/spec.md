## MODIFIED Requirements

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

### Requirement: Confirmation shows a non-default priority
The system SHALL write, in `add`'s confirmation line, right after the title, two spaces and the priority name in square brackets, such as `  [high]`, when the priority is not medium, and SHALL leave it out when it is medium. This is the one place that says how the confirmation shows the priority.

#### Scenario: High priority shown
- **WHEN** the user runs `tq add call dentist -p high`
- **THEN** the confirmation line contains `[high]`

#### Scenario: Medium priority not shown
- **WHEN** the user runs `tq add buy milk`
- **THEN** the confirmation line shows the new task's ID and the title `buy milk`
- **AND** the confirmation line contains none of `[high]`, `[medium]` and `[low]`
