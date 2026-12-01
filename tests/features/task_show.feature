Feature: Show tasks by ID
  A user who gives task IDs and no command sees those tasks, whatever their state.

  # Requirement: Show tasks by ID

  Scenario: Show a task by its ID
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call dentist -p high --due today 09:00`
    When the user runs each of `tq 1` and `tq "#1"`
    Then each prints the line `#1  high  Tue 24 Nov 09:00  call dentist`
    And each exits with status 0

  Scenario: Shown in the order given, a repeated ID once
    Given the user has added `tq add first`, then `tq add second`
    When the user runs `tq 2 1 2`
    Then standard output is the line `#2  -  -  second` followed by the line `#1  -  -  first`
    And the command exits with status 0

  Scenario: Unknown ID refused by the ID form
    Given the user has added `tq add buy milk`
    When the user runs `tq 1 7`
    Then standard error is the line `tq: There is no task #7.`
    And standard output is empty
    And the command exits with status 1

  Scenario: A word that is not an ID refused by the ID form
    Given the user has added `tq add buy milk`
    When the user runs each of `tq 1 x` and `tq 1 -p high`
    Then each prints a usage error and exits with status 2
    And `tq list` prints exactly the line `#1  -  -  buy milk`

  Scenario: Help for the task ID form
    Given the user has added `tq add buy milk`
    When the user runs `tq 1 --help`
    Then standard output starts with `usage: tq ID [ID ...] [--due WORD [WORD ...]]`
    And standard output holds no line with `buy milk`
    And the command exits with status 0

  # Requirement: A shown task's line marks its state

  Scenario: Show done tasks and tasks in the bin
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`, then `tq add second`, then `tq add third --due today 09:00`
    And the user has run `tq done 1`, then `tq rm 2`, then `tq done 3`, then `tq rm 3`
    When the user runs each of `tq 1`, `tq 2` and `tq 3`
    Then they print the lines `#1  -  - (done)  first`, `#2  -  - (in the bin)  second` and `#3  -  Tue 24 Nov 09:00 (done, in the bin)  third` respectively

  Scenario: Show an overdue task
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add stand-up --due today 09:00`
    And the local time is now 10:00
    When the user runs `tq 1`
    Then the command prints the line `#1  -  Tue 24 Nov 09:00 (overdue)  stand-up`

  Scenario: A done task past its due time is not shown overdue
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add stand-up --due today 09:00`
    And the local time is now 10:00
    And the user has run `tq done 1`
    When the user runs `tq 1`
    Then the command prints the line `#1  -  Tue 24 Nov 09:00 (done)  stand-up`

  # Requirement: At most 1000 task IDs per task ID form

  Scenario: More than 1000 IDs refused by the ID form
    Given the user has added `tq add call`
    When the user runs `tq` with the 1001 IDs 1 to 1001, and then the same followed by `--due +1h`
    Then each prints an error saying at most 1000 task IDs can be given at once and exits with status 1
    And `tq list` prints exactly the line `#1  -  -  call`

  Scenario: Exactly 1000 IDs accepted by the ID form
    Given 1000 active tasks with IDs 1 to 1000
    When the user runs `tq` with the 1000 IDs 1 to 1000
    Then the command prints 1000 lines
    And the command exits with status 0
