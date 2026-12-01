# Tasks

Backlog items: every group serves B-95.

The test engineer writes the tests and the software engineer the source. The Lead writes
the docs and records. Each group's README tree lines are written before its test-engineer
run, so its green gate sees them. Every `Run:` line uses `-q --tb=line -rf`.

## 1. Below the command line: domain, storage, service and render

- [x] 1.1 README tree (Lead), as design.md "Package tree and layers" says, for
  `domain/task_ids.py`, `domain/state_rules.py`, `storage/rescheduling.py` (new),
  `storage/task_store.py`, `storage/task_changes.py`, `service/due_text.py`,
  `render/results.py` and `render/table.py`.
- [x] 1.2 Tests (test engineer), as D2 to D6 say:
  - `looks_like_task_id`: `3`, `#3`, `0`, a thousand digits are IDs; `-3`, `3a`, `#`,
    `add`, an empty word are not;
  - `TaskDoneError`'s message for one and two IDs, `.ids`, and its `ValueError` on none;
    `check_none_done` on mixed lists, in the order given, an empty list passing;
  - `store.changes.reschedule`: a new due time and `None`; the reminded mark cleared (a
    task claimed by `claim_due_tasks` is claimed again after a reschedule); all or none for
    an unknown ID, a task in the bin and a done task; the bin refusal before the done one
    for a task that is both; a repeated ID once; the order given; a naive `due` refused
    with `ValueError`; priority, title and creation time unchanged;
  - `store.find`: the order given, a repeated ID once, `UnknownTaskError`, nothing changed;
  - the service: `show_tasks`, `reschedule_tasks` (both refuse more than the configured
    limit before reading) and `duplicate_task` (title and priority copied, the source in
    any state left as it was, a new ID, `UnknownTaskError`);
  - `check_due_or_none`: `none`, `NONE`, ` None ` give `None`; `tomorrow 9am` is read as
    `check_due_text` reads it; `none tomorrow` is refused as unrecognized;
  - `format_rescheduled` (medium, high, no due time), `format_task_lines` (each state mark,
    `(overdue)` only for an active task, `-` with a mark, alignment derived from the column
    widths), `format_task_done` (one and two IDs) and `format_due_example` (`#1` quoted).
  - Tests: `tests/unit/domain/test_task_ids.py`, `tests/unit/domain/test_state_rules.py`,
    `tests/unit/domain/test_errors_lifecycle.py`,
    `tests/unit/storage/test_task_store_reschedule.py` (new), `tests/unit/test_service.py`,
    `tests/unit/service/test_due_or_none.py` (new), `tests/unit/test_render.py`,
    `tests/unit/test_render_messages.py`.
  - Reuse:
    - the `db_path` and `store` fixtures and `by_id` of
      `tests/unit/storage/test_task_store_lifecycle.py` (copy the fixtures into the new
      file; do not import from a test module);
    - `claim_due_tasks` from `tq.storage.reminders` for the reminded mark;
    - `configured_settings` from `tests/support/configuration.py`;
    - the `add` helper and fixtures already in `tests/unit/test_service.py`;
    - the samples and helpers already in `test_render.py` and `test_render_messages.py`.
  - Design: D2, D3, D4, D5, D6.
  - Signatures:
    - `looks_like_task_id(word: str) -> bool` in `tq.domain.task_ids`;
    - `TaskDoneError(ids: Sequence[int])` with `.ids` in `tq.domain.errors`;
    - `check_none_done(tasks: Sequence[Task]) -> None` in `tq.domain.state_rules`;
    - `reschedule(connection: sqlite3.Connection, ids: Sequence[int], due: datetime | None)
      -> list[Task]` in `tq.storage.rescheduling`;
    - `TaskChanges.reschedule(self, ids: Sequence[int], due: datetime | None) ->
      list[Task]`;
    - `TaskStore.find(self, ids: Sequence[int]) -> list[Task]`;
    - `TaskService.show_tasks(self, ids: Sequence[int]) -> list[Task]`;
    - `TaskService.reschedule_tasks(self, ids: Sequence[int], due: datetime | None) ->
      list[Task]`;
    - `TaskService.duplicate_task(self, task_id: int, due: datetime | None, now: datetime)
      -> Task`;
    - `check_due_or_none(due_text: str, now: datetime, settings: Settings) -> datetime |
      None` in `tq.service.due_text`;
    - `format_rescheduled(task: Task, now: datetime) -> str` in `tq.render.results`;
    - `format_task_lines(tasks: Sequence[Task], now: datetime) -> list[str]` in
      `tq.render.table`;
    - `format_task_done(program: str, ids: Sequence[int]) -> str` and
      `format_due_example(program: str, command_words: Sequence[str], due_words:
      Sequence[str]) -> str` in `tq.render.hints`.
  - Red: import errors for the new names and module; `AttributeError` for the new store,
    changes and service methods.
  - Run: `uv run pytest tests/unit/domain/test_task_ids.py tests/unit/domain/test_state_rules.py tests/unit/domain/test_errors_lifecycle.py tests/unit/storage/test_task_store_reschedule.py tests/unit/test_service.py tests/unit/service/test_due_or_none.py tests/unit/test_render.py tests/unit/test_render_messages.py -q --tb=line -rf`.
- [x] 1.3 Code (software engineer): D2 to D6.
  - Code: `src/tq/domain/task_ids.py`, `src/tq/domain/errors.py`,
    `src/tq/domain/state_rules.py`, `src/tq/storage/rescheduling.py` (new),
    `src/tq/storage/task_changes.py`, `src/tq/storage/task_store.py`,
    `src/tq/service/tasks.py`, `src/tq/service/due_text.py`, `src/tq/render/results.py`,
    `src/tq/render/table.py`, `src/tq/render/hints.py`.
  - Makes 1.2 pass. Run: `uv run python scripts/run_gates.py`.

## 2. The task ID form: show, reschedule, help and reminders

- [x] 2.1 README (Lead): the tree lines of `cli/parsers.py` and `cli/schedule.py` (new);
  the usage section gains `tq <ID>...` (show), `tq <ID>... --due <value>` (with `none`) and
  `tq dup <ID> [--due <value>]`, with examples, the refusals of done and binned tasks, and
  the reminder that comes again at the new time.
- [x] 2.2 Tests (test engineer), as D1 says:
  - every scenario of the task-show and task-rescheduling deltas, in new feature files;
  - the changed program-help scenarios ("No command given", "Program help on standard
    output": the `dup` and `  ID ` lines);
  - the task-reminders scenarios "A rescheduled task is reminded again" and "A rescheduled
    task is not reminded before its new due time".
  - Tests: `tests/features/task_show.feature` (new), `tests/features/test_task_show.py`
    (new), `tests/features/task_rescheduling.feature` (new),
    `tests/features/test_task_rescheduling.py` (new), `tests/features/program_help.feature`,
    `tests/features/task_reminders.feature`, `tests/support/steps_by_id.py` (new, only for
    steps no existing module has), `tests/conftest.py` (register `support.steps_by_id`).
  - Reuse:
    - `World` from `tests/support/world.py`;
    - the steps of `tests/support/steps_common.py`, `steps_lifecycle.py`,
      `steps_command_line.py`, `steps_due.py`, `steps_failures.py` (the many-IDs steps and
      `seed_active_tasks`) and `steps_reminders.py`;
    - the binder pattern of `tests/features/test_task_completion.py`.
  - Design: D1, D6 (the exact lines), "Package tree and layers".
  - Signatures:
    - `cli.main(argv, stdin, now, settings) -> int`;
    - `id_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) ->
      int` in `tq.cli.schedule` (called only through `cli.main`).
  - Red: the ID-form scenarios fail on `unknown command '1'`; the help scenarios miss the
    `dup` and `  ID ` lines; the reminder scenarios fail on the reschedule's unknown
    command.
  - Run: `uv run pytest tests/features/test_task_show.py tests/features/test_task_rescheduling.py tests/features/test_program_help.py tests/features/test_task_reminders.py -q --tb=line -rf`.
- [x] 2.3 Code (software engineer): D1 for the task ID form, and the whole top help
  (the `dup` line included).
  - Code: `src/tq/cli/__init__.py`, `src/tq/cli/parsers.py`, `src/tq/cli/schedule.py`
    (new).
  - Makes 2.2 pass. Run: `uv run python scripts/run_gates.py`.

## 3. `dup`

- [x] 3.1 Tests (test engineer), as D1 says:
  - every scenario of the task-duplication delta, in a new feature file.
  - Tests: `tests/features/task_duplication.feature` (new),
    `tests/features/test_task_duplication.py` (new), `tests/support/steps_by_id.py` (only
    for steps no existing module has).
  - Reuse: the steps of group 2 and of `tests/support/steps_common.py`,
    `steps_lifecycle.py`, `steps_command_line.py` and `steps_due.py`; the binder pattern of
    `tests/features/test_task_completion.py`.
  - Design: D1 (`dup_command`, `dup_parser`), D5 (`duplicate_task`).
  - Signatures: `cli.main(argv, stdin, now, settings) -> int`; `dup_command(argv:
    list[str], stdin: TextIO, now: datetime, settings: Settings) -> int` in
    `tq.cli.schedule` (called only through `cli.main`).
  - Red: the scenarios fail on `unknown command 'dup'`.
  - Run: `uv run pytest tests/features/test_task_duplication.py -q --tb=line -rf`.
- [x] 3.2 Code (software engineer): D1 for `dup`.
  - Code: `src/tq/cli/__init__.py`, `src/tq/cli/parsers.py`, `src/tq/cli/schedule.py`.
  - Makes 3.1 pass. Run: `uv run python scripts/run_gates.py`.

## 4. Integration (Lead)

- [x] 4.1 At archive: the Purpose of the new specs. task-show: "Lets a user look at tasks
  by their IDs with `tq <ID>...`, whatever their state." task-rescheduling: "Lets a user
  give active tasks a new due time, or none, with `tq <ID>... --due`." task-duplication:
  "Lets a user add a copy of any task, with the same title and priority and a due time of
  its own, with `tq dup <ID>`." task-reminders' Purpose: "each active task with a due time
  is reminded once at or after that time" becomes "each active task with a due time is
  reminded once for each due time it is given, at or after that time" (spec review F-11).
- [x] 4.2 Code review: the `code-reviewer` on the change's diff, and its triaged findings.
- [x] 4.3 `/architect review reschedule-and-duplicate` (it stops by itself when nothing
  structural changed), and its report if it ran.
- [x] 4.4 UX review: the `ux-reviewer` on the diff (it touches `src/tq/cli/`,
  `src/tq/render/` and `README.md`).
- [x] 4.5 `/qa reschedule-and-duplicate`, with an exact report of its results.
- [x] 4.6 Gate: `uv run python scripts/run_gates.py` and `openspec validate --all --strict`.
