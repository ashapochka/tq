Feature: Failure reporting
  When its surroundings let it down, tq ends with one clear line and exit status 1,
  never a traceback, and changes nothing; a closed output pipe ends silently.

  Scenario: Data location cannot be written
    Given the data location exists and holds a task database, but the user may not write to it
    And the user may still enter the data location and read the files in it
    When the user runs `tq list`
    Then the command prints one line starting `tq: ` that names the data location, says the task data there cannot be written, and asks the user to check that they may write to it
    And the command exits with status 1

  Scenario: Data location cannot be created
    Given the data location does not exist and the folder that would contain it may not be written
    When the user runs `tq add first task`
    Then the command prints one line starting `tq: ` that names the data location, says it cannot be created, and suggests creating it or setting `XDG_DATA_HOME` to a folder the user owns
    And the command exits with status 1

  Scenario: File is not a task database
    Given the task database file holds text that is not a database
    When the user runs `tq list`
    Then the command prints one line starting `tq: ` that names the file, says it is not a tq task database, and suggests moving it aside to start a new one
    And the command exits with status 1
    And the file's content is unchanged

  Scenario: Database busy for too long
    Given another program holds a write lock on the task database and keeps it for longer than five seconds
    When the user runs `tq add call dentist`
    Then the command prints one line starting `tq: ` that names the file, says the task database is busy, and asks the user to try again
    And the command exits with status 1
    And after the lock is released, `tq list` shows no task "call dentist"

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
    And the command exits with status 1
    And no task is created
    And nothing is created at that location

  Scenario: Listing from a Windows mount refused
    Given the data location is under `/mnt`
    When the user runs `tq list`
    Then the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
    And the command exits with status 1
    And nothing is created at that location

  Scenario: Data location linked to a Windows mount refused
    Given the data location is a symbolic link to a folder under `/mnt`
    When the user runs `tq list`
    Then the command prints on standard error one line starting `tq: ` that names the data location and the folder under `/mnt` it leads to, and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
    And the command exits with status 1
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
    And the command exits with status 1
    And nothing is created at that location

  Scenario: Quick check on a Windows mount refused
    Given the data location is under `/mnt`
    When the user runs `tq watch --once`
    Then the command prints on standard error one line starting `tq: ` that names the data location and tells the user to set `XDG_DATA_HOME` to a folder on the Linux filesystem
    And the command exits with status 1
    And nothing is created at that location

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
