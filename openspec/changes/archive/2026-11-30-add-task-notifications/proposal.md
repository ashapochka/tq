# Proposal

## Why

`tq` keeps due times, but nothing tells the user when one comes: they must remember to
run `tq list`. The original requirement was reminders on the terminal (B-07), and the
database has kept an unused `announced_utc` column for them since the first schema
(ADR-06). ADR-14 proposed how, but waited for a spike (B-70). The spike has now run
(design: Spike), and the user chose the channels at the PROPOSE interview. At the user's
request, both changes of wave 1 are one change (L-50).

## What Changes

- **ADR-14's spike is recorded** (design: Spike): the installed command takes about 38 ms
  (p95 40 ms), inside QS-06's 50 ms, so a prompt hook is affordable; a Windows toast
  through `powershell.exe` works from WSL and takes about 0.45 s; OSC 777 and
  `notify-send` are not available on this machine. ADR-14 is revised with
  `/architect decide` and proposed for acceptance at G2; QS-06's measure and RK-01 get the
  figures.
- **`tq watch`** runs in a spare tab or pane until Ctrl-C. It checks at start and every
  30 seconds, and prints one line per task that has come due:
  `due #3  call mom  [high]  (Tue 24 Nov 17:00)`. Each task is reminded once, at its due
  time; tasks already overdue at the first check are each reminded once, earliest first.
  Done tasks, tasks in the bin and tasks without a due time are never reminded. A busy
  database skips a check silently.
- **`tq watch --once`** runs one check and exits, for a shell prompt hook
  (`PROMPT_COMMAND` in bash, `precmd` in zsh; the README gives the line). It prints
  nothing when nothing is due, and returns at once, printing nothing, when the database
  is busy.
- **`tq watch --toast`** also shows one Windows notification per check that reminds a
  task (title `tq: 2 tasks due`, one `#<id>  <title>` line per task). A title reaches the
  notification exactly as stored, never as PowerShell code. If the notification cannot be
  shown, `watch` says so once on standard error and goes on printing.
- **`tq --help`** lists `watch`.

## Capabilities

### New Capabilities

- `task-reminders`: `watch`, `--once` and `--toast`: when a task is reminded, once only,
  which tasks, the reminder line, the busy database, the notification and the command
  line.

### Modified Capabilities

- `program-help`: the command list names `watch`.

## Impact

- Backlog: completes B-70 and B-07.
- Decisions: ADR-14 is revised by `/architect decide` (design: Architecture draft) and
  listed for acceptance at G2. No accepted ADR is contradicted: the claim is one short
  write transaction (ADR-02), the reminder mark uses the reserved column with no schema
  change (ADR-06), and the layers stay as ADR-04 sets them.
- Code: the layers named in the design's package tree; a new `cli` command module, a
  claim in storage and the service, the reminder texts, and the notification runner.
- Tests: a new `task_reminders.feature` with its step module; unit tests for the claim,
  the loop and the notification; end-to-end tests for `watch --once`, two checks at once,
  and the notification through a fake `powershell.exe`.
- Docs: `README.md` (the command, the prompt-hook lines, the package tree), ADR-14 and
  the index, QS-06, RK-01.
- Data: no schema change. `announced_utc` is written for the first time.

## Assumptions

- The interval (30 seconds) and the quick check's busy timeout are tuning values in the
  configuration file, like the busy timeout.
- `--once` and `--toast` may be combined (for example, from a scheduled job).
- `undo` keeps a task's reminded mark: a task that was reminded, then done, then undone
  is not reminded again. `restore` keeps it too; a task that came due while in the bin
  was never reminded, so it is reminded after its restore.
- The reminder line goes to standard output and the start line to standard error, so the
  output of `watch` can be piped or logged as reminders only.
- A notification failure is reported once per `watch` run, not at every check.
