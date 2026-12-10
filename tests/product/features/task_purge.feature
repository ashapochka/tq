Feature: Task purge
  A user erases tasks in the bin for good. Purge asks first, at a terminal,
  and an erased task no longer exists.

  Unless a scenario says otherwise, the local time is 08:00 on Tuesday
  2026-11-24 and the local time zone is UTC.

  # Requirement: Erase tasks from the bin for good

  Scenario: Purge after confirming
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq purge 1` at a terminal and answers `y`
    Then the command prints the line `#1  -  Tue 24 Nov 08:00  buy milk`
    And the command asks `Erase 1 task for good? [y/N]` on standard error
    And the command prints the line `erased #1  buy milk`
    And the command exits with status 0
    And `tq list --bin` prints `Nothing in the bin.`

  Scenario: Purge accepts yes in any letter case
    Given the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq purge 1` at a terminal and answers `Yes`
    Then the command prints the line `erased #1  buy milk`
    And `tq list --bin` prints `Nothing in the bin.`

  Scenario: Purge accepts yes with spaces around it
    Given the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq purge 1` at a terminal and answers `  yes  `
    Then the command prints the line `erased #1  buy milk`
    And `tq list --bin` prints `Nothing in the bin.`

  Scenario: Purge the whole bin
    Given the local date is Tuesday 24 November 2026
    And the user has added `tq add first`
    And the user has added `tq add second`
    And the user has added `tq add third`
    And the local time is now 08:00
    And the user has run `tq rm 1`
    And the local time is now 09:00
    And the user has run `tq rm 3`
    When the user runs `tq purge --all` at a terminal and answers `y`
    Then the command asks `Erase 2 tasks for good? [y/N]`
    And the command prints the line `erased #3  third` and then the line `erased #1  first`
    And `tq list --bin` prints `Nothing in the bin.`
    And `tq list` prints the line `#2  -  -  second`

  Scenario: A repeated ID is purged once
    Given the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq purge --yes 1 1`
    Then standard output holds exactly the line `erased #1  buy milk`
    And the command exits with status 0

  # Requirement: Purge keeps the order of its tasks

  Scenario: Purge lists the tasks in the order the IDs were given
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq rm 1 2`
    When the user runs `tq purge 2 1` at a terminal and answers `y`
    Then the command prints the line `#2  -  Tue 24 Nov 08:00  second` and then the line `#1  -  Tue 24 Nov 08:00  first`
    And the command prints the line `erased #2  second` and then the line `erased #1  first`

  Scenario: Purge erases in the order the IDs were given
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq rm 1 2`
    When the user runs `tq purge --yes 2 1`
    Then the command prints the line `erased #2  second` and then the line `erased #1  first`

  # Requirement: Purge with --yes erases without asking

  Scenario: Purge without asking
    Given the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq purge --yes 1`
    Then standard output holds exactly the line `erased #1  buy milk`
    And the command exits with status 0
    And `tq list --bin` prints `Nothing in the bin.`

  Scenario: Purge with the short form of yes
    Given the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq purge -y 1`
    Then standard output holds exactly the line `erased #1  buy milk`
    And `tq list --bin` prints `Nothing in the bin.`

  Scenario: Purge the whole bin without asking
    Given the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq rm 2`
    When the user runs `tq purge --yes --all`
    Then standard output holds exactly the line `erased #2  second`
    And `tq list` prints the line `#1  -  -  first`

  # Requirement: An erased task is gone for good

  Scenario: A purged task no longer exists
    Given the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    And the user has run `tq purge --yes 1`
    When the user runs `tq restore 1`
    Then the command prints `tq: There is no task #1.` and exits with status 1

  Scenario: A purged task's ID is not given again
    Given the user has added `tq add first`
    And the user has run `tq rm 1`
    And the user has run `tq purge --yes 1`
    When the user runs `tq add second`
    Then the command prints a line starting `added #2  second`

  # Requirement: Purge erases nothing unless the user agrees

  Scenario: Purge declined
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq purge 1` at a terminal and answers `n`
    Then the command prints `tq: Nothing erased.` and exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

  Scenario: An empty answer declines purge
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq purge 1` at a terminal and answers with an empty line
    Then the command prints `tq: Nothing erased.` and exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

  Scenario: End of input declines purge
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq purge 1` at a terminal and ends the input without answering
    Then the command prints `tq: Nothing erased.` and exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

  Scenario: Purge interrupted at the question
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq purge 1` at a terminal and presses Ctrl-C at the question
    Then the command exits with status 130
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

  # Requirement: Purge asks only at a terminal

  Scenario: Purge without a terminal refused
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq purge 1` with standard input that is not a terminal
    Then the command prints `tq: Nothing erased: purge asks before it erases, and standard input is not a terminal. Add --yes to erase without asking.` and exits with status 1
    And the command prints nothing on standard output
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

  Scenario: Unknown ID refused by purge before the terminal check
    When the user runs `tq purge 7` with standard input that is not a terminal
    Then the command prints `tq: There is no task #7.` and exits with status 1

  Scenario: Task not in the bin refused by purge before the terminal check
    Given the user has added `tq add buy milk`
    When the user runs `tq purge 1` with standard input that is not a terminal
    Then the command prints `tq: Task #1 is not in the bin; remove it first with: tq rm 1` and exits with status 1

  # Requirement: Purge erases only tasks in the bin

  Scenario: Purge of a task not in the bin refused
    Given the user has added `tq add buy milk`
    When the user runs `tq purge --yes 1`
    Then the command prints `tq: Task #1 is not in the bin; remove it first with: tq rm 1` and exits with status 1
    And `tq list` prints the line `#1  -  -  buy milk`

  Scenario: Several tasks not in the bin refused by purge
    Given the user has added `tq add first`, then `tq add second`
    When the user runs `tq purge --yes 2 1`
    Then the command prints `tq: Tasks #2 and #1 are not in the bin; remove them first with: tq rm 2 1` and exits with status 1
    And `tq list` prints the line `#1  -  -  first`

  Scenario: One task not in the bin changes nothing for purge
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq rm 1`
    When the user runs `tq purge --yes 1 2`
    Then the command prints an error saying task #2 is not in the bin and to remove it first, and exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

  Scenario: A task restored while purge asks is not erased
    Given the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq purge 1` at a terminal, `tq restore 1` runs in another terminal before the answer, and the user answers `y`
    Then the command prints `tq: Task #1 is not in the bin; remove it first with: tq rm 1` and exits with status 1
    And `tq list` prints the line `#1  -  -  buy milk`

  # Requirement: Purge of the whole bin erases only what it listed

  Scenario: A task restored while purge of the whole bin asks keeps the bin
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq rm 1 2`
    When the user runs `tq purge --all` at a terminal, `tq restore 1` runs in another terminal before the answer, and the user answers `y`
    Then the command prints `tq: Task #1 is not in the bin; remove it first with: tq rm 1` and exits with status 1
    And `tq list --bin` prints the line `#2  -  Tue 24 Nov 08:00  second`

  Scenario: A task erased while purge of the whole bin asks keeps the bin
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq rm 1 2`
    When the user runs `tq purge --all` at a terminal, `tq purge --yes 1` runs in another terminal before the answer, and the user answers `y`
    Then the command prints `tq: There is no task #1.` and exits with status 1
    And `tq list --bin` prints the line `#2  -  Tue 24 Nov 08:00  second`

  Scenario: A task removed while purge of the whole bin asks is kept
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has added `tq add second`
    And the user has run `tq rm 1`
    When the user runs `tq purge --all` at a terminal, `tq rm 2` runs in another terminal before the answer, and the user answers `y`
    Then the command prints the line `erased #1  first` and exits with status 0
    And `tq list --bin` prints the line `#2  -  Tue 24 Nov 08:00  second`

  Scenario: Purge of an empty bin
    Given the user has added `tq add buy milk`
    When the user runs `tq purge --all` at a terminal
    Then the command prints `Nothing in the bin.` and exits with status 0
    And the command asks nothing
    And `tq list` prints the line `#1  -  -  buy milk`

  Scenario: Purge of an empty bin without a terminal
    When the user runs `tq purge --all` with standard input that is not a terminal
    Then the command prints `Nothing in the bin.` and exits with status 0

  # Requirement: Refuse unknown task IDs and bad command lines for purge

  Scenario: Unknown ID refused by purge
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq purge --yes 1 7`
    Then the command prints an error saying there is no task #7 and exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

  Scenario: A very long ID is an unknown ID for purge
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq purge --yes 1 99999999999999999999`
    Then the command prints an error saying there is no task #99999999999999999999 and exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

  Scenario: An ID with leading zeros is named without them by purge
    When the user runs `tq purge --yes 007`
    Then the command prints `tq: There is no task #7.` and exits with status 1

  Scenario: ID 0 is an unknown ID for purge
    When the user runs `tq purge --yes 0`
    Then the command prints `tq: There is no task #0.` and exits with status 1

  Scenario: An ID of thousands of digits is an unknown ID for purge
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq purge --yes` with the ID made of `1234567890` written 440 times (4400 digits)
    Then the command prints `tq: There is no task #` followed by those 4400 digits and `.`, and exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

  Scenario: Text that is not an ID refused by purge
    When the user runs `tq purge --yes milk`
    Then the command prints the usage error `tq purge: error: argument ID: 'milk' is not a task ID. Write the number, like 3 or #3.` and exits with status 2

  Scenario: No ID given to purge
    When the user runs `tq purge --yes`
    Then the command prints the usage error `tq purge: error: give task IDs, or --all for every task in the bin` and exits with status 2

  Scenario: Abbreviated option refused by purge
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq purge --ye 1`
    Then the command prints the usage error `tq purge: error: unrecognized arguments: --ye` and exits with status 2
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

  Scenario: IDs and all together refused by purge
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    When the user runs `tq purge --yes --all 1`
    Then the command prints the usage error `tq purge: error: give task IDs or --all, not both` and exits with status 2
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  buy milk`

  # Requirement: At most 1000 task IDs per purge command

  Scenario: More than 1000 IDs refused by purge
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq purge --yes` with the 1001 IDs 1 to 1001
    Then the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

  Scenario: Exactly 1000 IDs accepted by purge
    Given 1000 tasks in the bin with IDs 1 to 1000
    When the user runs `tq purge --yes` with the 1000 IDs 1 to 1000
    Then the command exits with status 0
    And `tq list --bin` prints `Nothing in the bin.`

  Scenario: Repeated IDs count towards the limit for purge
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq purge --yes` with the ID 1 given 1001 times
    Then the command prints an error saying at most 1000 task IDs can be given at once and exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

  # Requirement: One error names every unknown ID, before tasks not in the bin

  Scenario: Several unknown IDs refused by purge
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first`
    And the user has run `tq rm 1`
    When the user runs `tq purge --yes 8 7 8`
    Then standard error is the line `tq: There is no task #8. There is no task #7.`
    And the command exits with status 1
    And `tq list --bin` prints the line `#1  -  Tue 24 Nov 08:00  first`

  Scenario: Unknown ID refused by purge before a task not in the bin
    Given the user has added `tq add first`
    When the user runs `tq purge --yes 1 7`
    Then standard error is the line `tq: There is no task #7.`
    And the command exits with status 1

  # Requirement: Purge lists its tasks without waiting for a writer

  Scenario: Purge asks while another program writes
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    And another program holds a write lock on the task database and keeps it for longer than five seconds
    When the user runs `tq purge 1` at a terminal while the lock is still held, and answers `n`
    Then standard error starts with the line `#1  -  Tue 24 Nov 08:00  buy milk` and ends with the line `tq: Nothing erased.`
    And the command exits with status 1 before the lock is released

  Scenario: Purge agreed while another program writes waits for the lock
    Given the user has added `tq add buy milk`
    And the user has run `tq rm 1`
    And another program holds a write lock on the task database and keeps it for longer than five seconds
    When the user runs `tq purge 1` at a terminal while the lock is still held, and answers `y`
    Then standard error ends with one line starting `tq: ` that names the file, says the task database is busy, and asks the user to try again
    And the command exits with status 1
    And after the lock is released, `tq list --bin` still shows task 1 "buy milk"

  Scenario: Purge refuses an unknown ID while another program writes
    Given the user has added `tq add buy milk`
    And another program holds a write lock on the task database and keeps it for longer than five seconds
    When the user runs `tq purge --yes 7` while the lock is still held
    Then standard error is the line `tq: There is no task #7.`
    And the command exits with status 1 before the lock is released

  Scenario: Purge refuses a task not in the bin while another program writes
    Given the user has added `tq add buy milk`
    And another program holds a write lock on the task database and keeps it for longer than five seconds
    When the user runs `tq purge --yes 1` while the lock is still held
    Then standard error is the line `tq: Task #1 is not in the bin; remove it first with: tq rm 1`
    And the command exits with status 1 before the lock is released

  Scenario: Purge of an empty bin while another program writes
    Given the user has added `tq add buy milk`
    And another program holds a write lock on the task database and keeps it for longer than five seconds
    When the user runs `tq purge --all` while the lock is still held
    Then standard output is the line `Nothing in the bin.`
    And the command exits with status 0 before the lock is released
