Feature: Reschedule tasks
  A user who gives task IDs and --due gives those tasks a new due time, or removes it.

  # Requirement: Reschedule tasks with --due

  Scenario: Reschedule a task
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call dentist --due today 09:00`
    When the user runs `tq 1 --due tomorrow 10:00`
    Then the command prints the line `rescheduled #1  call dentist  (due Wed 25 Nov 10:00)`
    And the command exits with status 0
    And `tq list` prints the line `#1  -  Wed 25 Nov 10:00  call dentist`

  Scenario: Reschedule several tasks at once
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`, then `tq add second -p high`
    When the user runs `tq 1 2 1 --due +2h`
    Then standard output is the line `rescheduled #1  first  (due Tue 24 Nov 10:00)` followed by the line `rescheduled #2  second  [high]  (due Tue 24 Nov 10:00)`

  Scenario: Due option without a value refused by the ID form
    Given the user has added `tq add call`
    When the user runs `tq 1 --due`
    Then the command prints a usage error and exits with status 2
    And `tq list` prints exactly the line `#1  -  -  call`

  # Requirement: A new due time is read as add reads it

  Scenario: Remove a due time
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call --due today 09:00`
    When the user runs `tq 1 --due None`
    Then the command prints the line `rescheduled #1  call  (no due time)`
    And `tq list` prints the line `#1  -  -  call`

  Scenario: A repeated due option keeps the last value in the ID form
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call`
    When the user runs `tq 1 --due blah --due +1h`
    Then the command prints the line `rescheduled #1  call  (due Tue 24 Nov 09:00)`

  Scenario: Reschedule to a time that has passed refused
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call --due today 09:00`
    When the user runs `tq 1 --due "2020-01-01 09:00"`
    Then the command prints an error saying the due time is in the past and exits with status 1
    And `tq list` prints the line `#1  -  Tue 24 Nov 09:00  call`

  Scenario: Reschedule to an unrecognized time refused
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call --due today 09:00`
    When the user runs `tq 1 --due blah`
    Then the command prints an error listing the accepted forms and exits with status 1
    And `tq list` prints the line `#1  -  Tue 24 Nov 09:00  call`

  Scenario: Reschedule to a day whose default time has passed
    Given the local date is Tuesday 24 November 2026
    And the local time is now 10:00
    And the user has added `tq add first`, then `tq add second`
    When the user runs `tq "#2" 02 01 --due today`
    Then standard error is the line `tq: Today at 09:00 has already passed. Give a time, for example: tq 2 2 1 --due today 17:00.`
    And the command exits with status 1

  # Requirement: Rescheduling gives no title advice for words after a due time

  Scenario: Reschedule to a due time followed by other words
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call --due today 09:00`
    When the user runs `tq 1 --due fri 5pm call`
    Then the command prints an error listing the accepted forms that ends with `Only 'fri 5pm' reads as a due time.`
    And the command exits with status 1
    And `tq list` prints the line `#1  -  Tue 24 Nov 09:00  call`

  # Requirement: Only active tasks are rescheduled

  Scenario: Reschedule of a done task refused
    Given the user has added `tq add first`, then `tq add second`
    And the user has run `tq done 2`
    When the user runs `tq 1 2 --due +1h`
    Then standard error is the line `tq: Task #2 is done; put it back on the list first with: tq undo 2`
    And the command exits with status 1
    And `tq list` prints exactly the line `#1  -  -  first`

  Scenario: Reschedule of several done tasks refused
    Given the user has added `tq add first`, then `tq add second`, then `tq add third`
    And the user has run `tq done 1 2 3`
    When the user runs `tq 3 1 2 --due +1h`
    Then standard error is the line `tq: Tasks #3, #1 and #2 are done; put them back on the list first with: tq undo 3 1 2`
    And the command exits with status 1

  Scenario: Reschedule of a task in the bin refused
    Given the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq 1 --due +1h`
    Then standard error is the line `tq: Task #1 is in the bin; restore it first with: tq restore 1`
    And the command exits with status 1
    And `tq list --bin` prints a line starting `#1`

  Scenario: Unknown ID refused by reschedule before a done task
    Given the user has added `tq add first`, then `tq add second`
    And the user has run `tq done 2`
    When the user runs `tq 1 7 2 --due +1h`
    Then standard error is the line `tq: There is no task #7.`
    And the command exits with status 1
    And `tq list` prints exactly the line `#1  -  -  first`

  Scenario: Task in the bin refused by reschedule before a done task
    Given the user has added `tq add first`, then `tq add second`
    And the user has run `tq rm 1`
    And the user has run `tq done 2`
    When the user runs `tq 2 1 --due +1h`
    Then standard error is the line `tq: Task #1 is in the bin; restore it first with: tq restore 1`
    And the command exits with status 1
    And `tq list` prints `No tasks.`
    And `tq list --bin` prints a line starting `#1`

  Scenario: Unknown ID refused by reschedule before a task in the bin
    Given the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq 1 7 --due +1h`
    Then standard error is the line `tq: There is no task #7.`
    And the command exits with status 1
    And `tq list --bin` prints a line starting `#1`
