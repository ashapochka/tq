## MODIFIED Requirements

### Requirement: List accepts only a view option
The system SHALL accept after `list` only the option `--done` or the option `--bin`, written in full and one at a time, besides `--help` as program-help says, and SHALL reject any other argument, an abbreviation of either option, or both options together, with a usage error and a non-zero exit status, and SHALL NOT print the task list in that case.

#### Scenario: Extra argument rejected
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list soon`
- **THEN** the command prints a usage error and exits with a non-zero status
- **AND** the command does not print the task list

#### Scenario: Both views at once rejected
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list --done --bin`
- **THEN** the command prints a usage error and exits with a non-zero status
- **AND** the command does not print the task list

#### Scenario: Abbreviated view option rejected
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list --don`
- **THEN** the command prints a usage error naming `--don` and exits with status 2
- **AND** the command does not print the task list
