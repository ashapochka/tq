Feature: Task priority
  A user says how important a task is at the moment they add it, with one
  short option, and the priority stays with the task.

  Unless a scenario says otherwise, the local time is 08:00 on Tuesday
  2026-11-24 and the local time zone is UTC.

  # Requirement: Set a priority when adding a task

  Scenario: Priority given by name
    When the user runs `tq add call dentist --priority high`
    Then a task titled "call dentist" is created with high priority

  Scenario: Priority given by letter
    When the user runs `tq add call dentist -p L`
    Then the task is created with low priority

  Scenario: Priority given by number
    When the user runs `tq add call dentist -p 1`
    Then the task is created with high priority

  Scenario: Priority name in mixed case
    When the user runs `tq add call dentist -p Medium`
    Then the task is created with medium priority

  # Requirement: Default priority is medium

  Scenario: No priority option
    When the user runs `tq add buy milk`
    Then the task is created with medium priority

  # Requirement: Reject an invalid priority

  Scenario: Unknown priority name
    When the user runs `tq add call dentist -p urgent`
    Then no task is created
    And the command prints the error `tq: Unknown priority 'urgent'. Use high, medium or low (or h, m, l, or 1, 2, 3).` and exits with status 1

  Scenario: Priority number out of range
    When the user runs `tq add call dentist -p 4`
    Then no task is created
    And the command prints the error `tq: Unknown priority '4'. Use high, medium or low (or h, m, l, or 1, 2, 3).` and exits with status 1

  Scenario: Unknown priority with an apostrophe quoted like any other
    When the user runs `tq add call dentist -p "don't"`
    Then no task is created
    And the command prints the error `tq: Unknown priority 'don't'. Use high, medium or low (or h, m, l, or 1, 2, 3).` and exits with status 1

  Scenario: Priority option without a value
    When the user runs `tq add call dentist -p`
    Then no task is created
    And the command prints a usage error whose last line is `tq add: for a priority, write -p high (with a space).`
    And the command exits with status 2

  Scenario: Dash word after the priority option
    When the user runs each of `tq add call -p -hot` and `tq add call --priority -hot`
    Then each prints a usage error whose last line is `tq add: for a priority, write -p high (with a space).`
    And each exits with status 2
    And `tq list` prints `No tasks.`

  Scenario: Priority number with a leading zero
    When the user runs `tq add call -p 01`
    Then the command prints the line `added #1  call  [high]`

  Scenario: Zero priority refused
    When the user runs `tq add call -p 00`
    Then the command prints an error listing the accepted priority values and exits with status 1
    And `tq list` prints `No tasks.`

  # Requirement: Priority may be combined with other options in any order

  Scenario: Priority before the title
    When the user runs `tq add -p h call dentist`
    Then a task titled "call dentist" is created with high priority

  Scenario: Priority and due time together
    When the user runs `tq add call dentist -p high --due +2h`
    Then the task is created with high priority and a due time two hours from now

  # Requirement: Confirmation shows a non-default priority

  Scenario: High priority shown
    When the user runs `tq add call dentist -p high`
    Then the confirmation line contains `[high]`

  Scenario: Medium priority not shown
    When the user runs `tq add buy milk`
    Then the confirmation line shows the new task's ID and the title `buy milk`
    And the confirmation line contains none of `[high]`, `[medium]` and `[low]`

  # Requirement: A repeated priority option keeps the last value

  Scenario: Second priority option wins
    Given no task has been added yet
    When the user runs `tq add report -p high -p low`
    Then a task titled "report" is created with the priority low
    And the command prints the line `added #1  report  [low]`

  Scenario: Invalid first priority option is not checked
    Given no task has been added yet
    When the user runs `tq add report -p urgent -p high`
    Then the command prints the line `added #1  report  [high]`

  # Requirement: Existing data survives the upgrade

  Scenario: Database from before priorities
    Given a task database created before priorities existed that contains two tasks
    When the user runs `tq add call dentist -p high`
    Then the two earlier tasks are still stored, each with medium priority
    And the new task is stored with high priority

  Scenario: Upgrade interrupted
    Given a task database created before priorities existed that contains two tasks
    When `tq add call dentist -p high` is interrupted while it opens that database for the first time
    And the user runs `tq add buy milk`
    Then `tq list` shows the two earlier tasks and `buy milk`, each with priority `-`
