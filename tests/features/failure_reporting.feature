Feature: Failure reporting
  When its surroundings let it down, tq ends with one clear line and a non-zero exit
  status, never a traceback, and changes nothing; a closed output pipe ends silently.

  Scenario: Data location cannot be written
    Given the data location exists and holds a task database, but the user may not write to it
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
