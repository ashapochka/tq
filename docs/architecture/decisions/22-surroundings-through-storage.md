# ADR-22 Only storage reads the process's surroundings; the configuration is one packaged file read into a Settings value; Python 3.13 is the floor
- status: accepted
- date: 2026-11-27
- origin: route-external-reads-through-storage

## Context

- Reads of the process's surroundings are spread over three layers. `cli/__init__.py:58`
  reads `os.environ` for the `TZ` warning, `cli/time_zone.py:8,38` reads `zoneinfo` and
  checks paths with `Path.exists`, and `cli/parsers.py:56-58` reads the installed package
  metadata for `--version`. Only `storage/paths.py:73` (`XDG_DATA_HOME`) is in storage.
  ADR-04 says `storage` is "the only layer that touches the disk", but it does not say
  what counts as touching, and its tests check imports between layers only.
- The user asked for these reads to "go through the storage layer, having dedicated
  classes for that" (B-64). The user also asked for the version and similar values to be
  "configured in a single place in the repo ... and substituted across the repo" (B-59,
  merged into B-64).
- Today these values are code constants that tests and docs repeat. The values are
  `tq.COMMAND_NAME` (imported by 8 modules), `DATA_DIRECTORY_NAME` and
  `DATABASE_FILE_NAME` (`storage/paths.py`), `BUSY_TIMEOUT_SECONDS`
  (`storage/connection.py`), `DEFAULT_DUE_TIME` (`domain/due/resolve.py`) and
  `MAX_IDS_PER_COMMAND` (`domain/task_ids.py`). The version is written out in
  `pyproject.toml`, a spec scenario, a Gherkin step, the README and a QA scenario.
- ADR-01 records 3.10 as the floor, "so there is no built-in TOML reader".
  `tomllib` arrived in Python 3.11. ADR-01 rules out a runtime dependency such as `tomli`.
- At the PROPOSE interview (the change's design, Interview) the user chose:
  - a TOML file shipped in the package, read at run time through storage;
  - Python 3.11 as the floor;
  - one frozen `Settings` value passed down;
  - `cli` reaching the storage classes through service functions;
  - leaving the implicit `.astimezone()` in `domain` and `render` as it is.
- Start-up time matters (QS-06), and RK-01's review trigger is "a change adds work before
  command dispatch". Measured in the change: `tq list` at a median of 31 ms before and
  37 ms after (p95 up to 43 ms), against QS-06's assumed 50 ms; importing `tomllib` is about
  1.4 ms of it.

## Decision

1. **External data** is anything a command reads other than its arguments, its standard
   input and the clock: environment variables, the system's time zone database, files
   (the task database and the configuration file), and installed package data or metadata.
   Only `tq.storage` reads external data, through plain classes with no interface:
   - `Environment`: `TZ`, `XDG_DATA_HOME` and the home folder, read from a mapping that is
     normally `os.environ`;
   - `ZoneDatabase`: whether the system has zones and knows a name;
   - `ConfigurationFile`;
   - the existing database modules.

   `service` functions call these classes. `cli` still never imports `tq.storage`
   (ADR-04 unchanged).
2. **Not routed through storage.** Arguments, the standard streams and the exit status stay
   with `cli` (ADR-04). The clock is read once in `cli.run` and passed in (ADR-09).
3. **The one exception.** An argument-less `.astimezone()` in `tq.domain` and `tq.render` is
   allowed. It is the runtime's conversion to the local zone, which takes `TZ` and the
   zone files implicitly. It stays until B-01 decides how local time reaches the domain,
   because changing it changes daylight-saving results. A fitness test keeps it to those
   two layers.
4. **The one plumbing allowance.** `tq.cli.exits` may use `os.open`, `os.devnull`, `os.dup2`,
   `os.close` and `os.O_WRONLY` to redirect a closed output. These calls read no data.
5. **The configuration file** is `src/tq/config.toml`, shipped inside the package. It holds:
   - the version;
   - the names: the command, the data folder and the database file;
   - the tuning values: the busy timeout, the default due time and the most IDs per
     command.

   It is product data, not user configuration. There is no per-user override, and no
   lookup outside the package. `pyproject.toml` takes the version from it at build time
   (`dynamic = ["version"]`, hatch's regex source); a test checks that the pattern finds
   exactly the value `tomllib` reads.
6. **One `Settings` value, passed down.** `cli.run` calls `service.settings.load_settings()`
   once per start. That call reads the file into `Settings`, a frozen dataclass in
   `tq.domain.settings`. `Settings` lives in `domain` because it is the one layer that every
   other layer may import (ADR-04). `Settings` travels as an argument, in every layer:
   - a function or class that uses one configured value takes that value (for example
     `check_id_count(ids, limit)`, `data_directory(environment, folder)`);
   - one that uses two or more, or keeps them for later calls (`TaskStore`, `TaskChanges`,
     `TaskService`, `parse_due`), takes the whole `Settings`.

   No module keeps these values as constants. No module fetches `Settings` from a module
   global or cache. `domain` stays pure: ADR-09's "passed in, never read" now covers the
   default due time too.
7. **No fallback.** A missing or damaged file stops every command, `--help` and
   `--version` included. The command prints one line that names the file and exits with
   status 1 (`failure-reporting`). There are no built-in default values.
8. **Python 3.11 is the floor** (`requires-python = ">=3.11"`), so the standard library
   reads TOML (raised to 3.13 on 2026-12-11; see the dated lines at the end). ADR-01's standard-library-only rule is unchanged.
9. **Fitness test.** `tests/shared/unit/test_architecture_rules.py` asserts that no module of `tq`
   outside `tq.storage`:
   - imports `os`, `pathlib`, `zoneinfo`, `importlib`, `tomllib`, `configparser`, `shutil`
     or `glob`;
   - calls the builtin `open`;
   - uses an attribute named `environ`, `environb` or `getenv`;

   and that an argument-less `.astimezone()` appears only under `tq.domain` and in
   `tq.render` (rule 3). Rule 4 is the one allowance. The test cannot see these cases,
   which are left to review: reads through modules that are not on the list, and `sys`
   attributes other than the streams.

   Three more fitness tests keep rule 6: `load_settings` is called only in
   `cli/__init__.py`, inside a function; `ConfigurationFile` is named only in
   `storage/configuration.py` and `service/settings.py`; no module of `tq` imports a cache
   from `functools`. They match exact names, so an aliased import (`import functools as
   ft`), a star import, an aliased `load_settings`, a module global assigned inside a
   function and a cache made by hand (a module-level dict) are left to review.

Out of reach: storage's switch to SQLite error codes (B-65), how local time reaches the
domain (B-01), and any user-level configuration file, which would need its own decision.

## Options considered

| Question | Option | Why not |
|---|---|---|
| Where reads live | Keep the current choice: each layer reads what it needs (`cli` reads `TZ`, zones and metadata) | Reads stay scattered over three modules, against the user's request (B-64), and no test keeps them in place |
| Where reads live | `cli` imports the storage classes directly | Breaks ADR-04's edge rule; the user kept `cli` → `service` → `storage` (interview, 2) |
| Where reads live | A fifth package for the surroundings beside `storage` (weighed in the draft, not at the interview) | Adds a layer and new edges to ADR-04 for three small classes; the user named storage |
| How values reach code | Keep the current choice: constants in code (`tq.COMMAND_NAME` and the five module constants) | Tests, docs and `pyproject.toml` repeat the values, against B-59 |
| How values reach code | One Python module of constants, with hatch reading the version from it by regex | Fastest start-up (no TOML parse) and no floor change. The user chose a configuration file read at run time (interview, 3 and 5); scripts and tests would have to import `tq` or parse Python to read it |
| How values reach code | Each value as its own parameter | Seven values travel to more than two places each, and the command name alone goes to 8 modules; the signatures grow long |
| How values reach code | A cached loader in storage that any module calls | `domain` and `render` may not import storage (ADR-04), and a hidden input breaks ADR-09's "passed in, never read" |
| Where `Settings` lives | A root module `tq/settings.py` (precedent: `tq.COMMAND_NAME`, which `domain/due` imports today) | A module outside the four layers blurs ADR-04's tree. `domain` already holds the shared values |
| File format and floor | Keep 3.10 and use a JSON file (ADR-01 already uses JSON for project data, `qa/areas.json`) | No comments to explain each value and no time-of-day type. The user chose TOML and 3.11 (interview, 3) |
| File format and floor | Keep 3.10 and use `tomli` | A runtime dependency, against ADR-01 |
| Local-zone conversion | Pass the local zone in from storage and drop the argument-less `.astimezone()` | Changes daylight-saving results; that belongs with B-01 (interview, 1) |

## Consequences

- Easier:
  - The surroundings are read in three storage modules, so the user can find them from
    the tree.
  - `Environment` and `ZoneDatabase` take their inputs, so the storage tests and
    `judge_time_zone` need no environment patching; commands still read the process
    environment, which the test fixtures pin (QS-05).
  - A value changes in one file, and the tests that check its copies catch drift in the
    docs.
  - Python 3.11 brings SQLite error codes, which B-65 uses to retire RK-02.
- Harder:
  - Most signatures in `cli`, `service` and `domain` gain a `settings` argument.
  - `domain.settings` holds values (database file, busy timeout, version) that change
    for storage or packaging reasons. It is a value with no behaviour, accepted for that
    reason.
  - A start reads and parses a file before dispatch (QS-06, RK-01).
  - A broken installed file disables every command until reinstall (RK-05).
- Must change now:
  - `requires-python`, `pyproject.toml` (dynamic version), `uv.lock`.
  - `docs/architecture/drivers.md`: the Python constraint becomes 3.11 or newer, and
    QS-06's measure records the before and after start-up figures.
  - `.claude/rules/architecture.md` and `.claude/rules/storage.md` cite ADR-22.
  - The README's requirements and package tree.
  - The fitness test of rule 9, with a sample module that breaks it.
  - ADR-01, ADR-04, ADR-09, ADR-10 and ADR-16 each gain a consequence line pointing here;
    ADR-14, a proposed draft, names the new floor among its constraints.
- Deferred:
  - B-65, the error codes (next change).
  - B-01, the local-zone source; trigger: split-due-expressions is taken up.
  - A user configuration file; trigger: the user asks for a per-user override.
- 2026-11-29 (ADR-14): rule 5's list gains three tuning values, `watch_interval_seconds`,
  `reminder_busy_timeout_seconds` and `toast_timeout_seconds` (ADR-14 rule 11); rule 2's
  clock is also built by `watch_command` for its checks (rule 7); and launching
  `powershell.exe` is a read of the surroundings, so it lives in `storage/desktop.py`, the
  only module that imports `subprocess` (rule 8).
- 2026-12-10: rule 7's one line for a missing or damaged file is specified in program-help,
  no longer in failure-reporting (regroup-spec-requirements, B-132).
- 2026-12-11: rule 8's floor rises to 3.13 (`requires-python = ">=3.13"`, mypy's
  `python_version = "3.13"`), the Python every gate runs on: code that broke on 3.11 had
  passed the full gate (B-171), and a test now finds a floor below the gate's Python. The
  user chose it at the grooming of 2026-12-10; `tomllib`, rule 8's reason, still holds
  (raise-python-floor, B-190).
- 2026-12-14: two new surroundings are read in storage only: the state home
  (`XDG_STATE_HOME`, `Environment.state_home()`) and random bytes for a trace's run id
  (`trace_file.new_run_id()`); rule 9's import list gains `secrets`, `random` and `uuid`,
  and the trace's variable, file name and frame count join rule 5's configured values
  (add-agent-logging, ADR-48).
- 2026-12-14: three new kinds of external read happen in storage only: the network
  (`storage/google_http.py`), the downloaded client file (`storage/calendar_client_file.py`)
  and the loopback listener (`storage/calendar_redirect.py`), beside ADR-47's credentials
  file (`storage/calendar_credentials.py`). Rule 5's list gains `calendar_timeout_seconds`,
  `calendar_sign_in_seconds`, `calendar_max_read_bytes` and the credentials file's name
  (connect-google-calendar, ADR-47, ADR-49).
