# Design

## Interview

No interview was held. The probes of 2026-12-07 (L-62), below, answer the three wording
choices B-154 names (F-01, F-02, F-08), so the proposal writes down the current behavior
and the G1 brief asks the user to confirm each choice. The user accepted F-01 to F-10 as
proposed at the spec review of 2026-12-07. At G1 (2026-12-07T12:49Z) the user replied
"apply" to the brief that recommended the current behavior for all three choices: help
words after `add`'s `--` are a title, storage failures exit with status 1, and plain
`tq watch` creates the task database.

## D1. Probes (2026-12-07, throwaway data directory)

| Command | Result | Status |
|---|---|---|
| `tq add -- -h`, then `tq add -- --help` | `added #1  -h`, `added #2  --help`; `tq list` shows both titles | 0 |
| `tq 8 7 8` (no such tasks) | `tq: There is no task #8. There is no task #7.` | 1 |
| `tq add call --due fri 5pm dentist` and `tq add --due fri 5pm dentist` | the same error: the accepted forms, then `Only 'fri 5pm' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.` | 1 |
| `tq watch --once` and `tq list` with `XDG_DATA_HOME=/mnt/c/Temp/tqprobe` | the `/mnt` line of failure-reporting | 1 |
| `tq add` (no title words) with the data location's folder mode 000 | `tq: Cannot open the data location <folder>: permission denied. Check that you may open that folder and read and write the files in it.`, no `Title:` prompt | 1 |
| `tq add` (no title words, stdin `title x`) with `tq.db` a text file | `Title: ` printed, then `tq: <file> is not a tq task database. It has not been changed; move it aside to start a new one.` | 1 |
| `tq watch` for 3 s, then SIGINT, data location not existing yet | the start line; the data location and `tq.db` now exist | (Ctrl-C) |
| `tq watch --once`, data location not existing yet | nothing printed, nothing created | 0 |
| `tq` with ID 1 given 1001 times (task #1 exists) | `tq: At most 1000 task IDs can be given at once; 1001 were given.` | 1 |

Code facts: `add` splits its arguments at the first `--` before it reads any option
(`src/tq/cli/capture.py:43-44`), so help words after it never reach the help check
(`src/tq/cli/capture_parsers.py:61`); every `TqError` ends a command with `EXIT_REFUSED`,
which is 1 (`src/tq/cli/exits.py:19`, `src/tq/cli/__init__.py:91`); the next time of day is
strictly after now (`src/tq/domain/due/resolve.py:100`).

## D2. The delta specs

Each MODIFIED requirement is copied whole from its main spec, then changed only as listed.
Requirement paragraphs stay under 500 characters (`--strict`).

- **program-help:** MODIFIED "Help is printed on standard output" (F-01): after "whatever
  its own requirements say about its other options" it adds ", except after `add`'s `--`
  separator, where they are title words (task-capture)". New scenario "Help words after
  the separator of add are a title": `tq add -- -h`, then `tq add -- --help` print
  `added #1  -h` and `added #2  --help`, each exits 0, and `tq list` shows both.
- **task-capture:**
  - MODIFIED "Due expression spanning several words" (F-04): "A due expression that
    swallows the title words SHALL be rejected with an error that mentions the `--`
    separator." becomes "A due expression in no accepted form whose leading words read as
    a due time SHALL get due-expressions' error, ending with a sentence naming the longest
    such run of words and saying to put the title first or write `--` after it, with or
    without title words before `--due`." New scenario "Title words on both sides of the due
    expression": `tq add call --due fri 5pm dentist` creates no task, the error lists the
    accepted forms and ends with `Only 'fri 5pm' reads as a due time. If the rest is your
    title, put the title first, or write -- after the due time.`, status 1. Changed
    scenario "Due words before the title without a separator" (the change's spec review,
    F-03): its THEN says the error lists the accepted forms and ends with `Only 'tomorrow
    9am' reads as a due time. If the rest is your title, put the title first, or write --
    after the due time.`, then status 1, in place of "an error mentioning the `--`
    separator".
  - MODIFIED "Mistakes are reported before the title prompt" (F-06): text unchanged; new
    scenarios "Data location that cannot be entered refused before the title prompt" (its
    GIVEN in failure-reporting's words: the data location holds a task database and the
    user has no permission at all on it; the change's spec review, F-01) and "Database
    that is not a task database reported after the title prompt".
- **task-show:**
  - MODIFIED "An unknown ID in the task ID form is named without leading zeros" (F-03):
    adds "Several unknown IDs SHALL be named in one line, each once, in the order first
    given, as `done` names them (task-completion)." New scenario "Several unknown IDs
    refused by the ID form": `tq 8 7 8` prints `tq: There is no task #8. There is no task
    #7.`, status 1; and "Several unknown IDs refused by the ID form with --due" (the
    change's spec review, F-05): `tq 8 7 8 --due +1h`, the same line and status (probed:
    it holds).
  - MODIFIED "At most 1000 task IDs per task ID form" (F-05): text unchanged; new scenario
    "Repeated IDs count towards the limit for the ID form", shaped like done's "Repeated
    IDs count towards the limit for ...".
- **task-reminders:** MODIFIED "A rescheduled task is reminded at its new due time" (F-07):
  text unchanged; new scenario "A task whose due time was removed is not reminded". Its
  last line is `#1  -  -  call mom`, the list format of a task with no due time and the
  default priority (task-list).
- **task-storage:** MODIFIED "Which commands create the data location" (F-08): text
  unchanged; new scenario "Plain watch creates the task database".
- **due-expressions:** MODIFIED "A time of day alone" (F-09): text unchanged; new scenario
  "Time of day equal to now".
- **failure-reporting:** MODIFIED "Storage failures are reported in one line" and "A data
  location under /mnt is refused" (F-02): "a non-zero status" and "a non-zero exit
  status" become "exit status 1"; every scenario of the two that says "exits with a
  non-zero status" says "exits with status 1". Scenario names are unchanged.

task-capture's scenario "Windows mount refused before the title prompt" (in the
requirement above, main spec line 201) said "exits with a non-zero status"; it says "exits
with status 1" too, so that no spec promises only "non-zero" for a storage refusal (F-02).
Its mutation is the `EXIT_REFUSED = 2` of D3.

### The Purposes are Lead edits at archive

A Purpose is not part of a delta. At archive the Lead sets due-preview's Purpose to say "a
due expression" (F-10), and failure-reporting's Purpose to say "exit status 1" in place of
"a non-zero exit status" (F-02), as the model change did for its Purpose edits.

## D3. Test strategy and mutations

Behavior layer only: every new or changed scenario gets a Gherkin scenario of the same name
in the spec's feature file, in-process through `cli.main(argv, stdin, now, settings)` with
the injected clock. Corrected during apply (code review F-06): "Plain watch creates the task
database" runs through the existing step for a `tq watch` for some minutes and Ctrl-C
(`tests/support/steps_reminders.py`), which calls `run_watch` with a fake clock and sleep
rather than `cli.main`, as every plain-watch scenario does, because `main` cannot be given
them. The neighbours of the new scenarios have no end-to-end test that these
need: "Quick check on a Windows mount refused" is behavior only, and the end-to-end watch
test of Ctrl-C (`tests/product/e2e/test_watch_e2e.py`) already covers a real `tq watch`.
No end-to-end test is added.

Every new test passes on the current code, so each is accepted with `--passing` once the
Lead's mutation turns it red; the Lead restores the code after each:

| Scenario | Mutation that must turn it red |
|---|---|
| Help words after the separator of add are a title | pass `argv` in place of `before` to `read_add_arguments` in `src/tq/cli/capture.py:44`: `tq add -- -h` prints the help |
| Title words on both sides of the due expression | `understood == 0` to `understood >= 0` in `src/tq/service/due_text.py:41`: the error no longer says `Only 'fri 5pm' reads as a due time.` |
| Data location that cannot be entered refused before the title prompt | delete `check_data_location(settings)` at `src/tq/cli/capture.py:97`: `Title:` is printed first |
| Database that is not a task database reported after the title prompt | add `open_task_service(settings).close()` before `return ask("Title: ", stdin)` at `src/tq/cli/capture.py:98`: the error comes before the prompt |
| Several unknown IDs refused by the ID form | `list(dict.fromkeys(ids))` to `list(ids)` at `src/tq/storage/rows.py:53`: `#8` is named twice |
| Several unknown IDs refused by the ID form with --due | the same mutation of `rows.py:53` (`load_tasks` serves rescheduling too, `src/tq/storage/rescheduling.py:40`) |
| Due words before the title without a separator (tightened) | the `understood >= 0` mutation of `due_text.py:41` above |
| Repeated IDs count towards the limit for the ID form | `len(ids) > limit` to `len(set(ids)) > limit` at `src/tq/domain/task_ids.py:58` |
| A task whose due time was removed is not reminded | `SET due_utc = ?` to `SET due_utc = COALESCE(?, due_utc)` at `src/tq/storage/rescheduling.py:45`: `--due none` keeps the due time, so the task is reminded |
| Plain watch creates the task database | delete the open, the `list_tasks` read and the close, `src/tq/cli/watch.py:135-139`: nothing creates the database |
| Time of day equal to now | `today > local_now` to `today >= local_now` at `src/tq/domain/due/resolve.py:100`: due today at 09:00, not tomorrow |
| The changed scenarios of failure-reporting (exit status 1) | `EXIT_REFUSED = 1` to `EXIT_REFUSED = 2` at `src/tq/cli/exits.py:19`: storage failures exit 2 |

## Package tree and layers

No source file changes and no layer rule changes.

## Lint tools and coverage

Unchanged: ruff (lint and format, `--no-cache`), mypy strict, pytest with 100% branch
coverage of `src/` and `scripts/`. No new abstraction. No public function is added; the one
signature the tests call is `cli.main(argv, stdin, now, settings) -> int`.

## ADR candidates

None: no decision outlives this change.

## Estimate

Medium: ten findings across eight specs (seven with deltas, due-preview at
archive), 9 new scenarios and 10 changed requirements (the two of failure-reporting with
10 changed scenarios), three test-engineer runs in parallel, no software-engineer run,
10 Lead mutations. $12-26 and 30-75 min from G1 to G2; comparable to
close-spec-review-findings ($13.62) and close-spec-review-findings-2 ($12.69).

## Risks

- This change, low/low: a new test fails on the current code, which shows a defect; it
  then gets a fast-lane fix inside this change and the scope grows. Review: the first red
  test before a mutation.
