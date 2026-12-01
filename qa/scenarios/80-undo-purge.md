# Undo and purge

Written in R-23 for reopen-and-purge (`tq undo`, `tq purge`, and the B-52 gaps of done, rm,
restore and priority). Expectations are the change's delta specs: task-completion,
task-removal, task-purge, failure-reporting, task-capture and program-help. Lines the specs
leave open (the usage line, the add confirmation) are written as `<ANY>`.

Purge's question needs a terminal, which the runner never gives a command, so the
question itself is not in this file: a purge with no `--yes` is checked only where no
terminal is needed (refused, or nothing to ask).

## QA-094 Undo gives a done task back with its priority and due time [undo, done, rm, restore, list]
- origin: R-23, reopen-and-purge (task-completion: undo; task-removal: a restored task keeps its details)
$ tq add buy milk -p high --due 2099-06-01 09:00
added #1  <ANY>
$ tq done 1
done #1  buy milk
$ tq rm 1
removed #1  buy milk  (restore with: tq restore 1)
$ tq restore 1
restored #1  buy milk
$ tq undo 1
undone #1  buy milk
$ tq list
#1  high  Mon 1 Jun 2099 09:00  buy milk
$ tq list --done
No done tasks.

## QA-095 Undo of a task that is not done is harmless and says so [undo, list]
- origin: R-23, reopen-and-purge (task-completion: undoing a task that is not done)
$ tq add buy milk
added #1  buy milk
$ tq undo 1
#1 is not done
$ tq list
#1  -  -  buy milk

## QA-096 Undo refuses a task in the bin and changes nothing [undo, rm, done, list]
- origin: R-23, reopen-and-purge (task-completion: a task in the bin cannot be undone; restore first)
$ tq add buy milk
added #1  buy milk
$ tq done 1
done #1  buy milk
$ tq rm 1
removed #1  buy milk  (restore with: tq restore 1)
$ tq undo 1
! tq: Task #1 is in the bin; restore it first with: tq restore 1
[exit 1]
$ tq list --bin
#1  -  <TIME> (done)  buy milk
$ tq list --done
No done tasks.

## QA-097 Undo of several tasks: each done task undone, each other task named, in the order given [undo, done, list]
- origin: R-23, reopen-and-purge (task-completion: a command naming tasks in mixed states)
$ tq add first
added #1  first
$ tq add second
added #2  second
$ tq add third
added #3  third
$ tq done 1 2 3
done #1  first
done #2  second
done #3  third
$ tq undo 1
undone #1  first
$ tq undo 3 1 2
undone #3  third
#1 is not done
undone #2  second
$ tq list
#1  -  -  first
#2  -  -  second
#3  -  -  third

## QA-098 Undo: an unknown ID changes nothing, ID 0 and leading zeros are unknown, a repeated ID counts once [undo, errors, args]
- origin: R-23, reopen-and-purge (task-completion: unknown IDs for undo; ID 0; leading zeros; repeated IDs)
$ tq add buy milk
added #1  buy milk
$ tq done 1
done #1  buy milk
$ tq undo 1 7
! tq: There is no task #7.
[exit 1]
$ tq list --done
#1  -  <TIME>  buy milk
$ tq undo 0
! tq: There is no task #0.
[exit 1]
$ tq undo 007
! tq: There is no task #7.
[exit 1]
$ tq undo 1 1
undone #1  buy milk

## QA-099 Undo and purge refuse text that is not an ID, and a missing ID, as usage errors [undo, purge, args, errors]
- origin: R-23, reopen-and-purge (task-completion and task-purge: text that is not an ID, no ID, IDs together with --all)
$ tq undo milk
! usage: <ANY>
! tq undo: error: argument ID: 'milk' is not a task ID. Write the number, like 3 or #3.
[exit 2]
$ tq undo
! usage: <ANY>
! tq undo: error: the following arguments are required: ID
[exit 2]
$ tq purge --yes
! usage: <ANY>
! tq purge: error: give task IDs, or --all for every task in the bin
[exit 2]
$ tq purge --yes milk
! usage: <ANY>
! tq purge: error: argument ID: 'milk' is not a task ID. Write the number, like 3 or #3.
[exit 2]
$ tq purge --yes --all 1
! usage: <ANY>
! tq purge: error: give task IDs or --all, not both
[exit 2]

## QA-100 Undo and purge refuse 1001 IDs and pass exactly 1000 to the ID check [undo, purge, args, errors]
- origin: R-23, reopen-and-purge (the 1000-ID limit of undo and purge; the full 1000-task case needs 1000 adds, so only the boundary is covered, as QA-050 does for done)
$ tq add first
added #1  first
$ tq done 1
done #1  first
$ tq undo <RANGE:1-1001>
! tq: At most 1000 task IDs can be given at once; <ANY>
[exit 1]
$ tq undo <RANGE:1-1000>
! tq: There is no task #2. <ANY>
[exit 1]
$ tq list --done
#1  -  <TIME>  first
$ tq rm 1
removed #1  first  (restore with: tq restore 1)
$ tq purge --yes <RANGE:1-1001>
! tq: At most 1000 task IDs can be given at once; <ANY>
[exit 1]
$ tq purge --yes <RANGE:1-1000>
! tq: There is no task #2. <ANY>
[exit 1]
$ tq list --bin
#1  -  <TIME> (done)  first

## QA-101 Purge --yes erases the named bin tasks once each, in the order given [purge, rm, list]
- origin: R-23, reopen-and-purge (task-purge: purge with --yes, a repeated ID, the order of its tasks)
$ tq add first
added #1  first
$ tq add second
added #2  second
$ tq add third
added #3  third
$ tq rm 1 2 3
removed #1  first  (restore with: tq restore 1)
removed #2  second  (restore with: tq restore 2)
removed #3  third  (restore with: tq restore 3)
$ tq purge --yes 3 1 3
erased #3  third
erased #1  first
$ tq list --bin
#2  -  <TIME>  second

## QA-102 Purge --yes --all erases the whole bin and keeps the active tasks; an empty bin says so [purge, rm, list]
- origin: R-23, reopen-and-purge (task-purge: purge of the whole bin without asking; an empty bin)
$ tq add first
added #1  first
$ tq add second
added #2  second
$ tq rm 2
removed #2  second  (restore with: tq restore 2)
$ tq purge --yes --all
erased #2  second
$ tq list
#1  -  -  first
$ tq purge -y --all
Nothing in the bin.

## QA-103 Purge without --yes and without a terminal erases nothing, even when a piped answer says yes [purge, errors]
- origin: R-23, reopen-and-purge (task-purge: purge asks only at a terminal; the refusal names --yes)
$ tq add buy milk
added #1  buy milk
$ tq rm 1
removed #1  buy milk  (restore with: tq restore 1)
$ tq purge 1
! tq: Nothing erased: purge asks before it erases, and standard input is not a terminal. Add --yes to erase without asking.
[exit 1]
@stdin y
$ tq purge 1
! tq: Nothing erased: purge asks before it erases, and standard input is not a terminal. Add --yes to erase without asking.
[exit 1]
$ tq purge --all
! tq: Nothing erased: purge asks before it erases, and standard input is not a terminal. Add --yes to erase without asking.
[exit 1]
$ tq list --bin
#1  -  <TIME>  buy milk

## QA-104 Purge checks an unknown ID and a task not in the bin before the terminal [purge, errors]
- origin: R-23, reopen-and-purge (task-purge: the command line, unknown IDs and tasks not in the bin are checked before standard input)
$ tq purge 7
! tq: There is no task #7.
[exit 1]
$ tq add buy milk
added #1  buy milk
$ tq purge 1
! tq: Task #1 is not in the bin; remove it first with: tq rm 1
[exit 1]
$ tq list
#1  -  -  buy milk

## QA-105 Purge refuses the whole command when one named task is not in the bin [purge, rm, list]
- origin: R-23, reopen-and-purge (task-purge: a task not in the bin refused, nothing erased)
$ tq add first
added #1  first
$ tq add second
added #2  second
$ tq rm 1
removed #1  first  (restore with: tq restore 1)
$ tq purge --yes 1 2
! tq: Task #2 is not in the bin; remove it first with: tq rm 2
[exit 1]
$ tq list --bin
#1  -  <TIME>  first
$ tq list
#2  -  -  second

## QA-106 Purge of an empty bin says so, with or without --yes and without a terminal [purge, list]
- origin: R-23, reopen-and-purge (task-purge: an empty bin prints Nothing in the bin. and exits 0)
$ tq add buy milk
added #1  buy milk
$ tq purge --all
Nothing in the bin.
$ tq purge --all --yes
Nothing in the bin.
$ tq list
#1  -  -  buy milk

## QA-107 Purge names an unknown ID of any size, with leading zeros and 0, and changes nothing [purge, errors, args]
- origin: R-23, reopen-and-purge (task-purge: unknown IDs; leading zeros; ID 0; an ID beyond 64 bits, as D-01 for done)
$ tq add first
added #1  first
$ tq rm 1
removed #1  first  (restore with: tq restore 1)
$ tq purge --yes 1 99999999999999999999
! tq: There is no task #99999999999999999999.
[exit 1]
$ tq purge --yes 007
! tq: There is no task #7.
[exit 1]
$ tq purge --yes 0
! tq: There is no task #0.
[exit 1]
$ tq purge --yes 9223372036854775808
! tq: There is no task #9223372036854775808.
[exit 1]
$ tq list --bin
#1  -  <TIME>  first

## QA-108 A purged task is gone for good and its ID is not given again [purge, restore, rm, add]
- origin: R-23, reopen-and-purge (task-purge: an erased task no longer exists; its ID is never reused)
$ tq add first
added #1  first
$ tq rm 1
removed #1  first  (restore with: tq restore 1)
$ tq purge --yes 1
erased #1  first
$ tq restore 1
! tq: There is no task #1.
[exit 1]
$ tq rm 1
! tq: There is no task #1.
[exit 1]
$ tq add second
added #2  second
$ tq list --bin
Nothing in the bin.

## QA-109 Undo and purge with a closed output pipe still apply the change [undo, purge, errors]
- origin: R-23, reopen-and-purge (failure-reporting: a closed output pipe for undo and purge; a purge cut off before its question erases nothing)
$ tq add first
added #1  first
$ tq add second
added #2  second
$ tq done 1 2
done #1  first
done #2  second
@stdout-closed
$ tq undo 1 2
[exit 141]
$ tq list
#1  -  -  first
#2  -  -  second
$ tq rm 1 2
removed #1  first  (restore with: tq restore 1)
removed #2  second  (restore with: tq restore 2)
@stdout-closed
$ tq purge --yes 1 2
[exit 141]
$ tq list --bin
Nothing in the bin.

## QA-110 Undo and purge on a corrupt database name the file and change nothing [undo, purge, storage, errors]
- origin: R-23, reopen-and-purge; extends QA-058 to the new commands (failure-reporting: a file that is not a task database)
@db corrupt
$ tq undo 1
! tq: <ANY>tq.db is not a tq task database.<ANY>
[exit 1]
$ tq purge --yes 1
! tq: <ANY>tq.db is not a tq task database.<ANY>
[exit 1]
$ tq purge --all --yes
! tq: <ANY>tq.db is not a tq task database.<ANY>
[exit 1]

## QA-111 Undo and purge in a read-only folder with an existing database give one error line [undo, purge, storage, errors]
- origin: R-23, reopen-and-purge; extends QA-043 and QA-054 to the new commands (failure-reporting: a folder that cannot be written)
@db v2
@readonly
$ tq undo 1
! tq: <ANY>
[exit 1]
$ tq purge --yes 1
! tq: <ANY>
[exit 1]

## QA-112 A priority written attached to -p is refused by add, with the title hint [add, errors, args]
- origin: R-23, reopen-and-purge (task-capture: attached priority forms are dash words; B-52)
$ tq add call mom -p3
! usage: <ANY>
! tq add: error: <ANY>
! tq add: if '-p3' is part of the title, write -- before the title words.
! tq add: for a priority, write -p high (with a space).
[exit 2]
$ tq add call mom -phigh
! usage: <ANY>
! tq add: error: <ANY>
! tq add: if '-phigh' is part of the title, write -- before the title words.
! tq add: for a priority, write -p high (with a space).
[exit 2]
$ tq add call mom -p=high
! usage: <ANY>
! tq add: error: <ANY>
! tq add: if '-p=high' is part of the title, write -- before the title words.
! tq add: for a priority, write -p high (with a space).
[exit 2]
$ tq add call mom -pp
! usage: <ANY>
! tq add: error: <ANY>
! tq add: if '-pp' is part of the title, write -- before the title words.
! tq add: for a priority, write -p high (with a space).
[exit 2]
$ tq list
No tasks.

## QA-113 One ID written in several spellings counts once for done, undo, rm and purge [undo, purge, done, rm]
- origin: R-23, reopen-and-purge (repeated IDs count once; a leading zero names the same task, as the unknown-ID rule implies)
$ tq add buy milk
added #1  buy milk
$ tq done '#1' 1 001
done #1  buy milk
$ tq undo '#1' 1 01
undone #1  buy milk
$ tq rm '#1' 1 001
removed #1  buy milk  (restore with: tq restore 1)
$ tq purge --yes '#1' 1 001
erased #1  buy milk
$ tq list --bin
Nothing in the bin.

## QA-114 Undo and purge keep a Unicode title whole in their lines [undo, purge, done, rm]
- origin: R-23, reopen-and-purge (the charter's Unicode class for the new output lines)
$ tq add 日本語のタスク 🙂 café
added #1  日本語のタスク 🙂 café
$ tq done 1
done #1  日本語のタスク 🙂 café
$ tq undo 1
undone #1  日本語のタスク 🙂 café
$ tq rm 1
removed #1  日本語のタスク 🙂 café  (restore with: tq restore 1)
$ tq purge --yes 1
erased #1  日本語のタスク 🙂 café

## QA-116 Four undo commands for one done task at once all exit 0, and the task ends active [undo, done, list, concurrency]
- origin: R-23, reopen-and-purge; the charter's concurrency class (undo and undo on the same ID). Only exit statuses are checked for the parallel commands, and the next command checks the final state.
$ tq add buy milk
added #1  buy milk
$ tq done 1
done #1  buy milk
@parallel 4
$ tq undo 1
$ tq undo 1
$ tq undo 1
$ tq undo 1
$ tq list
#1  -  -  buy milk
$ tq list --done
No done tasks.

## QA-117 Two purges of one bin task at once: each exits 0 or 1, and the bin ends empty [purge, rm, list, concurrency]
- origin: R-23, reopen-and-purge; the charter's concurrency class (purge and purge on the same ID). Only the exit statuses are checked for the parallel commands; the two may exit 0 and 1 in either order.
$ tq add buy milk
added #1  buy milk
$ tq rm 1
removed #1  buy milk  (restore with: tq restore 1)
@parallel 2
$ tq purge --yes 1
[exit any]
$ tq purge --yes 1
[exit any]
$ tq list --bin
Nothing in the bin.
$ tq list
No tasks.

## QA-115 Undo and purge refuse a newer database and name the file (QA-085 covers the other commands) [undo, purge, storage, errors]
- origin: R-23, reopen-and-purge; extends QA-085 to the new commands (README: a database made by a newer tq is refused, never modified); specs failure-reporting (the exact line). D-11, verified in R-25
@db newer
$ tq undo 1
! tq: The task database <ANY>tq.db was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.
[exit 1]
$ tq purge --all --yes
! tq: The task database <ANY>tq.db was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.
[exit 1]

## QA-157 Purge at a terminal: y erases the task after the question [purge]
- origin: R-30, task-purge (the question, its answer `y`, the `erased` line, the list of the tasks first). The runner gives the command a terminal and types `y`; the captured output has no line end after the typed answer, so the question and the `erased` line share a line, as the `Title:` prompt does in QA-020
$ tq add buy milk
added #1  buy milk
$ tq rm 1
removed #1  buy milk  (restore with: tq restore 1)
@tty
@stdin y
$ tq purge 1
! #1  -  <TIME>  buy milk
! Erase 1 task for good? [y/N] <ANY>
erased #1  buy milk
$ tq list --bin
Nothing in the bin.

## QA-158 Purge at a terminal: Yes in capitals erases [purge]
- origin: R-30, task-purge ("on the answer `y` or `yes`, in any letter case")
$ tq add buy milk
added #1  buy milk
$ tq rm 1
removed #1  buy milk  (restore with: tq restore 1)
@tty
@stdin Yes
$ tq purge 1
! #1  -  <TIME>  buy milk
! Erase 1 task for good? [y/N] <ANY>
erased #1  buy milk
$ tq list --bin
Nothing in the bin.

## QA-159 Purge at a terminal: n declines and keeps the task [purge, errors]
- origin: R-30, task-purge ("Purge erases nothing unless the user agrees"): the error `Nothing erased.` and exit status 1
$ tq add buy milk
added #1  buy milk
$ tq rm 1
removed #1  buy milk  (restore with: tq restore 1)
@tty
@stdin n
$ tq purge 1
! #1  -  <TIME>  buy milk
! Erase 1 task for good? [y/N] <ANY>tq: Nothing erased.
[exit 1]
$ tq list --bin
#1  -  <TIME>  buy milk

## QA-160 Purge at a terminal: an empty answer and Ctrl-D each decline [purge, errors]
- origin: R-30, task-purge (an empty answer declines; the end of input declines). The Ctrl-D is typed as `\x04` at the start of the line
$ tq add first
added #1  first
$ tq add second
added #2  second
$ tq rm 1 2
removed #1  first  (restore with: tq restore 1)
removed #2  second  (restore with: tq restore 2)
@tty
@stdin \n
$ tq purge 1
! #1  -  <TIME>  first
! Erase 1 task for good? [y/N] <ANY>tq: Nothing erased.
[exit 1]
@tty
@stdin \x04
$ tq purge 2
! #2  -  <TIME>  second
! Erase 1 task for good? [y/N] <ANY>
! tq: Nothing erased.
[exit 1]
$ tq purge --yes 1 2
erased #1  first
erased #2  second

## QA-161 Purge at a terminal: an answer that is not y or yes declines, even when it starts with y [purge, errors]
- origin: R-30, task-purge ("the answer `y` or `yes` ... erases"; "nothing ... with anything other than `y` or `yes`"). The typed answer is `y please`
$ tq add buy milk
added #1  buy milk
$ tq rm 1
removed #1  buy milk  (restore with: tq restore 1)
@tty
@stdin y please
$ tq purge 1
! #1  -  <TIME>  buy milk
! Erase 1 task for good? [y/N] <ANY>tq: Nothing erased.
[exit 1]
$ tq list --bin
#1  -  <TIME>  buy milk

## QA-162 Purge at a terminal: Ctrl-C at the question erases nothing and exits 130 [purge, errors]
- origin: R-30, task-purge ("When interrupted at the question it SHALL erase nothing and exit with status 130"). Since polish-cli-wording (program-help, "An interrupted command prints only a line end") the question is on standard error and the interrupt adds nothing after it: the expected lines have no blank line after the question
$ tq add buy milk
added #1  buy milk
$ tq rm 1
removed #1  buy milk  (restore with: tq restore 1)
@tty
@signal INT 1
$ tq purge 1
! #1  -  <TIME>  buy milk
! Erase 1 task for good? [y/N] <ANY>
[exit 130]
$ tq list --bin
#1  -  <TIME>  buy milk

## QA-163 Purge --all at a terminal: y erases the one task in the bin [purge]
- origin: R-30, task-purge ("Purge the whole bin"); one task only, so the order of the list is not in question
$ tq add first
added #1  first
$ tq rm 1
removed #1  first  (restore with: tq restore 1)
@tty
@stdin y
$ tq purge --all
! #1  -  <TIME>  first
! Erase 1 task for good? [y/N] <ANY>
erased #1  first
$ tq list --bin
Nothing in the bin.

## QA-164 Purge --all at a terminal: n keeps the task [purge, errors]
- origin: R-30, task-purge ("Purge of the whole bin erases only what it listed"; the decline of QA-159 for --all)
$ tq add first
added #1  first
$ tq rm 1
removed #1  first  (restore with: tq restore 1)
@tty
@stdin n
$ tq purge --all
! #1  -  <TIME>  first
! Erase 1 task for good? [y/N] <ANY>tq: Nothing erased.
[exit 1]
$ tq list --bin
#1  -  <TIME>  first

## QA-165 Purge at a terminal refuses an unknown ID, a task not in the bin and 1001 IDs before the question [purge, errors, args]
- origin: R-30, task-purge ("the command line, the ID limit, unknown IDs and tasks not in the bin are checked before standard input is"): each refusal prints its line and no question, although a terminal and `y` are given
$ tq add first
added #1  first
$ tq add second
added #2  second
$ tq rm 2
removed #2  second  (restore with: tq restore 2)
@tty
@stdin y
$ tq purge 7
! tq: There is no task #7.
[exit 1]
@tty
@stdin y
$ tq purge 1
! tq: Task #1 is not in the bin; remove it first with: tq rm 1
[exit 1]
@tty
@stdin y
$ tq purge <RANGE:1-1001>
! tq: At most 1000 task IDs can be given at once; <ANY>
[exit 1]
$ tq list
#1  -  -  first
$ tq list --bin
#2  -  <TIME>  second

## QA-166 Purge at a terminal of exactly 1000 tasks in the bin: y erases all of them [purge, args]
- origin: R-30, task-purge ("At most 1000 task IDs per purge command", "Exactly 1000 IDs accepted by purge"), with a question at a terminal; the list and the erased lines are in the order given
@db tasks 1000
$ tq rm <RANGE:1-1000>
...
@tty
@stdin y
$ tq purge <RANGE:1-1000>
! #1     -  <TIME>  task 1
! ...
! #1000  -  <TIME>  task 1000
! Erase 1000 tasks for good? [y/N] <ANY>
erased #1  task 1
...
erased #1000  task 1000
$ tq list --bin
Nothing in the bin.

## QA-167 Purge at a terminal of exactly 1000 tasks in the bin: n keeps all of them [purge, errors, args]
- origin: R-30, task-purge ("Purge erases nothing unless the user agrees") at the 1000 limit; the bin is checked by purging the same IDs again with --yes
@db tasks 1000
$ tq rm <RANGE:1-1000>
...
@tty
@stdin n
$ tq purge <RANGE:1-1000>
! #1     -  <TIME>  task 1
! ...
! #1000  -  <TIME>  task 1000
! Erase 1000 tasks for good? [y/N] <ANY>tq: Nothing erased.
[exit 1]
$ tq purge --yes <RANGE:1-1000>
erased #1  task 1
...
erased #1000  task 1000

## QA-168 Purge --all at a terminal of 1000 tasks in the bin erases them all [purge, args]
- origin: R-30, task-purge ("Purge the whole bin"). The order of the 1000 lines is the order of `list --bin`, which is not pinned here for tasks removed in the same minute; the scenario checks the question's count and the empty bin
@db tasks 1000
$ tq rm <RANGE:1-1000>
...
@tty
@stdin y
$ tq purge --all
! ...
! Erase 1000 tasks for good? [y/N] <ANY>
...
$ tq list --bin
Nothing in the bin.

## QA-169 Purge --yes of exactly 1000 IDs erases them, and a second purge finds none [purge, args]
- origin: R-30, task-purge ("Exactly 1000 IDs accepted by purge"; the error for unknown IDs names them as in QA-100)
@db tasks 1000
$ tq rm <RANGE:1-1000>
...
$ tq purge --yes <RANGE:1-1000>
erased #1  task 1
...
erased #1000  task 1000
$ tq list --bin
Nothing in the bin.
$ tq list
No tasks.

## QA-170 Undo of exactly 1000 done tasks puts all of them back on the list [undo, done, list]
- origin: R-30, task-completion ("Exactly 1000 IDs accepted by undo"); the full 1000-task case that QA-100 could not make
@db tasks 1000
$ tq done <RANGE:1-1000>
...
$ tq undo <RANGE:1-1000>
undone #1  task 1
...
undone #1000  task 1000
$ tq list
#1     -  -  task 1
...
#1000  -  -  task 1000

## QA-171 Undo with a 4400-digit ID gives the unknown-ID error and changes nothing [undo, errors, args]
- origin: R-30, task-completion ("An ID of thousands of digits is an unknown ID for undo", D-10's case for undo); the digits are made by `<DIGITS:4400>` (a 1 and 4399 zeros). The expected line cannot name the digits (no token for them in expected output), so it checks the start and the end and that exit status is 1
@db tasks 3
$ tq done 1
done #1  task 1
$ tq undo <DIGITS:4400>
! tq: There is no task #<ANY>.
[exit 1]
$ tq list --done
#1  -  <TIME>  task 1

## QA-172 Purge --yes with a 4400-digit ID refuses the whole command, bin task kept [purge, errors, args]
- origin: R-30, task-purge ("An ID of thousands of digits is an unknown ID for purge"; the whole command is refused, so the task named before it is not erased). The digits are checked as in QA-171
@db tasks 3
$ tq rm 1
removed #1  task 1  (restore with: tq restore 1)
$ tq purge --yes 1 <DIGITS:4400>
! tq: There is no task #<ANY>.
[exit 1]
$ tq list --bin
#1  -  <TIME>  task 1

## QA-173 Purge at a terminal with a 4400-digit ID is refused before the question [purge, errors, args]
- origin: R-30, task-purge ("the ID limit, unknown IDs ... are checked before standard input is"); D-10's case for purge at a terminal
@db tasks 3
$ tq rm 1
removed #1  task 1  (restore with: tq restore 1)
@tty
@stdin y
$ tq purge <DIGITS:4400>
! tq: There is no task #<ANY>.
[exit 1]
$ tq list --bin
#1  -  <TIME>  task 1
