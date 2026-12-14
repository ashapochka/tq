# Defects

Every defect found by the QA engineer, from discovery to a verified fix. Format and
rules are in `qa/README.md`; `tests/shared/unit/test_qa_files_shared.py` checks them.

### D-01 A task ID beyond 64 bits ends in a traceback
- severity: crash
- status: verified
- found: pre-existing
- repro: tq done 99999999999999999999
- expected: one line `tq: There is no task #99999999999999999999.` and a non-zero exit status, as for any unknown ID (task-completion, task-removal: refuse unknown task IDs); nothing changes
- actual: a Python traceback ending in `OverflowError: Python int too large to convert to SQLite INTEGER`, exit 1. Same for `tq rm` and `tq restore`, and for any ID from 9223372036854775808 up; 9223372036854775807 gives the proper one-line error. Nothing is changed (checked with `tq done 1 99999999999999999999`, after which #1 is still active). Hypothesis: the ID is passed to SQLite without a range check.
- scenario: QA-031
- fixed-in: fix-database-errors
- commits: 8fe0610181c4abf4ddc9dc073171f978099c99ed


### D-02 A read-only data directory ends in a traceback
- severity: crash
- status: verified
- found: pre-existing
- repro: chmod a-w "$XDG_DATA_HOME/tq" && tq list
- expected: one line starting `tq: ` that says the data directory or database cannot be written, and a non-zero exit status
- actual: a Python traceback ending in `sqlite3.OperationalError: attempt to write a readonly database`, exit 1, for every command that opens the database, including `tq list`. When the `tq` folder does not exist yet and its parent is read-only, the traceback ends in `PermissionError: [Errno 13] Permission denied: '.../tq'` instead (QA-044). `tq when` is unaffected.
- scenario: QA-043
- fixed-in: fix-database-errors
- commits: 8fe0610181c4abf4ddc9dc073171f978099c99ed


### D-03 A corrupt database file ends in a traceback
- severity: crash
- status: verified
- found: pre-existing
- repro: printf 'not a database' > "$XDG_DATA_HOME/tq/tq.db" && tq list
- expected: one line starting `tq: ` that says the file is not a tq database (and where it is), a non-zero exit status, and the file left as it is
- actual: a Python traceback ending in `sqlite3.DatabaseError: file is not a database`, exit 1, for `tq list` and `tq add`
- scenario: QA-045
- fixed-in: fix-database-errors
- commits: 8fe0610181c4abf4ddc9dc073171f978099c99ed


### D-04 The last day of year 9999 is called "not a real date"
- severity: wrong
- status: verified
- found: pre-existing
- repro: tq when 9999-12-31 23:59
- expected: `Fri 31 Dec 9999 23:59`, or, if the date is out of range, a message that says so; 9999-12-30 09:00 is accepted
- actual: `tq: '9999-12-31 23:59' is not a real date and time.`, exit 1 (also `9999-12-31 00:00` and `dec 31 9999`, in TZ=UTC and TZ=Europe/Berlin). Low impact: no real user needs this date, but the message is untrue. A huge offset such as `+99999999d` gets the same message. Hypothesis: a calculation one day past the date overflows the largest representable year.
- scenario: QA-033
- fixed-in: settle-add-and-due-behavior
- commits: 369e591db86f834c6af957682975103d9c2965a2


### D-05 A due value that starts with a dash is reported as missing
- severity: wrong
- status: verified
- found: pre-existing
- repro: tq when -1h
- expected: the unrecognized-due-time error that lists the accepted forms (task-capture: reject unrecognized due formats; due-preview: same errors as add), exit 1
- actual: `usage: tq when [-h] words [words ...]` and `tq when: error: the following arguments are required: words`, exit 2, although a word was given. `tq add call --due -1h` says `argument --due: expected at least one argument`. Both read as if nothing was typed. Hypothesis: the argument parser takes `-1h` for an option.
- scenario: QA-034
- fixed-in: settle-add-and-due-behavior
- commits: 369e591db86f834c6af957682975103d9c2965a2


### D-06 list accepts abbreviated view options
- severity: rough
- status: verified
- found: pre-existing
- repro: tq list --don
- expected: a usage error, as for any argument other than `--done` or `--bin` (task-list: list accepts only a view option)
- actual: shows the done view, exit 0 (`--bi` shows the bin). `tq add` also accepts abbreviations such as `--pri high`. Harmless in practice, but it differs from the spec and would make a future option starting with the same letters ambiguous.
- scenario: QA-035
- fixed-in: settle-add-and-due-behavior
- commits: 369e591db86f834c6af957682975103d9c2965a2


### D-07 A very long list of IDs ends in a traceback
- severity: crash
- status: verified
- found: pre-existing
- repro: tq done <RANGE:1-40000> (the numbers 1 to 40000 as separate arguments; `tq done $(seq 1 40000)` in a shell)
- expected: one line starting `tq: ` and a non-zero exit status, either the usual "There is no task" message or a statement that too many IDs were given; nothing changes
- actual: a Python traceback ending in `sqlite3.OperationalError: too many SQL variables`, exit 1. Same for `tq rm` and `tq restore`. Hypothesis: all IDs go into one SQL statement, which SQLite limits to about 32000 values. Found in a manual pass and reproduced by the main session; the stand-in QA run could not build such a command until `<RANGE:a-b>` existed.
- scenario: QA-046
- fixed-in: fix-database-errors
- commits: 8fe0610181c4abf4ddc9dc073171f978099c99ed


### D-08 A closed output pipe leaves a stack message and exit status 120
- severity: rough
- status: verified
- found: pre-existing
- repro: tq list | head -0 (here: `tq list` with standard output already closed)
- expected: no message on standard error; the usual quiet end of a command whose reader went away
- actual: `Exception ignored on flushing sys.stdout: BrokenPipeError: [Errno 32] Broken pipe` on standard error and exit status 120. With `head -1` and a short list there is no message, because the reader had not yet gone. Found in a manual pass and reproduced by the main session.
- scenario: QA-047
- fixed-in: fix-database-errors
- commits: 8fe0610181c4abf4ddc9dc073171f978099c99ed


### D-09 A write lock held past the busy timeout ends in a traceback
- severity: crash
- status: verified
- found: pre-existing
- repro: in one terminal hold a write lock for 10 seconds on the database (`python3 -c "import sqlite3,time; c=sqlite3.connect('$XDG_DATA_HOME/tq/tq.db'); c.execute('begin immediate'); time.sleep(10)"`); within that time run `tq add call dentist`
- expected: after about 5 seconds, one line starting `tq: ` that names the database file, says the task database is busy and asks the user to try again, a non-zero exit status; after the lock is released `tq list` shows no task "call dentist" (failure-reporting: database busy for too long)
- actual: a Python traceback from the database library (reported by the architecture audit H-01 and by the main session). Before the fix QA could not reproduce it, because the runner could not hold a lock. Verified in R-17 with `@lock 6` (QA-083) on the installed command: one `tq: ` line naming the database file, asking to try again, exit 1; `tq list` afterwards shows no "call dentist".
- scenario: QA-083
- note: QA-052 is ordinary contention from 16 commands at once, which never reaches the timeout; it passes before and after the fix and is not tagged `@known`.
- fixed-in: fix-database-errors
- commits: 8fe0610181c4abf4ddc9dc073171f978099c99ed

### D-10 An ID of several thousand digits gets an internal-sounding usage error, not "no such task"
- severity: wrong
- status: verified
- found: working-tree
- repro: tq done <one argument of about 4400 digits, e.g. 1234567890 repeated 440 times> (`tq done $(python3 -c 'print("1234567890"*440)')` in a shell; QA-051 holds a full command)
- expected: `tq: There is no task #<the number>.` and exit status 1, as for any other ID that names no task (task-completion and task-removal: an ID of any length that names no task is refused this way); nothing changes
- actual: a usage error, exit status 2: `tq done: error: argument ID: invalid _task_id value: '<all the digits>'`. The message names an internal word (`_task_id`) and repeats the whole number, and it is not the "is not a task ID. Write the number, like 3 or #3." wording used for text that is not an ID. Same for `tq rm`. A 44-digit ID gets the right message. Nothing is changed and there is no traceback. Hypothesis: Python refuses to turn a string of more than 4300 digits into a number, and the argument parser reports that as a generic invalid value. Not checked whether the build before this change behaved the same.
- scenario: QA-051
- fixed-in: settle-add-and-due-behavior
- commits: 369e591db86f834c6af957682975103d9c2965a2


### D-11 A database from a newer tq is refused without naming the file
- severity: rough
- status: verified
- found: bb4afca
- repro: `mkdir -p "$XDG_DATA_HOME/tq" && python3 -c "import sqlite3; sqlite3.connect('$XDG_DATA_HOME/tq/tq.db').execute('PRAGMA user_version = 1000')" && tq list` (QA-085 holds the same starting state as `@db newer`)
- expected: one line starting `tq: ` that names the database file and says it was made by a newer tq and must not be used, a non-zero exit status, and the file left as it is (failure-reporting: a failure to open the task database is reported in one line that names the folder or file concerned; README: a database made by a newer `tq` is refused, never modified)
- actual: `tq: This task database was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.`, exit 1, for list, add, done, rm and restore. The line names no file or folder, so with another file in the way the user cannot tell which one. `tq when` is unaffected. The text is otherwise accurate and clear.
- scenario: QA-085
- fixed-in: settle-database-failures
- verified: R-25 (2026-11-30, working tree, not yet committed): QA-085 (list, add, when), QA-131 (done, rm, restore, list --done, list --bin), QA-115 (undo, purge), QA-123 (watch --once) and QA-124 (watch loop) pass; each prints `tq: The task database <file> was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.` with the database file's path and exit 1; the refusal repeats on the next command (the file is not checked for unchanged content from outside).
- commits: a0ff64143f53fcd30b45bd3496f342e1a6016585

### D-12 A quick check on a database made by a newer tq exits 0 and says nothing
- severity: wrong
- status: verified
- found: working-tree
- repro: mkdir -p "$XDG_DATA_HOME/tq" && python3 -c "import sqlite3; sqlite3.connect('$XDG_DATA_HOME/tq/tq.db').execute('PRAGMA user_version = 1000')" && tq watch --once; echo $?
- expected: one line starting `tq: ` that names the database file and says it cannot be used, exit status 1, and the file left as it is (task-reminders: a task database that watch cannot use, other than a busy one, is reported as every command reports it, with exit status 1; every command refuses a database made by a newer tq, README)
- actual: nothing on standard output or standard error, exit status 0. The same file gives the newer-version message and exit status 1 for `tq list` (QA-085, D-11). Hypothesis: the check reads the schema version and gives no tasks for any version other than the current one, without reporting it; the architecture draft (design D1, "an older or newer schema gives nothing") chose this, and the spec does not allow it for a newer database. Older databases are not in scope of this defect (they are upgraded by other commands, and the quick check does not upgrade them).
- scenario: QA-123
- fixed-in: add-task-notifications
- commits: f072391d5f715a10832a3d76142df51de9868819
- verified: QA-123 passes in the scripted pass of the fixes run (2026-11-29, installed command): `tq watch --once` on a newer database prints the newer-version line and exits 1

### D-13 A newer database under another program's write lock reports "busy" for list and add
- severity: wrong
- status: verified
- found: working-tree
- repro: a database made by a newer tq, while another program holds the write lock for 6 seconds: `tq list` and `tq add x` (QA-149 holds this state with `@db newer`, `@lock 6` and the two commands; the runner's newer database is not in write-ahead-log mode, see below). `tq watch --once` in the same state is not affected (QA-150)
- expected: at once, the newer-version line of settle-database-failures: `tq: The task database <file> was made by a newer version of tq (schema 1000; this version understands up to 3). Upgrade this program instead of using the file.`, exit 1, and no wait (failure-reporting: every command that uses a newer database prints that line; design D3: the version is read before any lock)
- actual: `tq: The task database <file> is busy: another program has been writing to it for more than 5 seconds. Try again.`, exit 1, after about 5 seconds. The message blames the other program, while the real cause is the newer tq. Once the lock is released, the same commands print the newer-version line. Hypothesis, not confirmed: opening the database switches it to write-ahead-log mode before the version is checked, and that switch needs the lock on a database that is not yet in that mode. The runner's newer database is not in that mode (`@keep-wal` refuses it), which the design's "no lock for a database already in write-ahead-log mode" rule would not cover. A real newer tq's database is probably in write-ahead-log mode, so this may not reproduce outside the runner; not checked.
- scenario: QA-149
- fixed-in: settle-database-failures
- commits: a0ff64143f53fcd30b45bd3496f342e1a6016585
- verified: R-26 (2026-11-30, working tree on c56b9fa, installed command): QA-149 passes (`tq list` and `tq add x` print the newer-version line with the database file's path and exit 1, and no busy line, under a 6-second lock; passed in the whole-pack run and in four runs by ID), QA-150 (`tq watch --once`) passes, and the explore QA-902 to QA-908 (qa/scratch/r26-newer-lock.md) shows the same line for every changing command and view under the lock, after a 2- or 3-second lock, and at once for `tq watch --once`. A 6-second lock is longer than the 5-second busy timeout, so the busy line would have shown had the command waited; the runner does not time the command, so "at once" is shown by the output, not measured. The write-ahead-log hypothesis is not checked: no runner state reaches a newer database in that mode

### D-14 A word that starts with a dash is traced as an option name
- severity: wrong
- status: verified
- found: working-tree
- repro: `D=$(mktemp -d); XDG_DATA_HOME=$D tq add call mom; TQ_TRACE=/dev/stdout XDG_DATA_HOME=$D tq 1 --due -2d` (the trace line on standard output holds `"options":["--due","-2d"]` and `"words":0`); and `TQ_TRACE=/dev/stdout XDG_DATA_HOME=$(mktemp -d) tq add -pizza` (the trace line holds `"options":["-pizza"]`)
- expected: outside an error's message, a trace line holds the option names only, never an option's value or a word typed in place of a command (openspec/changes/add-agent-logging/specs/command-trace/spec.md, requirement "A trace line names the command, its options, its task IDs and its exit status, never its free text"; README "Tracing for troubleshooting": "It never holds a title, an option's value or a word typed in place of a command"). So `tq 1 --due -2d` traces `"options":["--due"]`, `"ids":[1]` and `"words":1`, as `tq 3 --due fri` gives `"words":1` (the spec's scenario "The task ID form is traced as id"); `tq add -pizza` traces `"options":[]` with `"error":{"kind":"usage"}`. The refusal's message may quote `-2d`, as the README says a message can.
- actual: `tq 1 --due -2d` traces `"options":["--due","-2d"],"ids":[1],"words":0,"exit":1`; `tq add -pizza` traces `"options":["-pizza"],"ids":[],"exit":2,"error":{"kind":"usage"}`. The exit statuses and the standard error lines are as the spec says.
- scenario: QA-269
- also: QA-270 pins the second case (`tq add -pizza`)
- fixed-in: add-agent-logging
- commits: 332e788973c332254d4a367939f64cf8682449e4
- escaped: none
- verified: R-85 (2026-12-14, working tree, not yet committed, on the add-agent-logging fix): QA-269 and QA-270 pass by ID with no `@known` tag. The trace line of `tq 1 --due -2d` holds `"options":["--due"]` and `"words":1`, and `tq add -pizza` holds `"options":[]` with `"error":{"kind":"usage"}`
- hypothesis (not checked in the code): the trace takes the option names from the raw words, every word that starts with a dash, not from the options the parser knows, so a value that starts with a dash is kept as an option name and is not counted as a word.
