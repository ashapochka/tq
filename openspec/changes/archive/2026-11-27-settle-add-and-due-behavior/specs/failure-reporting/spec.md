## MODIFIED Requirements

### Requirement: A closed output pipe ends quietly
The system SHALL stop without writing anything to standard error, and with exit status 141, when the program reading its output stops reading before the output is complete. An `add`, `done`, `rm` or `restore` command whose output is cut off this way has still applied its change to every task it names. An `add` that is cut off while asking for the title stores nothing.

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
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141
- **AND** `tq list` prints `No tasks.`

## ADDED Requirements

### Requirement: Mistakes in an add command are reported before the database is used
The system SHALL check the title, priority and due value given to `add` before it opens the task database, so that a mistake in them is reported, and nothing changes, even when the database cannot be used.

#### Scenario: Empty title reported although the database is unusable
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq add "   "`
- **THEN** the command prints an error saying a title is required and exits with status 1
- **AND** the file's content is unchanged

#### Scenario: Bad due value reported although the database is unusable
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq add call --due blah`
- **THEN** the command prints an error listing the accepted due formats and exits with status 1
- **AND** the file's content is unchanged

#### Scenario: Bad priority reported although the database is unusable
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq add call -p urgent`
- **THEN** the command prints an error listing the accepted priority values and exits with status 1
- **AND** the file's content is unchanged

### Requirement: An unknown time zone is reported
When the `TZ` environment variable names neither a time zone the system knows nor a rule with an offset (such as `EST5EDT` or `UTC-3`), the system SHALL print the warning line `tq: warning: TZ is '<value>', which is not a known time zone; times are read and shown in UTC.` on standard error before anything else, and SHALL go on with the command, reading and showing times in UTC, with the exit status the command has without the warning.

#### Scenario: Unknown time zone warned about
- **GIVEN** `TZ` is set to `Nowhere/Land`
- **AND** the current time is 2026-11-24 08:00 UTC
- **WHEN** the user runs `tq when 2026-11-25 09:00`
- **THEN** standard error is the line `tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; times are read and shown in UTC.`
- **AND** the command prints `Wed 25 Nov 09:00` and exits with status 0

#### Scenario: Time zone written as an offset rule is not warned about
- **GIVEN** `TZ` is set to `UTC-3`, the rule for three hours ahead of UTC
- **AND** the current time is 2026-11-24 08:00 UTC
- **WHEN** the user runs `tq when +1h`
- **THEN** the command prints `Tue 24 Nov 12:00` and exits with status 0
- **AND** nothing is written to standard error
