## MODIFIED Requirements

### Requirement: Reject an invalid priority
The system SHALL reject a priority value that is not one of the accepted names, aliases or numbers with an error naming the value in single quotes and listing the accepted values, exit status 1, and SHALL NOT change the task database. `-p` or `--priority` without a value SHALL be a usage error, exit status 2, whose last line is `tq add: for a priority, write -p high (with a space).` A word right after `-p` or `--priority` starting with a dash, but not a dash and a digit, is not its value.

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
