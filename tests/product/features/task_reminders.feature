Feature: Task reminders
  A user is reminded of each task once, when its due time comes: by `tq watch` in a
  terminal pane, by a quick check at a shell prompt, and optionally by a Windows
  notification.

  Unless a scenario says otherwise, the local time zone is UTC.

  # Requirement: Watch reminds each task when it comes due

  Scenario: Watch reminds a task when it comes due
    Given the local date is Tuesday 24 November 2026
    And the local time is now 16:59:50
    And the user has added `tq add call mom --due today 17:00`
    When the user runs `tq watch` for 40 seconds and then presses Ctrl-C
    Then standard output holds exactly the line `due #1  call mom  (Tue 24 Nov 17:00)`
    And the command exits with status 0

  Scenario: Watch reminds a task added while it runs
    Given the local date is Tuesday 24 November 2026
    And the local time is now 16:59:00
    And the user will run `tq add call mom --due today 17:00` in another terminal at 16:59:30
    When the user runs `tq watch` for 2 minutes and then presses Ctrl-C
    Then standard output holds exactly the line `due #1  call mom  (Tue 24 Nov 17:00)`
    And the command exits with status 0

  Scenario: Watch does not remind a task done before it came due
    Given the local date is Tuesday 24 November 2026
    And the local time is now 16:59:00
    And the user has added `tq add call mom --due today 17:00`, then `tq add pay rent --due today 17:00`
    And the user will run `tq done 1` in another terminal at 16:59:30
    When the user runs `tq watch` for 2 minutes and then presses Ctrl-C
    Then standard output holds exactly the line `due #2  pay rent  (Tue 24 Nov 17:00)`
    And the command exits with status 0

  Scenario: Watch says how to stop it
    When the user runs `tq watch` for 1 minute and then presses Ctrl-C
    Then standard error holds the line `Watching for due tasks every 30 seconds. Press Ctrl-C to stop.`
    And the command exits with status 0

  # Requirement: A reminder names the task and its due time

  Scenario: A reminder shows a priority that is not medium
    Given the local date is Tuesday 24 November 2026
    And the local time is now 16:59:50
    And the user has added `tq add pay rent -p high --due today 17:00`, then `tq add water plants -p low --due today 17:00`
    When the user runs `tq watch` for 1 minute and then presses Ctrl-C
    Then the command prints the line `due #1  pay rent  [high]  (Tue 24 Nov 17:00)` and then the line `due #2  water plants  [low]  (Tue 24 Nov 17:00)`

  # Requirement: Each task is reminded once

  Scenario: A reminded task is not reminded again
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`
    And the local time is now 10:00
    And the user has run `tq watch --once`
    When the user runs `tq watch --once`
    Then standard output is empty
    And the command exits with status 0
    And the first `tq watch --once` printed the line `due #1  call mom  (Tue 24 Nov 09:00)`

  Scenario: Overdue tasks are reminded at the first check, earliest first
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 10:00`, then `tq add pay rent --due today 09:00`
    And the local time is now 11:00
    When the user runs `tq watch --once`
    Then the command prints the line `due #2  pay rent  (Tue 24 Nov 09:00)` and then the line `due #1  call mom  (Tue 24 Nov 10:00)`

  Scenario: Tasks due at the same time are reminded lowest ID first
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`, then `tq add pay rent --due today 09:00`
    And the local time is now 10:00
    When the user runs `tq watch --once`
    Then the command prints the line `due #1  call mom  (Tue 24 Nov 09:00)` and then the line `due #2  pay rent  (Tue 24 Nov 09:00)`

  Scenario: Two checks at the same time remind a task once
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`
    And the local time is now 10:00
    When two `tq watch --once` commands start before either has finished
    Then the task's `due` line appears in the output of exactly one of them
    And both commands exit with status 0

  Scenario: Reminded at exactly its due time
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`
    And the local time is now 09:00
    When the user runs `tq watch --once`
    Then the command prints the line `due #1  call mom  (Tue 24 Nov 09:00)`
    And the command exits with status 0

  # Requirement: A rescheduled task is reminded at its new due time

  Scenario: A rescheduled task is reminded again
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`
    And the local time is now 10:00
    And the user has run `tq watch --once`, then `tq 1 --due today 11:00`
    And the local time is now 11:30
    When the user runs `tq watch --once`
    Then the command prints the line `due #1  call mom  (Tue 24 Nov 11:00)`
    And the first `tq watch --once` printed the line `due #1  call mom  (Tue 24 Nov 09:00)`

  Scenario: A rescheduled task is not reminded before its new due time
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`
    And the user has run `tq 1 --due today 11:00`
    And the local time is now 10:00
    When the user runs `tq watch --once`
    Then standard output is empty
    And the command exits with status 0
    And `tq list` prints the line `#1  -  Tue 24 Nov 11:00  call mom`

  Scenario: A task whose due time was removed is not reminded
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due 09:00`
    And the local time is now 10:00
    And the user has run `tq 1 --due none`
    When the user runs `tq watch --once`
    Then standard output is empty
    And the command exits with status 0
    And `tq list` prints the line `#1  -  -  call mom`

  # Requirement: Only active tasks with a due time are reminded

  Scenario: A task undone after its reminder is not reminded again
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`, then `tq add pay rent --due today 09:30`
    And the local time is now 10:00
    And the user has run `tq watch --once`
    And the user has run `tq done 1` and `tq undo 1`
    And the user has run `tq rm 2` and `tq restore 2`
    When the user runs `tq watch --once`
    Then standard output is empty
    And the command exits with status 0
    And `tq list` prints the line `#1  -  Tue 24 Nov 09:00 (overdue)  call mom`

  Scenario: Done, removed and undated tasks are not reminded
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add first --due today 09:00`, then `tq add second --due today 09:00`, then `tq add third`, then `tq add fourth --due today 09:00`
    And the user has run `tq done 1` and `tq rm 2`
    And the local time is now 10:00
    When the user runs `tq watch --once`
    Then standard output holds exactly the line `due #4  fourth  (Tue 24 Nov 09:00)`

  Scenario: A task restored after its due time is reminded
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`
    And the user has run `tq rm 1`
    And the local time is now 10:00
    And the user has run `tq watch --once`
    And the user has run `tq restore 1`
    When the user runs `tq watch --once`
    Then standard output holds exactly the line `due #1  call mom  (Tue 24 Nov 09:00)`

  # Requirement: One quick check for a shell prompt

  Scenario: A quick check with nothing due prints nothing
    Given the user has added `tq add call mom`
    When the user runs `tq watch --once`
    Then standard output is empty
    And standard error is empty
    And the command exits with status 0

  Scenario: A quick check creates no database
    Given the data location does not exist yet
    When the user runs `tq watch --once`
    Then the command exits with status 0
    And standard output is empty
    And standard error is empty
    And the data location still does not exist

  Scenario: A quick check creates no task database in an existing data location
    Given the data location exists and holds no task database
    When the user runs `tq watch --once`
    Then the command exits with status 0
    And standard output and standard error are empty
    And the data location still holds no task database

  Scenario: A quick check on a busy database does not wait
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`
    And the local time is now 10:00
    And another program holds a write lock on the task database
    When the user runs `tq watch --once`
    Then standard output is empty
    And the command exits with status 0 within one second
    And after the lock is released, `tq watch --once` prints the line `due #1  call mom  (Tue 24 Nov 09:00)`

  # Requirement: Watch skips a check while the database is busy

  Scenario: Watch reminds after the database was busy
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`
    And the local time is now 08:59:50
    And another program will hold a write lock on the task database from 09:00:00 to 09:00:40
    When the user runs `tq watch` for 2 minutes and then presses Ctrl-C
    Then standard output holds exactly the line `due #1  call mom  (Tue 24 Nov 09:00)`
    And standard error holds the line `Watching for due tasks every 30 seconds. Press Ctrl-C to stop.` and no other text
    And the command exits with status 0

  # Requirement: Watch can show a Windows notification

  Scenario: Watch shows a Windows notification for a due task
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`
    And the local time is now 10:00
    And Windows PowerShell can show notifications
    When the user runs `tq watch --once --toast`
    Then a Windows notification is shown with the title `tq: 1 task due` and the text `#1  call mom`
    And the command prints the line `due #1  call mom  (Tue 24 Nov 09:00)`
    And the command exits with status 0

  Scenario: One notification names every task of a check
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 10:00`, then `tq add pay rent --due today 09:00`
    And the local time is now 11:00
    And Windows PowerShell can show notifications
    When the user runs `tq watch --once --toast`
    Then exactly one Windows notification is shown, with the title `tq: 2 tasks due` and the text lines `#2  pay rent` and `#1  call mom`

  Scenario: A title reaches the notification as written
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add 'it'"'"'s "$(date)" & <b>' --due today 09:00`
    And the local time is now 10:00
    And Windows PowerShell can show notifications
    When the user runs `tq watch --once --toast`
    Then a Windows notification is shown with the text `#1  it's "$(date)" & <b>`

  Scenario: No notification when nothing is due
    Given the user has added `tq add call mom`
    And Windows PowerShell can show notifications
    When the user runs `tq watch --once --toast`
    Then no Windows notification is shown
    And the command exits with status 0

  # Requirement: Watch goes on when a notification fails

  Scenario: Watch goes on when a notification cannot be shown
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`, then `tq add pay rent --due today 10:00`
    And `powershell.exe` cannot be found
    And the local time is now 09:30
    When the user runs `tq watch --toast` for 1 hour and then presses Ctrl-C
    Then standard output holds the line `due #1  call mom  (Tue 24 Nov 09:00)` and then the line `due #2  pay rent  (Tue 24 Nov 10:00)`
    And standard error holds the line `tq watch: could not show a Windows notification (powershell.exe was not found); reminders still print here.` exactly once
    And the command exits with status 0

  Scenario: A quick check says when PowerShell fails
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`
    And the local time is now 10:00
    And Windows PowerShell ends with status 1 when it is asked to show a notification
    When the user runs `tq watch --once --toast`
    Then the command prints the line `due #1  call mom  (Tue 24 Nov 09:00)`
    And standard error holds exactly the line `tq watch: could not show a Windows notification (powershell.exe ended with status 1); reminders still print here.`
    And the command exits with status 0

  # Requirement: A watch cut off by a closed pipe has counted its reminders

  Scenario: Reader of watch output goes away
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`
    And the local time is now 10:00
    When the user runs `tq watch --once` and the program reading its output has already closed the pipe
    Then nothing is written to standard error
    And the command exits with status 141
    And a second `tq watch --once` exits with status 0 and prints nothing

  Scenario: Reader goes away from a check of two tasks
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`
    And the user has added `tq add pay rent --due today 09:00`
    And the local time is now 10:00
    When the user runs `tq watch --once` and the program reading its output has already closed the pipe
    Then the command exits with status 141
    And a second `tq watch --once` exits with status 0 and prints nothing

  Scenario: Reader of a running watch goes away
    Given the local date is Tuesday 24 November 2026
    And the local time is now 08:00
    And the user has added `tq add call mom --due today 09:00`
    And the user has added `tq add pay rent --due today 09:01`
    And the local time is now 08:59
    When the user runs `tq watch` and the program reading its output closes the pipe after the first reminder line
    Then the command exits with status 141 at the 09:01 check, its next reminder
    And standard error holds only the line `Watching for due tasks every 30 seconds. Press Ctrl-C to stop.`
    And a second `tq watch --once` exits with status 0 and prints nothing

  # Requirement: Watch's command line

  Scenario: Watch takes no other words
    When the user runs `tq watch 3`
    Then standard error starts with `usage: tq watch`
    And the command exits with status 2

  Scenario: Watch refuses an abbreviated option
    When the user runs `tq watch --onc`
    Then standard error ends with the line `tq watch: error: unrecognized arguments: --onc`
    And the command exits with status 2
    And standard output is empty

  Scenario: Watch help names its options
    When the user runs `tq watch --help`
    Then the options it lists include `--once` and `--toast`
    And the command exits with status 0

  Scenario: Watch reports a database it cannot use
    Given the task database file holds text that is not a database
    When the user runs `tq watch --once`
    Then the command prints one line starting `tq: ` that names the file, says it is not a tq task database, and suggests moving it aside to start a new one
    And the command exits with status 1
    And the file's content is unchanged

  Scenario: Watch reports a damaged database before it starts
    Given the task database holds 200 tasks
    And the beginning of the file is intact, but the part of the file that holds the tasks is overwritten with other bytes, so that `tq list` must read the damaged part
    When the user runs `tq watch` for 1 minute and then presses Ctrl-C
    Then standard error is one line, starting `tq: The task database `
    And the command exits with status 1
