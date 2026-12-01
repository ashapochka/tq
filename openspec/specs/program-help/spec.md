# program-help Specification

## Purpose

Says how `tq`'s command line works as a whole: `tq` alone and `--help` list the commands, `--version` names the installed version, an unknown command or option is refused, prompts go to standard error, and an interrupt ends with status 130.

## Requirements

### Requirement: Running tq alone shows the commands
The system SHALL print the same help as `tq --help`, which lists every command and the task ID form, on standard error, and SHALL exit with status 2, when it is run with no command.

#### Scenario: No command given
- **WHEN** the user runs `tq` with no arguments
- **THEN** standard error holds the text that `tq --help` prints, with the lines for the commands `add`, `dup`, `list`, `done`, `undo`, `rm`, `restore`, `purge`, `when` and `watch`, and the line for the task ID form, which starts with `  ID `
- **AND** the command exits with status 2

### Requirement: Show the installed version
The system SHALL print one line, `tq` followed by a space and the version that the configuration file of the installed `tq` names, and exit with status 0 when it is run as `tq --version`; `tq --help` SHALL list this option. Any word after `--version` SHALL be a usage error: the system SHALL print the line `tq: unexpected '<word>' after --version. Try 'tq --version'.` on standard error, naming the first such word, print nothing on standard output, and exit with status 2.

#### Scenario: Version shown
- **WHEN** the user runs `tq --version`
- **THEN** the command prints the line `tq <version>`, where `<version>` is the version that the configuration file of the installed `tq` names
- **AND** the command exits with status 0

#### Scenario: Help names the version option
- **WHEN** the user runs `tq --help`
- **THEN** the options it lists include `--version`

#### Scenario: Words after the version option refused
- **WHEN** the user runs each of `tq --version x` and `tq --version --help`
- **THEN** standard error is the line `tq: unexpected '<word>' after --version. Try 'tq --version'.`, with `<word>` being `x` and `--help` respectively
- **AND** standard output is empty
- **AND** each exits with status 2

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

### Requirement: Prompts are written on standard error
The system SHALL write its prompts on standard error, so that standard output holds only the results: `add`'s `Title: ` prompt, and purge's list of the tasks it would erase with its question. When the input ends after an answer that has no line end, the system SHALL end the prompt's line on standard error before it prints anything else.

#### Scenario: Title prompt on standard error
- **WHEN** the user runs `tq add` with no title words and enters `call mom` at the "Title:" prompt
- **THEN** standard output is the line `added #1  call mom`
- **AND** standard error is `Title: ` with no line end

#### Scenario: Purge question on standard error
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge 1` at a terminal and answers `y`
- **THEN** standard output is the line `erased #1  buy milk`
- **AND** standard error is the line `#1  -  Tue 24 Nov 08:00  buy milk` followed by `Erase 1 task for good? [y/N] `

#### Scenario: Title ended without a line end
- **WHEN** the user runs `tq add` with no title words, types `call` at the "Title:" prompt and ends the input without a line end
- **THEN** standard error is `Title: ` followed by one line end
- **AND** standard output is the line `added #1  call`
- **AND** the command exits with status 0

#### Scenario: Answer ended without a line end
- **GIVEN** the user has added `tq add buy milk`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge 1` at a terminal, types `n` and ends the input without a line end
- **THEN** standard error ends with `Erase 1 task for good? [y/N] `, a line end, and the line `tq: Nothing erased.`
- **AND** the command exits with status 1

### Requirement: An interrupted command prints only a line end
When the user presses Ctrl-C while any command but `watch` runs, the system SHALL stop with exit status 130 and print nothing more on standard error than one line end, so that the shell's prompt starts on its own line. What an interrupt leaves stored is what each command's requirements say; at `add`'s title prompt it is nothing (task-capture, "An ended or interrupted title prompt stores nothing").

#### Scenario: Add interrupted at the title prompt
- **WHEN** the user runs `tq add` with no title words and presses Ctrl-C at the "Title:" prompt
- **THEN** standard error is `Title: ` followed by one line end
- **AND** the command exits with status 130
- **AND** `tq list` prints `No tasks.`
