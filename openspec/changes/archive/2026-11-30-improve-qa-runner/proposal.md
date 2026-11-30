# Proposal

## Why

B-92 collects what the QA runner cannot do, found in QA runs R-23 to R-27:

- it cannot give a command a terminal, so purge's question, its answers, Ctrl-D and Ctrl-C
  at the question have no black-box evidence;
- it has no cheap way to make 1000 tasks (exactly 1000 IDs for undo and purge) or an ID of
  thousands of digits (D-10 for undo and purge);
- no scenario can put a fake `powershell.exe` on `PATH`, so the `--toast` success path and
  its once-per-run failure line are covered only in-process;
- it cannot make a damaged database (a valid file with a damaged page), a data folder the
  user may not enter, or a data location that is a symbolic link to `/mnt`.

## What Changes

New runner features, documented in `qa/README.md`:

- `@tty`: the next command's standard input is a pseudo-terminal; `@stdin` text is typed
  into it (`\x04` types Ctrl-D).
- `@db tasks N`: a database that `tq` made, holding active tasks #1 to #N titled
  `task 1` to `task N`.
- `@db damaged`: a database that `tq` made, with one page overwritten, so reading it fails.
- `@noenter`: the data folder exists and has no search permission.
- `@data-link-to-mnt`: the data location is a symbolic link to `/mnt/tq-qa-<name>`, which
  does not exist; the scenario fails if `tq` creates it.
- `@fake-powershell` and `@fake-powershell fail`: a fake `powershell.exe` first on the
  commands' `PATH`, which succeeds (or fails with one line on standard error).
- `<DIGITS:n>` in a command: `1` followed by n−1 zeros.

Parked, as B-101: a way to move the clock for the installed `tq` (B-92's 60-second cap
and the real-clock waits of the watch scenarios and QA-153 need a product hook or a
clock-faking tool) and `@env XDG_DATA_HOME` values (they touch the data-home safety rule,
L-47). Dropped from B-92 with a reason: a padding token. QA-017 has checked titles only
since R-25, and QA-153 lists one row at a time since R-28.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The QA runner is tooling; `tq` and its specs do not change.

## Impact

- Backlog: B-92
- Tests (test engineer): new `tests/unit/qa/test_more_directives.py`; `tests/support/qa_fakes.py` if a fake needs a new mode.
- Code (software engineer): `scripts/qa_lib/model.py`, `scripts/qa_lib/directives.py`,
  `scripts/qa_lib/expand.py`, `scripts/qa_lib/sandbox.py`, `scripts/qa_lib/process.py`,
  `scripts/qa_lib/runner.py`, and a new module where a file would pass 200 lines.
- Docs (Lead): `qa/README.md`; `BACKLOG.md`, `PLAN.md`.
- Not changed: the product, its specs, the gate.

## Assumptions

- The pseudo-terminal is for standard input only. Standard output and standard error stay
  pipes, so the expected lines keep their meaning.
- `@db damaged` overwrites the `tasks` table's first page with `0xFF` bytes (corrected
  during apply), so any read of the tasks finds the damage.
