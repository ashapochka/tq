## MODIFIED Requirements

### Requirement: Running tq alone shows the commands
The system SHALL print the same help as `tq --help`, which lists every command and the task ID form, on standard error, and SHALL exit with status 2, when it is run with no command.

#### Scenario: No command given
- **WHEN** the user runs `tq` with no arguments
- **THEN** standard error holds the text that `tq --help` prints, with the lines for the commands `add`, `dup`, `list`, `done`, `undo`, `rm`, `restore`, `purge`, `when` and `watch`, and the line for the task ID form, which starts with `  ID `
- **AND** the command exits with status 2

### Requirement: Help is printed on standard output
The system SHALL print its help, which lists every command, the task ID form and the option `--version`, on standard output and exit with status 0 when it is run as `tq --help` or `tq -h`. Every command, the task ID form included, SHALL accept `--help` or `-h`, whatever its own requirements say about its other options: it SHALL print that command's help on standard output, change nothing, and exit with status 0.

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

### Requirement: An unknown command or option is refused
The system SHALL refuse a first word that is neither a command nor a task ID (task-show, "Show tasks by ID"), change nothing, and exit with status 2, with one line on standard error: `tq: unknown command '<word>'. Try 'tq --help'.` for a word that does not start with a dash, and `tq: unknown option '<word>'. Try 'tq --help'.` for one that does, other than `--help`, `-h` and `--version`.

#### Scenario: Mistyped command refused
- **WHEN** the user runs `tq lsit`
- **THEN** standard error is the line `tq: unknown command 'lsit'. Try 'tq --help'.`
- **AND** the command exits with status 2

#### Scenario: Unknown option in the place of a command refused
- **WHEN** the user runs each of `tq --versoin`, `tq --vers` and `tq -V`
- **THEN** standard error is the line `tq: unknown option '<word>'. Try 'tq --help'.`, with `<word>` being `--versoin`, `--vers` and `-V` respectively
- **AND** each exits with status 2
