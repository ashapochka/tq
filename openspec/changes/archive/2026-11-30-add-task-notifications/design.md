# Design: add-task-notifications

All of wave 1 as one change, at the user's request (L-50): decide-notifications (B-70,
ADR-14's spike and decision) and add-task-notifications (B-07, the reminders).

## Interview

Asked at the PROPOSE interview, 2026-11-29:

- **Channels:** the user chose all three: a foreground `tq watch` in a pane, a prompt
  hook, and a Windows toast from `watch`.
- **Toast:** the first two test toasts were not seen ("might have missed"); a third, with
  `scenario="reminder"` (it stays until dismissed), was seen. So a toast works from WSL
  with no install, through `powershell.exe`.
- **Timing:** a reminder fires at the due time, with no lead time.
- **Overdue at the first check:** each task already past due and not yet reminded is
  reminded once.
- **Scope (the user's instruction):** the whole wave is one change, with one review by
  every reviewer, the architect included, over the whole diff; the code reviewer runs on
  sonnet / high for this change, as an experiment.

## Spike (ADR-14, steps 1-4), 2026-11-29

Run by the Lead on this machine (WSL2, kernel 6.18), against a throwaway data directory
holding 20 tasks due today. Timing: 5 warm-up runs, then 50 runs, wall time of the
process, two rounds each.

| Step | What was run | Result |
|---|---|---|
| 1 | installed `tq list` (`~/.local/bin/tq`, `uv tool`, Python 3.13.18) | median 37.7 and 38.3 ms, p95 40.3 and 40.4 ms |
| 1 | the same interpreter, `-c pass` | median 7.8 and 8.1 ms, p95 9.2 and 9.4 ms |
| 1 | the same interpreter, `-c "import sqlite3"` | median 10.3 and 10.1 ms, p95 11.2 and 11.8 ms |
| 1 | `-X importtime` of `tq list` | `tq.cli` and what it imports: 29.7 ms cumulative under the tracer, of which `tq.cli.capture` 21.7 ms (`tq.domain.due` 9.8 ms, `argparse` 5.2 ms, `dataclasses` 6.0 ms) |
| 2 | `powershell.exe -NoProfile -NonInteractive -Command exit` | 0.29 to 0.34 s per launch (Windows PowerShell 5.1.26100) |
| 2 | an inline WinRT toast (`ToastNotificationManager`, PowerShell's AppUserModelID), 3 times | the API call returns in 0.44 to 0.45 s; the third toast (`scenario="reminder"`) was seen by the user |
| 3 | Windows Terminal version (`Get-AppxPackage`) | 1.25.3131.0 (stable): no Preview 1.26, so OSC 777 could not be tried |
| 4 | `notify-send`; D-Bus `org.freedesktop.Notifications` on WSLg's session bus | `notify-send` is not installed; the bus has no notification service (`ServiceUnknown`) |

Also measured: SQLite 3.53.1 in the installed tool's Python (3.46.1 in the system Python),
so `UPDATE ... RETURNING` (3.35 and newer) is available.

What the figures say:

- A prompt hook through the installed command costs about what `tq list` costs, 38 to
  40 ms, inside QS-06's 50 ms, with about 10 ms of margin. Of it, about 8 ms is the
  interpreter and about 30 ms is importing `tq.cli`; a check that imported less could be
  much faster, if the margin is ever needed.
- A toast costs about 0.45 s of a process per call: fine for a loop, far too slow for a
  prompt.
- OSC 777 and `notify-send` are not available on this machine.

Checked after the architect's draft (AR-2): a constant PowerShell script passed as
`-EncodedCommand` reads base64 text from standard input through WSL interop, and a title
with quotes, `$(...)`, `&`, `<`, `;`, an em dash, `é` and `✓` came back unchanged
(0.3 s). Importing `subprocess`, `shutil`, `base64` and `xml.etree.ElementTree` costs
about 10 ms under `-X importtime`, so the notification code is imported only under
`--toast` (D5, FT-5).

## Architecture draft (2026-11-29)

`/architect decide` drafted a revision of ADR-14 in place (it was never accepted), kept
`proposed` until G2. Its rules, as this design uses them:

1. The claim lives in storage (`storage/reminders.py`) and has its own way of opening the
   database. It creates no file or folder, never migrates (an older or newer schema gives
   nothing), reads before it locks (a read-only check; `BEGIN IMMEDIATE` only when
   something is due), re-selects under the lock and marks exactly those tasks, and
   returns them earliest due first, then lowest ID. One SQL predicate serves both the
   check and the claim.
2. The service gets `service/reminders.py`; `cli` reaches storage only through it.
3. `tq watch` lives in `cli/watch.py` (parser, texts, loop). At start it opens the ordinary
   service once and closes it, so it creates, upgrades and refuses a database as every
   command does; then it ticks at once and every interval, holding no connection between
   ticks.
4. The prompt hook is `tq watch --once`: one tick, no start-up open, so it creates and
   migrates nothing. Busy: nothing printed, status 0.
5. A busy tick of `watch` is skipped; any other `TqError` stops it with its usual line
   and status 1. One short busy timeout serves both.
6. Delivery is at most once: the claim commits before the line is printed (RK-14).
7. The real clock and sleep are built in `watch_command`; `run_watch` takes them as
   arguments.
8. The notification lives in storage (`storage/desktop.py`): launching a program and
   looking it up on `PATH` touch the surroundings (ADR-04, ADR-22).
9. No title is ever PowerShell code: a constant script as `-EncodedCommand`, the toast
   XML built with `xml.etree.ElementTree`, sent as base64 on standard input.
10. A notification failure never stops `watch` and never un-claims a task; each launch
    has a timeout.
11. Three new tuning values.

Findings and how this design takes them:

- F-01 (major), rescheduling and a missing driver. No command changes a due time today
  (`tq when` only previews), so a reminder cannot be re-armed by a reschedule yet: the
  predicate stays `announced_utc IS NULL`, and ADR-14 says that the change that adds
  editing a due time decides re-arming. `undo` and `restore` keep the mark, now a
  scenario ("A task undone after its reminder is not reminded again"). QS-08, "a due task
  reaches the user once and on time", is added to `drivers.md` (Lead, group 3).
- F-02 (major), stale statements: ADR-09 and ADR-22 get consequence lines,
  `.claude/rules/storage.md` replaces "`announced_utc` is reserved ... and unused", and the
  schema comment changes (group 3 and group 2).
- F-03 (minor): FT-1 below, and `subprocess` joins the list in
  `.claude/rules/architecture.md`.
- Seen in passing: Ctrl-C ends `watch` with status 0 (the spec); several tasks in one
  check get one notification (the spec); the README's hook keeps the shell's `$?`; the
  unknown-time-zone warning would show at every prompt when `TZ` is wrong, which is
  right, since every command shows it.
- The architect's FT-4 (the real clock built only in `run` and `watch_command`) is not
  added: `test_only_the_command_line_reads_the_clock` already keeps the clock in `cli`,
  and inside `cli` it is left to review (L-46: no new harness without need).
- The interval is 30 seconds (the spec), not the suggested 15.

## D1. The claim in storage

`src/tq/storage/connection.py` gains:

```python
def open_existing_connection(db_path: Path, busy_timeout_seconds: float) -> sqlite3.Connection:
    """Open an existing database file for reading and writing, never creating it.

    Same pragmas as ``open_connection`` (``synchronous = FULL``; the file is already in
    write-ahead-log mode, so the mode is not switched). Opens the URI
    ``db_path.as_uri() + "?mode=rw"`` with ``uri=True``, so SQLite refuses a missing file
    instead of creating it. The caller closes it.
    """
```

New `src/tq/storage/reminders.py`:

```python
_DUE = (
    "completed_utc IS NULL AND removed_utc IS NULL "
    "AND due_utc IS NOT NULL AND due_utc <= ? AND announced_utc IS NULL"
)


def claim_due_tasks(db_path: Path, now: datetime, settings: Settings) -> list[Task]:
    """Mark the tasks that have come due and were not reminded, and return them.

    Args:
        db_path: The task database file. Nothing is created when it is missing.
        now: The moment of the check. Must be timezone-aware; stored as whole UTC seconds.
        settings: The reminder busy timeout and the command name (for error messages).

    Returns:
        The claimed tasks, earliest due time first, then lowest ID; an empty list when the
        file is missing, its schema version is not ``SCHEMA_VERSION``, or nothing is due.

    Raises:
        DatabaseBusyError: If another program keeps the database locked for longer than
            ``settings.reminder_busy_timeout_seconds``. Nothing is changed.
        NotADatabaseError, DatabaseFailedError, DataNotWritableError: as ``TaskStore``.
    """
```

Steps, all inside `reported_as_tq_errors(db_path, settings)`: return `[]` if
`not db_path.exists()`; open with `open_existing_connection`; in `try/finally` close it;
read `PRAGMA user_version`: a newer version raises `DatabaseVersionError` with the same text
`ensure_schema` gives (D-12: a database `watch` cannot use is reported as every command
reports it), an older one returns `[]` (it waits for another command to upgrade it); run
`SELECT 1 FROM tasks WHERE {_DUE} LIMIT 1` with no transaction, return `[]` if none; then
in `transaction(connection)`: `SELECT {COLUMNS} FROM tasks WHERE {_DUE} ORDER BY due_utc,
id`, then `UPDATE tasks SET announced_utc = ? WHERE {_DUE}` (the same rows, under the same
lock: code review F-05); return the tasks (`task_from_row`). Every task returned is active, so its
`announced_utc` is not part of `Task`: no change to `Task` or `COLUMNS`.

`reported_as_tq_errors` already turns SQLite's busy and locked codes into
`DatabaseBusyError` (check `failures.py`; if it needs the busy timeout for the message, it
takes it from `settings`, as `TaskStore` does).

`src/tq/storage/paths.py` gains `database_location(environment: Environment, settings:
Settings) -> Path`: the database file's path, refusing a location under `/mnt` exactly as
`data_directory` does (`DataDirectoryError`), creating nothing. `database_path` keeps its
behavior and is built on it plus the folder creation, with no change to its messages.

`src/tq/storage/schema.py`: the comment on `announced_utc` becomes `# announced_utc is
set when a reminder is shown (tq.storage.reminders); NULL means not reminded yet.`

## D2. The service

New `src/tq/service/reminders.py`:

```python
def claim_reminders(settings: Settings, now: datetime) -> list[Task]:
    """Claim the tasks to remind now, in the user's task database. Creates nothing.

    A busy database gives an empty list: the check is skipped and the next one tries
    again (ADR-14 rules 4 and 5). ``cli`` may not import storage's errors, so the
    service, which may, decides this.

    Raises: DataDirectoryError and the errors of ``claim_due_tasks`` other than
        ``DatabaseBusyError``.
    """
    # database_location(Environment.of_this_process(), settings), then claim_due_tasks,
    # with DatabaseBusyError (tq.storage.failures) caught and turned into []


def show_desktop_notification(settings: Settings, title: str, lines: Sequence[str]) -> None:
    """Show one Windows notification with a title and one text line per entry.

    Imports ``tq.storage.desktop`` here, not at the top: ``watch --once`` runs at every
    shell prompt and must not pay for ``subprocess`` and ``xml`` (QS-06, FT-5).

    Raises:
        DesktopNotificationError: If it could not be shown; its text is the reason.
    """
```

## D3. The notification in storage

New `src/tq/storage/desktop.py`:

```python
class DesktopNotificationError(TqError):
    """A Windows notification could not be shown. The message is the reason only."""


class WindowsToast:
    """Shows Windows notifications from WSL through Windows PowerShell."""

    def __init__(self, environment: Environment, timeout_seconds: float) -> None: ...

    def show(self, title: str, lines: Sequence[str]) -> None:
        """Show one notification: the title, then the lines as its text.

        Raises:
            DesktopNotificationError: with one of the reasons below.
        """
```

- `Environment` gains `search_path() -> str`: `PATH` as set, `""` when not set.
- The program is found with `shutil.which("powershell.exe", path=environment.search_path())`.
  Not found: reason `powershell.exe was not found`.
- It runs `[found, "-NoProfile", "-NonInteractive", "-EncodedCommand", _ENCODED_SCRIPT]`
  with `subprocess.run(..., input=payload, capture_output=True, text=True,
  timeout=timeout_seconds, check=False)`. The argument list is the same for every
  notification.
- `_SCRIPT` is a module constant, `_ENCODED_SCRIPT` its UTF-16-LE base64. The script reads
  standard input, decodes it from base64 as UTF-8, loads it into
  `Windows.Data.Xml.Dom.XmlDocument` and shows it with
  `ToastNotificationManager.CreateToastNotifier(<PowerShell's AppUserModelID>)`, the one
  the spike used: `{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe`.
- The payload is base64 (ASCII) of the UTF-8 XML, built with `xml.etree.ElementTree`:
  `<toast scenario="reminder"><visual><binding template="ToastGeneric"><text>{title}</text>
  <text>{lines joined by "\n"}</text></binding></visual><actions><action
  activationType="system" arguments="dismiss" content=""/></actions></toast>` (the form the
  user saw: it stays until dismissed).
- Failures: a non-zero exit gives `powershell.exe ended with status {code}`; a timeout
  gives `powershell.exe did not finish within {timeout:g} seconds`; an `OSError` at start
  gives `powershell.exe could not be started: {strerror}`.

## D4. Configuration

`src/tq/config.toml`, `[tuning]`, after `max_ids_per_command`:

```toml
watch_interval_seconds = 30           # how often tq watch checks for due tasks
reminder_busy_timeout_seconds = 0.2   # how long a reminder check waits for a write lock
toast_timeout_seconds = 10            # how long tq watch --toast waits for a notification
```

`Settings` gains `watch_interval_seconds: float`, `reminder_busy_timeout_seconds: float`
and `toast_timeout_seconds: float`, documented like `busy_timeout_seconds`.
`storage/configuration.py` checks each as "must be a number above 0", like
`busy_timeout_seconds`. Every test setting built by hand (`tests/support/configuration.py`
and others) gains them. The README keeps checked copies of the tuning values
(`tests/unit/test_configuration_copies.py`): the Lead adds the three.

## D5. `tq watch` on the command line

New `src/tq/cli/watch.py` (ADR-25: its parser and texts live here):

```python
def watch_parser(program: str) -> argparse.ArgumentParser: ...
def watch_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run ``watch``: the registered handler. Builds the real clock and sleep."""


def run_watch(
    argv: list[str],
    now: datetime,
    settings: Settings,
    clock: Callable[[], datetime],
    sleep: Callable[[float], None],
) -> int:
    """Run ``watch`` with the given clock and sleep. Returns EXIT_OK; raises TqError."""


def format_reminder(task: Task, now: datetime) -> str: ...
def format_toast_title(program: str, count: int) -> str: ...
def format_toast_line(task: Task) -> str: ...
def format_toast_failure(program: str, reason: str) -> str: ...
def format_watch_start(interval_seconds: float) -> str: ...
```

`watch_command` returns `run_watch(argv, now, settings, lambda: datetime.now(UTC),
time.sleep)`. Behavior tests call `run_watch` with a fake clock and a fake sleep for the
`tq watch` loop scenarios; `--once` scenarios go through `cli.main`.

`run_watch`, in order:

1. Parse (`watch_parser`): `--once` and `--toast`, `store_true`; no positional words.
2. `--once`: one check at `now` (below); return `EXIT_OK`. No start-up open.
3. Otherwise: `open_task_service(settings).close()` (creates, upgrades or refuses the
   database as every command does); print `format_watch_start(...)` on standard error;
   then loop: check at the current moment (`now` for the first, `clock()` after), then
   `sleep(settings.watch_interval_seconds)`. A `KeyboardInterrupt` anywhere from the
   start-up open on (UX review, seen in passing)
   prints one empty line on standard error (so the shell prompt starts on its own line,
   as `main` does for an interrupt) and returns `EXIT_OK`.

One check: `claim_reminders(settings, moment)` (a busy database gives no tasks, D2; `cli`
recognizes no storage error).
With `--toast` and at least one task: `show_desktop_notification(settings,
format_toast_title(...), [format_toast_line(t) for t in tasks])`; on
`DesktopNotificationError`, print `format_toast_failure(program, str(error))` on standard
error the first time in this run only. Any other `TqError` passes up to `main` (status 1).

Exact texts (`{program}` is `settings.command`):

| Text | Wording |
|---|---|
| start line (standard error) | `Watching for due tasks every {interval:g} seconds. Press Ctrl-C to stop.` |
| reminder (standard output) | `due #{id}  {title}  ({due})`, with `  [{label}]` after the title for a high or low priority; `{due}` is `render.format_due(task.due, now)` |
| notification title | `{program}: 1 task due`, or `{program}: {n} tasks due` |
| notification line | `#{id}  {title}` |
| notification failure (standard error) | `{program} watch: could not show a Windows notification ({reason}); reminders still print here.` |
| parser description | `Remind you of each task once, when its due time comes: checking until Ctrl-C, or once with --once.` |
| `--once` help | `check once and exit; for a shell prompt` |
| `--toast` help | `also show a Windows notification (from WSL)` |
| `tq --help` line, after `when` | `  watch    remind you of tasks as they come due (--once for a shell prompt)` |

`cli/__init__.py`: `"watch": watch_command` in `_COMMANDS`, and the module docstring names
`watch`. `cli/parsers.py`: the `watch` line in `top_parser`'s epilog.

## D6. Fitness tests

In `tests/unit/test_architecture_rules.py`, each first tried on a sample that breaks it:

- FT-1: no module of `tq` outside `tq/storage/desktop.py` imports `subprocess`.
- FT-5: the start-up import test also runs `watch --once` (on a throwaway data home) and
  checks that neither `subprocess` nor `xml.etree` is loaded; the ordinary commands it
  already runs get the same check.
- The service-boundary test gains `reminders.py`: `tq.storage.environment`
  (`Environment`), `tq.storage.paths` (`database_location`), `tq.storage.reminders`
  (`claim_due_tasks`), `tq.storage.failures` (`DatabaseBusyError`) and
  `tq.storage.desktop` (`WindowsToast`).

In the storage unit tests (FT-2, FT-3):

- FT-2, no title changes the program's arguments: with a fake `powershell.exe` that
  records its arguments and standard input, the titles `"; Remove-Item x; "`, `$(calc)`,
  `` `whoami` ``, `</text><text>` and `café ✓` give the same argument list; standard input
  is ASCII base64; decoded, it is XML that parses and holds each title exactly.
- FT-3, the claim: (a) another connection holds `BEGIN IMMEDIATE` and nothing is due: the
  claim returns `[]` within 0.5 s, with the busy timeout set to 5 s; (b) a missing file is
  not created, nor its folder; (c) a version-2 file keeps `user_version` 2; (d) for every
  combination of done, in the bin, due past, due future, no due time and already reminded,
  the claim returns the task exactly when `Task.is_active` and `Task.is_overdue(now)` hold
  and it was not reminded (RK-15).

## D7. The fake `powershell.exe`

New `tests/support/fake_powershell.py`: `install_fake_powershell(folder: Path, log: Path,
exit_status: int = 0) -> Path` writes an executable `powershell.exe` into `folder` (a
`#!` line naming `sys.executable`) that reads standard input, decodes the base64, appends
the XML to `log` as one JSON line with its arguments, and exits with `exit_status`; and
`shown_notifications(log: Path) -> list[tuple[str, list[str]]]` reads back each
notification's title and text lines. Every test that passes `--toast` sets `PATH` to a
folder holding only the fake (or nothing, for "cannot be found"): this machine's `PATH`
has the real `powershell.exe`, and a test must never show the user a notification.

## D8. Docs and records (Lead)

- `README.md`: `tq watch` in the commands, with `--once` and `--toast`; the prompt hook
  for bash and zsh, keeping the shell's status:

  ```bash
  # ~/.bashrc
  __tq_remind() { local status=$?; tq watch --once; return $status; }
  PROMPT_COMMAND="__tq_remind${PROMPT_COMMAND:+; $PROMPT_COMMAND}"
  ```

  ```zsh
  # ~/.zshrc
  __tq_remind() { local status=$?; tq watch --once; return $status; }
  precmd_functions+=(__tq_remind)
  ```

  the three tuning values, and the package tree lines for `cli/watch.py`,
  `service/reminders.py`, `storage/reminders.py` and `storage/desktop.py`.
- ADR-14 rewritten as the architect drafted it (status `proposed`), and its index row.
- ADR-09 and ADR-22: one consequence line each, pointing to ADR-14 rules 7 and 11.
- `.claude/rules/storage.md`: the claim rule replaces "`announced_utc` is reserved for
  notifications and unused"; `.claude/rules/architecture.md`: `subprocess` joins the
  imports forbidden outside storage, allowed only in `storage/desktop.py`.
- `docs/architecture/drivers.md`: QS-06's measure gets the spike figures; QS-08 is added.
- At G2, as drafts for "accept": RK-01's change, RK-13, RK-14 and RK-15 (from the
  architect's draft).

## Package tree and layers

```
src/tq/
  cli/watch.py           presentation: watch's parser, texts, loop and command (new)
  service/reminders.py   application: claim_reminders(), show_desktop_notification() (new)
  storage/reminders.py   persistence: claim_due_tasks(), the read-before-lock claim (new)
  storage/desktop.py     persistence: WindowsToast, DesktopNotificationError (new)
  storage/connection.py  + open_existing_connection()
  storage/paths.py       + database_location()
  storage/environment.py + Environment.search_path()
  storage/configuration.py, domain/settings.py, config.toml: three tuning values
```

The edges are ADR-04's: `cli.watch` imports `render` (`format_due`), `service`
(`opening`, `reminders`) and `domain`; `service.reminders` imports `storage` and
`domain`; the storage modules import only `domain` and storage. No new abstraction: one
class (`WindowsToast`), because it holds two values (the environment and the timeout)
that tests replace; no protocol or base class.

## Test strategy

- **Unit** (`tests/unit/`): the claim (FT-3, ordering, chunked IDs, `announced_utc` set to
  `now` in whole seconds, the read-only path takes no lock), `open_existing_connection`,
  `database_location`, `Environment.search_path`, the three settings and their checks, the
  toast (FT-2, each failure reason, the timeout), the service functions, `run_watch`'s
  loop with a fake clock and sleep (the start line, Ctrl-C during the check and during the
  sleep, a busy check skipped, the failure line once, a `TqError` other than busy passing
  up), and the fitness tests (D6).
- **Behavior** (`tests/features/task_reminders.feature`, steps in
  `tests/support/steps_reminders.py`): every scenario of task-reminders, in-process. The
  `tq watch ... for N minutes` step calls `run_watch` with a fake clock that starts at the
  world's time and a fake sleep that moves it and raises `KeyboardInterrupt` once the
  duration has passed; scheduled steps (a lock taken and released, a command run in
  another terminal) run when the fake time passes their moment. The `program-help`
  scenario gains `watch`; `failure-reporting` gains "Reader of watch output goes away".
- **End-to-end** (`tests/e2e/test_watch_e2e.py`): the installed command: `watch --once`
  prints a due task and then nothing; two `watch --once` at the same time share one task;
  `watch --once` on a busy database returns within one second; `watch --once --toast`
  with the fake `powershell.exe`; `watch` started, its start line read, then SIGINT: exit
  0.
- Lint and types: `ruff check` and `ruff format` with `--no-cache` (a stale cache once hid
  failures), `mypy` strict on the source and scripts (the reviewer reads typed code);
  coverage stays at 100% branch coverage of the source and scripts (ADR-18).

## Tests that pass on the current code

None expected: `watch` does not exist, so every scenario fails at "unknown command" or at
the missing import; FT-1 and FT-5 are boundary guards that pass today by design (they
keep a rule that holds) and are proven by their breaking samples.

## ADR candidates

- ADR-14, revised (above), proposed for acceptance at G2.

## Estimate

Size: large. Drivers: 3 capabilities (1 new with 25 scenarios, 2 modified, 1 new scenario); about 9
source files (4 new); 2 task groups for the makers plus the Lead's docs; 1 ADR revised;
an external process at a new boundary. Comparable changes in the estimates record:
reopen-and-purge (large, $28.87, 65 min), settle-add-and-due-behavior (large, $33.92, 67
min), route-external-reads-through-storage (large, $32.98, 57 min). This one also runs
every reviewer (code review on sonnet / high, UX, prompt audit, architect, QA) once over
the whole wave. The two wave-1 rows were $30-56 and 45-115 minutes together.

Estimate: $30-52, 60-120 minutes from G1 to G2.

## Risks

- RK-01 (medium/medium): the hook's start-up. Mitigation: D1's read-before-lock, D2's
  late import, FT-5; measured again at G2 through the installed command.
- RK-13 (proposed, medium/low): the toast depends on Windows interop. Mitigation: opt-in,
  the terminal line comes first, a failure is reported once.
- This change (low/low): a test with `--toast` that keeps this machine's `PATH` would show
  the user a real notification. Mitigation: D7's rule, and the code reviewer is told.

## Fixes after the first review round (2026-11-29)

- The claim: a newer schema raises `DatabaseVersionError` (D-12, QA); the mark is one
  `UPDATE ... WHERE {_DUE}` (code review F-05); `settings` is passed to
  `reported_as_tq_errors` as it is, with no `replace` (F-06: the busy message never reaches
  the user, since the service turns busy into `[]`).
- The toast: `powershell.exe`'s output is not captured (`stdout` and `stderr` to
  `subprocess.DEVNULL`), and the payload is sent as ASCII bytes, so a non-UTF-8 byte in its
  error text cannot raise `UnicodeDecodeError` (code review F-02, architecture F-02).
- `run_watch`: a Ctrl-C during the start-up open or the start line also returns
  `EXIT_OK` (UX, architecture, seen in passing); the parser description is as the table
  says (UX F-02).
- Tests: a deterministic race test that runs a competing claim between the read-only
  check and the lock (code review F-01); the non-UTF-8 toast failure; the newer schema; the
  description; Ctrl-C at start-up; a fitness test that only `storage/reminders.py` (and the
  schema) writes `announced_utc` (architecture F-04).
