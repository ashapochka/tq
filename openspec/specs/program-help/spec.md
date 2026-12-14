# program-help Specification

## Purpose

Says how `tq`'s command line works as a whole: `tq` alone and `--help` list the commands, `--version` names the installed version, an unknown command or option is refused, prompts go to standard error, an interrupt ends with status 130, when the program reading its output goes away `tq` ends with status 141 having done the command's work, a missing or damaged configuration file of the installed `tq` ends with one line asking the user to reinstall it, and a value the user typed is quoted the same way in every message.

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
The system SHALL write its prompts on standard error, so that standard output holds only the results: `add`'s `Title: ` prompt, and purge's list of the tasks it would erase with its question. After reading an answer, the system SHALL end the prompt's line on standard error before printing anything else, unless the answer was typed at a terminal with a line end, which the terminal shows.

#### Scenario: Title prompt on standard error
- **WHEN** the user runs `tq add` with no title words at a terminal and enters `call mom` at the "Title:" prompt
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

#### Scenario: Piped title answer ends the prompt's line
- **WHEN** the user runs `tq add` with no title words and the line `call mom` piped into it
- **THEN** standard error is `Title: ` followed by one line end
- **AND** standard output is the line `added #1  call mom`
- **AND** the command exits with status 0

#### Scenario: Piped empty title answer puts the error on its own line
- **WHEN** the user runs `tq add` with no title words and an empty line piped into it
- **THEN** standard error is `Title: `, a line end, and the line `tq: A title is required.`
- **AND** no task is created
- **AND** the command exits with status 1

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

### Requirement: A typed value in a message is quoted in single quotes
When a message of `tq` names a value the user typed or set in `TZ`, the system SHALL write it between single quotes and as typed, whatever quotes it holds, with each control character (U+0000 to U+001F and U+007F to U+009F) written as an escape such as `\n` or `\x1b`. A usage error's `unrecognized arguments:` line lists the words without quotes, and the hint after a command name that follows task IDs writes them for the shell (task-show), both with control characters escaped the same way.

#### Scenario: Task ID with an apostrophe quoted in single quotes
- **WHEN** the user runs `tq done "don't"`
- **THEN** the last line of standard error is `tq done: error: argument ID: 'don't' is not a task ID. Write the number, like 3 or #3.`
- **AND** the command exits with status 2

#### Scenario: Due expression with an apostrophe quoted in single quotes
- **WHEN** the user runs `tq add call --due "don't"`
- **THEN** no task is created
- **AND** the command prints an error that starts with `tq: Unrecognized due time 'don't'.` and exits with status 1

#### Scenario: Control character in a quoted value written as an escape
- **WHEN** the user runs `tq done` with one ID made of `1`, the escape character and `[31m`
- **THEN** the last line of standard error is `tq done: error: argument ID: '1\x1b[31m' is not a task ID. Write the number, like 3 or #3.`
- **AND** the command exits with status 2

#### Scenario: Control character in an unknown command written as an escape
- **WHEN** the user runs `tq` with one word made of `ls`, the escape character and `[2J`
- **THEN** standard error is the line `tq: unknown command 'ls\x1b[2J'. Try 'tq --help'.`
- **AND** the command exits with status 2

#### Scenario: Control character in an unrecognized argument written as an escape
- **WHEN** the user runs `tq list` with one more word made of `x`, the escape character and `[2J`
- **THEN** the last line of standard error is `tq list: error: unrecognized arguments: x\x1b[2J`
- **AND** the command exits with status 2

#### Scenario: Value given to a flag quoted in single quotes
- **WHEN** the user runs `tq list --done="don't"`
- **THEN** the last line of standard error is `tq list: error: argument --done: ignored explicit argument 'don't'`
- **AND** the command exits with status 2

### Requirement: A closed output pipe ends quietly
The system SHALL stop with exit status 141, writing nothing on standard error but its prompts, when the program reading its output stops reading before the output is complete. An `add`, `dup`, `done`, `undo`, `rm`, `restore` or `purge` command, or a task ID form command with `--due` (task-rescheduling), whose output is cut off this way has still applied its change to every task it names; a closed output pipe does not stop `add`'s title prompt or `purge`'s question.

#### Scenario: Reader of the list goes away
- **GIVEN** 20 000 active tasks, more than a pipe can hold
- **WHEN** the user runs `tq list` and the program reading its output closes the pipe after the first line
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141

#### Scenario: Reader of done output goes away
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **WHEN** the user runs `tq done 1 2` and the program reading its output has already closed the pipe
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141
- **AND** `tq list --done` lists the tasks "first" and "second"

#### Scenario: Reader of add output goes away
- **WHEN** the user runs `tq add some title` and the program reading its output has already closed the pipe
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141
- **AND** `tq list` prints the line `#1  -  -  some title`

#### Scenario: Reader goes away before the title is asked for
- **GIVEN** the line `call mom` is waiting on standard input
- **WHEN** the user runs `tq add` with no title words and the program reading its output has already closed the pipe
- **THEN** standard error is `Title: ` followed by one line end
- **AND** the command exits with status 141
- **AND** `tq list` prints the line `#1  -  -  call mom`

#### Scenario: Reader of undo output goes away
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq done 1 2`
- **WHEN** the user runs `tq undo 1 2` and the program reading its output has already closed the pipe
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141
- **AND** `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

#### Scenario: Reader of rm output goes away
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **WHEN** the user runs `tq rm 1 2` and the program reading its output has already closed the pipe
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141
- **AND** `tq list` prints `No tasks.`

#### Scenario: Reader of restore output goes away
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1 2`
- **WHEN** the user runs `tq restore 1 2` and the program reading its output has already closed the pipe
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141
- **AND** `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

#### Scenario: Reader of purge output goes away
- **GIVEN** the user has added `tq add first`, then `tq add second`
- **AND** the user has run `tq rm 1 2`
- **WHEN** the user runs `tq purge --yes 1 2` and the program reading its output has already closed the pipe
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141
- **AND** `tq list --bin` prints `Nothing in the bin.`

#### Scenario: Reader goes away before purge asks
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add first`
- **AND** the user has run `tq rm 1`
- **WHEN** the user runs `tq purge 1` at a terminal, answers `y`, and the program reading its output has already closed the pipe
- **THEN** standard error is the line `#1  -  Tue 24 Nov 08:00  first` followed by `Erase 1 task for good? [y/N] `
- **AND** the command exits with status 141
- **AND** `tq list --bin` prints `Nothing in the bin.`

#### Scenario: Reader of dup output goes away
- **GIVEN** the user has added `tq add first`
- **WHEN** the user runs `tq dup 1` and the program reading its output has already closed the pipe
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141
- **AND** `tq list` prints the lines `#1  -  -  first` and `#2  -  -  first`

#### Scenario: Reader of reschedule output goes away
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 08:00
- **AND** the user has added `tq add call`
- **WHEN** the user runs `tq 1 --due +1h` and the program reading its output has already closed the pipe
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141
- **AND** `tq list` prints the line `#1  -  Tue 24 Nov 09:00  call`

### Requirement: A damaged configuration file is reported in one line
When the configuration file of the installed `tq` (`config.toml`, which holds its version as `project.version`) is missing, unreadable or unparsable, or lacks a value or holds one of the wrong kind, the system SHALL print one line on standard error that starts with the name the program was run as and `: `, names the file, says what is wrong with it and asks the user to reinstall `tq`, SHALL exit with status 1, SHALL print no program traceback, and SHALL create nothing at the data location.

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
