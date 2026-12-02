## MODIFIED Requirements

### Requirement: A typed value in a message is quoted in single quotes
When a message of `tq` names a value the user typed or set in `TZ`, the system SHALL write it between single quotes and as typed, whatever quotes it holds, with each control character (U+0000 to U+001F and U+007F to U+009F) written as an escape such as `\n` or `\x1b`. A usage error's `unrecognized arguments:` line lists the words without quotes, and the hint after a command name that follows task IDs writes them for the shell (task-show), both with control characters escaped the same way.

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

#### Scenario: Control character in an unrecognized argument written as an escape
- **WHEN** the user runs `tq list` with one more word made of `x`, the escape character and `[2J`
- **THEN** the last line of standard error is `tq list: error: unrecognized arguments: x\x1b[2J`
- **AND** the command exits with status 2

#### Scenario: Value given to a flag quoted in single quotes
- **WHEN** the user runs `tq list --done="don't"`
- **THEN** the last line of standard error is `tq list: error: argument --done: ignored explicit argument 'don't'`
- **AND** the command exits with status 2
