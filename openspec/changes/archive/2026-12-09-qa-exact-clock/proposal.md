# Proposal

## Why

B-134 (found at VERIFY of close-spec-review-findings-2, QA run R-46, observation 1): `@advance N`
only moves the fake clock forward from the real time (ADR-28), so the QA engineer could not pin,
on the installed command, the rules that need a time of day: `today` refused at exactly 09:00,
`midnight` read at 08:00, and `watch --once` at exactly a due time. Those rules are covered by the
behavior tests only. ADR-28 decision 8 lists "pinning an absolute time" as out of reach.

## What Changes

- **A directive `@clock YYYY-MM-DD HH:MM[:SS]`** in the QA scenario format, beside `@advance N`:
  it sets the fake clock to that exact instant for every later command of the scenario until the
  next `@clock`. The time is read in the zone of the `@env TZ` in force at that line, else UTC, so
  the time `tq` shows is the time written; a time that a daylight-saving change makes missing or
  double is refused. A later `@clock` may move the clock back; `@advance`
  still only adds, and after a `@clock` it adds to the pinned instant.
- **An exact start in the shim**: the shim of the runner's install pins the instant when the
  `tq` process first reads the clock (a new variable `QA_CLOCK_AT_SECONDS`), so that first
  reading is the instant itself, whatever the start-up took. The clock then runs on from the instant at the real rate.
- **The slow set refuses `@clock`** as it refuses `@advance`: a slow scenario runs on the real
  clock.
- **A third shared fitness test** proves the real installed `tq` reads the pinned instant.
- **Documentation**: `qa/README.md` gains the directive; a new record, ADR-43, amends ADR-28
  rules 2, 4, 5 and 8, with dated notes in ADR-28 and ADR-12 and RK-22 widened.

`tq` itself does not change (ADR-28 rule 1).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The QA runner is tooling; `tq` and its specs do not change (`skip_specs: true`).

## Impact

- Backlog: B-134
- Decision: ADR-43, new, amending ADR-28 (drafted by the solution architect: `adr-draft.md`).
- Tests: `tests/tooling/unit/qa/test_fake_clock.py`, `tests/tooling/unit/qa/test_selection.py`,
  `tests/shared/unit/test_fake_clock_shared.py`.
- Code (devops engineer): `scripts/qa_lib/` (`clock_shim.py`, `clock_directive.py` (new), `model.py`, `directives.py`,
  `transcript.py` (docstring), `sandbox.py`, `command_run.py`, `explore.py`, `slow_set.py`).
- Lead: `qa/README.md`; ADR-43, ADR-28, ADR-12, the decisions index, the risk register; the QA
  engineer's scenarios at VERIFY.
- Not changed: the product, its specs, the gate command.

## Assumptions

- With `--tq` (an executable given instead of an install) no shim is installed, so `@clock` has
  no effect there, as `@advance` has none (the README says so).
- `@db` setup runs on the real time, as it does with `@advance`.
- Time zone data is the standard library's `zoneinfo` on the machine that runs the QA runner.
