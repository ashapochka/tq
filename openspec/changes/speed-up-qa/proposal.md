# Proposal

## Why

Retro R-07's time analysis (B-110, B-111): in the six changes of R-07 the QA engineer's
runs took 135 of 403 G1-to-G2 minutes and the scripted passes 113 (17 passes, median 9
minutes). Three causes:

- seven scenarios wait on the real clock (QA-127, QA-128, QA-129, QA-153, QA-174, QA-175,
  QA-191: the watch loop, reminders, overdue marking) and take 610 of a full pass's 747
  seconds, while the median scenario takes 0.2 s;
- one change runs the whole pack up to four times: the QA engineer's own last step, `qa-end`
  and every `fixes` run;
- a new source module or spec capability that `qa/areas.json` does not map yet makes the
  scripted pass run every scenario, because the coverage tests check only tracked files and
  the capabilities already under `openspec/specs/` (B-111).

B-110 also carries two runner gaps merged from B-101: a scenario cannot see the title and
text of a Windows notification (the fake `powershell.exe` swallows them), and expected
output cannot name a run of n digits (QA-171 to QA-173 check `#<ANY>`).

## What Changes

- **A fake clock in the QA runner** (ADR-28, drafted by `/architect decide`): the runner's
  own throwaway install of `tq` gets a standard-library shim that shifts the time `tq` reads
  by the seconds in `QA_CLOCK_OFFSET_SECONDS`. A scenario line `@advance N` moves the scenario's clock
  N seconds ahead for every later command. `tq` itself does not change.
- **A slow set on the real clock**: `qa/areas.json` gains `"slow": ["real-clock"]`. A scenario
  tagged with a slow area waits on the real clock and runs only when a change selects that
  area (the files that read the clock, run the watch loop, remind or mark overdue), when
  named by ID, with `--slow`, or with `--all`. QA-127 and QA-153 form the slow set; QA-128,
  QA-129, QA-174, QA-175 and QA-191 move to `@advance`.
- **The pack**: a new runner mode `--pack [REV]` runs every scenario outside the slow set,
  plus the slow set when the changes since REV (default `HEAD`) select it. `qa-end` and
  `fixes` run the pack instead of `--all`, and take `--since REV`. A new mode `--slow` runs
  the slow set alone.
- **The QA engineer runs no pack**: it runs only the scenarios it writes or changes, by ID;
  `qa-end` runs the pack.
- **Every file and capability mapped** (B-111): the coverage tests of `qa/areas.json` also
  check untracked files and the capabilities of the changes in progress, so the
  run-everything fallback is caught by the gates before a QA pass.
- **Toast lines**: lines starting `~ ` after a command are the notifications the fake
  `powershell.exe` was asked to show during it (the title, then each text line).
- **Digits in expected output**: `<DIGITS:n>` in an expected line matches `1` followed by
  n−1 zeros, as it already does in a command.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The QA runner and the team's workflow are tooling; `tq` and its specs do not change.

## Impact

- Backlog: B-110, B-111
- Decision: ADR-28 (the QA runner's fake clock and the slow set; extends ADR-12).
- Tests (test engineer): new `tests/unit/qa/test_fake_clock.py` and
  `tests/unit/qa/test_toast_lines.py`; `tests/unit/qa/test_selection.py`,
  `tests/unit/qa/test_qa_run_cli.py`, `tests/unit/qa/test_transcript.py`,
  `tests/unit/qa/test_more_directives.py`, `tests/unit/test_qa_files.py`,
  `tests/unit/test_flow.py`.
- Code (software engineer): `scripts/qa_lib/` (`model.py`, `directives.py`, `transcript.py`,
  `sandbox.py`, `files.py`, `selection.py`, `runner.py`, `explore.py`, `matching.py`,
  `expand.py`, `fake_powershell.py`, new `clock_shim.py`), `scripts/qa_run.py`.
- Lead: `scripts/flow.py` (a guard script); `qa/README.md`, `qa/areas.json`, the seven
  real-time scenarios and QA-171 to QA-173; `.claude/agents/qa-engineer.md`,
  `.claude/commands/qa.md`, `.claude/skills/change-lifecycle/SKILL.md`,
  `docs/team/profile.md`, `STRUCTURE.md`; ADR-28 and the decision index; `BACKLOG.md`,
  `PLAN.md`.
- Not changed: the product, its specs, the gate command.

## Assumptions

- The shim fakes `datetime.now` only: `tq` reads the wall clock nowhere else (a fitness test
  keeps it so). Lock waits use `time.monotonic` and SQLite's busy timeout, which stay real;
  QA-128's 4-second busy-database wait stays real.
- With `--tq` (an executable given instead of an install), no shim is installed; such an
  executable sees `QA_CLOCK_OFFSET_SECONDS` and honours it only if it reads it itself.
- `~` lines are compared for commands run one at a time; parallel commands check only their
  exit statuses, as today.
- The slow set's areas are mapped from source files only, not from spec capabilities: a
  spec-only change never runs the slow set.
