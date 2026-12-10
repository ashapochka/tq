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

  # Requirement: A stored task survives interrupts and crashes

  Scenario: Command interrupted during add
    Given one task "first" is stored
    When `tq add second` is killed while it writes the task, before it has finished
    Then `tq list` prints either only the line `#1  -  -  first`, or that line and the line `#2  -  -  second`
    And a following `tq add third` prints a line starting `added #` and exits with status 0

  Scenario: Two terminals add at the same time
    When two `tq add` commands run at the same moment in different terminals
    Then both tasks are stored with different IDs
    And neither command fails because of the other

  # Requirement: A changing command waits up to five seconds for a writer

  Scenario: Database busy for a moment
    Given another program holds a write lock on the task database and releases it after about one second
    When the user runs `tq add call dentist`
    Then the command prints `added #1  call dentist` and exits with status 0

  # Requirement: Which commands create the data location

  Scenario: First run
    Given the data location does not exist yet
    When the user runs `tq add first task`
    Then the data location is created and the task is stored

  Scenario: Listing on the first run creates the data location
    Given the data location does not exist yet
    When the user runs `tq list`
    Then the command prints `No tasks.` and exits with status 0
    And the task database exists in the data location

  Scenario: Due preview and help create no data location
    Given the data location does not exist yet
    When the user runs each of `tq when tomorrow 9am` and `tq --help`
    Then `tq when tomorrow 9am` prints a due time and `tq --help` prints the usage, and each exits with status 0
    And the data location still does not exist

  Scenario: A mistake typed to add on the first run creates no data location
    Given the data location does not exist yet
    When the user runs each of `tq add "   "` and `tq add report --pri high`
    Then the first prints `tq: A title is required.` and exits with status 1, and the second prints a usage error naming `--pri` and exits with status 2
    And the data location still does not exist

  Scenario: Plain watch creates the task database
    Given the data location does not exist yet
    When the user runs `tq watch` for 1 minute and then presses Ctrl-C
    Then the command exits with status 0
    And the task database exists in the data location

  # Requirement: Tasks from before completion and removal existed stay active

  Scenario: Database from before completion
    Given a task database created before completion and removal existed that contains two tasks
    When the user runs `tq list`
    Then the command prints a line for each of the two earlier tasks
    And `tq done 1` marks the first task done

  Scenario: Completion upgrade interrupted
    Given a task database created before completion and removal existed that contains two tasks
    When `tq list` is interrupted while it opens that database for the first time
    And the user then runs `tq list`
    Then the command prints a line for each of the two earlier tasks

  # Requirement: Tasks from before priorities existed survive the upgrade

  Scenario: Database from before priorities
    Given a task database created before priorities existed that contains two tasks
    When the user runs `tq add call dentist -p high`
    Then the two earlier tasks are still stored, each with medium priority
    And the new task is stored with high priority

  Scenario: Priority upgrade interrupted
    Given a task database created before priorities existed that contains two tasks
    When `tq add call dentist -p high` is interrupted while it opens that database for the first time
    And the user runs `tq add buy milk`
    Then `tq list` shows the two earlier tasks and `buy milk`, each with priority `-`
