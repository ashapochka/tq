## RENAMED Requirements

- FROM: `### Requirement: Due value spanning several words`
- TO: `### Requirement: Due expression spanning several words`

- FROM: `### Requirement: A due value may start with a dash`
- TO: `### Requirement: A due expression may start with a dash`

## MODIFIED Requirements

### Requirement: Due expression spanning several words
The system SHALL read all words after `--due`, up to the next option or a `--` separator, as one due expression, so that a due expression needs no quotes. `--due` with no due words SHALL be a usage error, exit status 2. A due expression that swallows the title words SHALL be rejected with an error that mentions the `--` separator.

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

#### Scenario: Due option without a value refused by add
- **WHEN** the user runs each of `tq add call --due`, `tq add call --due -p high` and `tq add --due -- call`
- **THEN** each command prints a usage error and exits with status 2
- **AND** `tq list` prints `No tasks.`

### Requirement: A due expression may start with a dash
The system SHALL read a word after `--due` that starts with a dash followed by a digit as part of the due expression, not as an option, and SHALL reject such a due expression like any other unrecognized one.

#### Scenario: Due value starting with a dash
- **WHEN** the user runs `tq add call --due -1h`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted forms and exits with status 1

### Requirement: Titles that start with a dash
The system SHALL read a word that starts with a dash followed by a digit, and is not part of a due expression, as a title word. Any other word that starts with a single dash and is not an option of `add` SHALL be a title word only after `--`; without it the system SHALL refuse the command with a usage error that also says to write `--` before the title, and SHALL NOT change the task database.

#### Scenario: Title starting with a negative number
- **WHEN** the user runs `tq add -5 degrees outside`
- **THEN** a task titled "-5 degrees outside" is created

#### Scenario: Title starting with a dash after the separator
- **WHEN** the user runs `tq add -- -x marks the spot`
- **THEN** a task titled "-x marks the spot" is created

#### Scenario: Title starting with a dash without the separator
- **WHEN** the user runs `tq add -x marks the spot`
- **THEN** no task is created
- **AND** the command prints a usage error with the line `tq add: if '-x' is part of the title, write -- before the title words.` and exits with status 2

### Requirement: Mistakes are reported before the title prompt
Before `add` asks for a title, the system SHALL check the due expression and the priority given to `add`, and SHALL refuse a data location under `/mnt` or one that cannot be entered, as failure-reporting says, and SHALL report such a mistake or refusal without asking. Other failures of the task database are reported after the title is entered.

#### Scenario: Bad due value reported before the title prompt
- **WHEN** the user runs `tq add --due blah` with no title words
- **THEN** the command prints an error listing the accepted forms and exits with status 1
- **AND** the command does not print the `Title:` prompt

#### Scenario: Bad priority reported before the title prompt
- **WHEN** the user runs `tq add -p urgent` with no title words
- **THEN** the command prints an error listing the accepted priority values and exits with status 1
- **AND** the command does not print the `Title:` prompt

#### Scenario: Windows mount refused before the title prompt
- **GIVEN** the data location is under `/mnt`
- **WHEN** the user runs `tq add` with no title words
- **THEN** the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
- **AND** the command does not print the `Title:` prompt
- **AND** exits with a non-zero status
- **AND** nothing is created at that location

### Requirement: The example of a time is a whole add command
When `add` refuses a due expression that names today without a time because the default time has passed, the error SHALL end with `Give a time, for example: <command>.`, where `<command>` is `tq add`, the title words given on the command line, `--due`, the words of the due expression and `17:00`, each word written so that a shell reads it back as the same word (in single quotes where a shell needs them). When a title word starts with a dash, the title words come last instead, after `--`.

#### Scenario: Example of a time without title words
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add --due today`
- **THEN** the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add --due today 17:00.`
- **AND** the command does not print the `Title:` prompt
- **AND** exits with status 1

#### Scenario: Example of a time quotes a title word
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add "call mom & dad" --due today`
- **THEN** the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add 'call mom & dad' --due today 17:00.`
- **AND** exits with status 1

#### Scenario: Example of a time puts a dash title word after the separator
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add --due today -- -x go`
- **THEN** the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add --due today 17:00 -- -x go.`
- **AND** exits with status 1
