# Task ID form and reads under a lock (polish-task-id-form)

Written in R-33 for the change polish-task-id-form: the behaviors it adds that the pack did not
yet cover, one scenario per spec requirement it names. Each expected line is what the delta
specs promise, checked against the runner's first output.

## QA-199 A command name after one ID is hinted, and the task stays active [args, errors, done, list]
- origin: R-33, polish-task-id-form (task-show, "A command name after the IDs gets a hint", scenario "Command name after the IDs hinted"); B-105
@db new
$ tq add first
added #1  first
$ tq 1 done
! usage: <ANY>
! tq: error: argument ID: 'done' is not a task ID. Write the number, like 3 or #3.
! tq: to run done on these tasks, write: tq done 1
[exit 2]
$ tq list
#1  -  -  first

## QA-200 A duplicate after one ID is hinted, with its due words in order [args, errors, add, list]
- origin: R-33, polish-task-id-form (task-show, scenario "Duplicate after one ID hinted"; the spec's example is `--due fri`, this one uses the words `--due nov 25`, which the hint must keep in order); B-105
@db new
$ tq 4 dup --due nov 25
! usage: <ANY>
! tq: error: argument ID: 'dup' is not a task ID. Write the number, like 3 or #3.
! tq: to run dup on these tasks, write: tq dup 4 --due nov 25
[exit 2]
$ tq list
No tasks.

## QA-201 The hint keeps the other words in order and quotes them for the shell [args, errors, rm, list]
- origin: R-33, polish-task-id-form (task-show, "Hint keeps the other words in their order" and "Hint quotes a word with an apostrophe for the shell"); B-105
@db new
$ tq add first
added #1  first
$ tq 1 "#2" rm 3
! usage: <ANY>
! tq: error: argument ID: 'rm' is not a task ID. Write the number, like 3 or #3.
! tq: to run rm on these tasks, write: tq rm 1 '#2' 3
[exit 2]
$ tq 1 rm "don't"
! usage: <ANY>
! tq: error: argument ID: 'rm' is not a task ID. Write the number, like 3 or #3.
! tq: to run rm on these tasks, write: tq rm 1 'don'"'"'t'
[exit 2]
$ tq list
#1  -  -  first

## QA-202 A word that takes no task IDs gets the usage error alone [args, errors, list]
- origin: R-33, polish-task-id-form (task-show, "Word that takes no task IDs gets no hint": `tq 1 list` and `tq 1 2 dup`); B-105
@db new
$ tq add first
added #1  first
$ tq 1 list
! usage: <ANY>
! tq: error: argument ID: 'list' is not a task ID. Write the number, like 3 or #3.
[exit 2]
$ tq 1 2 dup
! usage: <ANY>
! tq: error: argument ID: 'dup' is not a task ID. Write the number, like 3 or #3.
[exit 2]
$ tq list
#1  -  -  first

## QA-203 An apostrophe in a value given to --done is quoted in single quotes [list, args, errors]
- origin: R-33, polish-task-id-form (program-help, MODIFIED "A typed value in a message is quoted in single quotes", scenario "Value given to a flag quoted in single quotes"); B-108
@db new
$ tq list --done="don't"
! usage: <ANY>
! tq list: error: argument --done: ignored explicit argument 'don't'
[exit 2]

## QA-204 Showing a task answers at once while another program holds the write lock [args, list, concurrency]
- origin: R-33, polish-task-id-form (task-show, "Showing tasks does not wait for a writer", scenario "Showing a task while another program writes"); the second locked command shows that the lock is held in this scenario; B-104
@db new
$ tq add first
added #1  first
@lock 3
$ tq 1
#1  -  -  first
@lock 3
$ tq add second
! tq: <ANY>tq.db is busy<ANY>Try again.
[exit 1]
$ tq list
#1  -  -  first

## QA-205 Purge lists its task and asks at once while another program holds the write lock, and an answer of n erases nothing [purge, rm, storage, concurrency, errors]
- origin: R-33, polish-task-id-form (task-purge, "Purge asks while another program writes"); the terminal and lock directives combine (checked in R-33's explore); B-104
@db new
$ tq add buy milk
added #1  buy milk
$ tq rm 1
removed #1  buy milk  (restore with: tq restore 1)
@tty
@lock 3
@stdin n
$ tq purge 1
! #1  -  <TIME>  buy milk
! Erase 1 task for good? [y/N] <ANY>tq: Nothing erased.
[exit 1]
$ tq list --bin
#1  -  <TIME>  buy milk
