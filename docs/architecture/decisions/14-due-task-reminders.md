# ADR-14 Reminders for due tasks: a shared claim step, delivered first by a foreground `tq watch`, with an opt-in prompt hook
- status: proposed
- date: 2026-11-26
- origin: initial exploration

This record was drafted by the stack evaluator on its first run (backlog B-07). It is
not accepted: the spike below should run first, and the decision is the user's.

## Context

Some tasks have a due time. The question is how `tq` should tell the user when one
comes due, so that they see it while working in a WSL2 terminal, either as text in the
terminal or as a desktop notification. Each task has a reserved, unused `announced_utc`
column (ADR-06). The first design expected later notification work to share one
function that claims "due and not yet announced" tasks atomically (add-task-command
proposal), and B-07 names a prompt hook and `tq watch`.

Drivers that matter, with the weights the evaluator used (`drivers.md`, ADR-01, ADR-02):

- Data safety (5). The notifier writes `announced_utc` in one short `BEGIN IMMEDIATE`
  transaction (ADR-02) and never holds a connection or lock between checks; a hook
  must never make a prompt wait the 5-second busy timeout.
- Reaches the user while working (5): the outcome the question asks for.
- Fast start (4): anything run on every prompt adds the start-up time, about 28 to
  43 ms under WSL (ADR-01).
- Easy to switch off (3), readable for the reviewer (3), testable without the
  machine (2).
- Constraints, pass or fail: standard library only, Python 3.11 or newer (ADR-22), Linux
  including WSL, one user.

A desktop notification only delivers a message; something must still decide when to
send it (a prompt hook, a watch loop or a timer), so the desktop options are scored
together with their trigger.

## Decision

Proposed:

1. Add one service operation that, in a single short transaction, claims active tasks
   that are due and not yet announced, and sets `announced_utc` on them.
2. Deliver reminders first through a foreground `tq watch` that the user runs in a tab
   or pane. Each tick opens a connection, claims, prints, closes and sleeps, comparing
   wall-clock times rather than elapsed sleep so it survives Windows sleep and clock
   jumps (flagged in the add-task-command design).
3. Offer a prompt hook (`PROMPT_COMMAND` or `precmd`) that calls the same claim,
   opt-in, one line in the shell rc file, adopted only after measuring through the
   installed `uv tool` launcher, with a short busy timeout and silent when the
   database is locked.
4. Leave desktop notifications to a time-boxed spike, not to this decision.

Confidence: medium. `watch` and the prompt hook score close together; that either
beats nothing is clear, which one to build first is not.

What would change this:

- If the user rarely keeps a spare pane open but presses Enter often, lead with the
  prompt hook.
- If the hook measures well above about 50 ms per prompt through the installed
  launcher (the evaluator's threshold, a judgment), drop it or gate it with a
  file-timestamp check in the shell.
- If the spike shows a Windows toast works reliably from WSL with no third-party
  install, add it as an opt-in channel of `watch`.
- If reminders are needed while no terminal is open, a scheduled job plus a toast
  (option F) is the only option that does it, at a higher cost.

## Options considered

Each driver scored 1 to 5 times its weight (reach 5, data safety 5, fast start 4,
switch off 3, readable 3, testable 2); maximum 110. The scores are the evaluator's
judgments, the facts cited. The main session recomputed the totals: the evaluator's
figures for E2 (88) and E3 (93) were wrong and are corrected here (90 and 98). E3 now
scores highest, but only on terminals that support it, and its support and focus
behavior are second-hand, so its reach score is optimistic.

| Option | Reach | Safety | Start | Off | Read | Test | Total | Notes |
|---|---|---|---|---|---|---|---|---|
| A. Keep current: no notifier | 1 | 5 | 5 | 5 | 5 | 5 | 90 | Nothing reaches the user unprompted, which fails the stated need |
| B. Prompt hook only | 3 | 4 | 3 | 5 | 4 | 4 | 82 | Adds start-up time on every prompt; misses an editor or long job in the foreground; a held lock can stall a prompt up to 5 s |
| C. Foreground `tq watch` only (proposed first) | 4 | 4 | 5 | 5 | 4 | 4 | 95 | No per-prompt cost; the user must keep it running; Ctrl-C stops it |
| B + C together | 5 | 4 | 3 | 5 | 4 | 4 | 92 | One shared claim step; inherits B's per-prompt cost |
| D. `notify-send` under WSLg, triggered by C | 1-2 | 4 | 5 | 4 | 4 | 2 | 73-78 | No primary source shows WSLg ships a notification service; unverified, likely silent |
| E1. Windows toast via `powershell.exe` and an inline WinRT script, triggered by C | 5 | 4 | 5 | 4 | 2 | 2 | 87 | Community examples only; reported to break under PowerShell 7; launch cost not measured |
| E2. `wsl-notify-send.exe`, triggered by C | 5 | 4 | 5 | 4 | 3 | 2 | 90 | Third-party Windows binary, so it fails the spirit of no runtime dependencies; MIT, maintenance unclear |
| E3. OSC 777 escape sequence printed by C | 3 | 5 | 5 | 5 | 5 | 4 | 98 | Windows Terminal PR merged 2026-06-04, off by default, reportedly Preview only and suppressed while focused (second-hand) |
| F. systemd user timer or cron running a one-shot claim, plus a toast | 5 | 4 | 5 | 2 | 2 | 2 | 81 | Microsoft: systemd services do not keep a WSL instance alive; needs E1 or E2 for the toast |

Excluded: a background daemon started from the rc file. It is option C without a
visible terminal, harder to stop, with the same delivery problem as F.

## Consequences

Costs:

- A new command, a service method and a store method. B-23 and B-17 apply: split
  `cli`, `service` and `task_store` first or together with this change.
- New spec scenarios for claiming, announcing once, and only active tasks
  (add-done-and-rm design).
- The claim must select and update inside one `BEGIN IMMEDIATE`. `UPDATE ... RETURNING`
  needs SQLite 3.35 or newer (from memory, not checked).
- Tests of `watch` need the clock and the sleeper injected.
- The hook needs a short-timeout connection path; decide whether a hook run may
  migrate the schema or must skip.

Enables:

- `announced_utc` finally gets used, with no migration (ADR-06); any later channel is a
  thin output added to the same claim.
- Recoverable: `watch` stops with Ctrl-C, the hook is one rc line, and clearing
  `announced_utc` re-arms a task.

Spike to run first (time-box 2 hours, throwaway `XDG_DATA_HOME`):

1. Time the installed `tq` (not `uv run`) for a read-only "anything due?" check, 50
   runs, median and 95th percentile.
2. Try an inline WinRT toast through `powershell.exe` from WSL, and time it.
3. If Windows Terminal Preview 1.26 is available, turn on `allowOSC777` and print an
   OSC 777 sequence with the window focused and unfocused.
4. Confirm `notify-send` fails or does nothing under WSLg on this machine.

## Could not verify

- Whether WSLg has no notification service by default; only indirect evidence.
- Which Windows Terminal release ships OSC 777, and whether it is suppressed while
  focused (third-party commit text).
- `powershell.exe` launch latency from WSL and the reliability of the raw WinRT toast.
- The release history of `wsl-notify-send`.
- The SQLite version bundled with the user's Python.
- The start-up cost of the `uv tool` launcher in a prompt hook.

## Sources (accessed 2026-11-26)

- Microsoft Learn, "Use systemd to manage Linux services with WSL"
  (https://learn.microsoft.com/en-us/windows/wsl/systemd), updated 2026-06-02.
- microsoft/terminal PR #20012, OSC 777 notifications
  (https://github.com/microsoft/terminal/pull/20012), merged 2026-06-04.
- stuartleeks/wsl-notify-send (https://github.com/stuartleeks/wsl-notify-send), no
  releases shown.
- WSL idle behavior discussions (https://github.com/microsoft/WSL/discussions/8659,
  https://github.com/microsoft/WSL/issues/13291), community, background only.
- PowerShell WinRT toast examples (two community gists), undated.
- Arch Wiki, "Desktop notifications", background on `notify-send`.
