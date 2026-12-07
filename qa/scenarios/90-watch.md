# Watch: reminders, the quick check and the command line

Scenarios for `tq watch` (the loop), `tq watch --once` (one check for a shell prompt) and the
command's options. The reminder scenarios use due times a minute ahead (`--due +1m`) and move
the clock past them with `@advance` (ADR-28), so they take about a second each. QA-127 alone
waits on the real clock: its point is the loop's 30-second rhythm with real sleeps, so it is in
the slow set (tag `real-clock`). It waits with a `@lock` on `tq when` (the next command starts
only once the lock is released; the runner caps a single command at 60 seconds), timed so that
every due task is reminded by a check before the run ends: a due time is at most 60 seconds
after the last add, and the checks come every 30 seconds. The Windows notification (`--toast`)
is checked only through `@fake-powershell`, whose `~` lines show its title and text; the real
`powershell.exe` would show a real notification each run.

## QA-118 Watch help names its options [watch, args]
- origin: R-24, specs task-reminders (`tq watch --help` lists `--once` and `--toast`), program-help
$ tq watch --help
usage: tq watch [-h] [--once] [--toast]
...
  --once      <ANY>
  --toast     <ANY>
[exit 0]

## QA-119 Watch refuses words it does not know, abbreviations included [watch, args, errors]
- origin: R-24, specs task-reminders (watch accepts only `--once`, `--toast` and `--help`; any other word is a usage error with status 2); the abbreviation rule of D-06 and task-list
$ tq watch 3
! usage: tq watch [-h] [--once] [--toast]
! tq watch: error: unrecognized arguments: 3
[exit 2]
$ tq watch --onc
! usage: tq watch [-h] [--once] [--toast]
! tq watch: error: unrecognized arguments: --onc
[exit 2]

## QA-120 A quick check with nothing due prints nothing [watch, due]
- origin: R-24, specs task-reminders (one quick check; prints nothing and no standard error when nothing is due)
$ tq add call mom
added #1  call mom
$ tq watch --once
$ tq list
#1  -  -  call mom

## QA-121 A quick check with no database yet prints nothing [watch, storage]
- origin: R-24, specs task-reminders (a quick check creates no database; exits 0 and prints nothing)
$ tq watch --once
$ tq list
No tasks.

## QA-122 A quick check reports a file that is not a task database [watch, storage, errors]
- origin: R-24, specs task-reminders (watch reports a database it cannot use, as every command does, with status 1); failure-reporting (file is not a task database)
@db corrupt
$ tq watch --once
! tq: <ANY>tq.db is not a tq task database.<ANY>
[exit 1]

## QA-123 A quick check on a newer database reports it [watch, storage, errors]
- origin: R-24, specs task-reminders (a database watch cannot use, other than a busy one, is reported as every command reports it, with status 1); failure-reporting (requirement "A database from a newer tq is refused naming its file", the quick check). D-12, fixed in add-task-notifications: the check exited 0 and printed nothing; expectation tightened in R-25 to the exact line
@db newer
$ tq watch --once
! tq: The task database <ANY>tq.db was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.
[exit 1]

## QA-124 The watch loop reports a newer database by name [watch, storage, errors]
- origin: R-24, specs task-reminders (as every command reports it, naming the file); failure-reporting (the exact line). D-11, verified in R-25
@db newer
$ tq watch
! tq: The task database <ANY>tq.db was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.
[exit 1]

## QA-125 A quick check under /mnt gives one error line [watch, storage, errors]
- origin: R-24, specs failure-reporting (a storage failure is one line starting `tq: `, exit status 1 since close-spec-review-findings-3; the busy check is the only exception)
@data-under-mnt
$ tq watch --once
! tq: <ANY>/mnt<ANY>
[exit 1]

## QA-126 Ctrl-C stops the watch loop with status 0 [watch, args]
- origin: R-24, specs task-reminders (watch runs until Ctrl-C, which stops it with status 0; the start line on standard error)
@signal INT 1
$ tq watch
! Watching for due tasks every 30 seconds. Press Ctrl-C to stop.
! <BLANK>
[exit 0]

## QA-127 The watch loop reminds each due task once, in due order [watch, due, real-clock]
- origin: R-24, specs task-reminders (checks at start and every 30 seconds; a reminder line per task that has come due; `[high]` and `[low]` after the title; done, removed and undated tasks are not reminded; each task once, earliest due first, lowest ID first for equal times). Waits 30 seconds with a `@lock` on `tq when`, so the start check finds the first tasks due and the check 30 seconds later the rest; then runs 45 seconds
$ tq add call mom --due +1m
added #1  call mom  (due <TIME>)
$ tq add pay rent -p high --due +1m
added #2  pay rent  [high]  (due <TIME>)
$ tq add water plants -p low --due +1m
added #3  water plants  [low]  (due <TIME>)
$ tq add tidy desk --due +1m
added #4  tidy desk  (due <TIME>)
$ tq done 4
done #4  tidy desk
$ tq add shred --due +1m
added #5  shred  (due <TIME>)
$ tq rm 5
removed #5  shred  (restore with: tq restore 5)
$ tq add plain task
added #6  plain task
@lock 30
$ tq when 2099-01-01 09:00
Thu 1 Jan 2099 09:00
@signal INT 45
$ tq watch
! Watching for due tasks every 30 seconds. Press Ctrl-C to stop.
! <BLANK>
due #1  call mom  (<TIME>)
due #2  pay rent  [high]  (<TIME>)
due #3  water plants  [low]  (<TIME>)
[exit 0]
$ tq watch --once
$ tq list --done
#4  -  <TIME>  tidy desk

## QA-128 A quick check waits out a busy database, then reminds each task once [watch, due, storage]
- origin: R-24, specs task-reminders (a quick check on a busy database prints nothing, exits 0 within a second; the task is reminded by a later check; a reminded task is not reminded again after done, undo, rm or restore; a restored task that came due in the bin is reminded). Moves the clock 62 seconds ahead (`@advance`); the busy database is a real 4-second lock
$ tq add call mom --due +1m
added #1  call mom  (due <TIME>)
$ tq add pay rent -p high --due +1m
added #2  pay rent  [high]  (due <TIME>)
$ tq add water plants -p low --due +1m
added #3  water plants  [low]  (due <TIME>)
$ tq add shred --due +1m
added #4  shred  (due <TIME>)
$ tq rm 4
removed #4  shred  (restore with: tq restore 4)
@advance 62
@lock 4
@signal INT 1
$ tq watch --once
$ tq watch --once
due #1  call mom  (<TIME>)
due #2  pay rent  [high]  (<TIME>)
due #3  water plants  [low]  (<TIME>)
$ tq watch --once
$ tq done 1
done #1  call mom
$ tq undo 1
undone #1  call mom
$ tq watch --once
$ tq rm 2
removed #2  pay rent  (restore with: tq restore 2)
$ tq restore 2
restored #2  pay rent
$ tq watch --once
$ tq restore 4
restored #4  shred
$ tq watch --once
due #4  shred  (<TIME>)

## QA-129 A quick check whose output is closed stops quietly, and its reminders count as given [watch, errors]
- origin: R-24, specs failure-reporting (a watch cut off by a closed pipe exits 141 with nothing on standard error and counts its reminders as given; a second check prints nothing). Moves the clock 62 seconds ahead (`@advance`)
$ tq add call mom --due +1m
added #1  call mom  (due <TIME>)
$ tq add pay rent --due +1m
added #2  pay rent  (due <TIME>)
@advance 62
@stdout-closed
$ tq watch --once
[exit 141]
$ tq watch --once
$ tq list --done
No done tasks.

## QA-130 A quick check with --toast and nothing due shows no notification [watch, errors]
- origin: R-24, specs task-reminders (no Windows notification when nothing is due; `--once` and `--toast` may be combined). Safe in the pack: with nothing due, `powershell.exe` is never started
$ tq add call mom
added #1  call mom
$ tq watch --once --toast
$ tq watch --toast --once
$ tq list
#1  -  -  call mom

## QA-146 The watch loop on a folder where the database file should be refuses at start [watch, storage, errors]
- origin: R-25, specs failure-reporting (requirement "A folder in place of the task database is reported", every command that uses the database, watch included). A loop that did not refuse would run until the runner's time limit, so a timeout is a failure
@db directory
$ tq watch
! tq: <ANY>tq.db is a folder, not a tq task database. It has not been changed; move it aside to start a new one.
[exit 1]

## QA-147 The watch loop on a text file that is not a database refuses at start [watch, storage, errors]
- origin: R-25, specs failure-reporting (requirement "File is not a task database") and task-reminders (a database watch cannot use is reported as every command reports it, with status 1)
@db corrupt
$ tq watch
! tq: <ANY>tq.db is not a tq task database. It has not been changed; move it aside to start a new one.
[exit 1]

## QA-148 The watch loop under /mnt refuses at start [watch, storage, errors]
- origin: R-25, specs failure-reporting (requirement "A data location under /mnt is refused": `watch` included); B-85
@data-under-mnt
$ tq watch
! tq: The data location <ANY>/tq is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]

## QA-174 A quick check with --toast prints the due tasks, and its notification succeeds [watch, due]
- origin: R-30, specs task-reminders (watch can show a Windows notification for a check that reminds a task; the due lines are still printed; exit 0). `@fake-powershell` puts a fake `powershell.exe` that succeeds first on PATH; its `~` lines pin the notification's title (`tq: 2 tasks due`) and one text line per task in the order of the due lines, as the spec words them. Moves the clock 62 seconds ahead (`@advance`), so both tasks are due at the check; the second check reminds nothing, so no notification
@db new
@fake-powershell
$ tq add call mom --due +1m
added #1  call mom  (due <TIME>)
$ tq add pay rent --due +1m
added #2  pay rent  (due <TIME>)
@advance 62
$ tq watch --once --toast
due #1  call mom  (<TIME>)
due #2  pay rent  (<TIME>)
~ tq: 2 tasks due
~ #1  call mom
~ #2  pay rent
$ tq watch --once --toast
$ tq watch --once

## QA-175 A quick check with --toast whose notification fails prints one line and still prints the reminder [watch, errors]
- origin: R-30, specs task-reminders ("A quick check says when PowerShell fails": the exact line, exit 0, the due line still printed); `@fake-powershell fail` makes the fake exit 1. The second check has nothing new to remind, so it prints nothing and no second failure line. The fake records what it was asked to show before it fails, so the `~` lines show the attempt. Moves the clock 62 seconds ahead (`@advance`)
@db new
@fake-powershell fail
$ tq add call mom --due +1m
added #1  call mom  (due <TIME>)
@advance 62
$ tq watch --once --toast
due #1  call mom  (<TIME>)
~ tq: 1 task due
~ #1  call mom
! tq watch: could not show a Windows notification (powershell.exe ended with status 1); reminders still print here.
$ tq watch --once --toast
