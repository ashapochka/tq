## ADDED Requirements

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
