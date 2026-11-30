# Watch: reminders, the quick check and the command line

Scenarios for `tq watch` (the loop), `tq watch --once` (one check for a shell prompt) and the
command's options. The reminder scenarios use due times a minute ahead (`--due +1m`) and wait
for them with a `@lock` on `tq when` (the next command starts only once the lock is released,
so the due times have passed by then; the runner caps a single command at 60 seconds, so the
wait is the only long step). The timing is set so that every due task is reminded by a check
that runs before the run ends: a due time is at most 60 seconds after the last add, and the
checks come every 30 seconds. The Windows notification (`--toast`) is not in the pack: it
would show a real notification each run, and `@env PATH` cannot hide the real
`powershell.exe`.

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
- origin: R-24, specs task-reminders (a database watch cannot use, other than a busy one, is reported as every command reports it, with status 1); a newer database is refused by every command (README). D-12, fixed in add-task-notifications: the check exited 0 and printed nothing
@db newer
$ tq watch --once
! tq: <ANY>
[exit 1]

## QA-124 The watch loop reports a newer database by name [watch, storage, errors]
- origin: R-24, specs task-reminders (as every command reports it, naming the file); D-11 (the newer-database message names no file). Known D-11
@db newer
@known D-11
$ tq watch
! tq: <ANY>tq.db<ANY>
[exit 1]

## QA-125 A quick check under /mnt gives one error line [watch, storage, errors]
- origin: R-24, specs failure-reporting (a storage failure is one line starting `tq: `, exit non-zero; the busy check is the only exception)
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

## QA-127 The watch loop reminds each due task once, in due order [watch, due]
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
- origin: R-24, specs task-reminders (a quick check on a busy database prints nothing, exits 0 within a second; the task is reminded by a later check; a reminded task is not reminded again after done, undo, rm or restore; a restored task that came due in the bin is reminded). Waits 62 seconds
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
@lock 62
$ tq when 2099-01-01 09:00
Thu 1 Jan 2099 09:00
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
- origin: R-24, specs failure-reporting (a watch cut off by a closed pipe exits 141 with nothing on standard error and counts its reminders as given; a second check prints nothing). Waits 62 seconds
$ tq add call mom --due +1m
added #1  call mom  (due <TIME>)
$ tq add pay rent --due +1m
added #2  pay rent  (due <TIME>)
@lock 62
$ tq when 2099-01-01 09:00
Thu 1 Jan 2099 09:00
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
