# Design

## Interview

This change is the first of a run the user chose on 2026-12-10: regroup-spec-requirements,
then clarify-spec-wording. The user's answers: spending cap: none; push each accepted change:
yes. No product question was asked: the work is a move, and the probes answered the rest.

## D1. Probes

None needed beyond the run's: the change moves text. The run's probes of 2026-12-10 found
nothing to change in the product, and they belong to clarify-spec-wording.

## D2. The delta specs

Each ADDED or MODIFIED requirement copies its text and every one of its scenarios word for
word from the main spec, changed only as listed. Requirement paragraphs stay under 500
characters (`--strict`); where a changed paragraph would pass it, its wording is tightened,
with no change of meaning.

- **failure-reporting:** REMOVED "A closed output pipe ends quietly", "An unknown time zone is
  reported" and "A damaged configuration file is reported in one line" (reason: moved to
  program-help, due-expressions and program-help; one home).
- **program-help:** ADDED "A closed output pipe ends quietly" (all its 11 scenarios; in its
  text, the pointer "(program-help)" after "its prompts" is dropped, since the prompts'
  requirement is now in the same spec; the rest is unchanged) and ADDED "A damaged configuration file is reported in
  one line" (its 3 scenarios).
- **due-expressions:** ADDED "An unknown time zone is reported" (its 2 scenarios), and the
  new scenario "Unknown time zone warned about before an error" (the change's spec review,
  F-05): with `TZ` set to `Nowhere/Land`, `tq when blah` writes the warning line first, then a
  line starting with `tq: Unrecognized due time 'blah'.`, nothing on standard output, status 1.
- **task-completion:** REMOVED "Tasks from before completion and removal existed stay active".
- **task-priority:** REMOVED "Existing data survives the upgrade".
- **task-storage:** ADDED "Tasks from before completion and removal existed stay active"
  (unchanged name, text and 2 scenarios) and ADDED "Tasks from before priorities existed
  survive the upgrade" (task-priority's "Existing data survives the upgrade", renamed so that
  its name says which upgrade; text and its 2 scenarios unchanged).
- **task-rescheduling:** MODIFIED "Only active tasks are rescheduled" (B-170, F-09 of
  2026-12-08): "unknown ones as `done` does" becomes "unknown ones as task-show says", because
  task-show owns the unknown-ID message of `tq <ID>... --due` (its requirement "An unknown ID
  in the task ID form is named without leading zeros", with or without `--due`). The pointer
  names the spec and not the requirement: with the requirement's name the paragraph passed
  the 500 characters of `--strict`, and task-show holds one unknown-ID requirement only.
  Scenarios unchanged.
- **task-show:** MODIFIED "Show tasks by ID" (F-03 of 2026-12-10): "Its only options SHALL be
  `--due` and `--help`" becomes "Its only options SHALL be `--due`, besides `--help` and `-h` as
  program-help says". Its scenarios are unchanged, and the new scenario "Short help for the
  task ID form" (the change's spec review, F-02) runs `tq 1 -h` with the THENs of "Help for
  the task ID form".
- **task-reminders:** MODIFIED "One quick check for a shell prompt" (F-04 of 2026-12-10): adds
  "When the data location or the task database does not exist, `tq watch --once` SHALL create
  neither, print nothing and exit with status 0." The existing scenario "A quick check creates
  no database" (no data location; no output; status 0; the location still absent) agrees with
  it; it covers the missing data location, the stronger case of the two. To fit 500
  characters, "`tq watch --once` SHALL print nothing" in the next sentence is written "it SHALL
  print nothing" and "the tasks are reminded by a later check" is written "a later check
  reminds the tasks". The new scenario "A quick check creates no task database in an
  existing data location" (the change's spec review, F-01) checks the other branch: the data
  location exists and holds no task database; `tq watch --once` prints nothing on either
  stream, exits with status 0, and the location still holds no task database. The kept
  scenario "A quick check creates no database" gains "**AND** standard error is empty", since
  the requirement now says the check prints nothing (corrected during apply, from the code
  review); its mutation: `print("x", file=sys.stderr)` after `_check(...)` in the `--once`
  branch at `src/tq/cli/watch.py:128`. MODIFIED "A watch cut off by a closed pipe has counted its reminders":
  "failure-reporting's "A closed output pipe ends quietly"" becomes "program-help's "A closed
  output pipe ends quietly"". Scenarios unchanged.

## D3. The Gherkin moves and the check

Every moved scenario's Gherkin block moves word for word to the feature file of its new spec
(`tests/product/features/<capability>.feature`), under a `# Requirement: <name>` comment line
as those files use; the renamed requirement's comment is renamed. No source feature file has a
`Background:`, so no moved scenario relies on one. Step definitions are shared
(`tests/support/`), so no step code should need to change.

| Scenarios | From | To |
|---|---|---|
| Reader of the list goes away; Reader of done output goes away; Reader of add output goes away; Reader goes away before the title is asked for; Reader of undo output goes away; Reader of rm output goes away; Reader of restore output goes away; Reader of purge output goes away; Reader goes away before purge asks; Reader of dup output goes away; Reader of reschedule output goes away (11) | `failure_reporting.feature` | `program_help.feature`, under `# Requirement: A closed output pipe ends quietly` |
| Missing configuration file reported; Unparsable configuration file reported; Configuration file without a version reported (3) | `failure_reporting.feature` | `program_help.feature`, under `# Requirement: A damaged configuration file is reported in one line` |
| Unknown time zone warned about; Time zone written as an offset rule is not warned about (2) | `failure_reporting.feature` | `due_expressions.feature`, under `# Requirement: An unknown time zone is reported` |
| Database from before completion; Completion upgrade interrupted (2) | `task_completion.feature` | `task_storage.feature`, under `# Requirement: Tasks from before completion and removal existed stay active` |
| Database from before priorities; Upgrade interrupted (2) | `task_priority.feature` | `task_storage.feature`, under `# Requirement: Tasks from before priorities existed survive the upgrade` |

That is 20 scenarios. In `failure_reporting.feature` the first two pipe scenarios sit before
their requirement's comment line, and in `task_completion.feature` other scenarios (for example
"A very long ID is an unknown ID for done") follow the upgrade scenarios' comment line: the test
engineer moves each scenario by its name and gives each moved block the comment of its own
requirement, so that a scenario left behind keeps a comment that is its own.

The moved scenarios are not changed, so they need no mutation: they pass before and after
(`--passing`). The three new scenarios of the change's spec review (F-01, F-02, F-05) are new
Gherkin scenarios in `task_reminders.feature`, `task_show.feature` and
`due_expressions.feature`, under their requirements' comment lines. The behavior already
holds (the Lead's probes of 2026-12-10: `tq watch --once` in an empty data location prints
nothing, exits 0 and leaves it empty; `tq 1 -h` prints the ID form's usage, exits 0;
`TZ=Nowhere/Land tq when blah` writes the warning line, then the unrecognized-due line, exits
1), so each is accepted with `--passing` once the Lead's mutation turns it red; the Lead
restores the code after each:

| Scenario | Mutation that must turn it red |
|---|---|
| A quick check creates no task database in an existing data location | `if not db_path.exists():` to `if not db_path.parent.exists():` at `src/tq/storage/reminders.py:55`: the check opens a database that is not there |
| Short help for the task ID form | `allow_abbrev=False,` to `allow_abbrev=False, add_help=False,` in the ID form's `CommandParser` at `src/tq/cli/parsers.py:70-75`, with `parser.add_argument("--help", action="help")` after it: `-h` is a usage error |
| Unknown time zone warned about before an error | the warning (`src/tq/cli/__init__.py:84-86`) moved after the `try` block, into a `finally:`: the error line comes first |

The Lead checks with a short scratchpad script that the multiset of (scenario
name, scenario body) over all feature files is the same before and after the move, and that
`scripts/check_traceability.py` passes. The move touches no step code and no layer: the tests
stay in the behavior layer, in-process through `cli.main(argv, stdin, now, settings)`.

## D4. Purposes at archive

OpenSpec deltas do not change a Purpose, so at CLOSE, right after the archive, the Lead
rewrites five Purposes and renames one scenario (task 2.6). The scenario: task-storage's
"Upgrade interrupted" becomes "Priority upgrade interrupted" (the change's spec review,
F-04), in the main spec and its Gherkin title in `task_storage.feature` together, since the
traceability check matches names across the main specs and the feature files and a rename
before the archive would fail it. The Purposes:

- **task-completion** (the change's spec review, F-07): "Lets a user mark tasks finished so
  they stop cluttering the list, while keeping a record of what was completed and when; a
  task marked done by mistake can be put back on the list with `undo`." ("without risk to
  the tasks already stored" described the upgrade, which moves to task-storage.)

- **failure-reporting:** "Says how `tq` fails when its surroundings let it down: when the data
  location or the task database cannot be used (a folder that cannot be entered or written, a
  data location under a Windows mount `/mnt`, a folder in place of the database, a damaged
  database, or one made by a newer `tq`), `tq` ends with one clear line on standard error and
  exit status 1, naming the folder or file and saying what to do, never a program traceback,
  and changes nothing; and a mistake in what the user typed to `add` is reported before the
  database is used."
- **program-help:** "Says how `tq`'s command line works as a whole: `tq` alone and `--help`
  list the commands, `--version` names the installed version, an unknown command or option is
  refused, prompts go to standard error, an interrupt ends with status 130, when the program
  reading its output goes away `tq` ends with status 141 having done the command's work, a
  missing or damaged configuration file of the installed `tq` ends with one line asking the
  user to reinstall it, and a value the user typed is quoted the same way in every message."
- **due-expressions:** "Says how `tq` reads a due expression, the words after `--due` and
  after `tq when`: its forms, its refusals, the daylight-saving changes, an unknown `TZ`, which
  is warned about in one line and read as UTC, and how a due time is written."
- **task-storage:** "Says where `tq` keeps the tasks, which commands create the data location,
  that a stored task survives an interrupt or a crash, that a changing command waits up to five
  seconds for another program's write lock, and that a database from an earlier version keeps
  every task, with the right state and priority."

## D5. QA areas

`qa/areas.json` maps each capability to QA tags. task-storage gains `upgrade` (from
task-completion and task-priority), and program-help gains the tags of the closed-pipe and
configuration-file QA scenarios (`errors` at least). The Lead edits it (task group 2).

## Package tree and layers

No source file changes and no layer rule changes. Specs and feature files only.

## Lint tools and coverage

Unchanged: ruff (lint and format, `--no-cache`), mypy strict, pytest with 100% branch coverage
of `src/` and `scripts/`. No new abstraction. No public function is added; the one signature
the moved tests call is `cli.main(argv, stdin, now, settings) -> int`.

## Spec review

`docs/reviews/spec-review/2026-12-10-regroup-spec-requirements.md`: 7 minor findings. F-01,
F-02 and F-05 add a scenario each (above), F-04 renames a scenario at CLOSE and F-07 adds
task-completion's Purpose to D4. F-03 (move "Unknown ID refused by the ID form" under the
requirement that states it) is deferred to B-194: OpenSpec refuses a MODIFIED block that drops
a scenario, so the move needs a requirement removed and added again, beyond this move. F-06 (a
scenario for a running `tq watch` whose reader goes away) is deferred to B-195: the loop
notices a closed pipe only at its next write, so the scenario needs its own probe.

## Estimate

Small: 9 delta specs, about 20 moved scenarios and 3 new ones, one test-engineer run, no
maker of code.
$5-11 and 15-30 minutes from G1 to G2 (the plan's estimate, revised at the 2026-12-10 spec
review when B-192 joined).

## Risks

None above low. One low risk, of this change: a moved scenario relies on its old file's
`Background:` or on a file-local step, and fails in its new file. Mitigation: the test engineer
runs every moved file, and the Lead's multiset check. No source feature file has a
`Background:` (D3).

## ADR candidates

None: no decision outlives this change.
