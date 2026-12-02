## MODIFIED Requirements

### Requirement: Watch's command line
The system SHALL accept only the options `--once` and `--toast` after `watch`, in any order and written in full, besides `--help` as program-help says; any other word, an abbreviation of an option included, SHALL be a usage error with exit status 2. `tq watch --help` SHALL list both options. A task database that `watch` cannot use, other than a busy one, SHALL be reported as every command reports it, with exit status 1, and before `watch` prints its start line.

#### Scenario: Watch takes no other words
- **WHEN** the user runs `tq watch 3`
- **THEN** standard error starts with `usage: tq watch`
- **AND** the command exits with status 2

#### Scenario: Watch refuses an abbreviated option
- **WHEN** the user runs `tq watch --onc`
- **THEN** standard error ends with the line `tq watch: error: unrecognized arguments: --onc`
- **AND** the command exits with status 2
- **AND** standard output is empty

#### Scenario: Watch help names its options
- **WHEN** the user runs `tq watch --help`
- **THEN** the options it lists include `--once` and `--toast`
- **AND** the command exits with status 0

#### Scenario: Watch reports a database it cannot use
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq watch --once`
- **THEN** the command prints one line starting `tq: ` that names the file, says it is not a tq task database, and suggests moving it aside to start a new one
- **AND** the command exits with status 1
- **AND** the file's content is unchanged

#### Scenario: Watch reports a damaged database before it starts
- **GIVEN** the task database holds 200 tasks
- **AND** the beginning of the file is intact, but the part of the file that holds the tasks is overwritten with other bytes, so that `tq list` must read the damaged part
- **WHEN** the user runs `tq watch` for 1 minute and then presses Ctrl-C
- **THEN** standard error is one line, starting `tq: The task database `
- **AND** the command exits with status 1
