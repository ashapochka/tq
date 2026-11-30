## MODIFIED Requirements

### Requirement: Running tq alone shows the commands
The system SHALL print the same help as `tq --help`, which lists every command, on standard error, and SHALL exit with status 2, when it is run with no command.

#### Scenario: No command given
- **WHEN** the user runs `tq` with no arguments
- **THEN** standard error holds the text that `tq --help` prints, with the lines for the commands `add`, `list`, `done`, `undo`, `rm`, `restore`, `purge`, `when` and `watch`
- **AND** the command exits with status 2
