# program-help Specification

## Purpose

Lets a user find out what `tq` can do and which version is installed: `tq` alone lists the commands, and `tq --version` names the installed version.

## Requirements

### Requirement: Running tq alone shows the commands
The system SHALL print the same help as `tq --help`, which lists every command, on standard error, and SHALL exit with status 2, when it is run with no command.

#### Scenario: No command given
- **WHEN** the user runs `tq` with no arguments
- **THEN** standard error holds the text that `tq --help` prints, with the lines for the commands `add`, `list`, `done`, `undo`, `rm`, `restore`, `purge`, `when` and `watch`
- **AND** the command exits with status 2

### Requirement: Show the installed version
The system SHALL print one line, `tq` followed by a space and the version that the configuration file of the installed `tq` names, and exit with status 0 when it is run as `tq --version`; `tq --help` SHALL list this option.

#### Scenario: Version shown
- **WHEN** the user runs `tq --version`
- **THEN** the command prints the line `tq <version>`, where `<version>` is the version that the configuration file of the installed `tq` names
- **AND** the command exits with status 0

#### Scenario: Help names the version option
- **WHEN** the user runs `tq --help`
- **THEN** the options it lists include `--version`
