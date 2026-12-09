# Design

## Interview

No interview was held. The probes of 2026-12-08 (L-62), below, answer every finding, and
the review's decisions say F-01 to F-08 and F-12 specify current behavior. One wording
choice goes to the user as an open question at G1 (F-06: the example of a time in a
reschedule's error repeats a repeated ID as often as it was given), with the recommendation
of the current behavior. At G1 (2026-12-08T18:23Z) the user replied "apply" to the brief
that recommended the current behavior: the example keeps a repeated ID.

## D1. Probes (2026-12-08, throwaway data directory)

| Command | Result | Status |
|---|---|---|
| `tq <ID of 1234567890 written 440 times>` and the same with `--due +1h` (task #1 exists) | `tq: There is no task #<those 4400 digits>.` | 1 |
| `tq dup 0` / `tq dup 007` / `tq dup 99999999999999999999` / `tq dup <4400 digits>` | `tq: There is no task #0.` / `#7.` / `#99999999999999999999.` / `#<4400 digits>.` | 1 |
| `tq 1 --due fri 5pm call` and `tq dup 1 --due fri 5pm call` | the accepted-forms error ending `Only 'fri 5pm' reads as a due time.` with no title advice | 1 |
| `tq add call --due fri 5pm call` (for contrast) | the same error, then ` If the rest is your title, put the title first, or write -- after the due time.` | 1 |
| `tq dup 1 --due blah --due +1h` | `added #4  first  (due …)`: the last `--due` wins | 0 |
| `tq dup "#01" --due today` at 18:57 | `tq: Today at 09:00 has already passed. Give a time, for example: tq dup 1 --due today 17:00.` | 1 |
| `tq purge` | usage line, then `tq purge: error: give task IDs, or --all for every task in the bin` | 2 |
| `tq purge 1 --all` | usage line, then `tq purge: error: give task IDs or --all, not both` | 2 |
| `tq 2 2 1 --due today` after 09:00 | `tq: Today at 09:00 has already passed. Give a time, for example: tq 2 2 1 --due today 17:00.` (the repeated ID stays) | 1 |
| `tq 1 2 4` with #1 done and in the bin, #2 due, #4 no due | `#1  -  - (done, in the bin)  one` / `#2  -  Tue 8 Dec 21:57       two` / `#4  -  -                     four`: titles aligned, no trailing space | 0 |
| while a second connection holds `BEGIN IMMEDIATE`: `tq purge --yes 7`, `tq purge --yes 1` (#1 active), `tq purge --all` (empty bin) | `tq: There is no task #7.` (1), `tq: Task #1 is not in the bin; remove it first with: tq rm 1` (1), `Nothing in the bin.` (0), each in 0.04 s or less | as listed |

Code facts: the ID is read in pieces of 1000 digits, so no piece meets Python's 4300-digit
limit (`src/tq/domain/digits.py:11-31`, `src/tq/domain/task_ids.py:44`) and the error names it
through `digits_of` (`src/tq/domain/errors.py:111`); only `add` adds the title advice
(`src/tq/cli/capture.py:56-57`), `dup` and the ID form do not; `--due` keeps the last value
because argparse stores it (`src/tq/cli/parsers.py:84-93, 114-123`); the example of a time
is built from `args.id` for `dup` (`src/tq/cli/schedule.py:73`) and from every ID given for
the ID form (`src/tq/cli/schedule.py:128`); `purge` reads under a deferred `BEGIN`, which
does not wait for a writer (`src/tq/storage/erasure.py:26`, `src/tq/storage/connection.py:125-135`),
and an empty bin is one plain read (`src/tq/storage/task_store.py:134`).

## D2. The delta specs

Each MODIFIED requirement is copied whole from its main spec, then changed only as listed.
Requirement paragraphs stay under 500 characters (`--strict`); so that the changed
requirements fit, their wording is tightened in places, with no change of meaning.

- **task-show:**
  - MODIFIED "Show tasks by ID" (F-12): `3` or `"#3"` becomes `3` or `#3`. No new scenario.
  - MODIFIED "A shown task's line marks its state" (F-08): text unchanged; new scenario
    "Shown tasks' titles line up": one done-and-in-the-bin task, one active task with a due
    time and one without, shown by one `tq 1 2 3`; every title starts in the same column, no
    line ends with a space, status 0 (model: task-list's "Titles line up"); and new scenario
    "A task in the bin past its due time is not shown overdue" (the change's spec review,
    F-03): at 08:00 `tq add stand-up --due today 09:00`, `tq rm 1`, at 10:00 `tq 1` prints
    `#1  -  Tue 24 Nov 09:00 (in the bin)  stand-up`.
  - MODIFIED "An unknown ID in the task ID form is named without leading zeros" (F-01): text
    unchanged; new scenarios "An ID of thousands of digits is an unknown ID for the ID form"
    and "An ID of thousands of digits is an unknown ID for the ID form with --due", worded
    like task-completion's 4400-digit scenario.
- **task-duplication:**
  - MODIFIED "Duplicate a task" (F-02, F-12): `3` or `"#3"` becomes `3` or `#3`, and "An ID
    of any length that names no task SHALL be refused with `tq: There is no task
    #<number>.`, without leading zeros, exit status 1" is added. New scenarios "ID 0 is an
    unknown ID for dup", "An ID with leading zeros is named without them by dup", "A very
    long ID is an unknown ID for dup" and "An ID of thousands of digits is an unknown ID for
    dup" (models: task-removal's matching scenarios).
  - MODIFIED "A copy's due time is read as add reads it" (F-04): text unchanged; new
    scenarios "A repeated due option keeps the last value in dup" (model:
    task-rescheduling's "A repeated due option keeps the last value in the ID form") and
    "The example of a time names the ID as a number in dup".
  - ADDED "Dup gives no title advice for words after a due time" (F-03): a due expression in
    no accepted form whose leading words read as a due time gets due-expressions' error,
    ending with `Only '<words>' reads as a due time.` for the longest such run of words
    (task-capture's wording, the change's spec review F-01), and no advice about a title, as
    `when` does (due-preview). Its scenario: "Dup to a due time followed by other words".
    A requirement of its own, because the sentence took the modified one past 500
    characters.
- **task-rescheduling:**
  - MODIFIED "A new due time is read as add reads it" (F-06): the example of a time is `tq`,
    "every ID as a number without `#` or leading zeros, in the order given, repeats
    included", `--due`, the words of the due expression and `17:00`, which is the current
    behavior (wording from the change's spec review, F-02); the rest of the text is
    unchanged. Changed scenario "Reschedule to a day whose default time has passed": its
    command is `tq "#2" 02 01 --due today`, which repeats task 2 in two spellings, and its
    THEN is `tq: Today at 09:00 has already passed. Give a time, for example: tq 2 2 1
    --due today 17:00.`; the two spellings keep the check that each ID is written as a
    number.
  - ADDED "Rescheduling gives no title advice for words after a due time" (F-03), worded as
    dup's. Its scenario: "Reschedule to a due time followed by other words".
- **task-purge:**
  - MODIFIED "Purge erases nothing unless the user agrees" (F-05): the text says the error
    `tq: Nothing erased.`; the four scenarios are unchanged (they already quote
    `tq: Nothing erased.`).
  - MODIFIED "Refuse unknown task IDs and bad command lines for purge" (F-05): the text
    quotes the two usage errors as whole lines, `tq purge: error: give task IDs, or --all for
    every task in the bin` and `tq purge: error: give task IDs or --all, not both`. Changed
    scenarios: "No ID given to purge" and "IDs and all together refused by purge" quote the
    whole line too.
  - MODIFIED "Purge lists its tasks without waiting for a writer" (F-07): text unchanged; new
    scenarios "Purge refuses an unknown ID while another program writes", "Purge refuses a
    task not in the bin while another program writes" and "Purge of an empty bin while
    another program writes", with the GIVENs of "Purge asks while another program writes"
    (the lock kept for longer than five seconds). The empty-bin scenario says the line
    `Nothing in the bin.` is on standard output, which is where `purge` prints it.

## D3. Test strategy and mutations

Behavior layer only: every new or changed scenario gets a Gherkin scenario of the same name
in the spec's feature file, in-process through `cli.main(argv, stdin, now, settings)` with
the injected clock. No end-to-end test is added: the neighbours of the new scenarios have
none that these need, and the real-process check of the lock (`tests/product/e2e`) is not
changed by them.

Every new test passes on the current code, so each is accepted with `--passing` once the
Lead's mutation turns it red; the Lead restores the code after each:

| Scenario | Mutation that must turn it red |
|---|---|
| An ID of thousands of digits is an unknown ID for the ID form, ... with --due, and for dup | `_PIECE_DIGITS = 1000` to `_PIECE_DIGITS = 5000` at `src/tq/domain/digits.py:11`: the 4400 digits are one piece, `int` refuses it, and no `no task #` line comes |
| the same three (the error's naming) | `digits_of(task_id)` to `str(task_id)` at `src/tq/domain/errors.py:111`: `str` refuses the 4400-digit number |
| ID 0 is an unknown ID for dup; An ID with leading zeros is named without them by dup | `digits_of(task_id)` to `f"{task_id:03d}"` at `src/tq/domain/errors.py:111`: the error names `#000` and `#007` |
| A very long ID is an unknown ID for dup | delete the filter `if task_id <= MAX_STORABLE_ID` in `src/tq/storage/rows.py:56` (`[task_id for task_id in wanted]`): SQLite refuses the 20-digit ID with an overflow, not `no task` |
| Shown tasks' titles line up | `cell.ljust(width)` to `cell` at `src/tq/render/table.py:100`: the cells are not padded, so the titles start in different columns |
| A task in the bin past its due time is not shown overdue | `if task.is_active:` to `if not task.is_done:` at `src/tq/render/table.py:109`: the task in the bin gets the active due cell, `Tue 24 Nov 09:00 (overdue)` |
| Dup to a due time followed by other words; Reschedule to a due time followed by other words | append ` If the rest is your title, put the title first, or write -- after the due time.` to the f-string at `src/tq/service/due_text.py:45` (`"... reads as a due time."`): both errors gain a title advice and no longer end with `Only 'fri 5pm' reads as a due time.`; `add`'s scenarios turn red too |
| (same two) | `understood == 0` to `understood >= 0` at `src/tq/service/due_text.py:41`: the error is the plain accepted-forms error |
| A repeated due option keeps the last value in dup | add `action="extend",` after `"--due",` at `src/tq/cli/parsers.py:115`: the two values are joined, `blah +1h` is refused |
| The example of a time names the ID as a number in dup | `str(args.id)` to `f"{args.id:02d}"` at `src/tq/cli/schedule.py:73`: the example reads `tq dup 01 --due today 17:00.` |
| Reschedule to a day whose default time has passed (repeated ID) | `[str(i) for i in ids]` to `[str(i) for i in dict.fromkeys(ids)]` at `src/tq/cli/schedule.py:128`: the example reads `tq 2 1 --due today 17:00.` |
| No ID given to purge; IDs and all together refused by purge | `prog=f"{program} purge"` to `prog=program` at `src/tq/cli/purge.py:43`: the lines read `tq: error: give task IDs...`, which is not the whole line the scenarios quote |
| Purge refuses an unknown ID while another program writes; Purge refuses a task not in the bin while another program writes | `read_transaction(connection)` to `transaction(connection)` at `src/tq/storage/erasure.py:26`: the read takes the write lock and waits (up to five seconds), so the command does not exit before the lock is released |
| Purge of an empty bin while another program writes | insert `self._connection.execute("BEGIN IMMEDIATE").close()` before `src/tq/storage/task_store.py:134`: the read waits for the lock, so the command does not exit 0 before the lock is released |

The mutations of `task_store.py:134` and `erasure.py:26` leave the connection in a
transaction; the Lead restores the file after each run.

## Package tree and layers

No source file changes and no layer rule changes.

## Lint tools and coverage

Unchanged: ruff (lint and format, `--no-cache`), mypy strict, pytest with 100% branch
coverage of `src/` and `scripts/`. No new abstraction. No public function is added; the one
signature the tests call is `cli.main(argv, stdin, now, settings) -> int`.

## Spec review

`/spec-review close-spec-review-findings-4` (`docs/reviews/spec-review/2026-12-08-close-spec-review-findings-4.md`)
found four minor findings, all fixed: F-01 (task-capture's wording for the words after a
due time, in both new requirements), F-02 (the example's IDs written without `#` or leading
zeros), F-03 (the new scenario for a task in the bin past its due time, probed in the code:
`src/tq/render/table.py:107-114` marks overdue only an active task) and F-04 (task-show's
Purpose names the unknown-ID error with or without `--due` and showing without waiting for
a writer; a delta cannot carry a Purpose, so the Lead edits it at archive, task 3.5).

## Estimate

Medium: about 15 new or changed scenarios in four specs, two test-engineer runs in
parallel, no maker run, 13 Lead mutations. $7-12 and 10-25 minutes from G1 to G2, as
B-169's estimate and the plan row say: comparables close-spec-review-findings ($13.62),
close-spec-review-findings-2 ($12.69) and close-spec-review-findings-3 ($10.81), corrected
by the estimates record's x0.66 (cost) and x0.50 (time).

## Risks

None above low. The change adds tests only; the one shared edit, the 4400-digit WHEN in
`steps_command_line.py`, widens a step pattern, and the full gate shows any step it
captures by mistake.

## ADR candidates

None: no decision outlives this change.
