## MODIFIED Requirements

### Requirement: Help is printed on standard output
The system SHALL print its help, which lists every command, the task ID form and the option `--version`, on standard output and exit with status 0 when it is run as `tq --help` or `tq -h`. Every command, the task ID form included, SHALL accept `--help` or `-h`, whatever its own requirements say about its other options, except after `add`'s `--` separator, where they are title words (task-capture): it SHALL print that command's help on standard output, change nothing, and exit with status 0.

#### Scenario: Program help on standard output
- **WHEN** the user runs each of `tq --help` and `tq -h`
- **THEN** standard output starts with `usage: tq <command> [options]` and holds the lines for the commands `add`, `dup`, `list`, `done`, `undo`, `rm`, `restore`, `purge`, `when` and `watch`, and the line for the task ID form, which starts with `  ID `
- **AND** standard error is empty
- **AND** each exits with status 0

#### Scenario: Help for the list command
- **GIVEN** the user has added `tq add buy milk`
- **WHEN** the user runs `tq list --help`
- **THEN** standard output starts with `usage: tq list`
- **AND** the command does not print the task list
- **AND** the command exits with status 0

#### Scenario: Help for the add command stores nothing
- **WHEN** the user runs `tq add --help`
- **THEN** standard output starts with `usage: tq add`
- **AND** the command exits with status 0
- **AND** `tq list` prints `No tasks.`

#### Scenario: Help words after the separator of add are a title
- **WHEN** the user runs `tq add -- -h`, and then `tq add -- --help`
- **THEN** standard output is the line `added #1  -h` for the first and the line `added #2  --help` for the second
- **AND** each command exits with status 0
- **AND** `tq list` shows the tasks `-h` and `--help`
