# Design

## Interview

Held on 2026-12-04, before the first change of the unattended run (L-62). The user chose:
the Lead passes G1 and G2 of close-spec-review-findings-2, show-red-import-error,
trim-review-diff and warn-unread-transcripts and closes each, as under L-53; no spending
cap; no push; a grooming that falls due during or after the run is run up to its plan
brief, which stays the user's. No product question was asked: the user accepted F-01 to
F-12 as proposed at the spec review of 2026-12-04, and the probes below show the code
already does what each proposal states.

## D1. Probes (2026-12-04, throwaway data directory)

| Command | Result | Status |
|---|---|---|
| `tq add call --due`, `tq add call --due -p high` | standard error `tq add: error: argument --due: expected at least one argument`; `tq list` then prints `No tasks.` | 2 |
| `tq 0` | `tq: There is no task #0.` | 1 |
| `tq 007` (no #7) | `tq: There is no task #7.` | 1 |
| `tq 1 --due +1h \| head -0` | `tq list` then shows #1 with its new due time | 141 (SIGPIPE in the shell) |
| `tq dup 1 \| head -0` | `tq list` then shows #1 and the copy #2 | 141 |
| `tq rm 1; tq done 2; tq 2 1 --due +1h` | `tq: Task #1 is in the bin; restore it first with: tq restore 1` | 1 |

Code facts: the default-time check uses `moment <= local_now`
(`src/tq/domain/due/resolve.py:108`), so at exactly 09:00 `tq add review --due today` gives
`Today at 09:00 has already passed.` and its hint; the reminder query uses `due_utc <= ?`
(`src/tq/storage/reminders.py:27`); the busy wait is `busy_timeout_seconds = 5` in the
installed `config.toml` (line 16).

## D2. The delta specs

Each MODIFIED requirement is copied whole from its main spec, then changed only as listed.
Requirement paragraphs stay under 500 characters (`--strict`).

- **failure-reporting:** MODIFIED "A closed output pipe ends quietly" (F-02) adds `dup` and
  the task ID form with `--due` to its list, and the scenarios "Reader of dup output goes
  away" (`tq dup 1`, then `tq list` shows #1 and the copy #2) and "Reader of reschedule
  output goes away" (`tq 1 --due +1h`, then `tq list` shows `#1  -  Tue 24 Nov 09:00
  call`), shaped like "Reader of rm output goes away". MODIFIED "Mistakes in an add command
  are reported before the database is used" says "due expression" (F-11).
- **task-storage:** ADDED "A changing command waits up to five seconds for a writer" (F-06)
  with "Database busy for a moment". It goes here, not in failure-reporting, which F-13
  already finds too broad (B-132 is not triggered). Past five seconds, failure-reporting's
  "Database busy for too long" applies. MODIFIED "A stored task survives interrupts and
  crashes" (F-07) makes "Command interrupted during add" concrete (design, "What
  interrupted means").
- **task-capture:** RENAMED "Due value spanning several words" to "Due expression spanning
  several words", MODIFIED (F-03, F-11) with "`--due` with no due words SHALL be a usage
  error, exit status 2" and the scenario "Due option without a value refused by add".
  RENAMED "A due value may start with a dash" to "A due expression may start with a dash".
  MODIFIED "Titles that start with a dash", "Mistakes are reported before the title prompt"
  and "The example of a time is a whole add command": "due value" becomes "due
  expression"; in the last one the echoed words are "the words of the due expression".
  "Add a task from the command line" is not modified: its text (line 10) already says "a due
  expression" and holds no "due value" (a finding in the drafting report).
- **task-show:** ADDED "An unknown ID in the task ID form is named without leading zeros"
  (F-04) with "ID 0 is an unknown ID for the ID form" and "An ID with leading zeros is named
  without them by the ID form". MODIFIED "Showing tasks does not wait for a writer" (F-10).
- **task-list, task-purge:** MODIFIED "Reading the tasks does not wait for a writer" and
  "Purge lists its tasks without waiting for a writer" (F-10): "a task database that this
  version of `tq` has already opened (so it needs no upgrade)", identical in all three.
- **due-expressions:** MODIFIED "Default time for date-only input" (F-05): "has already
  passed or is now", for `today`, a date with its year, a weekday and a month and day, with
  the scenario "Today at exactly the default time" (same message and hint as "Today with
  the default time already passed"). MODIFIED "12-hour and named times of day" (F-12) gains
  "Midnight as a word".
- **task-reminders:** MODIFIED "Each task is reminded once" (F-08): "came due at or before
  the time of the check", with "Reminded at exactly its due time".
- **task-rescheduling:** MODIFIED "Only active tasks are rescheduled" (F-09) gains "Task in
  the bin refused by reschedule before a done task". MODIFIED "A new due time is read as add
  reads it" (F-11): "the due words" becomes "the words of the due expression". The brief
  asked for it only where the text uses "due words" for the whole expression; it uses them
  for the echoed words, so this follows F-11's rule for echoed words, as for task-duplication.
- **task-duplication:** MODIFIED "A copy's due time is read as add reads it" (F-11): the
  same change.

### Scenario renames and the Purpose are Lead edits at archive

OpenSpec refuses a MODIFIED block that drops a scenario's old name, and refuses a
requirement present in both REMOVED and ADDED under one name (both probed). So a delta
cannot rename a scenario inside a requirement whose name stays. The five scenarios of F-11
are renamed by the Lead at archive, in the main spec and in the Gherkin feature file in one
step, so that `check_traceability.py` passes before and after. Until then every delta
keeps the old scenario name:

| Spec | Old name | New name |
|---|---|---|
| task-capture | Due value starting with a dash | Due expression starting with a dash |
| task-capture | Bad due value reported before the title prompt | Bad due expression reported before the title prompt |
| failure-reporting | Bad due value reported although the database is unusable | Bad due expression reported although the database is unusable |
| due-preview | Preview of a due value starting with a dash | Preview of a due expression starting with a dash |
| program-help | Due value with an apostrophe quoted in single quotes | Due expression with an apostrophe quoted in single quotes |

The folders `specs/due-preview/` and `specs/program-help/` hold only a note and no delta,
and are removed by the Lead (a drafter deletes nothing); the two specs change at archive by
the renames alone.

The Purpose of failure-reporting (F-01) is not part of a delta either. At archive the Lead
sets its parenthesis to "(an `add` whose output is cut off still asks for the title and
stores the task)". In the same edit, task-storage's Purpose gains "and that a changing
command waits up to five seconds for another program's write lock" (the change's spec
review, F-05).

### What interrupted means (F-07)

The current test (`tests/support/steps_capture.py`, `_when_interrupted`) interrupts a real
writer: `crash_writer.kill_writer_mid_transaction()` starts a second process that begins a
write on the task database and is killed before it commits. "At any point" therefore means
"killed in the middle of its transaction". The scenario keeps its name ("Command
interrupted during add" does not say "at any point"). Its new steps keep that means: the
GIVEN stores "first", the WHEN kills a writer that was adding "second", and the THENs read
the result through `tq list` and a following `tq add third`.

## D3. Test strategy and mutations

Behavior layer: every new or changed scenario gets a Gherkin scenario of the same name in
the spec's feature file, in-process through `cli.main(argv, stdin, now, settings)` with the
injected clock. The closed-pipe scenarios use the real pipe of `steps_failures.py`
(`_run_into_pipe`); the step regexes there (`done|undo|rm|restore|purge --yes`, `add ...`)
are extended for `tq dup 1` and `tq 1 --due +1h`. "Database busy for a moment" follows
"Database busy for too long": a behavior scenario with the shortened busy timeout
(`write_lock.py`, 0.2 s) and a lock released by a timer well inside it, and one end-to-end
test beside `test_a_lock_held_past_the_real_timeout` in `tests/e2e/test_failures_e2e.py`
with the real 5 s timeout and a lock held for about one second. No other new scenario needs
an end-to-end test: the neighbours of the rest are behavior only.

Every new test passes on the current code, so each is accepted with `--passing` once the
Lead's mutation turns it red; the Lead restores the code after each:

| Scenario | Mutation that must turn it red |
|---|---|
| Today at exactly the default time | `<=` to `<` in `src/tq/domain/due/resolve.py:108` (the message becomes "is in the past or now") |
| Reminded at exactly its due time | `<=` to `<` in `src/tq/storage/reminders.py:27` |
| Task in the bin refused by reschedule before a done task | swap `check_none_in_bin(tasks)` and `check_none_done(tasks)` (`src/tq/storage/rescheduling.py:41-42`) |
| Database busy for a moment | behavior: `open_connection(db_path, 0)` in place of `settings.busy_timeout_seconds` at `src/tq/storage/task_store.py:61`; end to end: `busy_timeout_seconds = 0.001` in `src/tq/config.toml:16` |
| Reader of dup output goes away | print the confirmation and flush before the copy is stored, in `dup_command` (`src/tq/cli/schedule.py:58`) |
| Reader of reschedule output goes away | the same in `_reschedule` (`src/tq/cli/schedule.py:112`) |
| ID 0 is an unknown ID for the ID form; An ID with leading zeros is named without them by the ID form | zero-pad the number in the unknown-ID error: `f"{digits_of(task_id):0>3}"` in `src/tq/domain/errors.py:111` (`#000`, `#007`) |
| A very long unknown ID refused by the ID form | cut the number to 19 digits: `digits_of(task_id)[:19]` in `src/tq/domain/errors.py:111` |
| An ID with leading zeros is named without them by the ID form with --due | the zero-pad mutation of `errors.py:111` above |
| Unknown ID refused by reschedule before a task in the bin | `load_tasks` (`src/tq/storage/rescheduling.py`, called at line 40) drops unknown IDs instead of refusing them, so the bin check speaks first |
| Due option without a value refused by add | `nargs="+"` to `nargs="*"` for `--due` in `src/tq/cli/capture_parsers.py:38` |
| Midnight as a word | drop `"midnight"` from `_NAMED` in `src/tq/domain/due/times.py:18` |
| Command interrupted during add (concrete) | none in `src/tq/`: the add is atomic by SQLite's commit, not by a line of `tq`. A test-side mutation instead: after the kill, `crash_writer.py` overwrites the database file's first 100 bytes, so `tq list` and `tq add third` fail and the scenario must go red |
| Scenarios whose wording only changed (F-10, F-11) | none: only the text changed |

## Package tree and layers

No source file changes and no layer rule changes.

## Lint tools and coverage

Unchanged: ruff (lint and format, `--no-cache`), mypy strict, pytest with 100% branch
coverage of `src/` and `scripts/`. No new abstraction. No public function is added; the one
signature the tests call is `cli.main(argv, stdin, now, settings) -> int`.

## ADR candidates

None: no decision outlives this change.

## Estimate

Medium: 10 specs, 3 test-engineer runs in parallel, no software-engineer run, 10 Lead
mutations and five scenario renames at CLOSE. $12-26 and 30-75 min from G1 to G2, as B-131
estimated; comparable to close-spec-review-findings ($13.62, 27 min, also specs and tests
only with three parallel test runs) and close-spec-gaps ($18.80, 75 min).

## Risks

- This change, low/low: the end-to-end "Database busy for a moment" depends on timing (a
  lock held about one second against the real five-second wait) and could fail under a
  loaded parallel gate run. Mitigation: the four-second margin, and the lock released by
  the helper's own timer, not by a sleep in the test. Review: the first gate run that
  fails it; then the margin widens.
- This change, low/low: the five scenario renames happen at CLOSE, after G2's review.
  Mitigation: they rename names only, with steps unchanged, and the gate command with the
  traceability check runs before the archive commit.
