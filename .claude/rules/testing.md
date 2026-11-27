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
