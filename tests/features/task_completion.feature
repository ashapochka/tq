Feature: Task completion
  A user marks tasks done so that they leave the list, while the tasks and
  the time they were finished are kept.

  Unless a scenario says otherwise, the local time is 08:00 on Tuesday
  2026-11-24 and the local time zone is UTC.

  # Requirement: Mark tasks done

  Scenario: Done by ID
    Given the user has added `tq add buy milk`
    When the user runs `tq done 1`
    Then the command prints the line `done #1  buy milk`
    And the command exits with status 0
    And `tq list` prints `No tasks.`

  Scenario: Done with the hash form
    Given the user has added `tq add buy milk`
    When the user runs `tq done "#1"`
    Then the command prints the line `done #1  buy milk`

  Scenario: Several tasks done at once
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the user has added `tq add third`
    When the user runs `tq done 1 3`
    Then the command prints the lines `done #1  first` and `done #3  third`
    And `tq list` prints the line `#2  -  -  second`

  # Requirement: Refuse unknown task IDs and change nothing

  Scenario: Unknown ID refused
    When the user runs `tq done 7`
    Then the command prints an error saying there is no task #7 and exits with a non-zero status

  Scenario: One unknown ID changes nothing
    Given the user has added `tq add first`
    And the user has added `tq add second`
    When the user runs `tq done 1 7`
    Then the command prints an error saying there is no task #7 and exits with a non-zero status
    And `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

  Scenario: Text that is not an ID refused
    Given the user has added `tq add buy milk`
    When the user runs `tq done milk`
    Then the command prints a usage error and exits with a non-zero status
    And `tq list` prints the line `#1  -  -  buy milk`

  Scenario: No ID given
    When the user runs `tq done`
    Then the command prints a usage error and exits with a non-zero status

  # Requirement: Marking done twice is harmless

  Scenario: Done twice
    Given the local date is Tuesday 24 November 2026
    And the user has added `tq add buy milk`
    And the local time is now 09:00
    And the user has run `tq done 1`
    And the local time is now 10:00
    When the user runs `tq done 1`
    Then the command prints the line `#1 is already done` and exits with status 0
    And `tq list --done` prints the line `#1  -  Tue 24 Nov 09:00  buy milk`

  # Requirement: A task in the bin cannot be marked done

  Scenario: Task in the bin refused
    Given the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq done 1`
    Then the command prints an error saying task #1 is in the bin and to restore it first, and exits with a non-zero status
    And `tq list --done` prints `No done tasks.`

  Scenario: One task in the bin changes nothing
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq rm 2`
    When the user runs `tq done 1 2`
    Then the command prints an error saying task #2 is in the bin and to restore it first, and exits with a non-zero status
    And `tq list` prints the line `#1  -  -  first`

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

  Scenario: A very long ID is an unknown ID for done
    Given the user has added `tq add first`
    When the user runs `tq done 1 99999999999999999999`
    Then the command prints an error saying there is no task #99999999999999999999 and exits with a non-zero status
    And `tq list` prints the line `#1  -  -  first`

  Scenario: An ID of thousands of digits is an unknown ID for done
    Given the user has added `tq add first`
    When the user runs `tq done` with the ID made of `1234567890` written 440 times (4400 digits)
    Then the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
    And `tq list` prints the line `#1  -  -  first`

  Scenario: An ID with leading zeros is named without them
    When the user runs `tq done 007`
    Then the command prints `tq: There is no task #7.` and exits with status 1

  Scenario: More than 1000 IDs refused by done
    Given the user has added `tq add first`
    When the user runs `tq done` with the 1001 IDs 1 to 1001
    Then the command prints an error saying at most 1000 task IDs can be given at once and exits with a non-zero status
    And `tq list` prints the line `#1  -  -  first`

  Scenario: Exactly 1000 IDs accepted by done
    Given 1000 active tasks with IDs 1 to 1000
    When the user runs `tq done` with the 1000 IDs 1 to 1000
    Then the command exits with status 0
    And `tq list --done` lists 1000 tasks
