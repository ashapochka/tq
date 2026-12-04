# failure-reporting Specification

## Purpose

Says how `tq` fails when its surroundings let it down: when the data location or the task database cannot be used (a folder that cannot be entered or written, a data location under a Windows mount `/mnt`, a folder in place of the database, a damaged database, or one made by a newer `tq`), `tq` ends with one clear line on standard error and a non-zero exit status, naming the folder or file and saying what to do, never a program traceback, and changes nothing; a mistake in what the user typed to `add` is reported before the database is used; when the program reading its output goes away, `tq` ends silently, having done the command's work (an `add` whose output is cut off still asks for the title and stores the task); when `TZ` names no known time zone, `tq` warns in one line and goes on in UTC; and when the configuration file of the installed `tq` is missing or damaged, `tq` ends with one line asking the user to reinstall it, creating nothing at the data location.

## Requirements

### Requirement: Storage failures are reported in one line
The system SHALL report a failure to create, open, read or write the data location or the task database as one line on standard error that starts with `tq: `, names the folder or file concerned and says what the user can do about it, SHALL exit with a non-zero status, SHALL print no program traceback, and SHALL leave the stored tasks and the database file as they were. A `watch` check on a busy database is the one exception: it reports nothing, as task-reminders says.

#### Scenario: Data location cannot be written
- **GIVEN** the data location exists and holds a task database, but the user may not write to it
- **AND** the user may still enter the data location and read the files in it
- **WHEN** the user runs `tq list`
- **THEN** the command prints one line starting `tq: ` that names the data location, says the task data there cannot be written, and asks the user to check that they may write to it
- **AND** exits with a non-zero status

#### Scenario: Data location cannot be created
- **GIVEN** the data location does not exist and the folder that would contain it may not be written
- **WHEN** the user runs `tq add first task`
- **THEN** the command prints one line starting `tq: ` that names the data location, says it cannot be created, and suggests creating it or setting `XDG_DATA_HOME` to a folder the user owns
- **AND** exits with a non-zero status

#### Scenario: File is not a task database
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq list`
- **THEN** the command prints one line starting `tq: ` that names the file, says it is not a tq task database, and suggests moving it aside to start a new one
- **AND** exits with a non-zero status
- **AND** the file's content is unchanged

#### Scenario: Database busy for too long
- **GIVEN** another program holds a write lock on the task database and keeps it for longer than five seconds
- **WHEN** the user runs `tq add call dentist`
- **THEN** the command prints one line starting `tq: ` that names the file, says the task database is busy, and asks the user to try again
- **AND** exits with a non-zero status
- **AND** after the lock is released, `tq list` shows no task "call dentist"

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

#### Scenario: Bad due expression reported although the database is unusable
- **GIVEN** the task database file holds text that is not a database
- **WHEN** the user runs `tq add call --due blah`
- **THEN** the command prints an error listing the accepted forms and exits with status 1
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

### Requirement: A damaged configuration file is reported in one line
When the configuration file of the installed `tq` (`config.toml`, which holds its version as `project.version`) is missing, unreadable or unparsable, or lacks a value or holds one of the wrong kind, the system SHALL print one line on standard error that starts with the name the program was run as and `: `, names the file, says what is wrong with it and asks the user to reinstall `tq`, SHALL exit with status 1, SHALL print no program traceback, and SHALL create nothing at the data location.

#### Scenario: Missing configuration file reported
- **GIVEN** the configuration file of the installed `tq` is missing
- **WHEN** the user runs `tq list`
- **THEN** standard error is one line that starts with `tq: `, names the configuration file, says it does not exist, and ends with `Reinstall tq.`
- **AND** the command exits with status 1
- **AND** nothing is created at the data location

#### Scenario: Unparsable configuration file reported
- **GIVEN** the configuration file of the installed `tq` holds text that cannot be parsed
- **WHEN** the user runs `tq list`
- **THEN** standard error is one line that starts with `tq: `, names the configuration file, says it is not valid, and ends with `Reinstall tq.`
- **AND** the command exits with status 1
- **AND** nothing is created at the data location

#### Scenario: Configuration file without a version reported
- **GIVEN** the configuration file of the installed `tq` has no version
- **WHEN** the user runs `tq --version`
- **THEN** standard error is one line that starts with `tq: `, names the configuration file, says that `project.version` is missing, and ends with `Reinstall tq.`
- **AND** the command exits with status 1
- **AND** nothing is created at the data location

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

### Requirement: A damaged task database is reported with the ways to save it
When the task database file begins as a database but content a command must read is damaged, the system SHALL print one `tq: ` line on standard error that names the file, says it is damaged and unchanged, and names SQLite's `.recover` command, a backup and moving it aside; SHALL exit with status 1; and SHALL leave the file as it was. A file that does not begin as a database is the scenario "File is not a task database".

#### Scenario: Damaged task database reported
- **GIVEN** the task database holds 200 tasks
- **AND** the beginning of the file is intact, but the part of the file that holds the tasks is overwritten with other bytes, so that `tq list` must read the damaged part
- **WHEN** the user runs `tq list`
- **THEN** the command prints on standard error one line starting `tq: The task database ` that names the file, says it is damaged, says it has not been changed, and names SQLite's `.recover` command, a backup and moving it aside
- **AND** exits with status 1
- **AND** the file's content is unchanged

### Requirement: A database from a newer tq is refused naming its file
When the task database was made by a newer version of `tq`, every command that uses it, `watch` included, SHALL print on standard error the line `tq: The task database <file> was made by a newer version of tq (schema <found>; this version understands up to <known>). Upgrade this program instead of using the file.`, where `<file>` is the path of the database file, SHALL exit with status 1, and SHALL leave the file as it was.

#### Scenario: Database from a newer tq refused naming the file
- **GIVEN** the task database was made by a version of `tq` whose schema version is 1000
- **WHEN** the user runs `tq list`
- **THEN** standard error is the line `tq: The task database <file> was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.`, with the path of the database file for `<file>`
- **AND** the command exits with status 1
- **AND** the file's content is unchanged

#### Scenario: Quick check on a database from a newer tq names the file
- **GIVEN** the task database was made by a version of `tq` whose schema version is 1000
- **WHEN** the user runs `tq watch --once`
- **THEN** standard error is the line `tq: The task database <file> was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.`, with the path of the database file for `<file>`
- **AND** the command exits with status 1

### Requirement: A folder in place of the task database is reported
When a folder stands where the task database file should be, every command that uses the database, `watch` included, SHALL print on standard error the line `tq: <file> is a folder, not a tq task database. It has not been changed; move it aside to start a new one.`, where `<file>` is the path of the database file, SHALL exit with status 1, and SHALL leave the folder and its content as they were.

#### Scenario: Folder in place of the task database reported
- **GIVEN** a folder holding one file stands where the task database file should be
- **WHEN** the user runs `tq add first task`
- **THEN** standard error is the line `tq: <file> is a folder, not a tq task database. It has not been changed; move it aside to start a new one.`, with the path of the database file for `<file>`
- **AND** the command exits with status 1
- **AND** the folder still holds that one file, unchanged

#### Scenario: Quick check on a folder in place of the task database reported
- **GIVEN** a folder stands where the task database file should be
- **WHEN** the user runs `tq watch --once`
- **THEN** standard error is the line `tq: <file> is a folder, not a tq task database. It has not been changed; move it aside to start a new one.`, with the path of the database file for `<file>`
- **AND** the command exits with status 1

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
