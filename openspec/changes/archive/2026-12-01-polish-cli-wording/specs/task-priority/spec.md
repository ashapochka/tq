## MODIFIED Requirements

### Requirement: Reject an invalid priority
The system SHALL reject a priority value that is not one of the accepted names, aliases or numbers, with an error that lists the accepted values, and SHALL NOT write anything to storage. `-p` or `--priority` given without a value SHALL be a usage error, with exit status 2, whose last line is `tq add: for a priority, write -p high (with a space).` A word right after `-p` or `--priority` that starts with a dash, other than a dash and a digit, is not taken as its value.

#### Scenario: Unknown priority name
- **WHEN** the user runs `tq add call dentist -p urgent`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted priority values and exits with a non-zero status

#### Scenario: Priority number out of range
- **WHEN** the user runs `tq add call dentist -p 4`
- **THEN** no task is created
- **AND** the command exits with a non-zero status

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

## ADDED Requirements

### Requirement: A priority number may have leading zeros
The system SHALL read a priority number written with leading zeros, such as `01` or `003`, as that number. `0`, `00` and any other number outside 1 to 3 SHALL stay refused, as "Reject an invalid priority" says.

#### Scenario: Priority number with a leading zero
- **WHEN** the user runs `tq add call -p 01`
- **THEN** the command prints the line `added #1  call  [high]`

#### Scenario: Zero priority refused
- **WHEN** the user runs `tq add call -p 00`
- **THEN** the command prints an error listing the accepted priority values and exits with status 1
- **AND** `tq list` prints `No tasks.`
