Feature: Task removal
  A user takes tasks off the active list by moving them to a bin, from which
  they can be reviewed or restored, so removing needs no confirmation.

  Unless a scenario says otherwise, the local time is 08:00 on Tuesday
  2026-11-24 and the local time zone is UTC.

  # Requirement: Remove tasks to the bin

  Scenario: Remove by ID
    Given the user has added `tq add call dentist`
    When the user runs `tq rm 1`
    Then the command prints the line `removed #1  call dentist  (restore with: tq restore 1)`
    And the command exits with status 0
    And `tq list` prints `No tasks.`

  Scenario: Remove with the hash form
    Given the user has added `tq add buy milk`
    When the user runs `tq rm "#1"`
    Then the command prints the line `removed #1  buy milk  (restore with: tq restore 1)`

  Scenario: Several tasks removed at once
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the user has added `tq add third`
    When the user runs `tq rm 1 3`
    Then the command prints the lines `removed #1  first  (restore with: tq restore 1)` and `removed #3  third  (restore with: tq restore 3)`
    And `tq list` prints the line `#2  -  -  second`

  Scenario: Removing a done task
    Given the user has added `tq add buy milk`
    And the user has run `tq done 1`
    When the user runs `tq rm 1`
    Then the command prints the line `removed #1  buy milk  (restore with: tq restore 1)`

  Scenario: A repeated ID is removed once
    Given the user has added `tq add buy milk`
    When the user runs `tq rm 1 1`
    Then standard output holds exactly the line `removed #1  buy milk  (restore with: tq restore 1)`
    And the command exits with status 0

  # Requirement: Removed tasks stay recorded

  Scenario: A removed task keeps its ID
    Given the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq add second`
    Then the command prints a line starting `added #2  second`

  # Requirement: Restore tasks from the bin

  Scenario: Restore a task
    Given the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq restore 1`
    Then the command prints the line `restored #1  buy milk`
    And `tq list` prints the line `#1  -  -  buy milk`

  Scenario: Restoring does not undo done
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add buy milk`
    And the user has run `tq done 1`
    And the user has run `tq rm 1`
    When the user runs `tq restore 1`
    Then `tq list` prints `No tasks.`
    And `tq list --done` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

  Scenario: Restore keeps the task's own details
    Given the local date is Tuesday 24 November 2026
    And the user has added `tq add call dentist -p high --due tomorrow 9am`
    And the user has run `tq rm 1`
    When the user runs `tq restore 1`
    Then `tq list` prints the line `#1  high  Wed 25 Nov 09:00  call dentist`

  Scenario: Restore with the hash form
    Given the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq restore "#1"`
    Then the command prints the line `restored #1  buy milk`

  Scenario: A repeated ID is restored once
    Given the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq restore 1 1`
    Then standard output holds exactly the line `restored #1  buy milk`
    And the command exits with status 0

  # Requirement: Removing or restoring twice is harmless

  Scenario: Remove twice
    Given the local date is Tuesday 24 November 2026
    And the user has added `tq add buy milk`
    And the local time is now 09:00
    And the user has run `tq rm 1`
    And the local time is now 10:00
    When the user runs `tq rm 1`
    Then the command prints the line `#1 is already in the bin` and exits with status 0
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 09:00  buy milk`

  Scenario: Restore a task that is not in the bin
    Given the user has added `tq add buy milk`
    When the user runs `tq restore 1`
    Then the command prints the line `#1 is not in the bin` and exits with status 0
    And `tq list` prints the line `#1  -  -  buy milk`

  Scenario: Remove of a removed and an active task
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq rm 1`
    And the local time is now 09:00
    When the user runs `tq rm 1 2`
    Then the command prints the line `#1 is already in the bin` and then the line `removed #2  second  (restore with: tq restore 2)`
    And the command exits with status 0
    And `tq list --bin` prints the lines `#2  -  Tue 24 Nov 09:00  second` and `#1  -  Tue 24 Nov 08:00  first`

  Scenario: Restore of a removed and an active task
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq rm 1`
    When the user runs `tq restore 1 2`
    Then the command prints the line `restored #1  first` and then the line `#2 is not in the bin`
    And the command exits with status 0
    And `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

  # Requirement: Refuse unknown task IDs for rm and restore

  Scenario: Unknown ID refused by rm
    When the user runs `tq rm 7`
    Then the command prints an error saying there is no task #7 and exits with status 1

  Scenario: One unknown ID changes nothing for rm
    Given the user has added `tq add first`
    And the user has added `tq add second`
    When the user runs `tq rm 1 7`
    Then the command prints an error saying there is no task #7 and exits with status 1
    And `tq list` prints the lines `#1  -  -  first` and `#2  -  -  second`

  Scenario: Unknown ID refused by restore
    When the user runs `tq restore 7`
    Then the command prints an error saying there is no task #7 and exits with status 1

  Scenario: No ID given to rm
    When the user runs `tq rm`
    Then the command prints the usage error `tq rm: error: the following arguments are required: ID` and exits with status 2

  Scenario: One unknown ID changes nothing for restore
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq restore 1 7`
    Then the command prints an error saying there is no task #7 and exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

  Scenario: No ID given to restore
    When the user runs `tq restore`
    Then the command prints the usage error `tq restore: error: the following arguments are required: ID` and exits with status 2

  Scenario: A very long ID is an unknown ID for rm
    Given the user has added `tq add first`
    When the user runs `tq rm 1 99999999999999999999`
    Then the command prints an error saying there is no task #99999999999999999999 and exits with status 1
    And `tq list` prints the line `#1  -  -  first`

  Scenario: A very long ID is an unknown ID for restore
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq restore 1 99999999999999999999`
    Then the command prints an error saying there is no task #99999999999999999999 and exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

  Scenario: An ID of thousands of digits is an unknown ID for rm
    Given the user has added `tq add first`
    When the user runs `tq rm` with the ID made of `1234567890` written 440 times (4400 digits)
    Then the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
    And `tq list` prints the line `#1  -  -  first`

  Scenario: Text that is not an ID refused by rm
    Given the user has added `tq add buy milk`
    When the user runs `tq rm milk`
    Then the command prints a usage error and exits with status 2
    And `tq list` prints the line `#1  -  -  buy milk`

  Scenario: Text that is not an ID refused by restore
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq restore milk`
    Then the command prints a usage error and exits with status 2
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

  Scenario: An ID with leading zeros is named without them by rm
    When the user runs `tq rm 007`
    Then the command prints `tq: There is no task #7.` and exits with status 1

  Scenario: An ID with leading zeros is named without them by restore
    When the user runs `tq restore 007`
    Then the command prints `tq: There is no task #7.` and exits with status 1

  Scenario: An ID of thousands of digits is an unknown ID for restore
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq restore` with the ID made of `1234567890` written 440 times (4400 digits)
    Then the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

  Scenario: ID 0 is an unknown ID for rm
    When the user runs `tq rm 0`
    Then the command prints `tq: There is no task #0.` and exits with status 1

  Scenario: ID 0 is an unknown ID for restore
    When the user runs `tq restore 0`
    Then the command prints `tq: There is no task #0.` and exits with status 1

  Scenario: Exactly 1000 IDs accepted by rm
    Given 1000 active tasks with IDs 1 to 1000
    When the user runs `tq rm` with the 1000 IDs 1 to 1000
    Then the command exits with status 0
    And `tq list` prints `No tasks.`

  Scenario: Exactly 1000 IDs accepted by restore
    Given 1000 tasks in the bin with IDs 1 to 1000
    When the user runs `tq restore` with the 1000 IDs 1 to 1000
    Then the command exits with status 0
    And `tq list --bin` prints `Nothing in the bin.`

  Scenario: Repeated IDs count towards the limit for rm
    Given the user has added `tq add first`
    When the user runs `tq rm` with the ID 1 given 1001 times
    Then the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
    And `tq list` prints the line `#1  -  -  first`

  Scenario: Repeated IDs count towards the limit for restore
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq restore` with the ID 1 given 1001 times
    Then the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

  Scenario: More than 1000 IDs refused by rm
    Given the user has added `tq add first`
    When the user runs `tq rm` with the 1001 IDs 1 to 1001
    Then the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
    And `tq list` prints the line `#1  -  -  first`

  Scenario: More than 1000 IDs refused by restore
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq restore` with the 1001 IDs 1 to 1001
    Then the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

  # Requirement: One error names every unknown ID for rm and restore

  Scenario: Several unknown IDs refused by rm
    Given the user has added `tq add first`
    When the user runs `tq rm 8 7 8`
    Then standard error is the line `tq: There is no task #8. There is no task #7.`
    And the command exits with status 1
    And `tq list` prints the line `#1  -  -  first`

  Scenario: Several unknown IDs refused by restore
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq restore 8 7 8`
    Then standard error is the line `tq: There is no task #8. There is no task #7.`
    And the command exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

  Scenario: Unknown ID refused by rm beside a task already in the bin
    Given the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq rm 1 7`
    Then standard error is the line `tq: There is no task #7.`
    And standard output is empty
    And the command exits with status 1
