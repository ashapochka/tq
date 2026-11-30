---
paths:
  - "tests/**"
---

# Testing

Layers are chosen by folder and marked automatically: `tests/unit` (unit),
`tests/features` (behavior: Gherkin through pytest-bdd, in-process
`cli.main(argv, stdin, now, settings)` with an injected clock and the configured settings
from `tests/support/configuration.py`; the configuration-failure scenarios run `cli.run`),
`tests/e2e` (the
installed `tq` run as a subprocess). Shared steps and helpers are in
`tests/support/`, registered in `tests/conftest.py`.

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
