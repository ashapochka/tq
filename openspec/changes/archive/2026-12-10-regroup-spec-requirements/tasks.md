# Tasks

Backlog items: every group serves B-170, B-132 and B-192.

The test engineer moves the Gherkin scenarios; no software-engineer run is planned, because no
behavior changes (design D1). The Lead checks the move, edits `qa/areas.json` and the
Purposes. Every `Run:` line uses `-q --tb=line -rf`.

## 1. Move the Gherkin scenarios

- [x] 1.1 Tests (test engineer): move every scenario of the table in D3 word for word to the
  feature file of its new spec, under a `# Requirement: <name>` comment line as those files
  use (the renamed requirement's comment renamed), and remove it from the old file together
  with its comment line when the requirement leaves. Keep the name "Upgrade interrupted": the
  Lead renames it at CLOSE (task 2.6).
- [x] 1.2 Tests (test engineer): the three new scenarios of D2 and D3, each a Gherkin
  scenario of the same name under its requirement's comment line: "A quick check creates no
  task database in an existing data location" (`task_reminders.feature`), "Short help for the
  task ID form" (`task_show.feature`, beside "Help for the task ID form", whose steps it
  reuses) and "Unknown time zone warned about before an error" (`due_expressions.feature`,
  in the moved requirement's block).
  - Tests: `tests/product/features/failure_reporting.feature`, `program_help.feature`,
    `due_expressions.feature`, `task_completion.feature`, `task_priority.feature`,
    `task_storage.feature`, `task_show.feature`, `task_reminders.feature`; a missing step goes
    into the step module its neighbours use (`tests/support/steps_watch.py` or the module
    holding "A quick check creates no database", `steps_by_id.py`, `steps_due.py`).
  - Reuse: the step modules in `tests/support/`: the steps of "A quick check creates no
    database", "Help for the task ID form" and "Unknown time zone warned about" (find each by
    its text).
  - Design: D2, D3.
  - Signatures: `cli.main(argv, stdin, now, settings) -> int` (read the real signature in
    `src/tq/cli/__init__.py`).
  - Red: none on the current code (`--passing`); each moved scenario passed before the move,
    and each new one is red under its D3 mutation.
  - Run: `uv run pytest tests/product/features/test_failure_reporting.py tests/product/features/test_program_help.py tests/product/features/test_due_expressions.py tests/product/features/test_task_completion.py tests/product/features/test_task_priority.py tests/product/features/test_task_storage.py tests/product/features/test_task_show.py tests/product/features/test_task_reminders.py -q --tb=line -rf`.

## 2. Check, QA, review and gates (Lead)

- [x] 2.1 The multiset check of D3: the (scenario name, scenario body) pairs over all feature
  files are the same before and after the move, but for the three new scenarios; and the D3
  mutations, each restored, with the result of each.
- [x] 2.2 `qa/areas.json` as D5.
- [x] 2.3 Code review of the diff, and its triaged findings.
- [x] 2.4 `/qa regroup-spec-requirements`, with an exact report of its results.
- [x] 2.5 Gate: `uv run python scripts/run_gates.py` and `openspec validate --all --strict`.
- [x] 2.6 At CLOSE, right after the archive and before its commit: the five Purposes of D4,
  and the rename of "Upgrade interrupted" to "Priority upgrade interrupted" in
  `openspec/specs/task-storage/spec.md` and `tests/product/features/task_storage.feature`;
  then the gate command passes, `check_traceability.py` included.
