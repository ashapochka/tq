## MODIFIED Requirements

### Requirement: Add a task from the command line
The system SHALL provide an `add` command that creates a task whose title is the words given after the command, joined by single spaces, without requiring the title to be quoted. It SHALL confirm the new task with one line: `added #<id>  <title>`, followed by the priority as task-priority says, followed by `  (due <due time>)` when the task has a due time. The value of `--due` is a due expression (due-expressions), written in the confirmation as due-expressions says.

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
The system SHALL reject a task whose title is empty after trimming whitespace, whether the title comes from the command line or from the prompt, with an error saying a title is required and a non-zero exit status, and SHALL NOT change the task database in that case. Title words that hold only whitespace are refused at once, without asking for a title.

#### Scenario: Prompt answered with an empty line
- **WHEN** the user runs `tq add` and submits an empty or whitespace-only line at the prompt
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with a non-zero status

#### Scenario: Only options given
- **WHEN** the user runs `tq add --due +1h` with no title words and enters an empty line at the prompt
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with a non-zero status

#### Scenario: Whitespace-only title argument
- **WHEN** the user runs `tq add "   "`
- **THEN** no task is created
- **AND** the command prints an error saying a title is required and exits with a non-zero status
- **AND** the command does not print the `Title:` prompt

### Requirement: A due value may start with a dash
The system SHALL read a word after `--due` that starts with a dash followed by a digit as part of the due value, not as an option, and SHALL reject such a due value like any other unrecognized one.

#### Scenario: Due value starting with a dash
- **WHEN** the user runs `tq add call --due -1h`
- **THEN** no task is created
- **AND** the command prints an error listing the accepted forms and exits with status 1

### Requirement: Titles that start with a dash
The system SHALL read a word that starts with a dash followed by a digit, and is not part of a due value, as a title word. Any other word that starts with a single dash and is not an option of `add` SHALL be a title word only after `--`; without it the system SHALL refuse the command with a usage error that also says to write `--` before the title, and SHALL NOT change the task database.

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
Before `add` asks for a title, the system SHALL check the due value and the priority given to `add`, and SHALL refuse a data location under `/mnt` or one that cannot be entered, as failure-reporting says, and SHALL report such a mistake or refusal without asking. Other failures of the task database are reported after the title is entered.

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

### Requirement: Confirmation names the interpreted due time
The system SHALL name the interpreted due time in the confirmation line, written as due-expressions writes a due time ("How a due time is written").

#### Scenario: Weekday and date shown
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add review --due fri 5pm`
- **THEN** the confirmation line shows the due time as `Fri 27 Nov 17:00`

#### Scenario: Confirmation shows the year when it is not the current year
- **GIVEN** the local date is Tuesday 24 November 2026
- **WHEN** the user runs `tq add visa --due "2027-03-05 14:00"`
- **THEN** the confirmation line shows the due time as `Fri 5 Mar 2027 14:00`

### Requirement: Options of add are written in full
The system SHALL accept the options of `add` only as written in full (`--due`, `--priority`, `-p`), besides `--help` as program-help says, and SHALL refuse any other word starting with `--` before the `--` separator, an abbreviation of an option included, with a usage error naming that word and a non-zero exit status, without changing the task database.

#### Scenario: Abbreviated option refused by add
- **WHEN** the user runs `tq add report --pri high`
- **THEN** no task is created
- **AND** the command prints a usage error naming `--pri` and exits with status 2

#### Scenario: Unknown long option refused by add
- **WHEN** the user runs `tq add --urgent call`
- **THEN** no task is created
- **AND** the command prints a usage error naming `--urgent` and exits with status 2

## REMOVED Requirements

### Requirement: Schedule a task with an absolute date and time
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: Schedule a task with a relative offset
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: Schedule a task with a time of day
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: Reject a due time in the past
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: Reject unrecognized due formats
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: Named days as dates
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: Weekday resolves to the next future occurrence
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: Default time for date-only input
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: Month-name dates
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: Additional numeric date and separator forms
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: 12-hour and named times of day
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: Combined and spelled-out offsets
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: Forgiving input shape
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: Reject ambiguous numeric dates
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: A time skipped by a daylight-saving change moves forward
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: Due times end before 31 December 9999
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: A date or time outside the calendar or the clock lists the accepted forms
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: Display times in local time
**Reason**: Moved to the due-expressions capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in due-expressions.

### Requirement: Tasks are kept in the data location
**Reason**: Moved to the task-storage capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in task-storage.

### Requirement: Stored tasks survive interrupts and crashes
**Reason**: Moved to the task-storage capability (B-01), which every command that reads a due value or the data shares.
**Migration**: None: the behavior is unchanged; the requirement and its scenarios are in task-storage.
