## MODIFIED Requirements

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

## ADDED Requirements

### Requirement: A typed value in a message is quoted in single quotes
When a message of `tq` names a value the user typed or set in `TZ`, the system SHALL write it between single quotes and as typed, whatever quotes it holds, with each control character (U+0000 to U+001F and U+007F to U+009F) written as an escape such as `\n` or `\x1b`. The command-line parser's own wording (`unrecognized arguments:`, `ignored explicit argument`) keeps its form.

#### Scenario: Task ID with an apostrophe quoted in single quotes
- **WHEN** the user runs `tq done "don't"`
- **THEN** the last line of standard error is `tq done: error: argument ID: 'don't' is not a task ID. Write the number, like 3 or #3.`
- **AND** the command exits with status 2

#### Scenario: Due value with an apostrophe quoted in single quotes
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
