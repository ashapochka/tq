# Proposal

## Why

The user does not want reads of the process's surroundings spread across the code: "reading
environment, tz database, etc. should also go through the storage layer, having dedicated
classes for that, so we do not springle persistant external data access all over the code"
(B-64). Today `cli/__init__.py` reads `os.environ` for the `TZ` warning, `cli/time_zone.py`
reads the system zone database and checks file paths, and `cli/parsers.py` reads the
installed package metadata for `--version`; only `storage/paths.py` keeps to storage.

The user also wants values such as the version "configured in a single place in the repo
(make a config file for values like that) and substituted across the repo (in tq sources,
in the tests of all kinds, in the documentation)" (B-59, merged into B-64). Today the version
is written out in `pyproject.toml`, a spec scenario, a Gherkin step, the README and a QA scenario,
and the command name, the data folder and file names and three tuning values are code
constants that tests and docs repeat. At the PROPOSE interview the user raised the Python
floor to 3.11 so that the standard library reads that file (`tomllib`), and chose to put
the version, the names and the tuning values in it, read at run time.

The plan (`PLAN.md`) has this change first.

## What Changes

- **BREAKING (install only):** the minimum Python version rises from 3.10 to 3.11, so that
  the configuration file is read with the standard library's TOML reader. Nothing changes
  for a user who already runs 3.11 or later; the development tools run 3.13.
- A new configuration file ships inside the package, `src/tq/config.toml`. It holds the
  version; the names (the command, the data folder, the database file); and the tuning
  values (the busy timeout of 5 seconds, the default due time 09:00, the limit of 1000
  task IDs per command). `tq` reads it once at every start, through storage, into one
  frozen value that the layers pass to each other; no module keeps these values as
  constants any more.
- `pyproject.toml` takes its version from that file at build time; a test checks that its
  project and script names equal the configured command name.
- The version is written nowhere else: the spec, the Gherkin feature, the README and the QA
  scenario write `<version>`, the tests read the configuration file, and a test fails when
  another tracked file (past records excepted) names the version literally.
- The names and tuning values stay readable in the specs, the README and the features
  (`09:00`, `five seconds`, `tq.db`, `1000`), and a test checks each of those anchored
  copies against the configuration file.
- New storage classes for the surroundings: `Environment` (the `TZ`, `XDG_DATA_HOME` and
  home folder values of the process), `ZoneDatabase` (whether the system has zones and
  knows a name) and `ConfigurationFile` (the configuration). Service functions ask them,
  so `cli` still never imports storage (ADR-04).
- `tq --version` prints the configured version instead of reading the package metadata.
- A missing or damaged configuration file is reported in one line, named with the program
  name the user typed, with exit status 1 and no traceback.
- A fitness test keeps every read of environment variables, the zone database, package
  data and files inside `tq.storage`. The implicit local-zone conversion of `.astimezone()`
  in `domain` and `render` stays as it is, by the user's choice, and the decision record
  names it as the one allowed exception.
- A decision record extends ADR-04 (what counts as external data, and the configuration
  file) and moves the Python floor of ADR-01; a draft comes from `/architect decide`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `program-help`: the version line names the configured version, written `<version>`.
- `failure-reporting`: a missing or damaged configuration file is reported in one line.

## Impact

- Code: `src/tq/config.toml` (new); `src/tq/storage/` (new `environment.py`,
  `zone_database.py`, `configuration.py`; edited `paths.py`, `connection.py`,
  `failures.py`, `schema.py`, `task_store.py`); `src/tq/domain/` (new `settings.py`;
  edited `due/__init__.py`, `due/resolve.py`, `task_ids.py`); `src/tq/service/` (new
  `settings.py`, `time_zone.py`; edited `opening.py`, `tasks.py`, `due_text.py`);
  `src/tq/cli/` (edited `__init__.py`, `parsers.py`, `capture.py`, `listing.py`,
  `changes.py`, `exits.py`; `time_zone.py` removed); `src/tq/render.py`;
  `src/tq/__init__.py` (`COMMAND_NAME` removed).
- Tests: every layer, mostly mechanical (the settings passed to `cli.main` and to the
  domain functions); new unit tests for the three storage classes, the configuration
  copies and the fitness rule; the e2e and behavior version checks read the file.
- Scripts: `scripts/qa_lib/` fills `<version>` in QA scenarios from the configuration file.
- Docs and configuration: `pyproject.toml` (floor 3.11, dynamic version, `tomli` dropped),
  `uv.lock`, `README.md` (requirements, `--version`, the package tree), `STRUCTURE.md`,
  `.claude/rules/architecture.md` and `.claude/rules/storage.md`, ADR-01 and ADR-04 (by the
  new record), `docs/architecture/drivers.md` (the Python constraint, QS-06's start-up
  figure), `qa/scenarios/70-settle.md`, `qa/areas.json`.
- Backlog: B-64
- Related, not completed: B-65 (switch storage to SQLite error codes, the next change,
  split out by the user); B-07 and RK-01 (start-up time: this change adds a file read at
  every start, measured and recorded); B-01 (the due-expression split meets the injected
  default due time).
- Decisions: a new record extends ADR-04 and moves ADR-01's Python floor; no accepted
  decision is contradicted. ADR-16's wording rules still hold: every message keeps its
  words, with the configured command name where it had `tq`.
- Also: `openspec/config.yaml` quotes one task rule whose `: ` made YAML read it as a
  mapping, so OpenSpec ignored every task rule (found while scaffolding this change).
- No database or schema change; no new runtime dependency.
