## ADDED Requirements

### Requirement: The command list names the calendar command
The system SHALL list `calendar` in the help of `tq` with the line `  calendar connect a Google calendar for your tasks, or disconnect it`, and for `tq calendar --help` or `-h` print the subcommands `connect [--client-file PATH]` and `disconnect` and exit with status 0. `tq calendar` with no or an unknown subcommand SHALL change nothing and exit with status 2; so SHALL `tq calendar connect` with `--client-file` and no value or with an unknown option, with the usage error every command prints.

#### Scenario: The command list names calendar
- **WHEN** the user runs each of `tq --help`, `tq calendar --help` and `tq calendar -h`
- **THEN** the standard output of `tq --help` holds the line `  calendar connect a Google calendar for your tasks, or disconnect it`
- **AND** the standard output of `tq calendar --help` and of `tq calendar -h` starts with `usage: tq calendar` and lists `connect [--client-file PATH]` and `disconnect`
- **AND** each exits with status 0

#### Scenario: Calendar without connect or disconnect is refused
- **WHEN** the user runs each of `tq calendar` and `tq calendar foo`
- **THEN** standard error of `tq calendar` is `tq: calendar needs connect or disconnect. Try 'tq calendar --help'.`
- **AND** standard error of `tq calendar foo` is `tq: unknown calendar command 'foo'. Try 'tq calendar --help'.`
- **AND** standard output is empty
- **AND** each exits with status 2

#### Scenario: A calendar connect with a missing or unknown option is refused
- **WHEN** the user runs each of `tq calendar connect --client-file` (no value) and `tq calendar connect --foo`
- **THEN** the last line of standard error of the first is `tq calendar connect: error: argument --client-file: expected one argument`
- **AND** the last line of standard error of the second is `tq calendar connect: error: unrecognized arguments: --foo`
- **AND** standard output is empty and each exits with status 2
