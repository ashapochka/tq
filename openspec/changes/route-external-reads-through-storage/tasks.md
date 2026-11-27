# Tasks

Backlog items for every task group: B-64. The test engineer writes the tests, the
software engineer the source (including `src/tq/config.toml`); the Lead writes the
configuration, docs and records. One test-engineer run serves group 2, one group 3, and
one groups 4 and 5; green, guarding and the loop count go per group.

## 1. Python 3.11 floor (Lead)

- [x] 1.1 Before any edit, measure start-up for QS-06: the installed `tq list` on an empty
  throwaway data directory, 50 runs, median and p95 (design, Test strategy). Keep the
  figures for 7.6.
- [x] 1.2 `pyproject.toml`: `requires-python = ">=3.11"`, drop the `tomli` dev dependency;
  `uv lock`, `uv sync`. Run the gate command: ruff then reports only UP017
  (`timezone.utc` to `datetime.UTC`: 4 source and 29 test files, 63 places) and UP036
  (the `sys.version_info` block in `tests/unit/test_coverage_gate.py`), which group 2's
  makers fix in their lanes; every other gate passes.

## 2. The configuration file and the storage classes (software engineer)

- [x] 2.1 Tests (test engineer): unit tests, as design D4, D5 and D6 say, for
  `domain/settings.py`, `storage/configuration.py` (every problem row, a bool refused,
  the default path looked up when called, the real file reads), `storage/environment.py`,
  `storage/zone_database.py`, `service/settings.py` and `service/time_zone.py` (the cases of
  `tests/unit/test_time_zone.py`, copied for `judge_time_zone`; the old file stays until
  group 3 removes `cli/time_zone.py`); the `tomli` fallback removed from
  `tests/unit/test_coverage_gate.py`; `uv run ruff check --no-cache --fix --select UP017,UP036 tests`
  for the 3.11 floor (a mechanical edit, not red). Red: the modules do not exist. Run:
  `uv run pytest tests/unit/storage tests/unit/domain tests/unit/service tests/unit/test_coverage_gate.py`.
- [x] 2.2 Code (software engineer): `src/tq/config.toml` with design D1's exact content
  (the current version in place of `<version>`), and the new modules of D4, D5 and D6;
  `uv run ruff check --no-cache --fix --select UP017 src scripts` for the 3.11 floor. No
  other existing code changes. Makes 2.1 pass. Run the gate command.

## 3. The settings flow through every layer (software engineer)

- [x] 3.1 Tests (test engineer):
  - `tests/support/configuration.py` (`configured_settings()`, design D9); `World.run`
    passes it to `cli.main`; `World.db_path` and the version step take their values from
    it; every unit test calls the new signatures of D5, D7 and D8;
  - `program_help.feature` "Version shown" with `tq <version>`;
    `failure_reporting.feature`: "Missing configuration file reported", "Unparsable
    configuration file reported" and "Configuration file without a version reported"
    (design, Test strategy);
  - unit tests for `format_unreadable_configuration` and `cli.run`'s configuration
    failure; the e2e version test reads the configured version;
  - `tests/unit/test_time_zone.py` and `tests/unit/test_installed_version.py` removed,
    their cases kept where design D6 and D8 put them.

  Red: the new signatures do not exist (`TypeError`), the two scenarios end in a
  traceback, and the version step finds no configured version. Run:
  `uv run pytest tests/unit tests/features tests/e2e`.
- [x] 3.2 Code (software engineer): design D5 (paths, connection, failures, schema,
  task store, task changes), D6, D7 and D8; remove `COMMAND_NAME`, the replaced
  constants, `cli/time_zone.py` and `parsers.installed_version`. Every message keeps its
  words. Makes 3.1 pass. Run the gate command.

## 4. QA scenarios fill in the version (software engineer)

- [x] 4.1 Tests (test engineer, with group 5): unit tests in the QA runner's tests that
  `<version>` in a scenario's expected output is replaced by `project.version` of
  `src/tq/config.toml`, and that a scenario without it is unchanged. Red: the placeholder
  is compared as written. Run: `uv run pytest tests/unit -k qa`.
- [x] 4.2 Code (software engineer): design D11 in `scripts/qa_lib/`. Makes 4.1 pass. Run
  the gate command.

## 5. Checked copies, the fitness rule, and the docs (Lead)

- [x] 5.1 Tests (test engineer, with group 4): `tests/unit/test_configuration_copies.py`
  (design D9, each check with a sample that must fail, the hatch pattern check included)
  and both fitness checks in `tests/unit/test_architecture_rules.py` (design D10: the
  external reads and the argument-less `.astimezone()`, each with a sample module that
  breaks it). Red: `pyproject.toml` still names the version, the program-help spec, README and
  QA-062 name it literally. The fitness rule passes on the code of group 3 (a boundary
  guard); its sample proves it can fail. Run:
  `uv run pytest tests/unit/test_configuration_copies.py tests/unit/test_architecture_rules.py`.
- [x] 5.2 Lead: `pyproject.toml` takes the version from the file (design D3), `uv lock`;
  build the wheel and check that `tq --version` prints the configured version;
  sync the delta specs into `openspec/specs/` now (`openspec-sync-specs`), so the
  literal-version test can pass before archive, and archive later with `--skip-specs`;
  with the sync, extend failure-reporting's Purpose with the damaged configuration file
  (spec review F-01);
  `README.md` (Python 3.11, `tq --version` as `tq <version>`, the package tree);
  `qa/scenarios/70-settle.md` QA-062 and `qa/README.md` (the `<version>` placeholder);
  `qa/areas.json` (the new modules); `STRUCTURE.md` (`src/tq/config.toml`);
  `.claude/rules/architecture.md` and `.claude/rules/storage.md` (the D10 rule and the
  settings flow, citing ADR-22); `docs/architecture/drivers.md` (the Python
  constraint); one dated consequence line pointing to ADR-22 in each of ADR-01 (the
  floor), ADR-04 (what counts as touching the surroundings), ADR-09 (the 09:00 default is
  configured and passed in) and ADR-10 (the `tq` folder name is configured), without
  superseding them (architect F-01). Makes 5.1 pass. Run the gate command.

## 6. Fixes from VERIFY (test engineer, software engineer, Lead)

- [x] 6.1 Tests (test engineer): design D12, items 1 to 10, and the test findings of the
  code review (F-03 not-UTF-8 bytes, F-04 the duplicate "exits with status 1" step, F-05
  the pinned values in the real-file test, F-07 the `surroundings_reads` docstring and the
  heading's rule number, F-08 `World.db_path` from `World.settings`). Red: the new message
  opening, the TOML wording, `inf`/`nan`, the reinstall advice and empty program name, the
  `data_directory` signature, `HOME` from the mapping and the unreadable zone path fail on
  today's code; the settings-flow fitness checks and the mypy check pass by design, each
  proven by a sample. Run: `uv run pytest tests --no-cov -q`.
- [x] 6.2 Code (software engineer): design D12 items 1 to 8. Makes 6.1 pass. Run the gate
  command.
- [x] 6.3 Lead: the rules (`.claude/rules/storage.md`, `architecture.md`, `testing.md`,
  `dates.md`), the README, ADR-22 (rule 6, Context, Consequences), ADR-14 and ADR-16 lines,
  the proposal's Impact, `pyproject.toml` (`[tool.mypy] python_version`). Run the gate
  command.

## 7. Integration (Lead)

- [x] 7.1 `/qa route-external-reads-through-storage`, with an exact report of its results.
- [x] 7.2 `/architect review route-external-reads-through-storage` (stops by itself when
  nothing structural changed), and its report.
- [x] 7.3 The `code-reviewer` agent on the change's diff, and the triaged findings.
- [x] 7.4 The `ux-reviewer` on the changed messages and help.
- [x] 7.5 The prompt audit of the rules files and `CLAUDE.md`, if edited.
- [x] 7.6 Measure start-up again as in 1.1 and record before and after in QS-06's measure
  and RK-01's mitigation.
- [x] 7.7 After the fixes: the reruns of the reviewers whose findings changed code (code review, UX, architecture, prompt audit, each given the diff since the snapshot) and the scripted QA pass `uv run python scripts/qa_run.py --all`.
