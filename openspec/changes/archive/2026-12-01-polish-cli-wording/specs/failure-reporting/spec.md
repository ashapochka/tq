## MODIFIED Requirements

### Requirement: A closed output pipe ends quietly
The system SHALL stop with exit status 141, writing nothing on standard error but its prompts (program-help), when the program reading its output stops reading before the output is complete. An `add`, `done`, `undo`, `rm`, `restore` or `purge` command whose output is cut off this way has still applied its change to every task it names; a closed output pipe does not stop `add`'s title prompt or `purge`'s question.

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
- **THEN** standard error is `Title: ` with no line end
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

### Requirement: A data location under /mnt is refused
For every command that reads or changes the tasks, `watch` included, the system SHALL refuse a data location that is `/mnt` or inside it, as written or through symbolic links, with one `tq: ` line on standard error that names the data location (and, through a link, the folder it leads to) and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem, a non-zero exit status, and nothing created there. A mistake typed to `add` SHALL be reported first.

#### Scenario: Data location on a Windows mount refused
- **GIVEN** the data location is under `/mnt`
- **WHEN** the user runs `tq add first task`
- **THEN** the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
- **AND** exits with a non-zero status
- **AND** no task is created
- **AND** nothing is created at that location

#### Scenario: Listing from a Windows mount refused
- **GIVEN** the data location is under `/mnt`
- **WHEN** the user runs `tq list`
- **THEN** the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
- **AND** exits with a non-zero status
- **AND** nothing is created at that location

#### Scenario: Data location linked to a Windows mount refused
- **GIVEN** the data location is a symbolic link to a folder under `/mnt`
- **WHEN** the user runs `tq list`
- **THEN** the command prints on standard error one line starting `tq: ` that names the data location and the folder under `/mnt` it leads to, and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
- **AND** exits with a non-zero status
- **AND** nothing is created at the folder the link points to

#### Scenario: Empty title reported although the data location is on a Windows mount
- **GIVEN** the data location is under `/mnt`
- **WHEN** the user runs `tq add "   "`
- **THEN** the command prints `tq: A title is required.` on standard error
- **AND** exits with status 1
- **AND** nothing is created at that location

#### Scenario: Completing a task on a Windows mount refused
- **GIVEN** the data location is under `/mnt`
- **WHEN** the user runs `tq done 1`
- **THEN** the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
- **AND** exits with a non-zero status
- **AND** nothing is created at that location

#### Scenario: Quick check on a Windows mount refused
- **GIVEN** the data location is under `/mnt`
- **WHEN** the user runs `tq watch --once`
- **THEN** the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
- **AND** exits with a non-zero status
- **AND** nothing is created at that location

### Requirement: A data location that cannot be entered is reported
When the user may not enter the data location (open the files in it), whatever their other permissions on it, every command that uses the task database, `watch` included, SHALL print on standard error the line `tq: Cannot open the data location <folder>: permission denied. Check that you may open that folder and read and write the files in it.` with the data location's path, in place of the cannot-be-written line, SHALL exit with status 1, and SHALL change nothing.

#### Scenario: Data location that cannot be opened reported
- **GIVEN** the data location holds a task database with the task "first"
- **AND** the user has no permission at all on the data location: not to enter it, list it or write to it
- **WHEN** the user runs `tq list`
- **THEN** standard error is the line `tq: Cannot open the data location <folder>: permission denied. Check that you may open that folder and read and write the files in it.`, with the path of the data location for `<folder>`
- **AND** the command exits with status 1
- **AND** once the user has every permission on the data location again, `tq list` prints the line `#1  -  -  first`

#### Scenario: Quick check on a data location that cannot be opened reported
- **GIVEN** the data location holds a task database
- **AND** the user has no permission at all on the data location: not to enter it, list it or write to it
- **WHEN** the user runs `tq watch --once`
- **THEN** standard error is the line `tq: Cannot open the data location <folder>: permission denied. Check that you may open that folder and read and write the files in it.`, with the path of the data location for `<folder>`
- **AND** the command exits with status 1
