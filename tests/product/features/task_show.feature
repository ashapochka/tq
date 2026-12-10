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

  Scenario: ID 0 is an unknown ID for the ID form
    When the user runs `tq 0`
    Then standard error is the line `tq: There is no task #0.`
    And the command exits with status 1

  Scenario: An ID with leading zeros is named without them by the ID form
    When the user runs `tq 007`
    Then standard error is the line `tq: There is no task #7.`
    And the command exits with status 1

  Scenario: A very long unknown ID refused by the ID form
    When the user runs `tq 99999999999999999999`
    Then standard error is the line `tq: There is no task #99999999999999999999.`
    And the command exits with status 1

  Scenario: An ID with leading zeros is named without them by the ID form with --due
    When the user runs `tq 007 --due +1h`
    Then standard error is the line `tq: There is no task #7.`
    And the command exits with status 1

  Scenario: An ID of thousands of digits is an unknown ID for the ID form
    Given the user has added `tq add first`
    When the user runs `tq` with the ID made of `1234567890` written 440 times (4400 digits)
    Then the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
    And `tq list` prints the line `#1  -  -  first`

  Scenario: An ID of thousands of digits is an unknown ID for the ID form with --due
    Given the user has added `tq add first`
    When the user runs `tq` with the ID made of `1234567890` written 440 times (4400 digits), followed by `--due +1h`
    Then the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
    And `tq list` prints the line `#1  -  -  first`

  Scenario: Several unknown IDs refused by the ID form
    When the user runs `tq 8 7 8`
    Then standard error is the line `tq: There is no task #8. There is no task #7.`
    And the command exits with status 1

  Scenario: Several unknown IDs refused by the ID form with --due
    When the user runs `tq 8 7 8 --due +1h`
    Then standard error is the line `tq: There is no task #8. There is no task #7.`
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

  Scenario: Short help for the task ID form
    Given the user has added `tq add buy milk`
    When the user runs `tq 1 -h`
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

  Scenario: A task in the bin past its due time is not shown overdue
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add stand-up --due today 09:00`
    And the user has run `tq rm 1`
    And the local time is now 10:00
    When the user runs `tq 1`
    Then the command prints the line `#1  -  Tue 24 Nov 09:00 (in the bin)  stand-up`

  Scenario: Shown tasks' titles line up
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`, then `tq add second --due today 09:00`, then `tq add third`
    And the user has run `tq done 1`, then `tq rm 1`
    When the user runs `tq 1 2 3`
    Then every title starts in the same column
    And no line ends with a space
    And the command exits with status 0

  # Requirement: A command name after the IDs gets a hint

  Scenario: Command name after the IDs hinted
    Given the user has added `tq add first`
    When the user runs `tq 1 done`
    Then standard error ends with the line `tq: error: argument ID: 'done' is not a task ID. Write the number, like 3 or #3.` followed by the line `tq: to run done on these tasks, write: tq done 1`
    And the command exits with status 2
    And `tq list` prints the line `#1  -  -  first`

  Scenario: Hint keeps the other words in their order
    When the user runs `tq 1 "#2" rm 3`
    Then the last line of standard error is `tq: to run rm on these tasks, write: tq rm 1 '#2' 3`
    And the command exits with status 2

  Scenario: Duplicate after one ID hinted
    When the user runs `tq 4 dup --due fri`
    Then the last line of standard error is `tq: to run dup on these tasks, write: tq dup 4 --due fri`
    And the command exits with status 2

  Scenario: Word that takes no task IDs gets no hint
    When the user runs each of `tq 1 list` and `tq 1 2 dup`
    Then the last line of standard error of each is the usage error naming the word, `tq: error: argument ID: 'list' is not a task ID. Write the number, like 3 or #3.` and `tq: error: argument ID: 'dup' is not a task ID. Write the number, like 3 or #3.`
    And each exits with status 2

  # Requirement: A hint's words are written for the shell

  Scenario: Hint quotes a word with an apostrophe for the shell
    When the user runs `tq 1 rm "don't"`
    Then the last line of standard error is `tq: to run rm on these tasks, write: tq rm 1 'don'"'"'t'`
    And the command exits with status 2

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

  Scenario: Repeated IDs count towards the limit for the ID form
    Given the user has added `tq add call`
    When the user runs `tq` with the ID 1 given 1001 times
    Then the command prints `tq: At most 1000 task IDs can be given at once; 1001 were given.` on standard error
    And the command exits with status 1

  # Requirement: Showing tasks does not wait for a writer

  Scenario: Showing a task while another program writes
    Given the user has added `tq add first`
    And another program holds a write lock on the task database, has marked task 1 done but not yet saved it, and keeps the lock for longer than five seconds
    When the user runs `tq 1` while the lock is still held
    Then the command prints the line `#1  -  -  first`
    And exits with status 0 before the lock is released
