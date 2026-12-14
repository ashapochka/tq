Feature: Program help
  A user who runs tq without a command, or who asks for its version, is told what the
  program offers and which version is installed.

  # Requirement: Running tq alone shows the commands

  Scenario: No command given
    When the user runs `tq` with no arguments
    Then standard error holds the text that `tq --help` prints, with the lines for the commands `add`, `dup`, `list`, `done`, `undo`, `rm`, `restore`, `purge`, `when` and `watch`, and the line for the task ID form, which starts with `  ID `
    And the command exits with status 2

  # Requirement: Show the installed version

  Scenario: Version shown
    When the user runs `tq --version`
    Then the command prints the line `tq <version>`, where `<version>` is the version that the configuration file of the installed `tq` names
    And the command exits with status 0

  Scenario: Help names the version option
    When the user runs `tq --help`
    Then the options it lists include `--version`

  Scenario: Words after the version option refused
    When the user runs each of `tq --version x` and `tq --version --help`
    Then standard error is the line `tq: unexpected '<word>' after --version. Try 'tq --version'.`, with `<word>` being `x` and `--help` respectively
    And standard output is empty
    And each exits with status 2

  # Requirement: Help is printed on standard output

  Scenario: Program help on standard output
    When the user runs each of `tq --help` and `tq -h`
    Then standard output starts with `usage: tq <command> [options]` and holds the lines for the commands `add`, `dup`, `list`, `done`, `undo`, `rm`, `restore`, `purge`, `when` and `watch`, and the line for the task ID form, which starts with `  ID `
    And standard error is empty
    And each exits with status 0

  Scenario: Help for the list command
    Given the user has added `tq add buy milk`
    When the user runs `tq list --help`
    Then standard output starts with `usage: tq list`
    And the command does not print the task list
    And the command exits with status 0

  Scenario: Help for the add command stores nothing
    When the user runs `tq add --help`
    Then standard output starts with `usage: tq add`
    And the command exits with status 0
    And `tq list` prints `No tasks.`

  Scenario: Help words after the separator of add are a title
    When the user runs `tq add -- -h`, and then `tq add -- --help`
    Then standard output is the line `added #1  -h` for the first and the line `added #2  --help` for the second
    And each command exits with status 0
    And `tq list` shows the tasks `-h` and `--help`

  # Requirement: Prompts are written on standard error

  Scenario: Title prompt on standard error
    When the user runs `tq add` with no title words at a terminal and enters `call mom` at the "Title:" prompt
    Then standard output is the line `added #1  call mom`
    And standard error is `Title: ` with no line end

  Scenario: Purge question on standard error
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq purge 1` at a terminal and answers `y`
    Then standard output is the line `erased #1  buy milk`
    And standard error is the line `#1  -  Tue 24 Nov 08:00  buy milk` followed by `Erase 1 task for good? [y/N] `

  Scenario: Title ended without a line end
    When the user runs `tq add` with no title words, types `call` at the "Title:" prompt and ends the input without a line end
    Then standard error is `Title: ` followed by one line end
    And standard output is the line `added #1  call`
    And the command exits with status 0

  Scenario: Piped title answer ends the prompt's line
    When the user runs `tq add` with no title words and the line `call mom` piped into it
    Then standard error is `Title: ` followed by one line end
    And standard output is the line `added #1  call mom`
    And the command exits with status 0

  Scenario: Piped empty title answer puts the error on its own line
    When the user runs `tq add` with no title words and an empty line piped into it
    Then standard error is `Title: `, a line end, and the line `tq: A title is required.`
    And no task is created
    And the command exits with status 1

  Scenario: Answer ended without a line end
    Given the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq purge 1` at a terminal, types `n` and ends the input without a line end
    Then standard error ends with `Erase 1 task for good? [y/N] `, a line end, and the line `tq: Nothing erased.`
    And the command exits with status 1

  # Requirement: An interrupted command prints only a line end

  Scenario: Add interrupted at the title prompt
    When the user runs `tq add` with no title words and presses Ctrl-C at the "Title:" prompt
    Then standard error is `Title: ` followed by one line end
    And the command exits with status 130
    And `tq list` prints `No tasks.`

  # Requirement: A typed value in a message is quoted in single quotes

  Scenario: Task ID with an apostrophe quoted in single quotes
    When the user runs `tq done "don't"`
    Then the last line of standard error is `tq done: error: argument ID: 'don't' is not a task ID. Write the number, like 3 or #3.`
    And the command exits with status 2

  Scenario: Due expression with an apostrophe quoted in single quotes
    When the user runs `tq add call --due "don't"`
    Then no task is created
    And the command prints an error that starts with `tq: Unrecognized due time 'don't'.` and exits with status 1

  Scenario: Control character in a quoted value written as an escape
    When the user runs `tq done` with one ID made of `1`, the escape character and `[31m`
    Then the last line of standard error is `tq done: error: argument ID: '1\x1b[31m' is not a task ID. Write the number, like 3 or #3.`
    And the command exits with status 2

  Scenario: Control character in an unknown command written as an escape
    When the user runs `tq` with one word made of `ls`, the escape character and `[2J`
    Then standard error is the line `tq: unknown command 'ls\x1b[2J'. Try 'tq --help'.`
    And the command exits with status 2

  Scenario: Control character in an unrecognized argument written as an escape
    When the user runs `tq list` with one more word made of `x`, the escape character and `[2J`
    Then the last line of standard error is `tq list: error: unrecognized arguments: x\x1b[2J`
    And the command exits with status 2

  Scenario: Value given to a flag quoted in single quotes
    When the user runs `tq list --done="don't"`
    Then the last line of standard error is `tq list: error: argument --done: ignored explicit argument 'don't'`
    And the command exits with status 2

  # Requirement: An unknown command or option is refused

  Scenario: Mistyped command refused
    When the user runs `tq lsit`
    Then standard error is the line `tq: unknown command 'lsit'. Try 'tq --help'.`
    And the command exits with status 2

  Scenario: Unknown option in the place of a command refused
    When the user runs each of `tq --versoin`, `tq --vers` and `tq -V`
    Then standard error is the line `tq: unknown option '<word>'. Try 'tq --help'.`, with `<word>` being `--versoin`, `--vers` and `-V` respectively
    And each exits with status 2

  # Requirement: A closed output pipe ends quietly

  Scenario: Reader of the list goes away
    Given 20 000 active tasks, more than a pipe can hold
    When the user runs `tq list` and the program reading its output closes the pipe after the first line
    Then nothing is written to standard error
    And the command exits with status 141

  Scenario: Reader of done output goes away
    Given the user has added `tq add first`
    And the user has added `tq add second`
    When the user runs `tq done 1 2` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And `tq list --done` lists the tasks "first" and "second"

  Scenario: Reader of add output goes away
    When the user runs `tq add some title` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And `tq list` prints the line `#1  -  -  some title`

  Scenario: Reader goes away before the title is asked for
    Given the line `call mom` is waiting on standard input
    When the user runs `tq add` with no title words and the program reading its output has already closed the pipe
    Then standard error is `Title: ` followed by one line end
    And the command exits with status 141
    And `tq list` prints the line `#1  -  -  call mom`

  Scenario: Reader of undo output goes away
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq done 1 2`
    When the user runs `tq undo 1 2` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

  Scenario: Reader of rm output goes away
    Given the user has added `tq add first`
    And the user has added `tq add second`
    When the user runs `tq rm 1 2` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And `tq list` prints `No tasks.`

  Scenario: Reader of restore output goes away
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq rm 1 2`
    When the user runs `tq restore 1 2` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

  Scenario: Reader of purge output goes away
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq rm 1 2`
    When the user runs `tq purge --yes 1 2` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And `tq list --bin` prints `Nothing in the bin.`

  Scenario: Reader goes away before purge asks
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq purge 1` at a terminal, answers `y`, and the program reading its output has already closed the pipe
    Then standard error is the line `#1  -  Tue 24 Nov 08:00  first` followed by `Erase 1 task for good? [y/N] `
    And the command exits with status 141
    And `tq list --bin` prints `Nothing in the bin.`

  Scenario: Reader of dup output goes away
    Given the user has added `tq add first`
    When the user runs `tq dup 1` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And `tq list` prints the lines `#1  -  -  first` and `#2  -  -  first`

  Scenario: Reader of reschedule output goes away
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call`
    When the user runs `tq 1 --due +1h` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And `tq list` prints the line `#1  -  Tue 24 Nov 09:00  call`

  # Requirement: A damaged configuration file is reported in one line

  Scenario: Missing configuration file reported
    Given the configuration file of the installed `tq` is missing
    When the user runs `tq list`
    Then standard error is one line that starts with `tq: `, names the configuration file, says it does not exist, and ends with `Reinstall tq.`
    And the command exits with status 1
    And nothing is created at the data location

  Scenario: Unparsable configuration file reported
    Given the configuration file of the installed `tq` holds text that cannot be parsed
    When the user runs `tq list`
    Then standard error is one line that starts with `tq: `, names the configuration file, says it is not valid, and ends with `Reinstall tq.`
    And the command exits with status 1
    And nothing is created at the data location

  Scenario: Configuration file without a version reported
    Given the configuration file of the installed `tq` has no version
    When the user runs `tq --version`
    Then standard error is one line that starts with `tq: `, names the configuration file, says that `project.version` is missing, and ends with `Reinstall tq.`
    And the command exits with status 1
    And nothing is created at the data location

  # Requirement: The command list names the calendar command

  Scenario: The command list names calendar
    When the user runs each of `tq --help`, `tq calendar --help` and `tq calendar -h`
    Then the standard output of `tq --help` holds the line `  calendar connect a Google calendar for your tasks, or disconnect it`
    And the standard output of `tq calendar --help` and of `tq calendar -h` starts with `usage: tq calendar` and lists `connect [--client-file PATH]` and `disconnect`
    And each exits with status 0

  Scenario: Calendar without connect or disconnect is refused
    When the user runs each of `tq calendar` and `tq calendar foo`
    Then standard error of `tq calendar` is `tq: calendar needs connect or disconnect. Try 'tq calendar --help'.`
    And standard error of `tq calendar foo` is `tq: unknown calendar command 'foo'. Try 'tq calendar --help'.`
    And standard output of each is empty
    And each exits with status 2

  Scenario: A calendar connect with a missing or unknown option is refused
    When the user runs each of `tq calendar connect --client-file` and `tq calendar connect --foo`
    Then the last line of standard error of the first is `tq calendar connect: error: argument --client-file: expected one argument`
    And the last line of standard error of the second is `tq calendar connect: error: unrecognized arguments: --foo`
    And standard output of each is empty
    And each exits with status 2
