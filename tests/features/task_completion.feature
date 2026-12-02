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

  Scenario: A repeated ID is done once
    Given the user has added `tq add buy milk`
    When the user runs `tq done 1 1`
    Then standard output holds exactly the line `done #1  buy milk`
    And the command exits with status 0

  # Requirement: Refuse unknown task IDs and change nothing

  Scenario: Unknown ID refused
    When the user runs `tq done 7`
    Then the command prints an error saying there is no task #7 and exits with status 1

  Scenario: One unknown ID changes nothing
    Given the user has added `tq add first`
    And the user has added `tq add second`
    When the user runs `tq done 1 7`
    Then the command prints an error saying there is no task #7 and exits with status 1
    And `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

  Scenario: Text that is not an ID refused
    Given the user has added `tq add buy milk`
    When the user runs `tq done milk`
    Then the command prints the usage error `tq done: error: argument ID: 'milk' is not a task ID. Write the number, like 3 or #3.` and exits with status 2
    And `tq list` prints the line `#1  -  -  buy milk`

  Scenario: No ID given
    When the user runs `tq done`
    Then the command prints the usage error `tq done: error: the following arguments are required: ID` and exits with status 2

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

  Scenario: Done of a done and an active task
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq done 1`
    And the local time is now 09:00
    When the user runs `tq done 1 2`
    Then the command prints the line `#1 is already done` and then the line `done #2  second`
    And the command exits with status 0
    And `tq list --done` prints the lines `#2  -  Tue 24 Nov 09:00  second` and `#1  -  Tue 24 Nov 08:00  first`

  # Requirement: A task in the bin cannot be marked done

  Scenario: Task in the bin refused
    Given the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq done 1`
    Then the command prints an error saying task #1 is in the bin and to restore it first, and exits with status 1
    And `tq list --done` prints `No done tasks.`

  Scenario: Several tasks in the bin refused by done
    Given the user has added `tq add first`, then `tq add second`
    And the user has run `tq rm 1 2`
    When the user runs `tq done 1 2`
    Then the command prints `tq: Tasks #1 and #2 are in the bin; restore them first with: tq restore 1 2` and exits with status 1

  Scenario: One task in the bin changes nothing
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq rm 2`
    When the user runs `tq done 1 2`
    Then the command prints an error saying task #2 is in the bin and to restore it first, and exits with status 1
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
    Then the command prints an error saying there is no task #99999999999999999999 and exits with status 1
    And `tq list` prints the line `#1  -  -  first`

  Scenario: An ID of thousands of digits is an unknown ID for done
    Given the user has added `tq add first`
    When the user runs `tq done` with the ID made of `1234567890` written 440 times (4400 digits)
    Then the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
    And `tq list` prints the line `#1  -  -  first`

  Scenario: An ID with leading zeros is named without them
    When the user runs `tq done 007`
    Then the command prints `tq: There is no task #7.` and exits with status 1

  Scenario: ID 0 is an unknown ID for done
    When the user runs `tq done 0`
    Then the command prints `tq: There is no task #0.` and exits with status 1

  Scenario: Repeated IDs count towards the limit for done
    Given the user has added `tq add first`
    When the user runs `tq done` with the ID 1 given 1001 times
    Then the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
    And `tq list` prints the line `#1  -  -  first`

  Scenario: More than 1000 IDs refused by done
    Given the user has added `tq add first`
    When the user runs `tq done` with the 1001 IDs 1 to 1001
    Then the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
    And `tq list` prints the line `#1  -  -  first`

  Scenario: Exactly 1000 IDs accepted by done
    Given 1000 active tasks with IDs 1 to 1000
    When the user runs `tq done` with the 1000 IDs 1 to 1000
    Then the command exits with status 0
    And `tq list --done` lists 1000 tasks

  # Requirement: Undo done

  Scenario: Undo a done task
    Given the local date is Tuesday 24 November 2026
    And the user has added `tq add buy milk -p high --due tomorrow 9am`
    And the user has run `tq done 1`
    When the user runs `tq undo 1`
    Then the command prints the line `undone #1  buy milk`
    And the command exits with status 0
    And `tq list` prints the line `#1  high  Wed 25 Nov 09:00  buy milk`
    And `tq list --done` prints `No done tasks.`

  Scenario: Undo with the hash form
    Given the user has added `tq add buy milk`
    And the user has run `tq done 1`
    When the user runs `tq undo "#1"`
    Then the command prints the line `undone #1  buy milk`

  Scenario: Several tasks undone at once
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has added `tq add second`
    And the user has added `tq add third`
    And the user has run `tq done 1 2 3`
    When the user runs `tq undo 1 3`
    Then the command prints the lines `undone #1  first` and `undone #3  third`
    And `tq list --done` prints the line `#2  -  Tue 24 Nov 08:00  second`

  Scenario: A repeated ID is undone once
    Given the user has added `tq add buy milk`
    And the user has run `tq done 1`
    When the user runs `tq undo 1 1`
    Then standard output holds exactly the line `undone #1  buy milk`
    And the command exits with status 0

  Scenario: Done again after undo records the new time
    Given the local date is Tuesday 24 November 2026
    And the user has added `tq add buy milk`
    And the local time is now 09:00
    And the user has run `tq done 1`
    And the user has run `tq undo 1`
    And the local time is now 10:00
    When the user runs `tq done 1`
    Then the command prints the line `done #1  buy milk`
    And `tq list --done` prints the line `#1  -  Tue 24 Nov 10:00  buy milk`

  # Requirement: Undoing a task that is not done is harmless

  Scenario: Undo a task that is not done
    Given the user has added `tq add buy milk`
    When the user runs `tq undo 1`
    Then the command prints the line `#1 is not done` and exits with status 0
    And `tq list` prints the line `#1  -  -  buy milk`

  Scenario: Undo of a done and a not-done task
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq done 1`
    When the user runs `tq undo 1 2`
    Then the command prints the line `undone #1  first` and then the line `#2 is not done`
    And the command exits with status 0
    And `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

  # Requirement: A task in the bin cannot be undone

  Scenario: Undo of a task in the bin refused
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add buy milk`
    And the user has run `tq done 1`
    And the user has run `tq rm 1`
    When the user runs `tq undo 1`
    Then the command prints `tq: Task #1 is in the bin; restore it first with: tq restore 1` and exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00 (done)  buy milk`

  Scenario: Several tasks in the bin refused by undo
    Given the user has added `tq add first`, then `tq add second`, then `tq add third`
    And the user has run `tq done 1 2 3`
    And the user has run `tq rm 3 1 2`
    When the user runs `tq undo 3 1 2`
    Then the command prints `tq: Tasks #3, #1 and #2 are in the bin; restore them first with: tq restore 3 1 2` and exits with status 1

  Scenario: One task in the bin changes nothing for undo
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq done 1 2`
    And the user has run `tq rm 2`
    When the user runs `tq undo 1 2`
    Then the command prints an error saying task #2 is in the bin and to restore it first, and exits with status 1
    And `tq list --done` prints the line `#1  -  Tue 24 Nov 08:00  first`

  # Requirement: Refuse unknown task IDs for undo and change nothing

  Scenario: Unknown ID refused by undo
    When the user runs `tq undo 7`
    Then the command prints an error saying there is no task #7 and exits with status 1

  Scenario: One unknown ID changes nothing for undo
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq done 1`
    When the user runs `tq undo 1 7`
    Then the command prints an error saying there is no task #7 and exits with status 1
    And `tq list --done` prints the line `#1  -  Tue 24 Nov 08:00  first`

  Scenario: A very long ID is an unknown ID for undo
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq done 1`
    When the user runs `tq undo 1 99999999999999999999`
    Then the command prints an error saying there is no task #99999999999999999999 and exits with status 1
    And `tq list --done` prints the line `#1  -  Tue 24 Nov 08:00  first`

  Scenario: An ID with leading zeros is named without them by undo
    When the user runs `tq undo 007`
    Then the command prints `tq: There is no task #7.` and exits with status 1

  Scenario: ID 0 is an unknown ID for undo
    When the user runs `tq undo 0`
    Then the command prints `tq: There is no task #0.` and exits with status 1

  Scenario: An ID of thousands of digits is an unknown ID for undo
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq done 1`
    When the user runs `tq undo` with the ID made of `1234567890` written 440 times (4400 digits)
    Then the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
    And `tq list --done` prints the line `#1  -  Tue 24 Nov 08:00  first`

  Scenario: Text that is not an ID refused by undo
    Given the user has added `tq add buy milk`
    And the user has run `tq done 1`
    When the user runs `tq undo milk`
    Then the command prints the usage error `tq undo: error: argument ID: 'milk' is not a task ID. Write the number, like 3 or #3.` and exits with status 2
    And `tq list` prints `No tasks.`

  Scenario: No ID given to undo
    When the user runs `tq undo`
    Then the command prints the usage error `tq undo: error: the following arguments are required: ID` and exits with status 2

  # Requirement: At most 1000 task IDs per undo command

  Scenario: More than 1000 IDs refused by undo
    Given the user has added `tq add first`
    And the user has run `tq done 1`
    When the user runs `tq undo` with the 1001 IDs 1 to 1001
    Then the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
    And `tq list` prints `No tasks.`

  Scenario: Exactly 1000 IDs accepted by undo
    Given 1000 done tasks with IDs 1 to 1000
    When the user runs `tq undo` with the 1000 IDs 1 to 1000
    Then the command exits with status 0
    And `tq list` lists 1000 tasks

  Scenario: Repeated IDs count towards the limit for undo
    Given the user has added `tq add first`
    And the user has run `tq done 1`
    When the user runs `tq undo` with the ID 1 given 1001 times
    Then the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
    And `tq list` prints `No tasks.`

  # Requirement: One error names every unknown ID, before tasks in the bin

  Scenario: Several unknown IDs refused by done
    Given the user has added `tq add first`
    When the user runs `tq done 8 7 8`
    Then standard error is the line `tq: There is no task #8. There is no task #7.`
    And the command exits with status 1
    And `tq list` prints the line `#1  -  -  first`

  Scenario: Unknown ID refused by done before a task in the bin
    Given the user has added `tq add first`, then `tq add second`
    And the user has run `tq rm 2`
    When the user runs `tq done 2 7`
    Then standard error is the line `tq: There is no task #7.`
    And the command exits with status 1

  Scenario: Unknown ID refused by done beside a task already done
    Given the user has added `tq add first`
    And the user has run `tq done 1`
    When the user runs `tq done 1 7`
    Then standard error is the line `tq: There is no task #7.`
    And standard output is empty
    And the command exits with status 1

  Scenario: Several unknown IDs refused by undo
    Given the user has added `tq add first`
    And the user has run `tq done 1`
    When the user runs `tq undo 8 7 8`
    Then standard error is the line `tq: There is no task #8. There is no task #7.`
    And the command exits with status 1
    And `tq list` prints `No tasks.`

  Scenario: Unknown ID refused by undo before a task in the bin
    Given the user has added `tq add first`, then `tq add second`
    And the user has run `tq rm 2`
    When the user runs `tq undo 2 7`
    Then standard error is the line `tq: There is no task #7.`
    And the command exits with status 1
