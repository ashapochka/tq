# Defects

Every defect found by the QA engineer, from discovery to a verified fix. Format and
rules are in `qa/README.md`; `tests/unit/test_qa_files.py` checks them.

### D-01 A task ID beyond 64 bits ends in a traceback
- severity: crash
- status: open
- found: pre-existing
- repro: tq done 99999999999999999999
- expected: one line `tq: There is no task #99999999999999999999.` and a non-zero exit status, as for any unknown ID (task-completion, task-removal: refuse unknown task IDs); nothing changes
- actual: a Python traceback ending in `OverflowError: Python int too large to convert to SQLite INTEGER`, exit 1. Same for `tq rm` and `tq restore`, and for any ID from 9223372036854775808 up; 9223372036854775807 gives the proper one-line error. Nothing is changed (checked with `tq done 1 99999999999999999999`, after which #1 is still active). Hypothesis: the ID is passed to SQLite without a range check.
- scenario: QA-031
- deferred: B-18


### D-02 A read-only data directory ends in a traceback
- severity: crash
- status: open
- found: pre-existing
- repro: chmod a-w "$XDG_DATA_HOME/tq" && tq list
- expected: one line starting `tq: ` that says the data directory or database cannot be written, and a non-zero exit status
- actual: a Python traceback ending in `sqlite3.OperationalError: attempt to write a readonly database`, exit 1, for every command that opens the database, including `tq list`. When the `tq` folder does not exist yet and its parent is read-only, the traceback ends in `PermissionError: [Errno 13] Permission denied: '.../tq'` instead (QA-044). `tq when` is unaffected.
- scenario: QA-043
- deferred: B-18


### D-03 A corrupt database file ends in a traceback
- severity: crash
- status: open
- found: pre-existing
- repro: printf 'not a database' > "$XDG_DATA_HOME/tq/tq.db" && tq list
- expected: one line starting `tq: ` that says the file is not a tq database (and where it is), a non-zero exit status, and the file left as it is
- actual: a Python traceback ending in `sqlite3.DatabaseError: file is not a database`, exit 1, for `tq list` and `tq add`
- scenario: QA-045
- deferred: B-18


### D-04 The last day of year 9999 is called "not a real date"
- severity: wrong
- status: open
- found: pre-existing
- repro: tq when 9999-12-31 23:59
- expected: `Fri 31 Dec 9999 23:59`, or, if the date is out of range, a message that says so; 9999-12-30 09:00 is accepted
- actual: `tq: '9999-12-31 23:59' is not a real date and time.`, exit 1 (also `9999-12-31 00:00` and `dec 31 9999`, in TZ=UTC and TZ=Europe/Berlin). Low impact: no real user needs this date, but the message is untrue. A huge offset such as `+99999999d` gets the same message. Hypothesis: a calculation one day past the date overflows the largest representable year.
- scenario: QA-033

### D-05 A due value that starts with a dash is reported as missing
- severity: wrong
- status: open
- found: pre-existing
- repro: tq when -1h
- expected: the unrecognized-due-time error that lists the accepted forms (task-capture: reject unrecognized due formats; due-preview: same errors as add), exit 1
- actual: `usage: tq when [-h] words [words ...]` and `tq when: error: the following arguments are required: words`, exit 2, although a word was given. `tq add call --due -1h` says `argument --due: expected at least one argument`. Both read as if nothing was typed. Hypothesis: the argument parser takes `-1h` for an option.
- scenario: QA-034

### D-06 list accepts abbreviated view options
- severity: rough
- status: open
- found: pre-existing
- repro: tq list --don
- expected: a usage error, as for any argument other than `--done` or `--bin` (task-list: list accepts only a view option)
- actual: shows the done view, exit 0 (`--bi` shows the bin). `tq add` also accepts abbreviations such as `--pri high`. Harmless in practice, but it differs from the spec and would make a future option starting with the same letters ambiguous.
- scenario: QA-035

### D-07 A very long list of IDs ends in a traceback
- severity: crash
- status: open
- found: pre-existing
- repro: tq done <RANGE:1-40000> (the numbers 1 to 40000 as separate arguments; `tq done $(seq 1 40000)` in a shell)
- expected: one line starting `tq: ` and a non-zero exit status, either the usual "There is no task" message or a statement that too many IDs were given; nothing changes
- actual: a Python traceback ending in `sqlite3.OperationalError: too many SQL variables`, exit 1. Same for `tq rm` and `tq restore`. Hypothesis: all IDs go into one SQL statement, which SQLite limits to about 32000 values. Found in a manual pass and reproduced by the main session; the stand-in QA run could not build such a command until `<RANGE:a-b>` existed.
- scenario: QA-046
- deferred: B-18

### D-08 A closed output pipe leaves a stack message and exit status 120
- severity: rough
- status: open
- found: pre-existing
- repro: tq list | head -0 (here: `tq list` with standard output already closed)
- expected: no message on standard error; the usual quiet end of a command whose reader went away
- actual: `Exception ignored on flushing sys.stdout: BrokenPipeError: [Errno 32] Broken pipe` on standard error and exit status 120. With `head -1` and a short list there is no message, because the reader had not yet gone. Found in a manual pass and reproduced by the main session.
- scenario: QA-047
