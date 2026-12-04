## MODIFIED Requirements

### Requirement: A closed output pipe ends quietly
The system SHALL stop with exit status 141, writing nothing on standard error but its prompts (program-help), when the program reading its output stops reading before the output is complete. An `add`, `dup`, `done`, `undo`, `rm`, `restore` or `purge` command, or a task ID form command with `--due` (task-rescheduling), whose output is cut off this way has still applied its change to every task it names; a closed output pipe does not stop `add`'s title prompt or `purge`'s question.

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

### Requirement: Mistakes in an add command are reported before the database is used
The system SHALL check the title, priority and due expression given to `add` before it opens the task database, so that a mistake in them is reported, and nothing changes, even when the database cannot be used.

#### Scenario: Empty title reported although the database is unusable
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq add "   "`
- **THEN** the command prints an error saying a title is required and exits with status 1
- **AND** the file's content is unchanged

#### Scenario: Bad due value reported although the database is unusable
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq add call --due blah`
- **THEN** the command prints an error listing the accepted forms and exits with status 1
- **AND** the file's content is unchanged

#### Scenario: Bad priority reported although the database is unusable
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq add call -p urgent`
- **THEN** the command prints an error listing the accepted priority values and exits with status 1
- **AND** the file's content is unchanged
