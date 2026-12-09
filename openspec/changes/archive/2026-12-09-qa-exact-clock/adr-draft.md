# ADR-43 draft (solution architect, PROPOSE of qa-exact-clock, 2026-12-09)

Written into `docs/architecture/decisions/43-qa-exact-clock.md` after the user's "apply" (task
2.2), status `accepted` at G2. The Lead's triage at PROPOSE kept it as drafted.

# ADR-43 The QA runner can pin its own install's wall clock to an exact instant with `@clock`; the clock then runs at the real rate
- status: proposed
- date: 2026-12-09
- origin: qa-exact-clock

## Context

- B-134 (QA run R-46, observation 1): "`@advance N` only moves forward from the real time, so
  the QA engineer could not pin `today` refused at exactly 09:00, `midnight` read at 08:00, or
  `watch --once` at exactly a due time on the installed command; those rules are covered by the
  behavior tests only."
- ADR-28 rule 4: "It raises the scenario's offset by N seconds for every later command; offsets
  add up and only move forward." Rule 8: "Out of reach: pinning an absolute time (so `<TIME>`
  could match exactly)". Its Consequences: "Deferred: absolute-time pinning, when a scenario
  needs an exact time on the fake clock." B-134 is that trigger.
- The shim (`scripts/qa_lib/clock_shim.py`) reads only `QA_CLOCK_OFFSET_SECONDS`, whole digits
  only, so it cannot hold a negative offset. `build_env` (`scripts/qa_lib/sandbox.py`) sets it
  when `clock_offset > 0`; `@env` refuses every `QA_` name. The slow-set refusal finds `@advance`
  through `clock_offset > 0` (`scripts/qa_lib/slow_set.py`).
- `@env` lines apply from the next command on; `@db` setup runs on the real time
  (`qa/README.md`). `tq` reads the wall clock only through `datetime.now` in `cli`.
- The user's choices at qa-exact-clock's PROPOSE: `@clock YYYY-MM-DD HH:MM[:SS]`, read in the
  `@env TZ` in force at that line, else UTC; each `@clock` sets the clock outright and a later
  one may move it back; `@advance N` adds to it; the product does not change.

## Decision

1. **The product does not change.** ADR-28 rule 1 stands.
2. **`@clock` pins the clock.** `@clock YYYY-MM-DD HH:MM[:SS]` sets the scenario's clock to that
   local time for every later command, read in the `TZ` that `@env` has in force at that line,
   or UTC when none is set (or it is empty). The runner turns it into whole Unix seconds before
   a pass and refuses, before it runs anything: a malformed value; a moment before 1970-01-01 00:00 UTC (the shim
   takes whole Unix seconds of at least 0; added at VERIFY, the code reviewer's F-01); a local time that does not
   exist or occurs twice in that zone (a daylight-saving gap or fold); a `TZ` value its zone
   reader cannot read. A later `@env TZ` changes how the pinned instant is shown, not the
   instant.
3. **`@clock` and `@advance` combine.** Each `@clock` sets the clock outright and discards the
   `@advance` seconds before it, so a later `@clock` may move the clock back. An `@advance N`
   after a `@clock` adds N seconds to the pinned instant. Without any `@clock`, `@advance` keeps
   ADR-28 rule 4's offset from the real time. Every command after a `@clock` starts at the
   pinned instant plus the `@advance` seconds since; real time between commands does not count.
4. **A second shim variable.** For a command under `@clock`, the runner sets
   `QA_CLOCK_AT_SECONDS` to the instant plus its later `@advance` seconds, never with
   `QA_CLOCK_OFFSET_SECONDS`. The shim refuses both set together and a value that is not whole
   digits. Holding an instant, the shim's `now()` returns that instant at the first reading in
   the process; later readings add the real time elapsed since that first reading, so the clock
   runs at the real rate. The watch loop and the busy wait stay real (ADR-28 rule 3). Only the
   runner sets the variable.
5. **The slow set.** A slow scenario may use neither `@advance` nor `@clock` (amends ADR-28
   rule 5).
6. **`@db` setup stays on the real time.** A scenario that needs tasks dated against a pinned
   instant makes them with commands after the `@clock`.
7. **Out of reach:** a clock frozen within a command; sub-second instants; a `TZ` value the
   runner cannot read (refused, not guessed); clock calls `tq` does not make (ADR-28 rule 8's
   second half stands).

This amends ADR-28 rules 2, 4, 5 and 8.

## Options considered

| Option | Why not |
|---|---|
| Keep ADR-28 as it is: `@advance` only | B-134's time-of-day rules stay covered by behavior tests only; a QA scenario about 09:00 depends on when it runs |
| The runner computes an offset and passes it in `QA_CLOCK_OFFSET_SECONDS` | Taken before the process starts, so the first reading misses the instant; a past instant needs a negative offset, which the shim refuses |
| Freeze the clock at the instant | The watch loop and later readings in one command never see time pass, against ADR-28 rule 3's model |
| One variable for both directives | Changes the clock model of the five scenarios ADR-28 moved, with no gain for them |
| Fix the shim's instant at import, not at the first reading | The first reading would be the instant plus `tq`'s start-up and machine load; fixing at the first reading costs a few lines |
| `@clock` always in UTC | A scenario about a zone's midnight or 09:00 would need hand conversion; the user chose the `TZ` in force |
| `@db` setup on the pinned clock | Gives `@db` two clocks, or changes its meaning for existing scenarios |
| A clock hook in `tq` | Excluded by ADR-28 rule 1 |
| Amend ADR-28's text in place | Rules 4 and 8 would be rewritten into near their opposite, which `.claude/rules/adr.md` forbids; ADR-32 set the pattern of a new record amending ADR-28 |
| Supersede ADR-28 entirely | Rules 1-3, 6 and 7 stand; a restatement leaves two records to keep equal |

## Consequences

- Easier: QA checks the installed command at an exact local time (`today` refused at 09:00,
  `watch --once` at a due time, `<TIME>` matched exactly), with the same result at any hour. No
  scenario waits longer, so QS-11 does not move.
- Harder: two clock variables and two directive rules. The README says that commands after a
  `@clock` do not see real time pass between them, that `@db` stays on real time, and that a
  later `@env TZ` changes the display, not the instant. The runner reads zones with `zoneinfo`
  and `tq` through the C library, both from the system zone database (a hypothesis that they
  agree, not yet seen to fail).
- Tests (`tests/tooling/unit/qa/test_fake_clock.py`, `test_selection.py` and
  `tests/shared/unit/test_fake_clock_shared.py`, citing ADR-43): the shim's instant at the first
  reading then real elapsed time, a past instant, the refusals; `@clock` under
  `@env TZ=Asia/Tokyo`, a gap, a fold and an unreadable `TZ` refused, `@clock` then `@advance`,
  a second `@clock` moving back; a slow scenario with only `@clock` refused; one run of the real
  installed `tq` under `@clock`.
- RK-22's statement widens from "the scenarios that use `@advance`" to "the scenarios that use
  `@advance` or `@clock`".
- Deferred: sub-second instants, until a scenario needs one.

## Note for ADR-28's Consequences (same commit as ADR-43)

- Rules 2, 4, 5 and 8 amended by ADR-43 (qa-exact-clock, 2026-12-09): `@clock` pins the
  runner's install to an exact instant through a second shim variable, `QA_CLOCK_AT_SECONDS`,
  and the clock then runs at the real rate. After a `@clock`, `@advance` adds to the pinned
  instant, and a later `@clock` may move the clock back. A slow scenario may use neither
  directive. Absolute pinning is no longer out of reach: the "Deferred" line is settled by
  ADR-43.

## Line for ADR-12's Consequences (same commit as ADR-43)

- 2026-12-09 (qa-exact-clock, ADR-43): scenarios outside the real-clock slow set may also pin
  the runner's install to an exact local instant with `@clock`, so QA is no longer limited to
  relative times. The black-box decision is unchanged.
