# Design

## Interview

None held. The user accepted every finding as proposed on 2026-12-02. The probes below
settle what each fix states, and no product behavior changes. Assumptions, open at G1:

- F-02: the spec states what `tq` does today. Every command that reads or changes the
  tasks creates the data location and the task database. That includes `list`, `tq <ID>`,
  and a `done` that then refuses an unknown ID. The review's example, "a command that
  stores a task", would be narrower than the code. Making `list` create nothing would be a
  behavior change for a later change.
- F-05: pin every status that is known in the specs this change touches: 1 for a refused
  value or task, 2 for a usage error. failure-reporting's failures of the surroundings
  keep "non-zero", which the review left open on purpose.

## D1. Probes (2026-12-02, throwaway data directory, `TZ=UTC`)

| Command | Standard error | Status | Data location created |
|---|---|---|---|
| `tq add x --due 2020-01-01` | `tq: The due time 2020-01-01 09:00 is in the past or now. It must be in the future.` | 1 | |
| `tq add x --due "2026-13-45 25:99"` | `tq: '2026-13-45 25:99' is not a real date and time. Use ...` | 1 | |
| `tq add x --due blah`, `--due 9`, `--due 3/4 10:00`, `--due 11-25`, `tq when 3/4 10:00` | accepted forms or `could be day-month or month-day` | 1 | |
| `tq add ""`, `tq add "   "`, `tq add --due tomorrow 9am call dentist` | `A title is required.`, unrecognized due time | 1 | |
| `tq add --dux x`, `tq list --bogus`, `tq list --done --bin` | usage error | 2 | no |
| `tq done 8 7 8 0008` (only #1 exists) | `tq: There is no task #8. There is no task #7.` | 1 | |
| `tq done 2 7`, `tq undo 2 7` (#2 in the bin) | `tq: There is no task #7.` | 1 | |
| `tq rm 7 8`, `tq restore 7 8`, `tq purge --yes 7 8` | `tq: There is no task #7. There is no task #8.` | 1 | |
| `tq purge --yes 1 7` (#1 not in the bin) | `tq: There is no task #7.` | 1 | |
| `tq undo 2` (in the bin), `tq purge --yes 3` (not in it), 1001 IDs to `done`, `rm`, `purge` | the bin hint, the 1000-ID error | 1 | |
| `tq list`, `tq add y`, `tq done 1`, `tq 3`, `tq rm 1`, `tq purge --all --yes`, `tq watch` | | 0 or 1 | yes |
| `tq when tomorrow`, `tq --help`, `tq --version`, `tq watch --once` | | 0 | no |
| `tq done abc`, `tq 1 --bogus`, `tq add x --due blah`, `tq add` (no input) | | 1 or 2 | no |

## D2. The delta specs

Each MODIFIED requirement is copied whole from its main spec, then changed only as
listed. Requirement texts stay under OpenSpec's 500 characters (`--strict`), so the new
rules are short ADDED requirements:

- due-expressions: "A due time must be in the future" gets "but not today's date without
  a time of day" and the scenario "Past date without a time of day". "An unrecognized due
  expression is refused" is REMOVED and returns as "A due expression in no accepted form
  is refused" with "Free-text due time" (status 1). "Impossible calendar value" moves
  under "A date or time outside the calendar or the clock lists the accepted forms" and
  checks `tq: '2026-13-45 25:99' is not a real date and time.`. "12-hour and named times
  of day" and "Reject ambiguous numeric dates" say status 1.
- due-preview: "Preview reports the same errors as add" says the same message and the same
  exit status, 1.
- task-capture: "Add a task from the command line" points to "Confirmation names the
  interpreted due time" (F-07). "Reject an empty title" and "Due value spanning several
  words" say status 1. "Options of add are written in full" says status 2.
- task-list: "List accepts only a view option" says status 2.
- task-completion: the six unknown-ID, bin and limit requirements say status 1. The ADDED
  "One error names every unknown ID, before tasks in the bin" covers `done` and `undo`,
  with five scenarios (corrected at VERIFY).
- task-removal: the unknown-ID and limit requirements say status 1. The ADDED "One error
  names every unknown ID for rm and restore" has three scenarios (corrected at VERIFY).
- task-purge: the not-in-bin, unknown-ID and limit requirements say status 1. The ADDED
  "One error names every unknown ID, before tasks not in the bin" has two scenarios.
- task-storage: "Stored tasks survive interrupts and crashes" is REMOVED and returns as "A
  stored task survives interrupts and crashes" without the first-run clause. The ADDED
  "Which commands create the data location" holds "First run" and three new scenarios.
  The rule applies unless failure-reporting refuses the command first. A usage error and
  a mistake typed to `add` create nothing. The spec review's F-01 and F-02 asked for
  both; the probes show `tq add report --pri high` (status 2) and `tq add "   "`
  (status 1) create nothing.
- The bin refusals ("A task in the bin cannot be marked done", "A task in the bin cannot
  be undone", "Purge erases only tasks in the bin") say that unknown IDs are refused first
  (spec review F-03). A command refused for unknown IDs prints nothing on standard output,
  even beside a task the "harmless" rules would report: `tq rm 1 7` with #1 in the bin
  prints only `tq: There is no task #7.` (spec review F-04, probed).
- task-storage (spec review F-05): at archive the Lead sets the Purpose to "Says where
  `tq` keeps the tasks, which commands create the data location, and that a stored task
  survives an interrupt or a crash."
- failure-reporting: "A watch cut off by a closed pipe has counted its reminders" is
  REMOVED. task-reminders ADDS it under the same name, with its scenario unchanged.
- task-show (F-08): a Purpose is not part of a delta. At archive the Lead sets it to:
  "Defines the task ID form `tq <ID>...`: showing tasks by ID whatever their state, its
  limit of 1000 IDs with or without `--due` (rescheduling is task-rescheduling), and the
  hint when a command name follows the IDs."

## D3. Scenarios that already hold

Every test of this change passes on the current code. It is accepted with `--passing`
once its mutation turns it red (`change-lifecycle`, BUILD step 2). The Lead runs the
mutations and restores the code after each:

| Scenarios | Mutation that must turn them red |
|---|---|
| every scenario pinned to status 1 | `EXIT_REFUSED = 2` in `src/tq/cli/exits.py` |
| every scenario pinned to status 2 (`list`, `add` options) | `self.exit(1, text)` in `CommandParser.error` (`src/tq/cli/command_parser.py`) |
| Past date without a time of day | `require_future` refuses nothing (`if False:` in `src/tq/domain/due/resolve.py`). Corrected during apply: skipping only `_fixed`'s check survived, because `parse_due` checks the moment again (`src/tq/domain/due/__init__.py:76`) |
| Impossible calendar value | drop `is not a real date and time.` from its message |
| Several unknown IDs refused by done, undo, rm, restore, purge | `UnknownTaskError` names only `self.ids[:1]` (`src/tq/domain/errors.py`) |
| Unknown ID refused by done/undo before a task in the bin; ... by purge before a task not in the bin | check the bin state before unknown IDs (`tq.storage.transitions`, `tq.storage.erasure`) |
| Listing on the first run creates the data location | `list` opens the database without creating it |
| Due preview and help create no data location | `when` opens the task store before printing |
| A mistake typed to add on the first run creates no data location | `add` opens the task store before it checks the title and the options |
| Unknown ID refused by rm beside a task already in the bin | print each "harmless" line before checking for unknown IDs |
| moved scenarios (First run, Free-text due time, Reader of watch output goes away, the crash scenarios) | none: only their place in the spec changed |

## Review fixes

The code review (first round) found four minor findings, all fixed:

| Finding | Fix | Mutation that must turn it red |
|---|---|---|
| F-01: the step "prints the prompt, then an error saying a title is required" did not check the prompt | it checks the whole standard error, `Title: ` and its line end, then `tq: A title is required.` | delete the `print(question, ...)` line in `src/tq/cli/prompts.py` |
| F-02: the new 1000-ID step only searched standard error | it checks one line starting `tq: ` with no traceback, as the step it replaced did | a line break inside the 1000-ID message (`src/tq/domain/errors.py:87`) |
| F-03: "Impossible calendar value" sat under a second copy of its requirement's comment | it moves beside the requirement's other scenarios and the copy is deleted | none: the scenario's place only |
| F-04: wrong scenario counts in the proposal and design | corrected | none |
| Code reviewer's note: only `rm` checked that a refusal prints nothing on standard output | the scenario "Unknown ID refused by done beside a task already done" | print a line on standard output at the start of `done_command` |

Dismissed: the note that the review diff left out the change's folder. `review_diff.py`
leaves out `openspec/changes/` on purpose (its docstring), and the reviewer is given the
change's documents by path. The brief's "new files included" was the Lead's wording.

The code reviewer's rerun confirmed the fixes and found one more minor finding (second
round, F-01): task-show's own 1000-ID step (`tests/support/steps_by_id.py`) only searched
standard error and took its number from the constant under test. It now checks one `tq: `
line with the literal 1000. The line-break mutation above turns "More than 1000 IDs
refused by the ID form" red. No third review, as the findings policy says.

## Package tree and layers

No source file changes and no layer rule changes.

## Test strategy

- Behavior: every new or changed scenario in the existing feature files and step modules.
  "Reader of watch output goes away" moves from `tests/features/failure_reporting.feature`
  to `tests/features/task_reminders.feature`. Gherkin comments that name a requirement
  follow the new names. A step "exits with a non-zero status" that no scenario uses any
  more is deleted.
- Unit and end-to-end: none needed, since no code changes. An end-to-end test that asserts
  a non-zero status where its scenario now pins one may be tightened in the same run.
- Tools, unchanged: ruff (lint and format, `--no-cache`), mypy strict, pytest with 100%
  branch coverage of `src/` and `scripts/`.

## Spec review of the deltas

Run at PROPOSE (`docs/reviews/spec-review/2026-12-02-close-spec-review-findings.md`). It
found five findings (F-01 major), all fixed in the deltas as D2 says. F-01 and F-02: the
data-location rule says that a usage error and a mistake typed to `add` create nothing,
and that it applies unless failure-reporting refuses first; a new scenario covers it. F-03:
the bin refusals say that unknown IDs are refused first. F-04: a refusal for unknown IDs
prints nothing on standard output, with a new scenario for `rm`. F-05: task-storage's
Purpose is set at archive.

## ADR candidates

None: no decision outlives this change.

## Estimate

Counted: 3 task groups, each a test-engineer run, run in parallel. No software-engineer
run. About 20 files: 10 delta specs, 10 feature files and about 7 step modules.
Scenarios: 14 added and 6 moved (corrected at VERIFY: the estimate said 15 and 3), and about 55 status lines pinned. No code points.
Reviewers: code review and QA. No UX review, since no user-visible text path changes. No
architecture review expected. Size **medium**. Comparable: close-spec-gaps ($18.80, 75
min). Range **$14-28, 45-90 min** from G1 to G2, as the plan has it.

## Risks

None above low. Pinned statuses mean a later change that changes a status on purpose must
edit these scenarios too. That is the purpose of F-05, so it is not rated.
