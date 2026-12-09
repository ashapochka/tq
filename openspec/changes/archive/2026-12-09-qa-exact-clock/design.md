# Design: qa-exact-clock

## Interview

Asked at PROPOSE on 2026-12-09.

1. Time zone of `@clock`: the user chose "Zone in force": the time is read in the `@env TZ` in
   force at the `@clock` line, else UTC, so the time `tq` shows is the time written (after
   `@env TZ=Asia/Tokyo`, `@clock 2026-11-24 09:00` means 09:00 in Tokyo).
2. May a later `@clock` move the clock back: the user chose "Yes, any instant": each `@clock`
   sets the clock outright; `@advance` still only adds.
3. At G1 (2026-12-09), the user replied "apply" to the brief, whose one open question was the
   architect's F-03 (widen driver QS-05 to the QA pack); the Lead's recommendation stands: QS-05
   is left as it is, since no measure yet shows the QA pack outside the slow set gives the same
   results at any hour.

## Context

ADR-28's fake clock is a shim (`scripts/qa_lib/clock_shim.py`) copied into the runner's install
of `tq`. Its `apply(environ)` reads `QA_CLOCK_OFFSET_SECONDS` and replaces `datetime.datetime`
with a subclass whose `now` is the real `now` plus the offset (`shifted_datetime`). The runner
sets the variable per command (`sandbox.build_env`) from `Command.clock_offset`, which the
transcript reader fills from `Pending.clock_offset`, the sum of `@advance` lines so far.

An offset can only move forward from the real time, so no scenario can say "it is exactly 09:00".
Pinning the time from the runner (set the variable to a computed offset at spawn) would be
inexact: the offset is computed before the process starts, so the command would read the clock a
little before the instant. The shim must pin the instant when the process starts.

How `@env` is tracked (read in `directives.py` and `model.py`): `Pending.env` holds every `@env`
setting of the scenario read so far, before and after the first command; `Scenario.env` holds
only those before the first command. So the zone in force at a `@clock` line is
`pending.env.get("TZ")`.

## Decisions

### D1 The directive

- `@clock YYYY-MM-DD HH:MM` or `@clock YYYY-MM-DD HH:MM:SS`: 24-hour, one space between date and
  time. It sets the instant for every later command of the scenario until the next `@clock`. It
  resets the `@advance` sum (`Pending.clock_offset`) to 0, and a later `@advance N` adds N
  seconds to the pinned instant.
- The time is read in the zone of the `@env TZ` setting in force at that line
  (`pending.env.get("TZ")`), else UTC. The runner turns it into whole Unix seconds (UTC) when it
  reads the line, with `zoneinfo` (standard library). A later `@env TZ` changes how the pinned
  instant is shown, not the instant.
- Refused with the reader's existing message `<where>: unknown directive or bad value: <line>`
  (a `ScenarioError`), before anything runs: a bad date or time; a moment before 1970-01-01
  00:00 UTC, whose negative Unix seconds the shim would refuse inside `tq`, where `site` only
  prints the error and `tq` runs on the real clock (the code reviewer's F-01 at VERIFY); a zone `zoneinfo` cannot read
  (`ZoneInfoNotFoundError`, or a `ValueError` for a malformed name, such as a POSIX rule
  string); a local time that does not exist or occurs twice in that zone (a daylight-saving gap
  or fold: the time read with `fold=0` and `fold=1` gives two instants, or one that does not
  convert back to the time written). The architect's ADR-43 draft, decision 2: exactness is the
  point, so an ambiguous time is refused, not guessed.
- The reading of a `@clock` value is a module of its own, `qa_lib/clock_directive.py`, with one
  public function `read_clock(value: str, zone: str | None) -> int | None` (the Unix seconds, or
  None when the value is bad); `directives.py` calls it from `_run_directive`. It keeps
  `directives.py` (153 lines) clear of RK-19's 170-line mark (the architect's F-02).
- Like `@advance`, it applies to the scenario's commands only: `@db` setup still runs on the
  real time. With `--tq` no clock is installed, so `@clock` has no effect there, as `@advance`
  (the README says so).
- A `@env TZ=` with an empty value reads as UTC, like no `TZ` (an empty `TZ` means UTC to the C
  library `tq` runs on too).

### D2 Exact at start: the shim pins the instant

- A new environment variable `QA_CLOCK_AT_SECONDS` holds the instant as whole Unix seconds. The
  runner folds any `@advance` after the `@clock` into it: instant + offset.
- When it is set, `apply` sets `datetime.datetime` to `pinned_datetime(current, at_seconds)`, a
  subclass of the current class whose `now(tz)` returns the instant itself at its first call in
  the process, and `base.fromtimestamp(at_seconds + (time.monotonic() - first), tz)` after, where
  `first` is `time.monotonic()` read at that first call (kept on the class). So the first reading
  is exactly the instant, whatever the process's start-up took or the machine's load, and the
  clock then runs on at the real rate, so the watch loop's sleeps still pass. (The architect's
  ADR-43 draft, decision 4 and its options table: fixing at the first reading rather than at
  import.)
- `QA_CLOCK_OFFSET_SECONDS` keeps its meaning (D4 never sets both).
- The shim refuses, with `ValueError`, as it does now for a bad offset: both variables set at
  once, and an instant that is not a whole number of at least 0. The messages, in the form of
  today's `QA_CLOCK_OFFSET_SECONDS must be a whole number above 0, not '<value>'`:
  - `QA_CLOCK_AT_SECONDS must be a whole number of at least 0, not '<value>'`
  - `QA_CLOCK_AT_SECONDS and QA_CLOCK_OFFSET_SECONDS cannot both be set`
- "Set" means what the shim acts on: an absent or empty `QA_CLOCK_AT_SECONDS` is not set, and an
  absent, empty or `0` `QA_CLOCK_OFFSET_SECONDS` is not set, as today. So an instant beside an
  offset of `0` is not refused.
- Only the runner sets the variables: `@env` already refuses every name with the `QA_` prefix
  (`sandbox.FORBIDDEN_PREFIXES`, `a scenario may not set <name>`); the comment there changes
  from "only @advance sets the clock" to "only @advance and @clock set the clock".

### D3 The model

- `Pending` and `Command` gain `clock_at: int | None = None`: the pinned instant in Unix seconds,
  or None. `clock_offset` stays; after a `@clock` it counts only the `@advance` seconds since
  that `@clock`. Like the offset, `clock_at` lasts until the next scenario heading.
- `transcript._command` copies `pending.clock_at` to the command beside `clock_offset`.

### D4 The environment

- `build_env(root, data, settings, clock_offset=0, clock_at=None)`: when `clock_at` is not None
  it sets `QA_CLOCK_AT_SECONDS` to `str(clock_at + clock_offset)` and leaves
  `QA_CLOCK_OFFSET_SECONDS` out; otherwise as today.
- Its callers pass the command's `clock_at`: `command_run.py` (twice) and `explore.py`
  (`_show`). `explore.py`'s call for the setup (`build_env(root, data, scenario.env)`) stays on
  the real time.

### D5 The slow set

A slow scenario may not use `@clock` either (it runs on the real clock). `slow_set_problems`
refuses it as it refuses `@advance`, with the same form, naming `@clock` and the line of the
scenario's first command that has a pinned instant (`clock_at` not None), as it does for
`@advance` (the line of the first command under the jump, not of the directive):
`<ID>: @clock in a slow scenario (line <n>); the slow set runs on the real clock`.
A slow scenario that uses both is reported once for each, `@advance` first, so the writer sees
every line to remove in one pass.

### D6 Documentation (the Lead's group)

- `qa/README.md` gains the directive's table line after the `@advance` line:
  `@clock 2026-11-24 09:00         set the clock to that time for every later command (the @env TZ in force, else UTC; HH:MM or HH:MM:SS)`,
  and a detail bullet beside `@advance N`'s: what D1 and D2 say in plain words, and that the slow
  set refuses `@clock` too. The `@advance` bullet's "the clock never goes back" becomes true of
  `@advance` only.
- `transcript.py`'s module docstring names `@clock` beside `@advance` (group 1: that file is the
  devops engineer's).
- The `@env` table line of `qa/README.md` names the `QA_` prefix among the names a scenario may
  not set (the architect's "seen in passing").
- The decision is a new record, ADR-43, which amends ADR-28 rules 2, 4, 5 and 8; ADR-28 is not
  rewritten (rules 4 and 8 would turn into near their opposite, which `.claude/rules/adr.md`
  forbids) nor superseded (rules 1-3, 6 and 7 stand), as ADR-32 amended it before. The
  architect's draft is `adr-draft.md` in this change's folder. After the user's "apply", the Lead
  writes `docs/architecture/decisions/43-qa-exact-clock.md` (status `proposed` until G2), its
  row in `docs/architecture/README.md`, the dated note in ADR-28's Consequences, the line in
  ADR-12's Consequences, and RK-22's widened statement in `docs/architecture/risks.md`, all in
  one commit's worth of edits (the record tests refuse an `ADR-43` mention with no record).

### D7 Fitness test

A third shared fitness test beside fitness test 3 in `tests/shared/unit/test_fake_clock_shared.py`:
the real installed `tq` (made by `install_tq`, as test 3 does, with `explore` and `scenario()`)
reads the pinned instant. The scenario is `@env TZ=UTC`, `@clock 2026-11-24 09:00`,
`$ tq when tomorrow 9:00`; the explore output holds the line `Wed 25 Nov 09:00`. `tq` leaves the
year out when it equals the current year, here the pinned one (`format_due`; a real clock on any
other day gives another date, and in another year a year). The design first said
`Wed 25 Nov 2026 09:00`, from the 2099 example in `qa/scenarios/00-seed.md`; the devops
engineer's test-dispute F-01 at BUILD corrected it. It goes through the runner's
`@clock`, so it covers the directive, `build_env` and the shim on the real install.
Going through `@clock`, not a hand-set `QA_CLOCK_AT_SECONDS` (which `@env` refuses as a `QA_`
name), is the stronger test: it covers the whole path a QA scenario takes.

### D8 QA scenarios

QA scenarios are not this change's tests. At VERIFY the QA engineer writes scenarios with `@clock`
for the three rules of B-134's why (`today` refused at exactly 09:00, `midnight` read at 08:00,
`watch --once` at exactly a due time); the Lead names them as gaps.

## Package tree

```
scripts/qa_lib/
  clock_shim.py    AT_VARIABLE, pinned_datetime, apply reads both variables
  model.py         Pending.clock_at, Command.clock_at
  clock_directive.py  new: read_clock, the @clock value to Unix seconds (zone, gap, fold)
  directives.py    @clock: calls read_clock, sets clock_at, resets clock_offset
  transcript.py    copies clock_at to the command; docstring names @clock
  sandbox.py       build_env(..., clock_at); the QA_ comment
  command_run.py   passes command.clock_at (twice)
  explore.py       passes command.clock_at
  slow_set.py      refuses @clock in a slow scenario
```

One new module, `clock_directive.py`, a single job split out for size (RK-19), not a new
abstraction. `pinned_datetime` is the second user of the shim's replace-the-class idea beside
`shifted_datetime`, and it must sit in the shim because only that file runs inside the installed
process. RK-19: `transcript.py` (191 lines) and `sandbox.py` (184 lines) are above 85% of the
200-line limit; this change keeps their growth to the one copy line and the one variable branch,
and plans no split (neither passes 200).

## Signatures

- `qa_lib.clock_shim.AT_VARIABLE = "QA_CLOCK_AT_SECONDS"`
- `qa_lib.clock_shim.pinned_datetime(base: type[datetime.datetime], at_seconds: int) ->
  type[datetime.datetime]`
- `qa_lib.clock_directive.read_clock(value: str, zone: str | None) -> int | None`
- `qa_lib.clock_shim.apply(environ: Mapping[str, str]) -> None` (extended)
- `qa_lib.sandbox.build_env(root: Path, data: Path, settings: dict[str, str], clock_offset: int =
  0, clock_at: int | None = None) -> dict[str, str]`
- `qa_lib.model.Pending.clock_at: int | None = None`; `qa_lib.model.Command.clock_at: int | None =
  None`
- `qa_lib.slow_set.slow_set_problems(scenarios: list[Scenario], areas: Areas) -> list[str]`
  (today's; its new message in D5)

## Test strategy

- Unit (`tests/tooling/unit/qa/`): each rule of D1 to D5, beside the existing tests of the same
  function: the directive and `build_env` tests with `@advance`'s in `test_fake_clock.py`, the
  shim's in-process and subprocess tests beside `shifted_datetime`'s, the slow-set problem in
  `test_selection.py` beside `slow_set_problems`'s.
- Shared (`tests/shared/unit/test_fake_clock_shared.py`): the fitness test of D7 on the real
  install.
- Behavior and end-to-end: none; `tq` does not change.
- QA scenarios: none in this change's tests (D8).
- Lint and types: ruff (with `--no-cache`) and mypy strict cover `scripts/` as before; coverage
  stays at 100% branches of `src/` and `scripts/` (the shim's new branches are covered by the
  in-process tests, as `apply`'s are).

## Estimate

- Counts: 2 task groups with makers (1 test-engineer run, 1 devops-engineer run) and the Lead's
  documentation; about 19 files (9 scripts, 3 test files, `qa/README.md`, ADR-43 new, ADR-28,
  ADR-12, the decisions index, the risk register, the plan; the change's own files not
  counted); 0 spec scenarios; 3 new public names (`AT_VARIABLE`, `pinned_datetime`,
  `read_clock`) and 2 extended (`apply`, `build_env`); reviewers: code review and QA (new
  `@clock` scenarios); a decision draft (the ADR-28 amendment); no risk rated high.
- Size: medium (more than 5 files and a decision draft, but no guard or gate script).
- Comparables (the estimates record, medium `other` with 2 to 3 groups and 13 to 20 files):
  close-spec-review-findings-4 ($9.56, 18 min), calibrate-estimates ($9.82, 26 min),
  close-spec-review-findings-3 ($10.81, 37 min). Range $9.56-10.81, widened to $9-13 for the
  architect's decision draft and the QA engineer's new scenarios; 18-37 min.
- Correction (the record's `Correction` line): cost x0.66, time x0.50.
- Estimate: medium, $6-9, 10-20 min from G1 to G2. It replaces the plan row's small, $3-5,
  10-20 min, made before the decision draft was known.

## Risks

- This change: the pinned clock reads a few milliseconds past the instant (the process's own
  start), so a rule that turns on the exact second might read the second after it. Likelihood
  low (`tq` stores and compares times to the second, and start-up takes well under a second),
  impact low (a QA scenario fails; the behavior tests still cover the rule). Mitigation: the
  subprocess test of D2 bounds the first reading's margin. None outlives the change, so the
  risk register is not changed.
- None above low.
