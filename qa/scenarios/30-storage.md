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
! tq: Cannot create the data folder <ANY>XDG_DATA_HOME<ANY>
[exit 1]
$ tq list
! tq: Cannot create the data folder <ANY>XDG_DATA_HOME<ANY>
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
- origin: R-17, qa/README.md (`@db newer`); README ("A database made by a newer `tq` is refused, never modified"); specs failure-reporting (a failure to open the task database is one line that names the folder or file concerned)
@db newer
@known D-11
$ tq list
! tq: <ANY>tq.db<ANY>
[exit 1]
$ tq add x
! tq: <ANY>tq.db<ANY>
[exit 1]
$ tq when +1h
<TIME>

## QA-086 A folder where the database file should be gives a one-line error that names the file [storage, errors]
- origin: R-17, qa/README.md (`@db directory`), charter "Storage" (a directory where the file should be); specs failure-reporting (storage failures are reported in one line that names the file)
@db directory
$ tq list
! tq: <ANY>tq.db<ANY>
[exit 1]
$ tq add x
! tq: <ANY>tq.db<ANY>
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
! tq: The data directory <ANY>is under /mnt<ANY>Set XDG_DATA_HOME to a folder on the Linux filesystem<ANY>
[exit 1]
$ tq list
! tq: The data directory <ANY>is under /mnt<ANY>Set XDG_DATA_HOME to a folder on the Linux filesystem<ANY>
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
