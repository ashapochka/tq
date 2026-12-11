---
paths:
  - "tests/**"
---

# Testing

Tests lie at `tests/<area>/<layer>/`, by the area rule of ADR-36 decision 6: a test's area is
the one whose files it reads, imports or runs: `product` (`src/tq`), `tooling` (`scripts/` outside
`scripts/team/`, and `notebooks/`), `records` (the team's and the project's documents), `team` (the team core's
scripts, `scripts/team/`; ADR-39) or `shared` (a test that reads, imports or runs two areas'
files, or the whole repository; it runs with every test set). Two exceptions: a product test
may import a script module that `scripts/gate_sets.py` also maps to product (today
`qa_lib.old_database`); a tooling test may import a core module or a `team_support` helper
and read the core's fixtures, since a tooling run always brings the team set and a change to those helpers or fixtures selects tooling (ADR-39 rules 7 and 8).
A test in `tests/team/` travels with the core: it imports neither `tq`, nor a module directly
under `scripts/`, nor `support`, and reads no file outside `tests/team/` and `tmp_path`; its
helpers are in `tests/team/team_support/` (imported as `team_support`) and its fixtures in
`tests/team/fixtures/`. A test of a core script against this project's real map, profile,
records or settings goes to `tests/shared/unit/<stem>_shared.py` (ADR-39 rule 7). Fixtures under `tests/fixtures/` or `tmp_path` and the helpers in `tests/support/`
belong to no area themselves; what a test reads, imports or runs through a helper counts
toward the test's area (ADR-36 decision 8: review checks it, no test does). When only some tests of a file read two areas, they move to
`tests/shared/unit/<stem>_shared.py`, with their helpers in `tests/support/`, or left in `tests/team/team_support/` when a test in `tests/team/` still uses them (a shared test may import `team_support`); a helper is never copied, but for one: `fake_powershell.py`,
in `tests/support/` for the product and in
`tests/team/team_support/` for the notifier: the core travels without the product's helpers.
`tests/shared/unit/test_test_layout.py` checks the layout and
`tests/shared/unit/test_test_areas.py` the rule by imports; the gate command's `--changed`
runs only the sets the changed files select (`scripts/gate_sets.py`), so a test in the
wrong area first fails at VERIFY's full gate. Layers are chosen by folder and
marked automatically: `unit` (unit, under any area; it runs in the UTC time zone),
`tests/product/features` (behavior: Gherkin through pytest-bdd, in-process
`cli.main(argv, stdin, now, settings)` with an injected clock and the configured settings
from `tests/support/configuration.py`; the configuration-failure scenarios run `cli.run`),
`tests/product/e2e` (the
installed `tq` run as a subprocess). Shared steps and helpers are in
`tests/support/`, registered in `tests/conftest.py`.

- A check lives at the lowest layer that can make it (AR-F01,
  `docs/reviews/test-suite/2026-11-28.md`): a rule of the domain or the parser in a unit
  test; a command's behavior, output and errors in its behavior scenario; an end-to-end
  test checks only what the installed process adds: real standard input and a real clock,
  the real environment (variables such as `TZ` and `XDG_DATA_HOME`), real processes running
  at once, that exit statuses and streams reach a shell (not each command's error cases
  again), and the installed entry point itself. Do not write a behavior scenario again
  end-to-end. The end-to-end helpers are in `tests/support/e2e_helpers.py`.
- Shared test support, reuse it rather than writing a copy: `tests/support/cli_runner.py`
  (the `run` fixture for `cli.main`; for another clock, build a `run` on
  `make_runner(capsys, now)`), `tests/team/team_support/git_repo.py` (`git()`, imported as
  `team_support.git_repo`, shut off from the developer's git configuration; every test that
  writes to a git repository uses it, checked by `tests/shared/unit/test_git_helper.py`; it
  lives with the core's helpers so the core's own tests can use it, so a records test that
  needs it goes to `tests/shared/`), `tests/support/qa_fakes.py` (`scenario()`,
  `run_one()` for the QA runner) and `tests/support/hook_payloads.py` (`PROJECT`, `bash()`,
  `write()` for the guard hooks), `tests/support/guard_asserts.py` (`assert_denied()`,
  `assert_write_denied()`: a guard's deny with its mode's exact reason), `tests/support/phase_guard.py` (`Guard`, its payload
  helpers and the `guard` fixture, for the phase guard's hooks; ADR-42), and
  `tests/support/samples.py` (`broken(good, old, new)`: a good sample with one text replaced
  once, failing when the text is absent; the team core's tests keep their inline idiom,
  ADR-39).
- Every spec `#### Scenario:` (ADR-18) has a Gherkin `Scenario:` (or `Scenario Outline:`) of the same name.
  `scripts/check_traceability.py` fails otherwise, but for a main-spec scenario whose
  requirement a checked change's delta of the same capability lists under `## REMOVED
  Requirements` (a started change, or any live change with `--all`; ADR-45). Names are
  unique project-wide.
- Write the test first and see it fail for the right reason. A scenario whose
  THEN is only a negative passes before the code exists: add a positive line.
- Never edit a scenario or feature to make a test pass.
- Tests are hermetic: fixtures pin `TZ` and `XDG_DATA_HOME`. Never touch the
  real database. The suite must pass in any time zone. Nor may a test change a file under
  `records/` or `docs/`: the autouse guards in `tests/conftest.py`
  (`tests/support/records_guard.py`) fail it; write to `tmp_path` or set `TEAM_RECORDS` (B-140).
- Data-driven tests: parametrize tests of one intent that differ only in data (three or
  more become one, two may stay apart); keep tests of different intent apart even when
  their bodies match (allowed against refused), and do not merge them into one table with
  an expected-result column. The body is straight-line: no `if` or loop on row values, no
  flag column. Every row carries an id in words (`pytest.param(..., id=...)` or `ids=`),
  except one short string or number whose automatic id already reads as its check; an
  empty or blank string always carries one. `strict_parametrization_ids` makes a duplicate
  id fail collection. Define a table in the test module that uses it, not in
  `tests/support/`; a new table holds at most about 15 rows (older, longer ones stay until
  a change splits them by intent); stack parametrize only when every combination checks
  something; use `indirect=` only when a fixture must build the value; no shared mutable
  rows, no xfail or skip rows, no subtests in place of a table. A Gherkin Scenario Outline
  serves one spec scenario with several examples, its first Examples column naming the
  row; the Outline's title, after `Scenario Outline:`, is the spec scenario's name word for word,
  with no `<...>` parameter in it, which
  `scripts/check_traceability.py` accepts as its `Scenario:`. Step texts of the same
  meaning share one function with stacked step decorators.
- Derive expected table padding from column widths; do not count spaces by hand.
- Assertions must be able to fail: no `or True`, `* 0` or similar.
- Any warning fails the run (`filterwarnings = ["error"]`); close what you open.
- Coverage floor is 100% branch coverage of `src/tq` and `scripts/` together, subprocess
  runs included (ADR-18). Only the `if __name__ == "__main__":` guard is excluded; any
  other `# pragma: no cover` states its reason on the same line. Code no test can reach
  is removed, not excluded.
- A test that runs a script as a subprocess with `env=` keeps `**os.environ` in it,
  or coverage cannot follow the run.
- A script that runs as a command (it has an `if __name__ == "__main__":` guard) is tested
  in-process through its `main(argv)` or the functions it calls. It runs as a subprocess
  only where a real process is the check: one test that proves it runs as a command, and
  for a hook, its reading of standard input in each mode.
- Tests run on parallel workers in the gate (ADR-36): a test owns its files under
  `tmp_path` and bounds a wait by a handshake, not by how fast the machine is. A test that
  fails at random under workers is fixed, never rerun or retried by a plugin (RK-17).
  One exception: `team_support.notebook_runs.one_kernel_at_a_time()` holds a lock file in
  the system temp folder, shared on purpose by every worker and every test session on the
  machine, so that notebook kernels start one at a time (B-189).
