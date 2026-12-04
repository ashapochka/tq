Feature: Failure reporting
  When its surroundings let it down, tq ends with one clear line and a non-zero exit
  status, never a traceback, and changes nothing; a closed output pipe ends silently.

  Scenario: Data location cannot be written
    Given the data location exists and holds a task database, but the user may not write to it
    And the user may still enter the data location and read the files in it
    When the user runs `tq list`
    Then the command prints one line starting `tq: ` that names the data location, says the task data there cannot be written, and asks the user to check that they may write to it
    And the command exits with a non-zero status

  Scenario: Data location cannot be created
    Given the data location does not exist and the folder that would contain it may not be written
    When the user runs `tq add first task`
    Then the command prints one line starting `tq: ` that names the data location, says it cannot be created, and suggests creating it or setting `XDG_DATA_HOME` to a folder the user owns
    And the command exits with a non-zero status

  Scenario: File is not a task database
    Given the task database file holds text that is not a database
    When the user runs `tq list`
    Then the command prints one line starting `tq: ` that names the file, says it is not a tq task database, and suggests moving it aside to start a new one
    And the command exits with a non-zero status
    And the file's content is unchanged

  Scenario: Database busy for too long
    Given another program holds a write lock on the task database and keeps it for longer than five seconds
    When the user runs `tq add call dentist`
    Then the command prints one line starting `tq: ` that names the file, says the task database is busy, and asks the user to try again
    And the command exits with a non-zero status
    And after the lock is released, `tq list` shows no task "call dentist"

  Scenario: Reader of the list goes away
    Given 20 000 active tasks, more than a pipe can hold
    When the user runs `tq list` and the program reading its output closes the pipe after the first line
    Then nothing is written to standard error
    And the command exits with status 141

  Scenario: Reader of done output goes away
    Given the user has added `tq add first`
    And the user has added `tq add second`
    When the user runs `tq done 1 2` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And `tq list --done` lists the tasks "first" and "second"

  # Requirement: A closed output pipe ends quietly

  Scenario: Reader of add output goes away
    When the user runs `tq add some title` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And `tq list` prints the line `#1  -  -  some title`

  Scenario: Reader goes away before the title is asked for
    Given the line `call mom` is waiting on standard input
    When the user runs `tq add` with no title words and the program reading its output has already closed the pipe
    Then standard error is `Title: ` followed by one line end
    And the command exits with status 141
    And `tq list` prints the line `#1  -  -  call mom`

  Scenario: Reader of undo output goes away
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq done 1 2`
    When the user runs `tq undo 1 2` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

  Scenario: Reader of rm output goes away
    Given the user has added `tq add first`
    And the user has added `tq add second`
    When the user runs `tq rm 1 2` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And `tq list` prints `No tasks.`

  Scenario: Reader of restore output goes away
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq rm 1 2`
    When the user runs `tq restore 1 2` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

  Scenario: Reader of purge output goes away
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq rm 1 2`
    When the user runs `tq purge --yes 1 2` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And `tq list --bin` prints `Nothing in the bin.`

  Scenario: Reader goes away before purge asks
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq purge 1` at a terminal, answers `y`, and the program reading its output has already closed the pipe
    Then standard error is the line `#1  -  Tue 24 Nov 08:00  first` followed by `Erase 1 task for good? [y/N] `
    And the command exits with status 141
    And `tq list --bin` prints `Nothing in the bin.`

  Scenario: Reader of dup output goes away
    Given the user has added `tq add first`
    When the user runs `tq dup 1` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And `tq list` prints the lines `#1  -  -  first` and `#2  -  -  first`

  Scenario: Reader of reschedule output goes away
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call`
    When the user runs `tq 1 --due +1h` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And `tq list` prints the line `#1  -  Tue 24 Nov 09:00  call`

  # Requirement: Mistakes in an add command are reported before the database is used

  Scenario: Empty title reported although the database is unusable
    Given the task database file holds text that is not a database
    When the user runs `tq add "   "`
    Then the command prints an error saying a title is required and exits with status 1
    And the file's content is unchanged

  Scenario: Bad due expression reported although the database is unusable
    Given the task database file holds text that is not a database
    When the user runs `tq add call --due blah`
    Then the command prints an error listing the accepted forms and exits with status 1
    And the file's content is unchanged

  Scenario: Bad priority reported although the database is unusable
    Given the task database file holds text that is not a database
    When the user runs `tq add call -p urgent`
    Then the command prints an error listing the accepted priority values and exits with status 1
    And the file's content is unchanged

  # Requirement: A data location under /mnt is refused

  Scenario: Data location on a Windows mount refused
    Given the data location is under `/mnt`
    When the user runs `tq add first task`
    Then the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
    And the command exits with a non-zero status
    And no task is created
    And nothing is created at that location

  Scenario: Listing from a Windows mount refused
    Given the data location is under `/mnt`
    When the user runs `tq list`
    Then the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
    And the command exits with a non-zero status
    And nothing is created at that location

  Scenario: Data location linked to a Windows mount refused
    Given the data location is a symbolic link to a folder under `/mnt`
    When the user runs `tq list`
    Then the command prints on standard error one line starting `tq: ` that names the data location and the folder under `/mnt` it leads to, and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
    And the command exits with a non-zero status
    And nothing is created at the folder the link points to

  Scenario: Empty title reported although the data location is on a Windows mount
    Given the data location is under `/mnt`
    When the user runs `tq add "   "`
    Then the command prints `tq: A title is required.` on standard error
    And the command exits with status 1
    And nothing is created at that location

  Scenario: Completing a task on a Windows mount refused
    Given the data location is under `/mnt`
    When the user runs `tq done 1`
    Then the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
    And the command exits with a non-zero status
    And nothing is created at that location

  Scenario: Quick check on a Windows mount refused
    Given the data location is under `/mnt`
    When the user runs `tq watch --once`
    Then the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
    And the command exits with a non-zero status
    And nothing is created at that location

  # Requirement: A damaged configuration file is reported in one line

  Scenario: Missing configuration file reported
    Given the configuration file of the installed `tq` is missing
    When the user runs `tq list`
    Then standard error is one line that starts with `tq: `, names the configuration file, says it does not exist, and ends with `Reinstall tq.`
    And the command exits with status 1
    And nothing is created at the data location

  Scenario: Unparsable configuration file reported
    Given the configuration file of the installed `tq` holds text that cannot be parsed
    When the user runs `tq list`
    Then standard error is one line that starts with `tq: `, names the configuration file, says it is not valid, and ends with `Reinstall tq.`
    And the command exits with status 1
    And nothing is created at the data location

  Scenario: Configuration file without a version reported
    Given the configuration file of the installed `tq` has no version
    When the user runs `tq --version`
    Then standard error is one line that starts with `tq: `, names the configuration file, says that `project.version` is missing, and ends with `Reinstall tq.`
    And the command exits with status 1
    And nothing is created at the data location

  # Requirement: An unknown time zone is reported

  Scenario: Unknown time zone warned about
    Given `TZ` is set to `Nowhere/Land`
    And the current time is 2026-11-24 08:00 UTC
    When the user runs `tq when 2026-11-25 09:00`
    Then standard error is the line `tq: warning: TZ is 'Nowhere/Land', which is not a known time zone; times are read and shown in UTC.`
    And the command prints `Wed 25 Nov 09:00` and exits with status 0

  Scenario: Time zone written as an offset rule is not warned about
    Given `TZ` is set to `UTC-3`, the rule for three hours ahead of UTC
    And the current time is 2026-11-24 08:00 UTC
    When the user runs `tq when +1h`
    Then the command prints `Tue 24 Nov 12:00` and exits with status 0
    And nothing is written to standard error

  # Requirement: A damaged task database is reported with the ways to save it

  Scenario: Damaged task database reported
    Given the task database holds 200 tasks
    And the beginning of the file is intact, but the part of the file that holds the tasks is overwritten with other bytes, so that `tq list` must read the damaged part
    When the user runs `tq list`
    Then the command prints on standard error one line starting `tq: The task database ` that names the file, says it is damaged, says it has not been changed, and names SQLite's `.recover` command, a backup and moving it aside
    And the command exits with status 1
    And the file's content is unchanged

  # Requirement: A database from a newer tq is refused naming its file

  Scenario: Database from a newer tq refused naming the file
    Given the task database was made by a version of `tq` whose schema version is 1000
    When the user runs `tq list`
    Then standard error is the line `tq: The task database <file> was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.`, with the path of the database file for `<file>`
    And the command exits with status 1
    And the file's content is unchanged

  Scenario: Quick check on a database from a newer tq names the file
    Given the task database was made by a version of `tq` whose schema version is 1000
    When the user runs `tq watch --once`
    Then standard error is the line `tq: The task database <file> was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.`, with the path of the database file for `<file>`
    And the command exits with status 1

  # Requirement: A folder in place of the task database is reported

  Scenario: Folder in place of the task database reported
    Given a folder holding one file stands where the task database file should be
    When the user runs `tq add first task`
    Then standard error is the line `tq: <file> is a folder, not a tq task database. It has not been changed; move it aside to start a new one.`, with the path of the database file for `<file>`
    And the command exits with status 1
    And the folder still holds that one file, unchanged

  Scenario: Quick check on a folder in place of the task database reported
    Given a folder stands where the task database file should be
    When the user runs `tq watch --once`
    Then standard error is the line `tq: <file> is a folder, not a tq task database. It has not been changed; move it aside to start a new one.`, with the path of the database file for `<file>`
    And the command exits with status 1

  # Requirement: A data location that cannot be entered is reported

  Scenario: Data location that cannot be opened reported
    Given the data location holds a task database with the task "first"
    And the user has no permission at all on the data location: not to enter it, list it or write to it
    When the user runs `tq list`
    Then standard error is the line `tq: Cannot open the data location <folder>: permission denied. Check that you may open that folder and read and write the files in it.`, with the path of the data location for `<folder>`
    And the command exits with status 1
    And once the user has every permission on the data location again, `tq list` prints the line `#1  -  -  first`

  Scenario: Quick check on a data location that cannot be opened reported
    Given the data location holds a task database
    And the user has no permission at all on the data location: not to enter it, list it or write to it
    When the user runs `tq watch --once`
    Then standard error is the line `tq: Cannot open the data location <folder>: permission denied. Check that you may open that folder and read and write the files in it.`, with the path of the data location for `<folder>`
    And the command exits with status 1
