## MODIFIED Requirements

### Requirement: Show the installed version
The system SHALL print one line, `tq` followed by a space and the version that the configuration file of the installed `tq` names, and exit with status 0 when it is run as `tq --version`; `tq --help` SHALL list this option.

#### Scenario: Version shown
- **WHEN** the user runs `tq --version`
- **THEN** the command prints the line `tq <version>`, where `<version>` is the version that the configuration file of the installed `tq` names
- **AND** the command exits with status 0

#### Scenario: Help names the version option
- **WHEN** the user runs `tq --help`
- **THEN** the options it lists include `--version`
