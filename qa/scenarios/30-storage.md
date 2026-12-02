# Storage, upgrades and concurrency

Older databases, damaged or unwritable storage, and several commands at once. Written in
R-01. The v1 and v2 seed databases hold two tasks: #1 "earlier task one" (no due time)
and #2 "earlier task two" (due 15 Jan 2027, so its line is matched with `<ANY>`).

## QA-036 Upgrade day from version 1: every command works on the old tasks [upgrade, storage, done, rm, restore, list]
- origin: R-01, charter "Upgrade day"; specs task-priority and task-completion (existing data survives the upgrade)
@db v1
$ tq list
#2  -  <ANY>  earlier task two
#1  -  -<ANY>  earlier task one
$ tq list --done
No done tasks.
$ tq list --bin
Nothing in the bin.
$ tq add new -p high --due 2099-01-02 09:00
added #3  new  [high]  (due Fri 2 Jan 2099 09:00)
$ tq done 1
done #1  earlier task one
$ tq rm 2
removed #2  earlier task two  (restore with: tq restore 2)
$ tq list
#3  high  Fri 2 Jan 2099 09:00  new
$ tq list --done
#1  -  <TIME>  earlier task one
$ tq restore 2
restored #2  earlier task two
$ tq list
#3  high  <ANY>  new
#2  -     <ANY>  earlier task two

## QA-037 Upgrade day from version 2: old tasks can be binned, restored and finished [upgrade, storage, rm, restore, done, list]
- origin: R-01, charter "Upgrade day"; specs task-completion (tasks from before completion stay active)
@db v2
$ tq rm 1 2
removed #1  earlier task one  (restore with: tq restore 1)
removed #2  earlier task two  (restore with: tq restore 2)
$ tq list
No tasks.
$ tq list --bin
#2  -  <TIME>  earlier task two
#1  -  <TIME>  earlier task one
$ tq restore 1
restored #1  earlier task one
$ tq done 1
done #1  earlier task one
$ tq add after upgrade
added #3  after upgrade
$ tq list
#3  -  -  after upgrade

## QA-038 A new empty database lists nothing and numbers from 1 [storage, list, add]
- origin: R-01, corner-case class "Storage"
@db new
$ tq list
No tasks.
$ tq add first
added #1  first

## QA-039 Eight adds at once all succeed with distinct IDs [concurrency, add]
- origin: R-01, charter "Two terminals"; specs task-capture (two terminals add at the same time)
@parallel 8
$ tq add p1
$ tq add p2
$ tq add p3
$ tq add p4
$ tq add p5
$ tq add p6
$ tq add p7
$ tq add p8
$ tq list
#1  -  -  p<ANY>
#2  -  -  p<ANY>
#3  -  -  p<ANY>
#4  -  -  p<ANY>
#5  -  -  p<ANY>
#6  -  -  p<ANY>
#7  -  -  p<ANY>
#8  -  -  p<ANY>
$ tq add p9
added #9  p9

## QA-040 done on the same task from four terminals is harmless [concurrency, done]
- origin: R-01, corner-case class "Interruption and concurrency" (done and done on the same ID)
$ tq add one
added #1  one
@parallel 4
$ tq done 1
$ tq done 1
$ tq done 1
$ tq done 1
$ tq list --done
#1  -  <TIME>  one
$ tq list
No tasks.

## QA-041 add, done, rm and restore at once each apply [concurrency, add, done, rm, restore]
- origin: R-01, corner-case class "Interruption and concurrency" (add and done at once)
$ tq add one
added #1  one
$ tq add two
added #2  two
$ tq add three
added #3  three
$ tq rm 3
removed #3  three  (restore with: tq restore 3)
@parallel 5
$ tq rm 1
$ tq done 2
$ tq restore 3
$ tq add four
$ tq list
$ tq list
#3  -  -  three
#4  -  -  four
$ tq list --done
#2  -  <TIME>  two
$ tq list --bin
#1  -  <TIME>  one

## QA-042 The first use of a version 1 database from several terminals at once [concurrency, upgrade, storage]
- origin: R-01, charters "Upgrade day" and "Two terminals"
@db v1
@parallel 4
$ tq list
$ tq add a
$ tq add b
$ tq list --done
$ tq list
#2  -  <ANY>  earlier task two
#1  -  -<ANY>  earlier task one
#3  -  -<ANY>  <ANY>
#4  -  -<ANY>  <ANY>

## QA-052 Sixteen mixed commands at once all succeed, none ends in a busy error [concurrency, storage, add, done, rm, list]
- origin: R-03, defect D-09 (database busy past the timeout). The runner cannot hold a write lock for more than 5 seconds (BACKLOG B-20), so this is the closest runnable scenario: it only shows that ordinary contention does not reach the busy error. It does not test the 5-second timeout itself.
@db v2
@parallel 16
$ tq add a long title long title long title long title long title long title long title long title
$ tq add b
$ tq add c
$ tq add d
$ tq add e
$ tq add f
$ tq add g
$ tq add h
$ tq done 1
$ tq rm 2
$ tq list
$ tq list --done
$ tq list --bin
$ tq list
$ tq list
$ tq list
$ tq list
#3   -  -  <ANY>
#4   -  -  <ANY>
#5   -  -  <ANY>
#6   -  -  <ANY>
#7   -  -  <ANY>
#8   -  -  <ANY>
#9   -  -  <ANY>
#10  -  -  <ANY>
$ tq list --done
#1  -  <TIME>  earlier task one
$ tq list --bin
#2  -  <TIME>  earlier task two

## QA-043 A read-only data directory gives a one-line error, not a traceback [storage, errors]
- origin: R-01, corner-case class "Storage" (read-only directory); defect D-02, verified in R-03; specs failure-reporting (data location cannot be written)
@db v2
@readonly
$ tq list
! tq: Cannot write the task data in <ANY>
[exit 1]
$ tq add buy milk
! tq: Cannot write the task data in <ANY>
[exit 1]
$ tq done 1
! tq: Cannot write the task data in <ANY>
[exit 1]
$ tq rm 1
! tq: Cannot write the task data in <ANY>
[exit 1]
$ tq restore 1
! tq: Cannot write the task data in <ANY>
[exit 1]
$ tq when +1h
<TIME>

## QA-044 A data directory that cannot be created gives a one-line error [storage, errors]
- origin: R-01, corner-case class "Storage" (no data directory, read-only parent); defect D-02, verified in R-03; specs failure-reporting (data location cannot be created)
@readonly
$ tq add buy milk
! tq: Cannot create the data location <ANY>: you may not write to the folder that would contain it. Create it yourself or set XDG_DATA_HOME to a folder you own.
[exit 1]
$ tq list
! tq: Cannot create the data location <ANY>: you may not write to the folder that would contain it. Create it yourself or set XDG_DATA_HOME to a folder you own.
[exit 1]

## QA-045 A corrupt database file gives a one-line error, not a traceback [storage, errors]
- origin: R-01, corner-case class "Storage" (corrupt file); defect D-03, verified in R-03; specs failure-reporting (file is not a task database)
@db corrupt
$ tq list
! tq: <ANY>tq.db is not a tq task database.<ANY>
[exit 1]
$ tq add x
! tq: <ANY>tq.db is not a tq task database.<ANY>
[exit 1]
$ tq done 1
! tq: <ANY>tq.db is not a tq task database.<ANY>
[exit 1]
$ tq list --bin
! tq: <ANY>tq.db is not a tq task database.<ANY>
[exit 1]

## QA-053 An old database in a read-only data directory gives the one-line write error [storage, errors, upgrade]
- origin: R-04, charter "storage failures after fix-database-errors" (an upgrade needs a write, so reading an old database from a read-only folder must not end in a traceback); specs failure-reporting (data location cannot be written)
@db v1
@readonly
$ tq list
! tq: Cannot write the task data in <ANY>
[exit 1]
$ tq list --done
! tq: Cannot write the task data in <ANY>
[exit 1]
$ tq when fri 5pm
<TIME>

## QA-054 A corrupt database in a read-only data directory is still called not a database [storage, errors]
- origin: R-04, charter "storage failures after fix-database-errors" (two failures at once: the message should name the file, not the folder permission); specs failure-reporting (file is not a task database)
@db corrupt
@readonly
$ tq list
! tq: <ANY>tq.db is not a tq task database.<ANY>
[exit 1]
$ tq add x
! tq: <ANY>tq.db is not a tq task database.<ANY>
[exit 1]

## QA-080 A new database in a read-only data directory gives the one-line write error for every command [storage, errors]
- origin: R-14, charter "storage failures after use-sqlite-error-codes" (no database file yet and the folder is read-only: the first open must still say the folder cannot be written, not that the file is damaged or the folder cannot be created); specs failure-reporting (data location cannot be written)
@db new
@readonly
$ tq list
! tq: Cannot write the task data in <ANY>: check that you may write to that folder and the files in it.
[exit 1]
$ tq add buy milk
! tq: Cannot write the task data in <ANY>: check that you may write to that folder and the files in it.
[exit 1]
$ tq done 1
! tq: Cannot write the task data in <ANY>: check that you may write to that folder and the files in it.
[exit 1]
$ tq rm 1
! tq: Cannot write the task data in <ANY>: check that you may write to that folder and the files in it.
[exit 1]
$ tq restore 1
! tq: Cannot write the task data in <ANY>: check that you may write to that folder and the files in it.
[exit 1]
$ tq when +1h
<TIME>

## QA-081 Mistakes in an add command are reported before a read-only data directory is written [storage, errors, args]
- origin: R-14, charter "storage failures after use-sqlite-error-codes" (the check order of add in a read-only folder); specs failure-reporting (mistakes in an add command are reported before the database is used)
@db v2
@readonly
$ tq add "   "
! tq: A title is required.
[exit 1]
$ tq add x --due blah
! tq: Unrecognized due time 'blah'. <ANY>
[exit 1]
$ tq add x -p urgent
! tq: Unknown priority 'urgent'. <ANY>
[exit 1]
$ tq add x --due 2099-01-02 09:00 -p high
! tq: Cannot write the task data in <ANY>: check that you may write to that folder and the files in it.
[exit 1]

## QA-082 A closed output pipe does not hide the write error of a read-only data directory [storage, errors]
- origin: R-14, charter "storage failures after use-sqlite-error-codes" (a closed pipe and a failure at once; the message must still be written); specs failure-reporting (data location cannot be written; closed output pipe ends quietly, for output that was produced)
@db new
@readonly
@stdout-closed
$ tq add some title
! tq: Cannot write the task data in <ANY>: check that you may write to that folder and the files in it.
[exit 1]
@stdout-closed
$ tq list
! tq: Cannot write the task data in <ANY>: check that you may write to that folder and the files in it.
[exit 1]

## QA-083 A write lock held past the busy timeout gives a one-line busy error [storage, errors, concurrency]
- origin: R-17, defect D-09 (a traceback when another program holds the database past the timeout; QA could not hold a lock before this runner directive); specs failure-reporting (database busy for too long); charter "Interruption and concurrency"
@db v2
@lock 6
$ tq add call dentist
! tq: <ANY>tq.db is busy<ANY>Try again.
[exit 1]
$ tq list
#2  -  <ANY>  earlier task two
#1  -  -<ANY>  earlier task one

## QA-084 A zero-byte database file is an empty database [storage, list, add]
- origin: R-17, qa/README.md (`@db empty`), charter "Storage" (empty file); the specs do not say what an empty file means, so this pins that it is a new, empty database, as it is for a fresh data location
@db empty
$ tq list
No tasks.
$ tq add after empty
added #1  after empty
$ tq list
#1  -  -  after empty

## QA-085 A database from a newer tq is refused by a one-line error that names the file [storage, errors, upgrade]
- origin: R-17, qa/README.md (`@db newer`); README ("A database made by a newer `tq` is refused, never modified"); specs failure-reporting (requirement "A database from a newer tq is refused naming its file"); D-11, verified in R-25 (the exact line, with the file, from the change settle-database-failures)
@db newer
$ tq list
! tq: The task database <ANY>tq.db was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.
[exit 1]
$ tq add x
! tq: The task database <ANY>tq.db was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.
[exit 1]
$ tq when +1h
<TIME>

## QA-086 A folder where the database file should be gives a one-line error that names the file [storage, errors]
- origin: R-17, qa/README.md (`@db directory`), charter "Storage" (a directory where the file should be); specs failure-reporting (requirement "A folder in place of the task database is reported"); expectation tightened in R-25 to the spec's exact line
@db directory
$ tq list
! tq: <ANY>tq.db is a folder, not a tq task database. It has not been changed; move it aside to start a new one.
[exit 1]
$ tq add x
! tq: <ANY>tq.db is a folder, not a tq task database. It has not been changed; move it aside to start a new one.
[exit 1]
$ tq when +1h
<TIME>

## QA-087 A write left in the write-ahead log is read back by the next command [storage, add, list]
- origin: R-17, qa/README.md (`@keep-wal`: writes left in the write-ahead log, as a crash would); specs task-capture (stored tasks survive interrupts and crashes)
@db new
$ tq add first
added #1  first
@keep-wal
$ tq add crashed write
added #2  crashed write
$ tq list
#1  -  -  first
#2  -  -  crashed write

## QA-088 A data location under /mnt is refused by add and by list [storage, errors, add, list]
- origin: R-17, qa/README.md (`@data-under-mnt`); specs failure-reporting (a data location under /mnt is refused, one line, nothing created there)
@data-under-mnt
$ tq add first task
! tq: The data location <ANY>is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]
$ tq list
! tq: The data location <ANY>is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]

## QA-089 Mistakes typed to add under /mnt are reported before the refusal [storage, errors, add]
- origin: R-17, qa/README.md (`@data-under-mnt`); specs failure-reporting (a mistake typed to add is reported first)
@data-under-mnt
$ tq add "   "
! tq: A title is required.
[exit 1]
$ tq add x --due blah
! tq: Unrecognized due time 'blah'. <ANY>
[exit 1]
$ tq add y -p urgent
! tq: Unknown priority 'urgent'. <ANY>
[exit 1]

## QA-091 An add killed while it waits for a lock stores nothing, and later adds work [add, storage, concurrency]
- origin: R-17, task 6.1 of close-qa-runner-gaps ("an interrupted add"), charter "Interruption and concurrency" (a killed process mid-command); specs task-capture (command interrupted during add: the complete task or no trace of it, and later adds still work)
@db new
$ tq add seed
added #1  seed
@lock 6
@signal KILL 2
$ tq add interrupted add
[exit 137]
$ tq list
#1  -  -  seed
$ tq add after the kill
added #2  after the kill
$ tq list
#1  -  -  seed
#2  -  -  after the kill

## QA-131 A database from a newer tq is refused by every changing command and view, naming the file [storage, errors, done, rm, restore, list]
- origin: R-25, specs failure-reporting (requirement "A database from a newer tq is refused naming its file", the exact line); README (refused, never modified); D-11 (verified in R-25). `add` checks its title before the database, so the blank title still gets its own message
@db newer
$ tq done 1
! tq: The task database <ANY>tq.db was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.
[exit 1]
$ tq rm 1
! tq: The task database <ANY>tq.db was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.
[exit 1]
$ tq restore 1
! tq: The task database <ANY>tq.db was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.
[exit 1]
$ tq list --done
! tq: The task database <ANY>tq.db was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.
[exit 1]
$ tq list --bin
! tq: The task database <ANY>tq.db was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.
[exit 1]
$ tq add "   "
! tq: A title is required.
[exit 1]

## QA-132 A folder where the database file should be is named by every command that uses the database [storage, errors, done, rm, restore, list, undo, purge]
- origin: R-25, specs failure-reporting (requirement "A folder in place of the task database is reported", every command that uses the database); README (a folder in place of `tq.db` is named as such); the `add` title check comes first (README, "Order of errors")
@db directory
$ tq done 1
! tq: <ANY>tq.db is a folder, not a tq task database. It has not been changed; move it aside to start a new one.
[exit 1]
$ tq rm 1
! tq: <ANY>tq.db is a folder, not a tq task database. It has not been changed; move it aside to start a new one.
[exit 1]
$ tq restore 1
! tq: <ANY>tq.db is a folder, not a tq task database. It has not been changed; move it aside to start a new one.
[exit 1]
$ tq list --bin
! tq: <ANY>tq.db is a folder, not a tq task database. It has not been changed; move it aside to start a new one.
[exit 1]
$ tq undo 1
! tq: <ANY>tq.db is a folder, not a tq task database. It has not been changed; move it aside to start a new one.
[exit 1]
$ tq purge --yes 1
! tq: <ANY>tq.db is a folder, not a tq task database. It has not been changed; move it aside to start a new one.
[exit 1]
$ tq add "   "
! tq: A title is required.
[exit 1]

## QA-133 An empty database file shows the empty views and refuses an unknown task [storage, list, done]
- origin: R-25, specs task-capture (requirement "Tasks are kept in the data location": an empty file is used as a new database); README (an empty `tq.db` is used as a new database)
@db empty
$ tq watch --once
$ tq list --done
No done tasks.
$ tq list --bin
Nothing in the bin.
$ tq done 1
! tq: There is no task #1.
[exit 1]

## QA-134 Every view of the task list shows the saved tasks while another program holds the write lock [list, concurrency, storage]
- origin: R-25, specs task-list (requirement "Reading the tasks does not wait for a writer", every view); README (`tq list` does not wait while another program writes); B-71. The lock is held for 6 seconds, longer than the 5-second busy timeout, so a reader that waited would fail
@db new
$ tq add first
added #1  first
$ tq add second
added #2  second
$ tq done 2
done #2  second
@lock 6
$ tq list
#1  -  -  first
@lock 6
$ tq list --done
#2  -  <TIME>  second
@lock 6
$ tq list --bin
Nothing in the bin.
@lock 6
$ tq watch --once

## QA-135 Every changing command waits for the write lock and then reports the busy database [storage, errors, concurrency, done, rm, restore, undo, purge]
- origin: R-25, specs failure-reporting (requirement "Database busy for too long"), task-list (a command that changes tasks still waits for the lock); D-09 (QA-083 covers `add`). R-33, polish-task-id-form (task-purge: purge refuses a task not in the bin without waiting, so task 1 is put in the bin before the locked purge and the erase is what waits)
@db new
$ tq add first
added #1  first
@lock 6
$ tq done 1
! tq: <ANY>tq.db is busy<ANY>Try again.
[exit 1]
@lock 6
$ tq rm 1
! tq: <ANY>tq.db is busy<ANY>Try again.
[exit 1]
@lock 6
$ tq restore 1
! tq: <ANY>tq.db is busy<ANY>Try again.
[exit 1]
@lock 6
$ tq undo 1
! tq: <ANY>tq.db is busy<ANY>Try again.
[exit 1]
$ tq rm 1
removed #1  first  (restore with: tq restore 1)
@lock 6
$ tq purge --yes 1
! tq: <ANY>tq.db is busy<ANY>Try again.
[exit 1]
$ tq list
No tasks.
$ tq list --bin
#1  -  <TIME>  first

## QA-136 The first use of an old database waits for the write lock, then upgrades it [storage, upgrade, concurrency, list]
- origin: R-25, specs task-list (requirement "Reading the tasks does not wait for a writer": a first use that must upgrade the database still waits); failure-reporting (database busy for too long)
@db v2
@lock 6
$ tq list
! tq: <ANY>tq.db is busy<ANY>Try again.
[exit 1]
$ tq list
#2  -  <ANY>earlier task two
#1  -  <ANY>earlier task one

## QA-137 An empty database file is created under the write lock, so a reader waits for it [storage, concurrency, list]
- origin: R-25, specs task-list (a first use that must create the database still waits for the lock); task-capture (an empty file is used as a new database). The docs do not say whether an empty file counts as "to create"; this pins that it does, as the lock rule says
@db empty
@lock 6
$ tq list
! tq: <ANY>tq.db is busy<ANY>Try again.
[exit 1]
$ tq list
No tasks.

## QA-138 A data location under /mnt is named by done and by the quick check [storage, errors, done, watch]
- origin: R-25, specs failure-reporting (requirement "A data location under /mnt is refused", scenarios for `done` and `watch --once`); B-85
@data-under-mnt
$ tq done 1
! tq: The data location <ANY>/tq is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]
$ tq watch --once
! tq: The data location <ANY>/tq is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]

## QA-139 A data location under /mnt is refused by every other changing command and view [storage, errors, rm, restore, undo, purge, list]
- origin: R-25, specs failure-reporting (requirement "A data location under /mnt is refused", every command that reads or changes the tasks); B-85
@data-under-mnt
$ tq rm 1
! tq: The data location <ANY>/tq is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]
$ tq restore 1
! tq: The data location <ANY>/tq is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]
$ tq undo 1
! tq: The data location <ANY>/tq is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]
$ tq purge --yes 1
! tq: The data location <ANY>/tq is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]
$ tq list --done
! tq: The data location <ANY>/tq is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]
$ tq list --bin
! tq: The data location <ANY>/tq is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]

## QA-140 Writes and reads that overlap in time all succeed, and the tasks are saved in order [concurrency, add, list]
- origin: R-25, specs task-list (readers do not wait for a writer) and task-capture (stored tasks survive); charter "Two terminals". Only exit statuses are checked for the parallel commands; the final list checks the state
@db new
$ tq add seed
added #1  seed
@parallel 4
$ tq add one
$ tq list
$ tq list --done
$ tq watch --once
$ tq add two
added #3  two
$ tq list
#1  -  -  seed
#2  -  -  one
#3  -  -  two

## QA-149 A database from a newer tq is refused at once while another program holds the write lock [storage, concurrency, errors, list, add]
- origin: R-25, specs failure-reporting (requirement "A database from a newer tq is refused naming its file": every command that uses it prints the line); design D3 of settle-database-failures (the version is read before any lock). The lock is held 6 seconds, longer than the busy timeout, so a command that waits prints the busy line instead. D-13, fixed in settle-database-failures; QA verifies it (B-97)
@db newer
@lock 6
$ tq list
! tq: The task database <ANY>tq.db was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.
[exit 1]
@lock 6
$ tq add x
! tq: The task database <ANY>tq.db was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.
[exit 1]

## QA-150 A quick check on a newer database under a write lock names the file at once [storage, concurrency, watch, errors]
- origin: R-25, specs failure-reporting (the quick check on a newer database names the file) and task-reminders (a busy check is silent; a database that cannot be used is not busy). Passes on the working tree; QA-149 is the same state for the other commands
@db newer
@lock 6
$ tq watch --once
! tq: The task database <ANY>tq.db was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.
[exit 1]

## QA-151 A quick check in a data folder that cannot be written gives the one-line write error [watch, storage, errors]
- origin: R-25, specs failure-reporting (storage failures are one line that names the folder; the quick check is reported as every command reports it, with status 1), and the data-location scenario "Data location cannot be written". Charter "Storage" (read-only folder for every command)
@db v2
@readonly
$ tq watch --once
! tq: Cannot write the task data in <ANY>: check that you may write to that folder and the files in it.
[exit 1]

## QA-152 A mistake typed to add is reported at once under a write lock on a newer database [storage, concurrency, errors, add]
- origin: R-26, README "Order of errors" (add checks the title before it opens the task database, so a mistake is reported even when the database cannot be used) and specs failure-reporting (a newer database is refused naming its file, at once). Explored in qa/scratch/r26-newer-lock.md (QA-901). The check must not wait for the lock, so a blank title gives its own message and never the busy line
@db newer
@lock 6
$ tq add "   "
! tq: A title is required.
[exit 1]

## QA-155 A data location under /mnt is refused by add before the title prompt, so no title is asked for [storage, errors, add]
- origin: R-29 explore (qa/scratch/r30-mnt-b.md, QA-931); specs failure-reporting (requirement "A data location under /mnt is refused": a mistake typed to add is reported first); task-capture (requirement "Mistakes are reported before the title prompt", modified in polish-cli-wording: the refusal comes before the prompt, where R-29 had the prompt first)
@data-under-mnt
@stdin buy milk
$ tq add
! tq: The data location <ANY>is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]

## QA-156 Task IDs under /mnt are refused, not looked up [storage, errors, done, rm]
- origin: R-29 explore (qa/scratch/r30-mnt-c.md, QA-932); specs failure-reporting (requirement "A data location under /mnt is refused": every command that reads or changes the tasks, so the refusal comes before any task is looked up, and "There is no task" is never shown there). Wording: "data location" since polish-cli-wording
@data-under-mnt
$ tq done 0
! tq: The data location <ANY>is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]
$ tq rm 1 2 3
! tq: The data location <ANY>is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]

## QA-176 A damaged task database is reported by every command that reads or changes tasks [storage, errors, list, add, done, rm, undo, purge]
- origin: R-30, specs failure-reporting (requirement "A damaged task database is reported with the ways to save it": one `tq: ` line that names the file, says it is damaged and unchanged, names `.recover`, a backup and moving it aside; exit 1). The runner makes it with `@db damaged` (the first page intact, the tasks' page overwritten). SQLite's own words are not checked
@db damaged
$ tq list
! tq: The task database <ANY>tq.db is damaged<ANY>It has not been changed.<ANY>.recover<ANY>backup<ANY>aside<ANY>
[exit 1]
$ tq add after damage
! tq: The task database <ANY>tq.db is damaged<ANY>It has not been changed.<ANY>.recover<ANY>backup<ANY>aside<ANY>
[exit 1]
$ tq done 1
! tq: The task database <ANY>tq.db is damaged<ANY>It has not been changed.<ANY>.recover<ANY>backup<ANY>aside<ANY>
[exit 1]
$ tq rm 1
! tq: The task database <ANY>tq.db is damaged<ANY>It has not been changed.<ANY>.recover<ANY>backup<ANY>aside<ANY>
[exit 1]
$ tq undo 1
! tq: The task database <ANY>tq.db is damaged<ANY>It has not been changed.<ANY>.recover<ANY>backup<ANY>aside<ANY>
[exit 1]
$ tq purge --yes 1
! tq: The task database <ANY>tq.db is damaged<ANY>It has not been changed.<ANY>.recover<ANY>backup<ANY>aside<ANY>
[exit 1]

## QA-177 A damaged task database is reported by the quick check and by the watch loop, before any start line [storage, errors, watch]
- origin: R-30, specs failure-reporting (damaged database) and task-reminders (a database watch cannot use is reported as every command reports it, with status 1). Modified in polish-cli-wording: watch reads the tasks before it prints its start line, so the loop prints only the damaged-database line and exits at once (task-reminders, "Watch reports a damaged database before it starts")
@db damaged
$ tq watch --once
! tq: The task database <ANY>tq.db is damaged<ANY>It has not been changed.<ANY>.recover<ANY>backup<ANY>aside<ANY>
[exit 1]
$ tq watch
! tq: The task database <ANY>tq.db is damaged<ANY>It has not been changed.<ANY>.recover<ANY>backup<ANY>aside<ANY>
[exit 1]

## QA-178 A data location that cannot be entered is reported by list, add, done and both watch checks [storage, errors, list, add, done, watch]
- origin: R-30, specs failure-reporting (requirement "A data location that cannot be entered is reported": the exact line with the data location's path, exit 1). The runner's `@noenter` gives the folder mode 0o600 (no search permission); the scenario checks the messages only, not that nothing changed, since the runner restores the folder only at the end. Wording "data location" since polish-cli-wording
@db tasks 3
@noenter
$ tq list
! tq: Cannot open the data location <ANY>: permission denied. Check that you may open that folder and read and write the files in it.
[exit 1]
$ tq add first
! tq: Cannot open the data location <ANY>: permission denied. Check that you may open that folder and read and write the files in it.
[exit 1]
$ tq done 1
! tq: Cannot open the data location <ANY>: permission denied. Check that you may open that folder and read and write the files in it.
[exit 1]
$ tq watch --once
! tq: Cannot open the data location <ANY>: permission denied. Check that you may open that folder and read and write the files in it.
[exit 1]
$ tq watch
! tq: Cannot open the data location <ANY>: permission denied. Check that you may open that folder and read and write the files in it.
[exit 1]

## QA-179 A data location that is a link to /mnt is refused by list, add, done and the quick check, naming both paths [storage, errors, list, add, done, watch]
- origin: R-30, specs failure-reporting (requirement "A data location under /mnt is refused", scenario "Data location linked to a Windows mount refused": the link is named, nothing is created at the folder it points to). The runner's `@data-link-to-mnt` makes the link to `/mnt/tq-qa-<name>`, which does not exist and must not be created. Modified in polish-cli-wording: the message names the link and the folder it leads to
@data-link-to-mnt
$ tq list
! tq: The data location <ANY>leads to <ANY>, which is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]
$ tq add first
! tq: The data location <ANY>leads to <ANY>, which is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]
$ tq done 1
! tq: The data location <ANY>leads to <ANY>, which is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]
$ tq watch --once
! tq: The data location <ANY>leads to <ANY>, which is under /mnt, where Windows drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as ~/.local/share.
[exit 1]
