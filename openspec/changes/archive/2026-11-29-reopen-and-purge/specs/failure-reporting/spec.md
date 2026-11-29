## MODIFIED Requirements

### Requirement: A closed output pipe ends quietly
The system SHALL stop without writing anything to standard error, and with exit status 141, when the program reading its output stops reading before the output is complete. An `add`, `done`, `undo`, `rm`, `restore` or `purge` command whose output is cut off this way has still applied its change to every task it names. An `add` that is cut off while asking for the title stores nothing, and a `purge` that is cut off before its question erases nothing.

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
- **WHEN** the user runs `tq purge 1` at a terminal and the program reading its output has already closed the pipe
- **THEN** nothing is written to standard error
- **AND** the command exits with status 141
- **AND** `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`
