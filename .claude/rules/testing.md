---
paths:
  - "tests/**"
---

# Testing

Tests lie at `tests/<area>/<layer>/`, with the area names of ADR-26 decision 3. The area is what a test
exercises: `product` (`src/tq`), `tooling` (`scripts/`), `records` (the team's and the
project's documents) or `shared` (a test that reads two areas or the whole repository).
`tests/shared/unit/test_test_layout.py` checks the layout. Layers are chosen by folder and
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
  `make_runner(capsys, now)`), `tests/support/git_repo.py` (`git()`, shut off from
  the developer's git configuration; every test that writes to a git repository uses it,
  checked by `tests/shared/unit/test_git_helper.py`), `tests/support/qa_fakes.py` (`scenario()`,
  `run_one()` for the QA runner) and `tests/support/hook_payloads.py` (`PROJECT`, `bash()`,
  `write()` for the guard hooks).
- Every spec `#### Scenario:` (ADR-18) has a Gherkin `Scenario:` of the same name.
  `scripts/check_traceability.py` fails otherwise. Names are unique project-wide.
- Write the test first and see it fail for the right reason. A scenario whose
  THEN is only a negative passes before the code exists: add a positive line.
- Never edit a scenario or feature to make a test pass.
- Tests are hermetic: fixtures pin `TZ` and `XDG_DATA_HOME`. Never touch the
  real database. The suite must pass in any time zone.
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
- Tests run on parallel workers in the gate (ADR-26): a test owns its files under
  `tmp_path` and bounds a wait by a handshake, not by how fast the machine is. A test that
  fails at random under workers is fixed, never rerun or retried by a plugin (RK-17).
