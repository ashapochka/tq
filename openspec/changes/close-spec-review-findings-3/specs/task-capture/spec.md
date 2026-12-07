## MODIFIED Requirements

### Requirement: Due expression spanning several words
The system SHALL read all words after `--due`, up to the next option or a `--` separator, as one due expression, so that a due expression needs no quotes. `--due` with no due words SHALL be a usage error, exit status 2. A due expression in no accepted form whose leading words read as a due time SHALL get due-expressions' error, ending with a sentence naming the longest such run of words and saying to put the title first or write `--` after it, with or without title words before `--due`.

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
- **AND** the command prints an error listing the accepted forms that ends with `Only 'tomorrow 9am' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.`
- **AND** the command exits with status 1

#### Scenario: Due option without a value refused by add
- **WHEN** the user runs each of `tq add call --due`, `tq add call --due -p high` and `tq add --due -- call`
- **THEN** each command prints a usage error and exits with status 2
- **AND** `tq list` prints `No tasks.`

#### Scenario: Title words on both sides of the due expression
- **WHEN** the user runs `tq add call --due fri 5pm dentist`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted forms that ends with `Only 'fri 5pm' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.`
- **AND** the command exits with status 1

### Requirement: Mistakes are reported before the title prompt
Before `add` asks for a title, the system SHALL check the due expression and the priority given to `add`, and SHALL refuse a data location under `/mnt` or one that cannot be entered, as failure-reporting says, and SHALL report such a mistake or refusal without asking. Other failures of the task database are reported after the title is entered.

#### Scenario: Bad due expression reported before the title prompt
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
- **AND** exits with status 1
- **AND** nothing is created at that location

#### Scenario: Data location that cannot be entered refused before the title prompt
- **GIVEN** the data location holds a task database
- **AND** the user has no permission at all on the data location: not to enter it, list it or write to it
- **WHEN** the user runs `tq add` with no title words
- **THEN** standard error is the line `tq: Cannot open the data location <folder>: permission denied. Check that you may open that folder and read and write the files in it.`, with the path of the data location for `<folder>`
- **AND** the command does not print the `Title:` prompt
- **AND** no task is created
- **AND** the command exits with status 1

#### Scenario: Database that is not a task database reported after the title prompt
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq add` with no title words and types `call`
- **THEN** the command prints the `Title:` prompt
- **AND** then prints one line starting `tq: ` that names the file, says it is not a tq task database, and suggests moving it aside to start a new one
- **AND** the command exits with status 1
- **AND** the file's content is unchanged
