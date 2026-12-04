# ADR-32 The QA runner's own install waits 2 seconds for a busy database; the shipped 5-second wait is checked end to end
- status: accepted
- date: 2026-12-03
- origin: speed-up-qa

## Context

- Decided in the light-lane fix shorten-lock-waits (B-118), which has no OpenSpec change of
  its own; B-118 was raised at speed-up-qa's VERIFY, the change that made ADR-28, so that
  change is the origin.
- ADR-28 rule 1: "The product does not change." Rule 3: "`time.monotonic`, `time.sleep` and
  SQLite's busy waits stay real, so a busy-database check (QA-128's `@lock 4`) and the watch
  loop's sleep behave as they do for a user."
- QS-11 assumes a QA pack of 150 s without the slow set. After ADR-28 the pack took 178 to
  189 s. Twenty `@lock 6` steps in `qa/scenarios/30-storage.md` and `67-task-id-form.md`
  waited out `tq`'s shipped busy timeout of 5 seconds (`busy_timeout_seconds` in
  `src/tq/config.toml`) in real seconds: about 120 s of the pack. Scenarios run one after
  another.
- The busy timeout is configuration, not code: `tq` reads it from the `config.toml` next to
  its installed package. The specs say "longer than five seconds"; the unit test
  `tests/shared/unit/test_configuration_copies.py` keeps that wording equal to the shipped value.
- The behavior tests already shorten it to 0.2 s (`tests/support/write_lock.py`). One
  end-to-end test, `tests/product/e2e/test_failures_e2e.py`, runs the installed command against a
  real lock and checks that it waits the shipped timeout before the busy error.
- The user's choice at shorten-lock-waits' escalation (2026-12-03): write a new decision
  and keep the shortened wait.

## Decision

1. **The runner's copy waits 2 seconds.** After `uv tool install` and the clock shim
   (ADR-28 rule 2), the runner rewrites the one `busy_timeout_seconds` line of its throwaway
   install's `tq/config.toml` to `QA_BUSY_TIMEOUT_SECONDS` (2) (`shorten_busy_timeout` in
   `scripts/qa_lib/files.py`). It refuses to run when that file is missing or has not
   exactly one such line. No other value and no code of `tq` changes. This amends ADR-28
   rule 1 (the product's shipped files do not change; the runner's own copy of one
   configuration value does) and rule 3 (SQLite's busy wait stays real, but is 2 seconds
   long in a QA pass).
2. **Locks outlast it.** A scenario whose locked command expects the busy error holds a
   lock above 2 seconds (`@lock 3`). A scenario that must not reach the busy error
   (`@parallel`, QA-052) runs under the 2-second wait too.
3. **The shipped wait is checked below QA.** The 5-second value stays checked by the
   end-to-end test and the configuration-copies test; QA checks the behavior around the
   wait (the busy line, readers that do not wait, writers that do), not its length.
4. **With `--tq` the given command's own timeout applies**, so the scenarios whose lock must
   outlast it fail against a `tq` that waits 3 seconds or more, and the scenarios that show a
   command does not wait cannot catch a wait there (`qa/README.md`).

## Options considered

| Option | Why not |
|---|---|
| Keep ADR-28 as it is, the steps at `@lock 6` | The pack stays at about 185 s, over QS-11's 150 s, with no other large saving left (the median scenario takes 0.2 s). |
| A lock just past the shipped timeout (`@lock 5.5`) | Saves about 10 s, and leaves half a second of margin against a slow start of `tq`. |
| Release the lock as soon as the locked command ends | The slow set uses `@lock` on `tq when` as a timed wait (QA-127, QA-153), which this would break; the busy steps would still wait the full 5 s. |
| A shorter timeout of 1 second | QA-052 runs sixteen commands at once and must never reach the busy error; 2 seconds leaves more margin on a loaded machine. |
| A `tq` option or environment variable for the timeout | Changes the product for its tests, which ADR-28 rule 1 rejects for the clock for the same reason. |

## Consequences

**Easier:**
- The QA pack without the slow set takes about 130 s (205 scenarios, measured 2026-12-03),
  inside QS-11.

**Harder:**
- QA no longer sees the length of the shipped wait; a change to it is caught only by the
  end-to-end test and the configuration-copies test.
- A timing in a scenario that relies on the wait's length (QA-091's kill during the wait)
  must fit 2 seconds, not 5.
- `--tq` against a normally installed `tq` fails the busy-line scenarios, and its passes of
  the scenarios that show a command does not wait prove nothing; the README says so.
