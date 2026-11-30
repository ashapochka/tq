# Tasks

Backlog items: every group serves B-70 and B-07.

The test engineer writes the tests and the software engineer the source. The Lead writes
the docs and records. Each group's README lines are written before its test-engineer run,
so its green gate sees them. Every `Run:` line uses `-q --tb=line -rf`. Every test that
passes `--toast` sets `PATH` to a folder holding only the fake `powershell.exe`, or
nothing (design D7): it must never start the real one.

## 1. The claim, the notification and the settings, below the command line

- [x] 1.1 README (Lead): the tree lines for `service/reminders.py`, `storage/reminders.py`
  and `storage/desktop.py`, the new names on the `connection.py`, `paths.py` and
  `environment.py` lines, and the three tuning values where the README copies them
  (design D4, Package tree).
- [x] 1.2 Tests (test engineer), as design D1 to D4, D6 (FT-2, FT-3) and D7 say:
  - `claim_due_tasks`: FT-3 (a) to (d); the order (due time, then ID); `announced_utc`
    set to `now` in whole UTC seconds; a second claim returns nothing; more tasks than
    `QUERY_CHUNK`; two claims racing on one file claim each task once; a database that is
    not a database gives `NotADatabaseError`; a busy claim gives `DatabaseBusyError`
    within about the reminder busy timeout;
  - `open_existing_connection`: a missing file is refused and not created;
    `synchronous` is FULL;
  - `database_location`: the path, nothing created, `/mnt` refused as `data_directory`
    refuses it; `database_path` unchanged;
  - `Environment.search_path`: `PATH` as set, `""` when not set;
  - the three tuning values: read, and refused when not a number above 0, as
    `busy_timeout_seconds` is;
  - `WindowsToast.show`: FT-2; the XML's form (`scenario="reminder"`, the title, the lines
    joined by a line break, the dismiss action); each failure reason (not found, a
    non-zero status, the timeout, an `OSError` at start);
  - `claim_reminders` and `show_desktop_notification` on a throwaway data home;
  - the fake `powershell.exe` helper (D7).
  - Tests: `tests/unit/storage/test_reminders.py` (new), `tests/unit/storage/test_desktop.py`
    (new), `tests/unit/storage/test_paths.py`, `tests/unit/storage/test_environment.py`,
    `tests/unit/storage/test_configuration_file.py`, `tests/unit/service/test_reminder_service.py`
    (new), `tests/support/fake_powershell.py` (new), `tests/support/configuration.py`.
  - Reuse: `configured_settings` from `tests/support/configuration.py`;
    `tests/support/sqlite_errors.py`; the fixtures of `tests/unit/storage/` and
    `tests/unit/conftest.py`; `tests/unit/storage/test_task_store_concurrency.py` for
    racing two processes.
  - Design: D1, D2, D3, D4, D6, D7.
  - Signatures: `claim_due_tasks(db_path: Path, now: datetime, settings: Settings) ->
    list[Task]`; `open_existing_connection(db_path: Path, busy_timeout_seconds: float) ->
    sqlite3.Connection`; `database_location(environment: Environment, settings: Settings)
    -> Path`; `Environment.search_path(self) -> str`; `WindowsToast(environment:
    Environment, timeout_seconds: float)`, `WindowsToast.show(self, title: str, lines:
    Sequence[str]) -> None`; `DesktopNotificationError(TqError)`;
    `claim_reminders(settings: Settings, now: datetime) -> list[Task]`;
    `show_desktop_notification(settings: Settings, title: str, lines: Sequence[str]) ->
    None`; `Settings.watch_interval_seconds`, `.reminder_busy_timeout_seconds`,
    `.toast_timeout_seconds` (all `float`); `install_fake_powershell(folder: Path, log:
    Path, exit_status: int = 0) -> Path`; `shown_notifications(log: Path) ->
    list[tuple[str, list[str]]]`.
  - Red: the new test modules fail at import (`ModuleNotFoundError: No module named
    'tq.storage.reminders'`, `'tq.storage.desktop'`, `'tq.service.reminders'`); the paths,
    environment and configuration tests fail with `ImportError` or `AttributeError` on
    the new names, or on the missing tuning keys.
  - Run: `uv run pytest tests/unit/storage/test_reminders.py tests/unit/storage/test_desktop.py tests/unit/storage/test_paths.py tests/unit/storage/test_environment.py tests/unit/storage/test_configuration_file.py tests/unit/service/test_reminder_service.py -q --tb=line -rf`.
- [x] 1.3 Code (software engineer): D1 to D4.
  - Code: `src/tq/config.toml`, `src/tq/domain/settings.py`,
    `src/tq/storage/configuration.py`, `src/tq/storage/connection.py`,
    `src/tq/storage/paths.py`, `src/tq/storage/environment.py`,
    `src/tq/storage/reminders.py` (new), `src/tq/storage/desktop.py` (new),
    `src/tq/storage/schema.py` (the comment), `src/tq/service/reminders.py` (new).
  - Makes 1.2 pass. Run: `uv run python scripts/run_gates.py`.

## 2. `tq watch` on the command line

- [x] 2.1 README tree (Lead): the line for `cli/watch.py`.
- [x] 2.2 Tests (test engineer), as design D5 and D6 (FT-1, FT-5, the service boundary)
  say:
  - `task_reminders.feature`: every scenario of the task-reminders delta, by name; the
    `tq watch ... for N minutes and then presses Ctrl-C` step calls `run_watch` with a fake
    clock starting at the world's time and a fake sleep that moves it and raises
    `KeyboardInterrupt` once the duration has passed; `another program will hold a write
    lock ... from <t> to <t>` takes and releases the lock as the fake time passes those
    moments, and so does `the user will run <command> in another terminal at <t>` (with
    the world's clock set to that moment); `Windows PowerShell can show notifications`
    and `... ends with status 1 ...` install the fake `powershell.exe` of group 1 on
    `PATH`;
  - `program_help.feature`: "No command given" names `watch`;
  - `failure_reporting.feature`: "Reader of watch output goes away", and the busy
    exception's wording (no scenario changes there besides the new one);
  - unit tests of `run_watch` and the texts: the start line; Ctrl-C during a check and
    during the sleep (status 0, one empty line on standard error); a busy check skipped;
    the notification failure printed once in a run; a `TqError` other than busy passing
    up; `--once` makes no start-up open; each exact text of D5's table;
  - FT-1 and FT-5, each with its breaking sample; the service-boundary test with
    `reminders.py`;
  - end-to-end, the installed command: `watch --once` prints a due task, then nothing; two
    `watch --once` at the same time; `watch --once` on a busy database returns within one
    second; `watch --once --toast` with the fake `powershell.exe`; `watch` started, its
    start line read, then SIGINT: status 0.
  - Tests: `tests/features/task_reminders.feature` (new),
    `tests/features/test_task_reminders.py` (new), `tests/support/steps_reminders.py`
    (new), `tests/features/program_help.feature`, `tests/features/failure_reporting.feature`,
    `tests/unit/cli/test_watch.py` (new),
    `tests/unit/test_architecture_rules.py`, `tests/e2e/test_watch_e2e.py` (new).
  - Reuse: `tests/support/world.py` (`World`, `run`, `run_command_line`),
    `tests/support/steps_common.py`, `tests/support/steps_capture.py`,
    `tests/support/steps_lifecycle.py`, `tests/support/steps_failures.py` (the lock and
    not-a-database steps), `tests/support/steps_command_line.py`,
    `tests/support/fake_powershell.py`; `tests/e2e/conftest.py` (`tq_executable`,
    `tq_env`).
  - Design: D5, D6, D7, Test strategy.
  - Signatures: `run_watch(argv: list[str], now: datetime, settings: Settings, clock:
    Callable[[], datetime], sleep: Callable[[float], None]) -> int`; `watch_command(argv:
    list[str], stdin: TextIO, now: datetime, settings: Settings) -> int`;
    `watch_parser(program: str) -> argparse.ArgumentParser`; `format_reminder(task: Task,
    now: datetime) -> str`; `format_toast_title(program: str, count: int) -> str`;
    `format_toast_line(task: Task) -> str`; `format_toast_failure(program: str, reason:
    str) -> str`; `format_watch_start(interval_seconds: float) -> str`; and group 1's.
  - Red: the feature and unit tests fail with `ModuleNotFoundError: No module named
    'tq.cli.watch'` or `unknown command 'watch'` (exit 2); "No command given" fails on the
    missing `watch` line; "Reader of watch output goes away" fails on status 2; the service-boundary test fails until `reminders.py` imports
    exist only if group 1 left them out (else it passes); FT-1 and FT-5 pass by design
    (boundary guards, `--passing`), proven by their samples; the end-to-end tests fail on
    the unknown command.
  - Run: `uv run pytest tests/features/test_task_reminders.py tests/features/test_program_help.py tests/features/test_failure_reporting.py tests/unit/cli/test_watch.py tests/unit/test_architecture_rules.py tests/e2e/test_watch_e2e.py -q --tb=line -rf`.
- [x] 2.3 Code (software engineer): D5.
  - Code: `src/tq/cli/watch.py` (new), `src/tq/cli/__init__.py`, `src/tq/cli/parsers.py`.
  - Makes 2.2 pass. Run: `uv run python scripts/run_gates.py`.

## 3. Docs and records (Lead)

- [x] 3.1 `README.md`: `tq watch`, `--once`, `--toast`, and the prompt hook for bash and
  zsh (design D8).
- [x] 3.2 ADR-14 rewritten from the architect's draft (status `proposed`), its index row;
  ADR-09 and ADR-22 consequence lines. Check: `uv run pytest tests/unit/test_arch_docs.py -q`.
- [x] 3.3 `.claude/rules/storage.md` (the claim replaces the reserved-column sentence) and
  `.claude/rules/architecture.md` (`subprocess`, only in `storage/desktop.py`).
- [x] 3.4 `docs/architecture/drivers.md`: QS-06's measure gets the spike figures; QS-08 is
  added.

## 4. Integration

- [x] 4.1 The gate command passes in full: `uv run python scripts/run_gates.py`, with
  exact counts.
- [x] 4.2 The hook's cost, measured through the installed command (`uv tool install`
  of this tree into a throwaway tool directory): `watch --once` on a throwaway database
  with 20 tasks, nothing due, 50 runs, median and p95, against QS-06's 50 ms.
- [x] 4.3 `code-reviewer` over the whole diff, on sonnet / high for this change (the
  user's experiment, L-50), told that an architecture review runs if the `verify` task
  lists a TRIGGER; the triaged findings; the mutations it proposes, run.
- [x] 4.4 `/architect review add-task-notifications` over the whole diff (it stops by
  itself when nothing structural changed), and its report.
- [x] 4.5 `ux-reviewer` (the diff touches `src/tq/cli/` and `README.md`) and
  `prompt-auditor` (the diff edits `.claude/rules/`), and their triaged findings.
- [x] 4.6 `/qa add-task-notifications`, with an exact report of its results, including
  one manual `--toast` check on this machine noted for the user.
