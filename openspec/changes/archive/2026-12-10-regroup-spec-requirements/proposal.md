# Proposal

## Why

Three whole-spec reviews found rules that are split between specs or filed under the wrong
one, and the user accepted them. The review of 2026-12-08
(`docs/reviews/spec-review/2026-12-08-all.md`) found, in F-09, that task-rescheduling and
task-show both define the unknown-ID refusal of `tq <ID>... --due`; in F-10, that the
upgrade guarantees sit in task-completion and task-priority and not in task-storage; and, in
F-11, that failure-reporting does five jobs and holds the closed-pipe rule that belongs next
to program-help's interrupt requirement (B-170). The review of 2026-12-04 (`2026-12-04-all.md`,
F-13) found the same overload in failure-reporting: the time-zone fallback and the
configuration-file failure sit beside storage failures (B-132). The review of 2026-12-10
(`2026-12-10-all.md`) found, in F-03, that task-show lists `--help` as its only other option
and leaves out `-h`, which program-help accepts; in F-04, that "One quick check for a shell
prompt" has no SHALL for creating nothing, which a scenario already checks; and, in F-09, the
split of signal exits between failure-reporting (141) and program-help (130) (B-192).

Each rule gets one home. The Lead's probes of 2026-12-10 found nothing to change in the
product, so this change moves text and tests only.

## What Changes

Specs and Gherkin only. Every moved requirement keeps its scenarios word for word; no
behavior changes and no product code changes:

- **failure-reporting:** loses "A closed output pipe ends quietly", "An unknown time zone is
  reported" and "A damaged configuration file is reported in one line".
- **program-help:** gains "A closed output pipe ends quietly" (its pointer to program-help
  is dropped, since it is now the same spec) and "A damaged configuration
  file is reported in one line".
- **due-expressions:** gains "An unknown time zone is reported", with a new scenario from
  the change's spec review: the warning comes before an error.
- **task-completion:** loses "Tasks from before completion and removal existed stay active".
- **task-priority:** loses "Existing data survives the upgrade".
- **task-storage:** gains "Tasks from before completion and removal existed stay active" and
  "Tasks from before priorities existed survive the upgrade" (task-priority's requirement,
  renamed so that its name says which upgrade).
- **task-rescheduling (F-09 of 2026-12-08, B-170):** "Only active tasks are rescheduled"
  points to task-show ("An unknown ID in the task ID form is named without leading zeros")
  for the unknown-ID line.
- **task-show (F-03 of 2026-12-10):** "Show tasks by ID" names `--help` and `-h` as
  program-help says, and gains the scenario "Short help for the task ID form" (`tq 1 -h`).
- **task-reminders (F-04 of 2026-12-10):** "One quick check for a shell prompt" says that,
  with no data location or database, `tq watch --once` creates neither, prints nothing and
  exits with status 0, with a new scenario for a data location that holds no task database.
  "A watch cut off by a closed pipe has counted its reminders" points to
  program-help's "A closed output pipe ends quietly".

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `failure-reporting`, `program-help`, `due-expressions`, `task-completion`,
  `task-priority`, `task-storage`, `task-rescheduling`, `task-show`, `task-reminders`: the
  regrouping above.

## Impact

- Code: none.
- Specs and tests: the nine delta specs, and the Gherkin of the moved scenarios, which moves
  between six feature files in `tests/product/features/` (design, D3). `qa/areas.json` changes with the
  move (design, D5); five Purposes and the scenario name "Upgrade interrupted" change at
  CLOSE (design, D4).
- Docs: ADR-22 gains a dated line saying its rule 7 is now specified in program-help
  (corrected during apply: the code review's F-01). Decisions: no new ADR.
- Backlog: `Backlog: B-170, B-132, B-192`.
- Risks: see the design ("Risks").
