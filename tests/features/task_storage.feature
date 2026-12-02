Feature: Task storage
  The tasks are kept in one file in a known place, and a stored task survives an
  interrupt or a crash.

  Unless a scenario says otherwise, the local time is 08:00 on Tuesday
  2026-11-24 and the local time zone is UTC.

  # Requirement: Tasks are kept in the data location

  Scenario: Tasks kept in the folder XDG_DATA_HOME names
    Given `XDG_DATA_HOME` is set to an absolute path of an empty folder
    When the user runs `tq add first task`
    Then the file `tq/tq.db` exists in that folder
    And `tq list` prints the line `#1  -  -  first task`

  Scenario: Unset XDG_DATA_HOME uses the home folder
    Given `XDG_DATA_HOME` is not set
    And the home folder holds no `.local` folder
    When the user runs `tq add first task`
    Then the file `.local/share/tq/tq.db` exists in the home folder
    And `tq list` prints the line `#1  -  -  first task`

  Scenario: Empty XDG_DATA_HOME ignored
    Given `XDG_DATA_HOME` is set to the empty value
    And the home folder holds no `.local` folder
    When the user runs `tq add first task`
    Then the file `.local/share/tq/tq.db` exists in the home folder
    And `tq list` prints the line `#1  -  -  first task`

  Scenario: Relative XDG_DATA_HOME ignored
    Given `XDG_DATA_HOME` is set to the relative path `data`
    And the home folder holds no `.local` folder
    When the user runs `tq add first task`
    Then the file `.local/share/tq/tq.db` exists in the home folder
    And no folder `data` is created in the current folder
    And `tq list` prints the line `#1  -  -  first task`

  Scenario: Empty database file used as a new database
    Given the task database file exists and is empty
    When the user runs `tq add first task`
    Then the command prints `added #1  first task` and exits with status 0
    And `tq list` prints the line `#1  -  -  first task`

  # Requirement: Stored tasks survive interrupts and crashes

  Scenario: Command interrupted during add
    When `tq add` is interrupted at any point before it prints its confirmation
    Then the task database contains either the complete new task or no new task
    And later `tq add` commands still work

  Scenario: Two terminals add at the same time
    When two `tq add` commands run at the same moment in different terminals
    Then both tasks are stored with different IDs
    And neither command fails because of the other

  Scenario: First run
    Given the data location does not exist yet
    When the user runs `tq add first task`
    Then the data location is created and the task is stored
