# ADR-14 Reminders for due tasks: one claim step in storage that reads before it locks, delivered by `tq watch`, its one-shot form in a prompt hook, and an opt-in Windows toast
- status: accepted
- date: 2026-11-29
- origin: add-task-notifications

This record revises the stack evaluator's draft of 2026-11-26 (B-07), which was never
accepted, after its spike ran (B-70). The solution architect drafted the revision
(`/architect decide`, 2026-11-29).

## Context

- **The question.** How does `tq` tell the user that a task has come due while they work
  in a WSL2 terminal? The 2026-11-26 draft proposed a shared claim step, `tq watch` and an
  opt-in prompt hook, and left desktop notifications to a time-boxed spike.
- **The user's choices** (add-task-notifications, PROPOSE interview, 2026-11-29): all three
  channels (`tq watch` in a pane, a prompt hook, a Windows toast from `watch`); a reminder
  fires at the due time, with no lead time; each task already past due and not yet
  reminded is reminded once, at the first check; the whole wave is one change (L-50).
- **The spike** (on the user's machine, 2026-11-29):
  - the installed `tq list` takes a median of 37.7 and 38.3 ms, p95 40.3 and 40.4 ms (50
    runs, two rounds); the interpreter alone 7.8 to 8.1 ms; importing `tq.cli` about 30 ms
    under `-X importtime`, of which `tq.cli.capture` 21.7 ms;
  - `powershell.exe` launches in 0.29 to 0.34 s (Windows PowerShell 5.1); an inline WinRT
    toast returns in 0.44 to 0.45 s; the toast with `scenario="reminder"` was seen by the
    user; a constant script passed as `-EncodedCommand` reads base64 from standard input
    through WSL interop and returns non-ASCII text unchanged;
  - Windows Terminal is 1.25 (stable), so OSC 777 could not be tried;
  - `notify-send` is absent, and WSLg's session bus has no notification service;
  - importing `subprocess`, `shutil`, `base64` and `xml.etree.ElementTree` costs about
    10 ms under `-X importtime`.
- **The code before this change:** each task had an unused `announced_utc` column (ADR-06);
  opening a `TaskStore` always runs `ensure_schema` in a `BEGIN IMMEDIATE` transaction
  with the 5 s busy timeout (ADR-02); `sqlite3.connect` creates a missing file, and
  `open_task_service` creates the data folder.
- **Rules that bind:** the clock is read in `cli` and passed in (ADR-09, ADR-22 rule 2);
  only `storage` touches the disk and the surroundings (ADR-04, ADR-22 rule 1); a text
  used by one command may live in its `cli` module (ADR-25).
- **Drivers:** QS-01 and QS-02 (data safety), QS-03 (readable), QS-05 (testable without
  the machine), QS-06 (the prompt hook stays fast), QS-08 (a due task reaches the user
  once and on time).

## Decision

1. **The claim lives in storage**, `storage/reminders.py`, `claim_due_tasks(db_path, now,
   settings)`. It opens the database its own way (`connection.open_existing_connection`,
   the URI `mode=rw`): it creates no file or folder, never migrates (an older schema version gives
   nothing until another command upgrades the file; a newer one is refused as every command
   refuses it, D-12), and reads before it locks. A read-only check finds
   whether anything is due; only then does one `BEGIN IMMEDIATE` transaction select the
   due tasks again under the lock and set `announced_utc = now` on exactly those. One SQL
   predicate serves both: active (not done, not in the bin), a due time at or before now,
   not yet announced. The result is ordered by due time, then ID.
2. **The service**, `service/reminders.py`, finds the database location without creating
   it (`paths.database_location`) and calls the claim with the short
   `reminder_busy_timeout_seconds`. A busy database gives an empty list there: `cli` may
   not import storage's errors, so the service decides that a busy check is skipped.
3. **The command is `tq watch`**, `cli/watch.py` (its parser, texts and loop). At start it
   opens the ordinary service once and closes it, so it creates, upgrades and refuses a
   database as every command does; then it checks at once and every
   `watch_interval_seconds`, holding no connection or lock between checks.
4. **The prompt hook is `tq watch --once`**: one check, no start-up open, so it creates
   and migrates nothing; it is one opt-in line in the shell's start-up file, which the
   README gives. On the common path, nothing due, it costs one start-up and one read.
5. **A busy check is skipped** in both forms, silently; the next check catches up. Any
   other `TqError` stops `watch` with its usual line and status 1.
6. **Delivery is at most once.** The claim commits before the line is printed or the toast
   sent, so `watch` and a hook never both remind one task. A process killed, or a reader
   that goes away, between the commit and the print loses that reminder (RK-14).
7. **The clock and the sleep** are built in `watch_command`, the registered handler, and
   passed to `run_watch`; tests pass a fake clock and a fake sleep that raises
   `KeyboardInterrupt`. Each check reads the wall clock and claims everything due up to
   it, so the machine's sleep and clock jumps are harmless.
8. **The toast lives in storage**, `storage/desktop.py`, `WindowsToast`: launching a
   program and looking it up on `PATH` touch the surroundings. It is the only module that
   imports `subprocess`, and the service imports it only when `--toast` is used, so the
   hook path does not pay for it.
9. **No title is ever PowerShell code.** The script is a module constant passed as
   `-EncodedCommand`; the toast XML is built with `xml.etree.ElementTree` and sent as
   base64 on standard input. The argument list is the same for every title.
10. **A toast failure never stops `watch`** and never un-claims a task: the terminal line
    is printed first, each launch has `toast_timeout_seconds`, and a failure is reported
    once per run on standard error.
11. **Three tuning values** join `src/tq/config.toml` and `Settings`:
    `watch_interval_seconds` (30), `reminder_busy_timeout_seconds` (0.2) and
    `toast_timeout_seconds` (10). The program name and script of the toast are code
    constants of `storage/desktop.py`: details of the Windows channel, not product names.

Out of reach for now: reminders while no terminal is open (option F), OSC 777, a lead
time before the due time, and re-arming a reminder after a due time changes: no command
changes a due time yet, and the change that adds one decides it.

## Options considered

The evaluator's scores of 2026-11-26 (reach 5, safety 5, start 4, off 3, readable 3,
testable 2; maximum 110) are kept as recorded; the second column says what the spike and
the code changed.

| Option | Draft total | After the spike | Why chosen or not |
|---|---|---|---|
| A. Keep current: no notifier | 90 | unchanged | Fails the stated need; the user chose all three channels |
| B. Prompt hook only | 82 | 38 to 40 ms measured; reading before locking removes the 5 s stall | Not alone: it misses an editor or a long job in the foreground |
| C. Foreground `tq watch` only | 95 | unchanged | Kept as the main channel |
| B + C together | 92 | the hook's cost is measured and inside QS-06 | Chosen, with the hook as C's one-shot form, so there is one code path |
| D. `notify-send` under WSLg | 73-78 | not installed, no notification service on the bus | Dropped |
| E1. Toast through `powershell.exe` and inline WinRT | 87 | works with no install, 0.45 s, Windows PowerShell 5.1 | Chosen as `--toast`: too slow for every prompt, so opt-in |
| E2. `wsl-notify-send.exe` | 90 | not needed, since E1 works with no install | Dropped: a third-party binary, against ADR-01's spirit |
| E3. OSC 777 printed by C | 98 | Windows Terminal 1.25 stable, cannot be tried | Deferred until Windows Terminal ships it as stable |
| F. A systemd timer or cron job plus a toast | 81 | unchanged | Out of reach: the user works in a terminal |

| Sub-question | Option | Why not |
|---|---|---|
| Hook form | A separate command such as `tq remind` | Two commands for one check; `--once` shares the loop's code and texts |
| Claim location | A method on `TaskStore` | A store's open creates, migrates and takes the write lock at once, which breaks QS-06 at every prompt and creates files in a fresh account |
| Read before lock | Always `BEGIN IMMEDIATE` | Every prompt would contend for the write lock with every other command |
| Claim SQL | `UPDATE ... RETURNING` | Atomic too, but ties the floor to SQLite 3.35 and reads less plainly than a select and an update under one lock |
| Delivery order | Deliver, then commit (at least once) | `watch` and the hook could both show one task, against "reminded once" |
| Toast placement | `subprocess` in `cli` | Launches a program and looks it up on `PATH` outside storage, against ADR-04 and ADR-22 |
| Toast payload | The title escaped into the script, or an environment variable | Injection-prone and subtle to review; WSL passes a variable only through `WSLENV` |
| Busy handling | `cli` recognizes the busy error | `cli` may not import storage's errors; matching by class name is fragile |
| Hook schema | Let the hook migrate | A prompt would silently change the database's schema |
| Clock | A `clock` parameter on `main` and every handler | Changes every command's signature for one command's needs |

What would change this:

- The hook measures above 45 ms median through the installed command: cut the import path
  of `watch --once` (a lazy import of `cli.capture`, RK-01), then gate the hook in the
  shell with a file-timestamp check.
- OSC 777 ships in stable Windows Terminal and shows while focused: add it as a channel
  of `watch`.
- Reminders are needed with no terminal open: option F.
- The toast stops working after a Windows update: `--toast` reports it, and the terminal
  line still carries the reminder (RK-13).

## Consequences

Easier:

- `announced_utc` is used with no migration (ADR-06); every channel is a thin output over
  one claim.
- A prompt hook costs one start-up and one read.

Harder:

- Storage has a second way to open the database (no create, no migrate, short timeout);
  both keep ADR-02's `synchronous = FULL`.
- The claim's SQL restates the domain's rule for an active task (RK-15); a storage test
  compares the two for every combination of states.

Changed with this record:

- ADR-09 and ADR-22 gain consequence lines (the clock and sleep of `watch`; three tuning
  values); `.claude/rules/storage.md` states the claim rule in place of "`announced_utc`
  is reserved"; `.claude/rules/architecture.md` confines `subprocess` to
  `storage/desktop.py`.
- Fitness tests in `tests/shared/unit/test_architecture_rules.py`: no module outside
  `storage/desktop.py` imports `subprocess`; no ordinary command and not `watch --once`
  loads `subprocess` or `xml.etree`; the service reaches the new storage names only
  through its listed boundary. In the storage tests: no title changes the program's
  arguments; the claim takes no lock when nothing is due, creates nothing, migrates
  nothing, and agrees with the domain's state rule.
- QS-06's measure gets the spike's figures, and QS-08 is a new driver.
- 2026-12-01, reschedule-and-duplicate: a new due time re-arms the reminder, as the "Out
  of reach" paragraph left to the change that first changes a due time.
  `storage/reminders.py`'s `clear_reminded` clears `announced_utc` inside the reschedule's
  own transaction; only the claim sets it, and every write stays in that module. A task is
  reminded once for each due time it is given (task-reminders; QS-08).
  The trade-off, accepted at its G2: `--due` refuses past times, as `add` does, so the old
  due time of an overdue task is not kept, and a reschedule of one cannot be taken back
  ("Recoverable by default" in the drivers; RK-20).
