## MODIFIED Requirements

### Requirement: Prompt for a missing title
The system SHALL prompt for the title when `add` is run with no title words, and SHALL read the entered line as the title without any shell interpretation. The prompt is written as program-help says for prompts.

#### Scenario: Title entered at the prompt
- **WHEN** the user runs `tq add` with no title words and enters `call mom & dad` at the "Title:" prompt
- **THEN** a task titled "call mom & dad" is created

#### Scenario: Prompt answered with an empty line
- **WHEN** the user runs `tq add` and submits an empty or whitespace-only line at the prompt
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with a non-zero status

### Requirement: Options of add are written in full
The system SHALL accept the options of `add` only as written in full (`--due`, `--priority`, `-p`), besides `--help` as program-help says, and SHALL refuse any other word starting with `--` before the `--` separator, an abbreviation of an option included, with a usage error naming that word and a non-zero exit status, without writing anything to storage.

#### Scenario: Abbreviated option refused by add
- **WHEN** the user runs `tq add report --pri high`
- **THEN** no task is created
- **AND** the command prints a usage error naming `--pri` and exits with status 2

#### Scenario: Unknown long option refused by add
- **WHEN** the user runs `tq add --urgent call`
- **THEN** no task is created
- **AND** the command prints a usage error naming `--urgent` and exits with status 2

### Requirement: A priority attached to its option is a dash word
The system SHALL treat a priority written attached to `-p`, such as `-p3`, `-phigh`, `-p=high` or `-pp`, as a word that starts with a dash, refused as "Titles that start with a dash" says; a priority is written after a space, as `-p high`, and the usage error SHALL end with the line `tq add: for a priority, write -p high (with a space).`

#### Scenario: Attached priority forms refused
- **WHEN** the user runs each of `tq add call mom -p3`, `tq add call mom -phigh`, `tq add call mom -p=high` and `tq add call mom -pp`
- **THEN** each prints a usage error with the line `tq add: if '<word>' is part of the title, write -- before the title words.`, with `<word>` the attached form, followed by the last line `tq add: for a priority, write -p high (with a space).`, and exits with status 2
- **AND** `tq list` prints `No tasks.`

### Requirement: Default time for date-only input
The system SHALL use 09:00 local time when a due value gives a date but no time of day. When that date is today and 09:00 has already passed, the system SHALL reject `today` and a date written with its year, with the example of a time that "The example of a time is a whole add command" gives, and SHALL read a weekday name as the same weekday next week and a month and day without a year as the same date next year.

#### Scenario: Date only gets the default time
- **GIVEN** the local time is 08:00 on a Tuesday
- **WHEN** the user runs `tq add review --due fri`
- **THEN** the task is created with a due time of Friday at 09:00

#### Scenario: Today with the default time already passed
- **GIVEN** the local time is 10:00
- **WHEN** the user runs `tq add review --due today`
- **THEN** no task is created
- **AND** the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add review --due today 17:00.`
- **AND** exits with status 1

#### Scenario: Today's weekday without a time after the default time
- **GIVEN** the local date is Monday 23 November 2026
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq add review --due mon`
- **THEN** the task is created with a due time of Monday 30 November 2026 at 09:00

#### Scenario: Today's month and day without a time after the default time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq add review --due nov 24`
- **THEN** the task is created with a due time of 24 November 2027 at 09:00

#### Scenario: Today's full date without a time after the default time
- **GIVEN** the local date is Tuesday 24 November 2026
- **AND** the local time is now 10:00
- **WHEN** the user runs `tq add review --due 2026-11-24`
- **THEN** no task is created
- **AND** the command prints `tq: Today at 09:00 has already passed. Give a time, for example: tq add review --due 2026-11-24 17:00.`
- **AND** exits with status 1

## ADDED Requirements

### Requirement: An ended or interrupted title prompt stores nothing
When the input ends at the title prompt before a title is entered (Ctrl-D), the system SHALL end the prompt's line, print the error `tq: A title is required.`, exit with status 1 and store nothing. When the user presses Ctrl-C at the prompt, it SHALL store nothing, and exit as program-help says for an interrupt.

#### Scenario: Prompt ended without a title
- **WHEN** the user runs `tq add` with no title words and ends the input at the "Title:" prompt without typing
- **THEN** standard error is `Title: `, a line end, and the line `tq: A title is required.`
- **AND** the command exits with status 1
- **AND** `tq list` prints `No tasks.`

### Requirement: Mistakes are reported before the title prompt
Before `add` asks for a title, the system SHALL check the due value and the priority given to `add`, and SHALL refuse a data location under `/mnt` or one that cannot be entered, as failure-reporting says, and SHALL report such a mistake or refusal without asking. Other failures of the task database are reported after the title is entered.

#### Scenario: Bad due value reported before the title prompt
- **WHEN** the user runs `tq add --due blah` with no title words
- **THEN** the command prints an error listing the accepted due formats and exits with status 1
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
When `add` refuses a due value that names today without a time because the default time has passed, the error SHALL end with `Give a time, for example: <command>.`, where `<command>` is `tq add`, the title words given on the command line, `--due`, the due words and `17:00`, each word written so that a shell reads it back as the same word (in single quotes where a shell needs them). When a title word starts with a dash, the title words come last instead, after `--`.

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

### Requirement: A date or time outside the calendar or the clock lists the accepted forms
The system SHALL refuse a due value whose numbers are outside the calendar or the clock (a month past 12, a day past the end of its month, an hour past 23, or past 12 with `am` or `pm`, an hour 0 with `am` or `pm`, a minute past 59), with the error `'<value>' is not a real date and time.` followed by the accepted due formats, a non-zero exit status, and nothing stored. A time skipped by a daylight-saving change is read as "A time skipped by a daylight-saving change moves forward" says.

#### Scenario: Hour outside the clock refused with the accepted forms
- **WHEN** the user runs each of `tq add call --due 13 pm` and `tq add call --due 0 am`
- **THEN** each prints an error that starts `tq: '<value>' is not a real date and time.`, with `<value>` being `13 pm` and `0 am` respectively, and lists the accepted due formats
- **AND** each exits with status 1
- **AND** `tq list` prints `No tasks.`

#### Scenario: Day outside the calendar refused with the accepted forms
- **WHEN** the user runs `tq add call --due 2026-02-30 10:00`
- **THEN** the command prints an error that starts `tq: '2026-02-30 10:00' is not a real date and time.` and lists the accepted due formats
- **AND** exits with status 1
- **AND** `tq list` prints `No tasks.`
