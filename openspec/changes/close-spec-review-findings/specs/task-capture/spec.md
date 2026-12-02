## MODIFIED Requirements

### Requirement: Add a task from the command line
The system SHALL provide an `add` command that creates a task whose title is the words given after the command, joined by single spaces, without requiring the title to be quoted. It SHALL confirm the new task with one line: `added #<id>  <title>`, followed by the priority as task-priority says, followed by `  (due <due time>)` when the task has a due time, as "Confirmation names the interpreted due time" says. The value of `--due` is a due expression (due-expressions).

#### Scenario: Title given as separate words
- **GIVEN** no task has been added yet
- **WHEN** the user runs `tq add write report`
- **THEN** a task titled "write report" is created
- **AND** the command prints the line `added #1  write report` and exits with status 0

#### Scenario: Title given as a single quoted argument
- **WHEN** the user runs `tq add "don't forget milk"`
- **THEN** a task titled "don't forget milk" is created

#### Scenario: Task without a due time
- **GIVEN** no task has been added yet
- **WHEN** the user runs `tq add buy milk` with no `--due` option
- **THEN** the task is created with no due time
- **AND** the command prints the line `added #1  buy milk`

#### Scenario: Confirmation with a priority and a due time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** no task has been added yet
- **WHEN** the user runs `tq add call -p high --due "2026-11-25 09:00"`
- **THEN** the command prints the line `added #1  call  [high]  (due Wed 25 Nov 09:00)`

### Requirement: Reject an empty title
The system SHALL reject a task whose title is empty after trimming whitespace, whether the title comes from the command line or from the prompt, with an error saying a title is required and exit status 1, and SHALL NOT change the task database in that case. Title words that hold only whitespace are refused at once, without asking for a title.

#### Scenario: Prompt answered with an empty line
- **WHEN** the user runs `tq add` and submits an empty or whitespace-only line at the prompt
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with status 1

#### Scenario: Only options given
- **WHEN** the user runs `tq add --due +1h` with no title words and enters an empty line at the prompt
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with status 1

#### Scenario: Whitespace-only title argument
- **WHEN** the user runs `tq add "   "`
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with status 1
- **AND** the command does not print the `Title:` prompt

### Requirement: Due value spanning several words
The system SHALL read all words after `--due`, up to the next option or a `--` separator, as one due value, so that a due value needs no quotes. A due value that swallows the title words SHALL be rejected with an error that mentions the `--` separator.

#### Scenario: Due words after the title
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add call dentist --due tomorrow 9am`
- **THEN** a task titled "call dentist" is created with a due time of Wednesday at 09:00

#### Scenario: Due words before the title with a separator
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add --due tomorrow 9am -- call dentist`
- **THEN** a task titled "call dentist" is created with a due time of Wednesday at 09:00

#### Scenario: Due words before the title without a separator
- **WHEN** the user runs `tq add --due tomorrow 9am call dentist`
- **THEN** no task is created
- **AND** the command prints an error mentioning the `--` separator and exits with status 1

### Requirement: Options of add are written in full
The system SHALL accept the options of `add` only as written in full (`--due`, `--priority`, `-p`), besides `--help` as program-help says, and SHALL refuse any other word starting with `--` before the `--` separator, an abbreviation of an option included, with a usage error naming that word and exit status 2, without changing the task database.

#### Scenario: Abbreviated option refused by add
- **WHEN** the user runs `tq add report --pri high`
- **THEN** no task is created
- **AND** the command prints a usage error naming `--pri` and exits with status 2

#### Scenario: Unknown long option refused by add
- **WHEN** the user runs `tq add --urgent call`
- **THEN** no task is created
- **AND** the command prints a usage error naming `--urgent` and exits with status 2
