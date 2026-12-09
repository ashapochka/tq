# ADR-28 The QA runner shifts its own install's wall clock with a standard-library shim; only scenarios about the real clock wait on it
- status: accepted
- date: 2026-12-02
- origin: speed-up-qa

## Context

- Retro R-07's time analysis: seven scenarios that wait on the real clock take 610 of a full
  QA pass's 747 seconds; the median scenario takes 0.2 s. They wait through `@lock N` on
  `tq when`: QA-127 (30 + 45 s), QA-128 (62 s), QA-129 (62 s), QA-153 (40 + 25 s), QA-174
  (62 s), QA-175 (62 s), QA-191 (62 + 124 s).
- ADR-12, Consequences: "The runner cannot control the clock of the real binary, so QA uses
  relative times." ADR-12's decision stands: QA tests the installed command as a user would,
  black-box.
- `tq` reads the wall clock only in `cli`: `datetime.now(UTC)` in `cli.run`
  (`src/tq/cli/__init__.py`) and in the watch loop's clock (`src/tq/cli/watch.py`); ADR-22
  rule 2 and ADR-14 rule 7 require it, and `test_only_the_command_line_reads_the_clock`
  checks it. Elapsed-time waits use `time.monotonic` and `time.sleep`
  (`src/tq/storage/connection.py`, `src/tq/cli/watch.py`). No SQL statement reads SQLite's
  own clock.
- ADR-14 rule 7: each check reads the wall clock and claims everything due up to it, so a
  clock that jumps forward between checks is a faithful model.
- The runner installs the working tree into a throwaway tool folder with `uv tool install`
  (`scripts/qa_lib/files.py`); `build_env` (`scripts/qa_lib/sandbox.py`) gives each command
  its environment and refuses variables that would break the sandbox.
- CPython's C `datetime.now` reads the system clock itself, not through `time.time`, so a
  shim must replace `datetime.datetime.now` (a hypothesis of the decision draft, confirmed at
  speed-up-qa: the third fitness test sees a due time pass on a real install).
- The user's choices at speed-up-qa's PROPOSE, recorded as given: combine a fake clock with a
  slow set, and use the real clock only where a scenario's point is the real clock; the fake
  clock lives in the QA runner and `tq` gets no clock hook; QA-153 and QA-127 keep the real
  clock; QA-128, QA-129, QA-174, QA-175 and QA-191 move to the fake clock; the slow set runs
  in a change's scripted passes only when the change touches the watch loop, reminders,
  overdue marking or the clock, and whenever asked for by hand.

## Decision

1. **The product does not change.** `tq` gets no clock variable, option or hook; the clock
   stays read in `cli` (ADR-22 rule 2, ADR-14 rule 7).
2. **A shim in the runner's own install.** After `uv tool install`, the runner adds a
   standard-library module (`qa_clock_shim.py`) and a `.pth` file that imports it to the
   site-packages of its throwaway tool environment, and only there. When
   `QA_CLOCK_OFFSET_SECONDS` holds a whole number above 0, the module replaces
   `datetime.datetime` with a subclass whose `now()` returns the real time plus that many
   seconds; otherwise it does nothing. A `.pth` is used, not `sitecustomize.py` (another one
   earlier on the path would shadow it), nor a launcher in place of the installed `bin/tq`
   (the pass would no longer run the entry point the install made).
3. **Only the wall clock moves.** `time.monotonic`, `time.sleep` and SQLite's busy waits stay
   real, so a busy-database check (QA-128's `@lock 4`) and the watch loop's sleep behave as
   they do for a user.
4. **Scenarios move the clock with `@advance N`.** It raises the scenario's offset by N
   seconds for every later command; offsets add up and only move forward. Only the runner
   sets the variable: `@env` refuses every `QA_` name.
5. **The slow set.** A scenario whose point is the real clock carries a slow area's tag
   (`real-clock`, listed under `slow` in `qa/areas.json`); today QA-127 and QA-153. A slow
   scenario may not use `@advance`; a scenario outside the slow set may not hold `@lock` above
   10 seconds (a lock that long is a wait on the real clock). The runner refuses both before
   a pass.
6. **When the slow set runs.** In a selected pass, only when a changed path maps to a slow
   area (the source files that read the clock, run the watch loop, remind, reschedule or mark
   overdue) or a path is unmapped (the run-everything fallback); never from a spec
   capability, so a spec-only change does not run it. Always with `--all`, `--slow` or by ID.
   The pack that `qa-end` and the fixes pass run is every scenario outside the slow set plus
   the slow set when the change selects it.
7. **Black-box stays.** The QA engineer writes `@advance` and the `real-clock` tag in its own
   scenarios and reads neither the shim nor the source (ADR-12).
8. **Out of reach:** pinning an absolute time (so `<TIME>` could match exactly), and shifting
   `time.time` or other clock calls `tq` does not make; the fitness test below forces the shim
   to grow in the change that adds such a call.

## Options considered

| Option | Why not |
|---|---|
| Keep every scenario on the real clock | 610 of 747 s of a full pass is waiting (R-07), paid by every pass that selects watch or due |
| A slow set only, with no fake clock | The five moved scenarios check the once-per-due-time rules and the toast paths on the installed command, and would leave the ordinary passes; the user chose to combine both |
| A test-only clock hook in `tq` (an environment variable or option) | Ships a test seam to the user and adds an environment read that ADR-22 rule 1 would route through storage; the user excluded it |
| A clock-faking tool outside the standard library (an `LD_PRELOAD` time library) | Not standard library, and at that level it also shifts the monotonic clock and sleeps that QA-127 and QA-128's busy check need real |
| Load the shim through `sitecustomize.py` | Another `sitecustomize` earlier on `sys.path` would shadow it; a uniquely named `.pth` has no such clash |
| Replace the installed `bin/tq` with a launcher that imports the shim first | The pass would no longer run the entry point the install made, which is part of "as a user would" |
| Patch `time.time` instead of `datetime.now` | It would not move CPython's C `datetime.now`, the one call `tq` makes |
| A canary run of `tq when` with an offset before each pass | The faked scenarios already fail loudly when the shim does not load: each expects a reminder or an overdue mark that only the moved clock can produce |
| Freeze the clock at an absolute moment | Would make `<TIME>` exact, but every scenario uses relative times and the user chose a shift; deferred until a scenario needs an exact time |

## Consequences

- Rules 1 and 3 amended by ADR-32 (shorten-lock-waits, 2026-12-03): the
  runner's own install waits 2 seconds for a busy database instead of the shipped 5; the
  shipped wait is checked end to end.
- Rules 2, 4, 5 and 8 amended by ADR-43 (qa-exact-clock, 2026-12-09): `@clock` pins the
  runner's install to an exact instant through a second shim variable, `QA_CLOCK_AT_SECONDS`,
  and the clock then runs at the real rate. After a `@clock`, `@advance` adds to the pinned
  instant, and a later `@clock` may move the clock back. A slow scenario may use neither
  directive. Absolute pinning is no longer out of reach: the "Deferred" line below is settled by
  ADR-43.
- Easier: the five moved scenarios lose about 438 s of waiting; a pass without the slow set
  was estimated at about 150 s, with it about 290 s (desk arithmetic from R-07's figures).
  Measured at speed-up-qa: the pack without the slow set ran 199 scenarios in 189 s, against
  747 s for the whole pack before; the rest is mostly the storage scenarios' real 6-second
  locks. ADR-28 is judged against QS-11 (team turnaround), whose measure the runner's last
  line now records in every pass.
- Harder: the QA install is not byte for byte the user's. Its interpreter runs one extra
  import at start-up, and its `datetime.datetime` is a subclass. A product change that tests
  `type(x) is datetime`, or reads the clock by another call, would behave differently under
  QA. The fitness test catches the second; the first is left to review.
- Start-up measurements (RK-01) never use the QA install; B-103's method installs `HEAD` into
  its own folder.
- Fitness tests (in `tests/tooling/unit/qa/test_fake_clock.py`, citing ADR-28):
  1. The shim covers every wall-clock read: the clock-read finder of
     `tests/shared/unit/test_architecture_rules.py` is widened to `now`, `utcnow` and `today` on any
     object and `time`, `time_ns`, `localtime`, `gmtime`, `ctime` and `strftime` on the `time`
     module, plus SQL string literals holding `'now'`, `CURRENT_TIMESTAMP`, `CURRENT_DATE` or
     `CURRENT_TIME`; every read in `src/tq` must be a `now` call, the one the shim moves. A
     sample source with `time.time()`, `date.today()` and an SQL `'now'` must be flagged.
     Widening it there also tightens ADR-22's test.
  2. Every `src/tq` module with a wall-clock read maps to a slow area in `qa/areas.json`.
  3. The shim works: its builder is tested in-process without touching the global module, and
     one test runs the real installed `tq` with `@advance` and sees a due time pass.
  What the tests cannot see: a clock read through an alias or `getattr`, and a
  `type(x) is datetime` comparison; those are left to review.
- ADR-12's consequence on the clock gets a dated note pointing here when this record is
  accepted; the black-box decision is unchanged, so ADR-12 is not superseded.
- Deferred: absolute-time pinning, when a scenario needs an exact time on the fake clock.
