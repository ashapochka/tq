# Tasks

Backlog items: every group serves B-134. The test engineer writes group 1's tests (task 1.1),
the devops engineer makes them green (task 1.2); the Lead writes group 2.

## 1. The runner: the pinned clock (tests, then devops engineer)

- [x] 1.1 Tests, as design.md D1 to D5 and D7 say.
  - Tests: `tests/tooling/unit/qa/test_fake_clock.py` (beside the existing tests of the same
    function: `pinned_datetime` and `apply` with the new variable beside `shifted_datetime`'s
    and `apply`'s; `@clock` beside `@advance`'s; `build_env` beside its offset tests);
    `tests/tooling/unit/qa/test_selection.py` (beside the `slow_set_problems` tests);
    `tests/shared/unit/test_fake_clock_shared.py` (the fitness test of D7).
    Each test checks:
    - the directive's two forms (`HH:MM` and `HH:MM:SS`): each command after it has the instant
      as `clock_at` in Unix seconds, and the commands before it have None;
    - the zone in force: with `@env TZ=Asia/Tokyo` before `@clock` the instant is read in Tokyo;
      with `@env TZ` set after the first command, the setting in force at the `@clock` line
      counts; with none, UTC;
    - a bad date, a bad time (`24:00`, `9:00`, no space, a third part), a missing time, an
      unknown zone, a local time in a daylight-saving gap and one in a fold (for example in
      `Europe/Berlin`) are each refused with `t.md:<n>: unknown directive or bad value`, and
      `read_clock` returns None for each; an empty `@env TZ=` reads as UTC;
    - a later `@clock` earlier than the first sets the clock back (the second `clock_at` is
      the smaller);
    - `@advance` after `@clock` adds to the pinned instant (`clock_offset` counts the seconds
      since the `@clock`), and a `@clock` after an `@advance` resets `clock_offset` to 0;
    - `clock_at` lasts to the next heading and a new heading resets it;
    - the shim's pinned mode: the first `pinned_datetime(...).now()` is exactly the instant,
      a later one is the instant plus the real time since that first reading (a fake
      monotonic clock), the zone given to `now` is honoured, a past instant works, the base
      class is left alone; in a subprocess with the variable set, the first reading of
      `datetime.datetime.now(UTC)` is exactly the instant, and a second reading after a short
      sleep is later by about that sleep;
    - `apply` refuses both variables set at once, and an instant that is not a whole number or
      is negative, with `ValueError`; it does nothing when the instant is absent or empty;
    - `build_env` with `clock_at` sets `QA_CLOCK_AT_SECONDS` to `clock_at + clock_offset` and
      leaves `QA_CLOCK_OFFSET_SECONDS` out; without it, the offset variable as today and no
      instant variable; `@env QA_CLOCK_AT_SECONDS=5` is refused as a `QA_` name;
    - each command gets the instant in force for it, with the fake `tq` of `test_fake_clock.py`
      (`run_one`), and `explore` passes it too; the `@db` setup gets no instant;
    - `slow_set_problems` gives `<ID>: @clock in a slow scenario (line <n>); the slow set runs
      on the real clock` for a slow scenario with `@clock`, and nothing for `@clock` outside
      the slow set;
    - a slow scenario with only a `@clock` (no `@advance`) is refused (the architect's F-01);
    - the fitness test: the installed `tq` with `@env TZ=UTC`, `@clock 2026-11-24 09:00` and
      `tq when tomorrow 9:00` prints `Wed 25 Nov 09:00` (corrected at BUILD: `tq` leaves out the
      current year; design D7);
  - Reuse: `scenario()`, `fake_command()` and `run_one()` from `tests/support/qa_fakes.py`; the
    `offset_tq` fixture and `OFFSET_TQ` source of `test_fake_clock.py` (extend the fake to print
    `QA_CLOCK_AT_SECONDS` too); `shim_in()` and `python()` of `test_fake_clock.py` for the
    subprocess tests; `parsed()` and `SLOW_AREAS` of `test_selection.py`; for the fitness test,
    `install_tq`, `explore` and `scenario` as fitness test 3 uses them (it has no fixture: it
    builds `install_tq(REPO, tmp_path / "install")` in the test).
  - Design: D1, D2, D3, D4, D5, D7.
  - Signatures: `qa_lib.clock_shim.AT_VARIABLE = "QA_CLOCK_AT_SECONDS"`;
    `qa_lib.clock_shim.pinned_datetime(base: type[datetime.datetime], at_seconds: int) ->
    type[datetime.datetime]`; `qa_lib.clock_directive.read_clock(value: str, zone: str | None)
    -> int | None`; `qa_lib.clock_shim.apply(environ: Mapping[str, str]) ->
    None` (extended); `qa_lib.sandbox.build_env(root: Path, data: Path, settings: dict[str,
    str], clock_offset: int = 0, clock_at: int | None = None) -> dict[str, str]`;
    `Pending.clock_at: int | None`; `Command.clock_at: int | None`;
    `qa_lib.slow_set.slow_set_problems(scenarios: list[Scenario], areas: Areas) -> list[str]`
    (today's).
  - Red: each new test fails on a missing attribute or function, a directive refused as
    unknown, or the variable absent. The refusal tests of a bad value pass on today's tree (every
    `@clock` is refused as unknown today); each has a good-value twin that fails.
  - Run: `uv run pytest tests/tooling/unit/qa/test_fake_clock.py
    tests/tooling/unit/qa/test_selection.py tests/shared/unit/test_fake_clock_shared.py -q
    --tb=line -rf`.

- [x] 1.2 Code (devops engineer), as D1 to D5 say. Makes 1.1 pass.
  - Code: `scripts/qa_lib/clock_shim.py`, `clock_directive.py` (new), `model.py`, `directives.py`, `transcript.py` (the
    module docstring names `@clock` beside `@advance`, and `_command` copies `clock_at`),
    `sandbox.py` (`build_env` and the `FORBIDDEN_PREFIXES` comment), `command_run.py`,
    `explore.py`, `slow_set.py`. `transcript.py` and `sandbox.py` grow by their one line or
    branch only (RK-19).
  - Design: D1, D2, D3, D4, D5.
  - Signatures: as 1.1.
  - Run: `uv run python scripts/run_gates.py`.

## 2. Documentation (Lead)

- [x] 2.1 `qa/README.md`, as D6 says: the table line, the detail bullet (with ADR-43's points:
  no real time between commands after a `@clock`, `@db` on real time, a later `@env TZ` changes
  the display only, gaps and folds refused), the `@advance` bullet's "never goes back" made
  true of `@advance` only, and `QA_` named in the `@env` line. Run: `uv run python scripts/run_gates.py`.
- [x] 2.2 ADR-43 from `adr-draft.md` (status `proposed` until G2), its index row, the note in
  ADR-28's Consequences, the line in ADR-12's Consequences and RK-22's widened statement, as D6
  says. Run: `uv run pytest tests/records tests/shared -q --tb=line -rf`, then the full gate (`uv run python scripts/run_gates.py`).

## 3. Integration checks

- [x] 3.1 `/qa qa-exact-clock`: the QA engineer writes scenarios with `@clock` for the three rules
  of B-134's why (D8), and an exact report of the results.
- [x] 3.2 A `code-reviewer` pass on the change's diff and the triaged findings.
