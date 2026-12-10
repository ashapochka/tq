# Design

## Interview

This change is the second of a run the user chose on 2026-12-10: regroup-spec-requirements,
then clarify-spec-wording. The user's answers: spending cap: none; push each accepted change:
yes. No product question was asked: the Lead's probes answered them.

## D1. Probes

The Lead's probes of 2026-12-10, in a throwaway data directory:

| Command | Result |
|---|---|
| `tq add x --due 25/11 10:00`, `--due 13-4`, `--due 11-25` | each prints `tq: '<value>' could be day-month or month-day. Write the date as YYYY-MM-DD, or use a month name, for example 2026-04-03 or apr 3.`, exit 1, nothing added |
| on 10 December 2026, `tq add x --due feb 29` and `--due 29 feb` | `added #1  x feb 29  (due Tue 29 Feb 2028 09:00)`, exit 0 |
| `tq add x --due feb 29 2027` | `'feb 29 2027' is not a real date and time.` with the accepted forms, exit 1 |

Code facts:

- A numeric date that is not `YYYY-MM-DD` is refused by one pattern check before any reading of
  its numbers (`src/tq/domain/due/dates.py:111-115`).
- A month and day without a year search up to 9 years for one where the date exists and is in
  the future (`src/tq/domain/due/resolve.py:21, 124-133`).
- Every list view, the bin included, is one plain read with no write lock
  (`src/tq/storage/task_store.py:117-135`, `src/tq/service/tasks.py:50-60`).
- `purge` erases a list of IDs read beforehand and refuses, erasing nothing, when any has left
  the bin (`src/tq/storage/erasure.py:32-51`), with `--yes` too.

## D2. The delta specs

Each MODIFIED requirement copies its text and every one of its scenarios word for word from
the main spec, changed only as listed. Requirement paragraphs stay under 500 characters
(`--strict`).

- **due-expressions:**
  - MODIFIED "Reject ambiguous numeric dates" (F-01): the text becomes "The system SHALL reject
    a numeric date that does not start with a four-digit year (such as `3/4`, `25/11`,
    `03.04.2026` or `11-25`), since it does not guess the order of its day and month, with exit
    status 1, and SHALL NOT change the task database. The error SHALL suggest an unambiguous
    form." New scenario "Day above twelve in a numeric date refused": `tq add review --due
    25/11 10:00` creates no task, prints an error that starts `tq: '25/11' could be day-month
    or month-day.` and exits with status 1.
  - MODIFIED "Month-name dates" (F-02): the second sentence becomes "Without a year it SHALL use
    the earliest year in which that day exists and the due time is in the future, so that
    `feb 29` is the next leap day." New scenario "Leap day without a year": on 24 November
    2026, `tq add leap --due feb 29` creates a task with a due time of 29 February 2028 at
    09:00.
- **task-list:** MODIFIED "Reading the tasks does not wait for a writer" (F-05): text
  unchanged; new scenario "Listing the bin view while another program writes", modelled on
  "Listing the done view while another program writes": after `tq add first` and `tq rm 1`,
  with another program holding a write lock for longer than five seconds, `tq list --bin`
  prints one task line, for task 1 "first", and exits with status 0 before the lock is
  released.
- **task-rescheduling:**
  - MODIFIED "Reschedule tasks with --due" (F-06): "when the task ID form (task-show) has
    `--due` and a due time, give each named task that due time" becomes "when the task ID form
    (task-show) has `--due` and a due expression or `none`, give each named task the due time
    it reads as, or none". Scenarios unchanged.
  - MODIFIED "A new due time is read as add reads it" (F-07): "The priority, title and other
    times stay as they were." becomes "The priority and title stay as they were." Scenarios
    unchanged.
- **task-purge:** MODIFIED "Purge of the whole bin erases only what it listed" (F-08): "The
  system SHALL erase, for `purge --all`, only the tasks it listed" becomes "The system SHALL
  erase, for `purge --all`, only the tasks in the bin when it read them, which are those it
  lists when it asks: nothing when one of them has left the bin before it erases them, and
  never a task that reached the bin after it read them." The rest is unchanged, and so are the
  scenarios, but for the new scenario "A task erased while purge of the whole bin asks keeps
  the bin" (the change's spec review, F-03): `tq purge --yes 1` in another terminal before the
  answer, then `y`; `tq: There is no task #1.`, status 1, task 2 still in the bin.

From the change's spec review (`docs/reviews/spec-review/2026-12-10-clarify-spec-wording.md`),
also:

- **due-expressions, "Month-name dates"** (F-02): adds "A day that does not exist in the year
  given, or in any year, SHALL be refused as \"A date or time outside the calendar or the clock
  lists the accepted forms\" says.", with the new scenarios "Month-name date in a year without
  that day refused" (`tq add leap --due feb 29 2027`) and "Month-name date that never exists
  refused" (`tq add leap --due feb 30`), each `tq: '<value>' is not a real date and time.`,
  status 1, no task (probed 2026-12-10: so does `apr 31`).
- **due-expressions, MODIFIED "Default time for date-only input"** (F-01): "a month and day
  without a year as the same date next year" becomes "a month and day without a year as
  \"Month-name dates\" says", so that the two requirements agree on 29 February; new scenario
  "Leap day given on a leap day after its default time": on Tuesday 29 February 2028 at
  10:00, `tq add leap --due feb 29` is due 29 February 2032 at 09:00.

## D3. Test strategy and mutations

Behavior layer only. The seven new scenarios become Gherkin scenarios of the same name in
`due_expressions.feature`, `task_list.feature` and `task_purge.feature`, under their requirements' comment lines,
in-process through `cli.main(argv, stdin, now, settings)` with the injected clock and the
existing lock fixture. The behavior already holds (D1), so each is accepted with `--passing`
once the Lead's mutation turns it red; the Lead restores the code after each:

| Scenario | Mutation that must turn it red |
|---|---|
| Day above twelve in a numeric date refused | `if _AMBIGUOUS.fullmatch(first):` to `if _AMBIGUOUS.fullmatch(first) and "25" not in first:` at `src/tq/domain/due/dates.py:111`: `25/11` falls to the month-name reading, whose error is another |
| Leap day without a year | `_YEARS_TO_SEARCH = 9` to `_YEARS_TO_SEARCH = 2` at `src/tq/domain/due/resolve.py:21`: no year with 29 February is searched |
| Listing the bin view while another program writes | `with reported_as_tq_errors(self._db_path, self._settings):` in `all_tasks` to `with reported_as_tq_errors(self._db_path, self._settings), transaction(self._connection):` at `src/tq/storage/task_store.py:133`: the read takes the write lock and waits |
| Leap day given on a leap day after its default time | the same `_YEARS_TO_SEARCH = 2`: 2028's day has passed and 2029 has none |
| Month-name date in a year without that day refused | `FixedDate(date(int(rest[0]), month, day))` to `FixedDate(date(int(rest[0]), month, min(day, 28)))` at `src/tq/domain/due/dates.py:145`: 28 February 2027 is accepted |
| Month-name date that never exists refused | delete `date(_LEAP_YEAR, month, day)` at `src/tq/domain/due/dates.py:146`: `feb 30` reaches the year search, which finds no year and fails otherwise |
| A task erased while purge of the whole bin asks keeps the bin | in `purge` (`src/tq/storage/erasure.py`), keep only the IDs that still have a row before `load_tasks`: task 2 is erased and the command exits 0 |

The wording-only edits (F-06, F-07, F-08) change no scenario and need no test.

## Package tree and layers

No source file changes and no layer rule changes. Specs and feature files only.

## Lint tools and coverage

Unchanged: ruff (lint and format, `--no-cache`), mypy strict, pytest with 100% branch coverage
of `src/` and `scripts/`. No new abstraction. No public function is added; the one signature
the new tests call is `cli.main(argv, stdin, now, settings) -> int`.

## Estimate

Small: 4 delta specs, 7 new scenarios, one test-engineer run, no maker of code.
$5-12 and 20-40 minutes from G1 to G2 (the plan's estimate).

## Risks

None above low.

## ADR candidates

None: no decision outlives this change.
