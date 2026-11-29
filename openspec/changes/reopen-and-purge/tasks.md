# Tasks

Backlog items:

- group 1 serves B-62;
- group 2 serves B-49, B-16 and B-15;
- group 3 serves B-16;
- group 4 serves B-15;
- group 5 serves B-52;
- group 6 serves all five.

The test engineer writes the tests and the software engineer the source. The Lead writes
the docs and records, and runs group 5's mutations. Each group's README tree lines are
written before its test-engineer run, so its green gate sees them. Every `Run:` line uses
`-q --tb=line -rf`.

## 1. One way to add a task in the service (B-62)

- [x] 1.1 README tree (Lead): add the line `new_task.py  NewTask, check_new_task(): the
  checks of a new task before it is stored` under `service/`.
- [x] 1.2 Tests (test engineer), as design.md D4 says:
  - `test_new_task.py` imports `NewTask` and `check_new_task` from `tq.service.new_task`;
  - `test_service.py` replaces every `service.add_task(...)` with a local helper `add(...)`
    that calls `check_new_task`, then `service.store_new_task`;
  - a test that `TaskService` has no attribute `add_task`.
  - Tests: `tests/unit/test_new_task.py`, `tests/unit/test_service.py`.
  - Reuse: `configured_settings` from `tests/support/configuration.py`; the fixtures and
    constants already in both files.
  - Design: D4.
  - Signatures: `check_new_task(title: str, due_text: str | None, now: datetime,
    priority_text: str | None, settings: Settings) -> NewTask`;
    `TaskService.store_new_task(self, new: NewTask, now: datetime) -> Task`.
  - Red: `test_new_task.py` fails with `ModuleNotFoundError: No module named
    'tq.service.new_task'`, and the `add_task` absence test fails. The migrated
    `test_service.py` tests pass by design (a refactor under green: `--passing`).
  - Run: `uv run pytest tests/unit/test_new_task.py tests/unit/test_service.py -q --tb=line -rf`.
- [x] 1.3 Code (software engineer): D4.
  - Code: `src/tq/service/new_task.py` (new), `src/tq/service/tasks.py`,
    `src/tq/cli/capture.py`.
  - Makes 1.2 pass. Run: `uv run python scripts/run_gates.py`.

## 2. State rules, undo and purge below the command line (B-49, B-16, B-15)

- [x] 2.1 README tree (Lead):
  - `state_rules.py  check_none_in_bin(), check_all_in_bin(): which state changes the
    tasks allow (B-49)` under `domain/`;
  - `erasure.py  bin_tasks(), purge(): erasing tasks from the bin for good, the only
    module that deletes rows (ADR-24)` under `storage/`;
  - `transitions.py`'s line names `undo_done()`.
- [x] 2.2 Tests (test engineer), as D1, D2, D3 and D6 say:
  - unit tests for both checks (mixed lists, the order of the named IDs, an empty list
    passes);
  - `TaskNotInBinError`'s message and its `ValueError` on no IDs;
  - `store.changes.undo_done`: it clears only the completion; a task that is not done is
    unchanged; all or none for an unknown ID and a task in the bin; a repeated ID counts
    once; the order given;
  - `complete` still refuses a task in the bin through the domain check;
  - `store.changes.bin_tasks` and `store.changes.purge`: all or none; unknown IDs; a task
    not in the bin; a repeated ID counts once; the order given; the highest ID stays used
    after its purge (a new task gets the next number);
  - the service's `undo_done_tasks`, `tasks_to_purge` (`None` gives the bin in its view's
    order, the ID limit for typed IDs) and `purge_tasks` (no limit);
  - the fitness test of D6.
  - Tests: `tests/unit/domain/test_state_rules.py` (new),
    `tests/unit/domain/test_errors_lifecycle.py`,
    `tests/unit/storage/test_task_store_lifecycle.py`,
    `tests/unit/storage/test_task_store_purge.py` (new), `tests/unit/test_service.py`,
    `tests/unit/test_architecture_rules.py`.
  - Reuse:
    - the `db_path` and `store` fixtures and `by_id` of
      `tests/unit/storage/test_task_store_lifecycle.py` (copy the fixtures into the new
      purge file; do not import from a test module);
    - `configured_settings` from `tests/support/configuration.py`;
    - the `add` helper of group 1 in `test_service.py`;
    - the sample-tree pattern already in `test_architecture_rules.py`.
  - Design: D1, D2, D3, D6.
  - Signatures:
    - `check_none_in_bin(tasks: Sequence[Task]) -> None` and `check_all_in_bin(tasks:
      Sequence[Task]) -> None` in `tq.domain.state_rules`;
    - `TaskNotInBinError(ids: Sequence[int])` with `.ids` in `tq.domain.errors`;
    - `TaskChanges.undo_done(self, ids: Sequence[int]) -> list[Outcome]`;
    - `TaskChanges.bin_tasks(self, ids: Sequence[int]) -> list[Task]`;
    - `TaskChanges.purge(self, ids: Sequence[int]) -> list[Task]`;
    - `TaskService.undo_done_tasks(self, ids: Sequence[int]) -> list[Outcome]`;
    - `TaskService.tasks_to_purge(self, ids: Sequence[int] | None) -> list[Task]`;
    - `TaskService.purge_tasks(self, ids: Sequence[int]) -> list[Task]`;
    - `delete_statements(paths: Iterable[Path]) -> list[str]` (in the test file).
  - Red: import errors for `tq.domain.state_rules` and `TaskNotInBinError`;
    `AttributeError` for the new `TaskChanges` and `TaskService` methods; the real-code
    fitness test finds no `storage/erasure.py` line. The `complete` refusal test passes by
    design (boundary guard: `--passing`).
  - Run: `uv run pytest tests/unit/domain/test_state_rules.py tests/unit/domain/test_errors_lifecycle.py tests/unit/storage/test_task_store_lifecycle.py tests/unit/storage/test_task_store_purge.py tests/unit/test_service.py tests/unit/test_architecture_rules.py -q --tb=line -rf`.
- [x] 2.3 Code (software engineer): D1, D2, D3, D5.
  - Code: `src/tq/domain/state_rules.py` (new), `src/tq/domain/errors.py`,
    `src/tq/storage/transitions.py`, `src/tq/storage/erasure.py` (new),
    `src/tq/storage/task_changes.py`, `src/tq/service/tasks.py`.
  - Makes 2.2 pass. Run: `uv run python scripts/run_gates.py`.

## 3. `undo` and the help's command list (B-16)

- [x] 3.1 README (Lead):
  - the commands section gains `tq undo <ID>...`, with its example, its `#3 is not done`
    and its bin refusal;
  - the tree lines of `changes.py` (`done, undo, rm and restore`) and `render.py`
    (`format_undone`).
- [x] 3.2 Tests (test engineer), as D7 says:
  - the scenarios of task-completion's ADDED requirements (the requirements on `undo`);
  - the changed program-help scenario "No command given", whose help lists `undo` and
    `purge`;
  - unit tests of `format_undone` and of `undo_command`'s bin refusal text;
  - an end-to-end test: `done`, `undo`, `list` through the installed `tq`.
  - Tests: `tests/features/task_completion.feature`, `tests/features/program_help.feature`,
    `tests/support/steps_lifecycle.py`, `tests/support/steps_failures.py`,
    `tests/unit/test_render.py`, `tests/unit/test_cli_lifecycle.py`,
    `tests/e2e/test_done_rm_e2e.py`.
    - `steps_lifecycle.py` gets `standard output holds exactly the line ...` and `... prints
      the line ... and then the line ...`.
    - `steps_failures.py` gets the step `1000 done tasks with IDs 1 to 1000`, `undo` in the
      many-IDs step and the long-ID step, the step `with the ID 1 given 1001 times`, and a
      `tq list` count step.
  - Reuse:
    - `World` from `tests/support/world.py`;
    - the steps of `tests/support/steps_common.py`, `steps_lifecycle.py` and
      `steps_command_line.py`;
    - `seed_active_tasks` in `tests/support/steps_failures.py`;
    - the `tq` fixture of `tests/e2e/conftest.py` and `states` in
      `tests/e2e/test_done_rm_e2e.py`.
  - Design: D7, D9 (its new steps).
  - Signatures:
    - `format_undone(outcome: Outcome) -> str` in `tq.render`;
    - `undo_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) ->
      int` in `tq.cli.changes`;
    - `cli.main(argv, stdin, now, settings) -> int`.
  - Red: the undo scenarios fail on `unknown command 'undo'`; "No command given" misses
    the `undo` and `purge` lines; `format_undone` is an import error.
  - Run: `uv run pytest tests/features/test_task_completion.py tests/features/test_program_help.py tests/unit/test_render.py tests/unit/test_cli_lifecycle.py tests/e2e/test_done_rm_e2e.py -q --tb=line -rf`.
- [x] 3.3 Code (software engineer): D7.
  - Code: `src/tq/cli/parsers.py`, `src/tq/cli/changes.py`, `src/tq/cli/__init__.py` (only
    the `undo` entry and the docstring; `purge` comes in group 4), `src/tq/render.py`.
  - Makes 3.2 pass. Run: `uv run python scripts/run_gates.py`.

## 4. `purge` (B-15)

- [x] 4.1 Docs and records (Lead):
  - README: the commands section gains `tq purge <ID>...` and `tq purge --all`, with the
    question, `--yes` and the refusals; the tree line `purge.py  purge: its parser, the
    question, its texts and the command` under `cli/`.
  - `docs/architecture/drivers.md`: "Recoverable by default" and QS-07's measure name
    `undo`, and `purge` with its question, `--yes`, its refusal without a terminal and its
    bin-only rule (ADR-24 F-02).
- [x] 4.2 Tests (test engineer), as D8 says:
  - every scenario of the new task-purge capability;
  - unit tests of `format_purge_question`, `format_erased`, `format_task_not_in_bin`, both
    usage errors, and `purge_command`'s order of checks (D8 steps 1 to 8) with injected
    stdins;
  - end-to-end tests through the installed `tq` (standard input is a pipe):
    - `rm`, `purge --yes`, then `restore` refused with `There is no task #1.`;
    - `purge 1` without `--yes`, refused with `NO_TERMINAL`, the task still in the bin.
  - Tests: `tests/features/task_purge.feature` (new), `tests/features/test_task_purge.py`
    (new, binds the feature as the other `test_task_*.py` files do),
    `tests/support/steps_purge.py` (new, registered in `tests/conftest.py`),
    `tests/support/world.py`, `tests/conftest.py`, `tests/support/steps_failures.py`,
    `tests/unit/test_cli_purge.py` (new), `tests/e2e/test_purge_e2e.py` (new).
    - `world.py` gets a terminal-like standard input and a hook that runs another command
      while the answer is read.
    - `steps_failures.py` gets the step `1000 tasks in the bin with IDs 1 to 1000`, and
      `purge --yes` in the many-IDs, repeated-ID and long-ID steps.
  - Reuse:
    - `World` and the steps as in 3.2, including that group's new ones;
    - `seed_active_tasks`;
    - `NOTHING_IN_BIN` from `tq.render`;
    - the `tq` fixture of `tests/e2e/conftest.py`.
  - Design: D8.
  - Signatures:
    - `purge_parser(program: str) -> argparse.ArgumentParser`;
    - `format_purge_question(count: int) -> str`;
    - `format_erased(task: Task) -> str`;
    - `format_task_not_in_bin(program: str, ids: Sequence[int]) -> str`;
    - `purge_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) ->
      int`;
    - `NOTHING_ERASED`, `NO_TERMINAL`, all in `tq.cli.purge`;
    - `task_id_argument(text: str) -> int` in `tq.cli.parsers`.
  - Red: the purge scenarios fail on `unknown command 'purge'`, and `tq.cli.purge` is an
    import error.
  - Run: `uv run pytest tests/features/test_task_purge.py tests/unit/test_cli_purge.py tests/e2e/test_purge_e2e.py -q --tb=line -rf`.
- [x] 4.3 Code (software engineer): D8.
  - Code: `src/tq/cli/purge.py` (new), `src/tq/cli/__init__.py`, `src/tq/cli/parsers.py`
    (only if 3.3 left `task_id_argument` unrenamed).
  - Makes 4.2 pass. Run: `uv run python scripts/run_gates.py`.

## 5. The spec gaps of B-52

- [x] 5.1 Tests (test engineer), as D9 says:
  - the scenarios that B-52 adds to the MODIFIED requirements of task-completion,
    task-removal and failure-reporting (the existing scenarios of those blocks are already
    in the features and stay as they are);
  - the ADDED task-capture scenario "Attached priority forms refused".
  - Tests: `tests/features/task_completion.feature`, `tests/features/task_removal.feature`,
    `tests/features/failure_reporting.feature`, `tests/features/task_capture.feature`,
    `tests/support/steps_lifecycle.py`, `tests/support/steps_failures.py`,
    `tests/support/steps_capture.py`, `tests/support/steps_purge.py`.
  - Reuse:
    - the steps of groups 3 and 4;
    - the closed-pipe steps in `tests/support/steps_failures.py`;
    - `World`.
  - Design: D9.
  - Signatures: `cli.main(argv, stdin, now, settings) -> int`.
  - Red: these describe today's behavior, so they pass by design (`--passing`). The Lead
    then runs D9's mutations, and each scenario must fail under its mutation. A scenario
    that fails on the current code goes to the software engineer (5.2).
  - Run: `uv run pytest tests/features/test_task_completion.py tests/features/test_task_removal.py tests/features/test_failure_reporting.py tests/features/test_task_capture.py -q --tb=line -rf`.
- [x] 5.2 Code (software engineer), only if a 5.1 scenario fails on the current code: the
  smallest fix, in the files the failure names. Run: `uv run python scripts/run_gates.py`.
  Not needed: all 25 scenarios passed on the current code, and each failed under its D9
  mutation (11 mutations, 25 of 25 red, run by the Lead).

## 6. Integration checks

- [ ] 6.1 The gate command passes in full, with exact counts.
- [ ] 6.2 `/qa reopen-and-purge`, and its results reported exactly.
- [ ] 6.3 The `code-reviewer` pass on the change's diff (the `verify` task), the triaged
  findings, and the mutations it proposes run.
- [ ] 6.4 `/architect review reopen-and-purge` (it stops by itself when the `verify` task
  prints no `TRIGGER`), and its report if it ran.
- [ ] 6.5 The `ux-reviewer` pass (the diff touches `src/tq/cli/`, `src/tq/render.py`,
  `src/tq/domain/errors.py` and `README.md`).
