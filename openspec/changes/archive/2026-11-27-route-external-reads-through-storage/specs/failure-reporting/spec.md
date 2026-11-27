## ADDED Requirements

### Requirement: A damaged configuration file is reported in one line
When the configuration file of the installed `tq` is missing, cannot be read, cannot be parsed, or lacks a value or holds a value of the wrong kind, the system SHALL print one line on standard error that starts with the name the program was run as followed by `: `, names the file, says what is wrong with it and asks the user to reinstall `tq`, SHALL exit with status 1, SHALL print no program traceback, and SHALL create nothing at the data location.

#### Scenario: Missing configuration file reported
- **GIVEN** the configuration file of the installed `tq` is missing
- **WHEN** the user runs `tq list`
- **THEN** standard error is one line that starts with `tq: `, names the configuration file, says it does not exist, and ends with `Reinstall tq.`
- **AND** the command exits with status 1
- **AND** nothing is created at the data location

#### Scenario: Unparsable configuration file reported
- **GIVEN** the configuration file of the installed `tq` holds text that cannot be parsed
- **WHEN** the user runs `tq list`
- **THEN** standard error is one line that starts with `tq: `, names the configuration file, says it is not valid, and ends with `Reinstall tq.`
- **AND** the command exits with status 1
- **AND** nothing is created at the data location

#### Scenario: Configuration file without a version reported
- **GIVEN** the configuration file of the installed `tq` has no version
- **WHEN** the user runs `tq --version`
- **THEN** standard error is one line that starts with `tq: `, names the configuration file, says that `project.version` is missing, and ends with `Reinstall tq.`
- **AND** the command exits with status 1
- **AND** nothing is created at the data location
