# Design

## Interview

The PROPOSE interview of 2026-11-27, three rounds:

1. The implicit local-zone conversion of `.astimezone()` in `domain/due` and `render` stays
   as it is: it is the runtime's clock conversion, not a data read, and changing it would
   change daylight-saving results, which belongs with split-due-expressions (B-01). The
   decision record names it as the one exception.
2. `cli` reaches the new storage classes through service functions; ADR-04's import rules
   stay (`cli` never imports `tq.storage`).
3. The user: "switch the minimal python version to the one with tomllib support, make a
   configuration file to keep version number and other such pieces". The file holds the
   version, the names and the tuning values; it ships in the package and `tq` reads it at
   run time through storage.
4. Specs, the README and the features keep the names and tuning values as readable
   literals, checked against the file by a test. The version alone is written `<version>`.
5. The values reach the code at run time, in one frozen `Settings` value passed down; no
   module keeps them as constants.
6. The switch to SQLite error codes, which 3.11 allows, is its own change right after this
   one (B-65, `use-sqlite-error-codes`).
7. The rituals edit was committed on its own first (b4976c1).

## Context

Explicit reads of the process's surroundings outside storage today: `cli/__init__.py`
(`os.environ` for `TZ`), `cli/time_zone.py` (`zoneinfo`, `Path.exists`), `cli/parsers.py`
(`importlib.metadata`). Constants that the new file replaces: `tq.COMMAND_NAME`
(`"tq"`, used in 8 modules), `storage/paths.py` `DATA_DIRECTORY_NAME` and
`DATABASE_FILE_NAME`, `storage/connection.py` `BUSY_TIMEOUT_SECONDS`,
`domain/due/resolve.py` `DEFAULT_DUE_TIME`, `domain/task_ids.py` `MAX_IDS_PER_COMMAND`, and
the word `tq` in the not-a-database message of `storage/failures.py`.

## Decisions

### D1 The configuration file (ADR candidate)

`src/tq/config.toml`, shipped in the wheel (hatchling includes every file under
`src/tq`). Exact content:

```toml
# tq's configuration: values that more than one file of the repository uses.
# tq reads this file at every start (tq.storage.configuration); pyproject.toml takes
# the version from it; the tests read it; the docs keep checked copies of the names
# and tuning values (tests/unit/test_configuration_copies.py) and write the version
# as <version>. Change a value here, then run the gates.

[project]
version = "<version>"           # the current version, as today in pyproject.toml

[names]
command = "tq"                  # the command users type, and the name in every message
data_directory = "tq"           # the folder inside the XDG data home
database_file = "tq.db"         # the task database inside that folder

[tuning]
busy_timeout_seconds = 5        # how long to wait for another program's write lock
default_due_time = 09:00:00     # the time of a due date given without a time of day
max_ids_per_command = 1000      # the most task IDs one done, rm or restore accepts
```

(`<version>` above stands for the current version string; the design names it nowhere.)
TOML's local time type makes `default_due_time` a `datetime.time` without parsing code.

### D2 Python 3.11 is the floor (ADR candidate)

`requires-python = ">=3.11"`; the dev dependency `tomli` and its fallback import in
`tests/unit/test_coverage_gate.py` go. ADR-01's consequence "3.10 is the floor, so there is
no built-in TOML" is moved by the new record; `docs/architecture/drivers.md`'s constraint
line follows.

### D3 `pyproject.toml` takes the version from the file

```toml
[project]
name = "tq"
dynamic = ["version"]

[tool.hatch.version]
path = "src/tq/config.toml"
pattern = '(?m)^version = "(?P<version>[^"]+)"'
```

`uv.lock` is regenerated with `uv lock`; it is a generated file and exempt from the
literal-version test.

### D4 One `Settings` value, passed down

`domain/settings.py` holds a frozen dataclass, a pure value that every layer may import:

```python
@dataclass(frozen=True)
class Settings:
    """The values of tq's configuration file, read once at every start."""

    version: str
    command: str
    data_directory: str
    database_file: str
    busy_timeout_seconds: float
    default_due_time: time
    max_ids_per_command: int
```

Flow: `cli.run` → `service.settings.load_settings()` → `storage.configuration.ConfigurationFile().read()`
→ `Settings` → `cli.main(argv, stdin, now, settings)` → handlers, parsers, render, and
`open_task_service(settings)` → `TaskService` → domain functions; `TaskStore` and
`TaskChanges` get it from the service opening.

Why a single object and not each value as its own parameter: seven values travel to
more than two places each (the command name alone to 8 modules); one object keeps the
signatures short and the reading plain. It is a value, not an abstraction.

### D5 Storage classes for the surroundings (ADR candidate: the rule)

Each is a plain class (the user asked for dedicated classes); none has an interface.

`storage/environment.py`:

```python
class Environment:
    """The environment variables tq uses, read from a mapping (normally os.environ)."""

    def __init__(self, variables: Mapping[str, str]) -> None: ...

    @classmethod
    def of_this_process(cls) -> "Environment":
        """The environment of the running process (``os.environ``)."""

    def time_zone(self) -> str:
        """The value of ``TZ`` as set, or ``""`` when it is not set."""

    def data_home(self) -> Path:
        """``XDG_DATA_HOME`` when it is an absolute path, else ``~/.local/share``."""
```

`storage/zone_database.py`:

```python
class ZoneDatabase:
    """The system's time zone database."""

    def has_zones(self) -> bool:
        """Whether the system has any zones to judge a name by."""

    def knows(self, name: str) -> bool:
        """Whether ``name`` is an existing zone file path (starting with /) or a zone it loads."""
```

`storage/configuration.py`:

```python
CONFIGURATION_FILE: Path  # src/tq/config.toml, found next to the tq package

class ConfigurationError(TqError):
    """The configuration file is missing, unreadable, not TOML, or lacks a valid value."""

    def __init__(self, file: Path, problem: str) -> None:
        # message: f"cannot read the configuration file {file}: {problem}"

class ConfigurationFile:
    """tq's configuration file."""

    def __init__(self, path: Path | None = None) -> None:
        """``path`` defaults to ``CONFIGURATION_FILE``, looked up when called."""

    @property
    def path(self) -> Path: ...

    def read(self) -> Settings:
        """Read and check every value. Raises: ConfigurationError."""
```

Problems, checked in this order, the first one reported (exact text):

| Condition | `problem` |
|---|---|
| the file does not exist | `it does not exist` |
| any other `OSError` | `error.strerror` (such as `Permission denied`), else `str(error)` |
| not valid TOML | `it is not valid TOML (<tomllib's message>)` |
| a key missing, in the order of D1 | `<table>.<key> is missing` (such as `project.version is missing`) |
| `project.version`, `names.*` not a non-empty string | `<table>.<key> must be text that is not empty` |
| `tuning.busy_timeout_seconds` not an int or float above 0 (a bool is not a number); an int is stored as `float` | `tuning.busy_timeout_seconds must be a number above 0` |
| `tuning.default_due_time` not a TOML local time | `tuning.default_due_time must be a time of day, such as 09:00:00` |
| `tuning.max_ids_per_command` not an int of 1 or more (a bool is not) | `tuning.max_ids_per_command must be a whole number of 1 or more` |

`storage/paths.py`: `data_directory(environment: Environment, settings: Settings) -> Path`
and `database_path(environment: Environment, settings: Settings) -> Path`; the constants and
`_base_directory` go (`Environment.data_home` replaces it). Messages unchanged.

Storage functions that need one value take that value:
`open_connection(db_path: Path, busy_timeout_seconds: float)`,
`ensure_schema(connection, command: str)` (`DatabaseVersionError`'s message keeps its words
with `command` for `tq`), `reported_as_tq_errors(database: Path, settings: Settings)`
(it needs both the timeout and the command), `NotADatabaseError(database, command)`,
`DatabaseBusyError(database, busy_timeout_seconds)`. Classes take the whole value:
`TaskStore(db_path: Path, settings: Settings)`,
`TaskChanges(connection, db_path: Path, settings: Settings)`.

### D6 Service functions

- `service/settings.py`: `load_settings() -> Settings` returns `ConfigurationFile().read()`.
  Raises `ConfigurationError`.
- `service/time_zone.py`: `unknown_time_zone() -> str | None` judges
  `Environment.of_this_process().time_zone()` with `ZoneDatabase()`, by today's rule moved
  unchanged from `cli/time_zone.py` (the `:` prefix, the POSIX offset-rule pattern, no
  judgment without zones). `judge_time_zone(value: str, zones: ZoneDatabase) -> str | None`
  holds the rule, for unit tests.
- `service/opening.py`: `open_task_service(settings: Settings) -> TaskService` opens
  `TaskStore(database_path(Environment.of_this_process(), settings), settings)`.
- `service/tasks.py`: `TaskService(store: TaskStore, settings: Settings)`;
  `check_new_task(title, due_text, now, priority_text, settings)`; `check_id_count(ids,
  self._settings.max_ids_per_command)`.
- `service/due_text.py`: `check_due_text(due_text: str, now: datetime, settings: Settings)`.

### D7 Domain

- `parse_due(text: str, now: datetime, settings: Settings) -> datetime` and
  `longest_valid_prefix(words: list[str], now: datetime, settings: Settings) -> int`: the
  default time is `settings.default_due_time`, the too-far message uses
  `settings.command` (words unchanged).
- `resolve(date_part, time_of_day, local_now, default_time: time)`; `DEFAULT_DUE_TIME` goes.
- `check_id_count(ids: Sequence[int], limit: int) -> None`; `MAX_IDS_PER_COMMAND` goes.

### D8 Presentation

- `tq/__init__.py`: `COMMAND_NAME` goes; the docstring stays.
- `cli.run()`: reads the clock, then `load_settings()`; on a `TqError` from it prints
  `render.format_unreadable_configuration(program, str(error))` on standard error and exits
  1, where `program` is the last `/`-separated part of `sys.argv[0]`. Otherwise
  `exits.finish(lambda: main(sys.argv[1:], sys.stdin, now, settings), sys.stdout,
  settings.command)`.
- `cli.main(argv, stdin, now, settings: Settings) -> int`: the warning comes from
  `service.time_zone.unknown_time_zone()`; errors print as `f"{settings.command}: {error}"`.
- `--version` prints `format_version(settings.command, settings.version)`;
  `parsers.installed_version` goes, and with it the only `importlib.metadata` use.
- Handlers: `add_command`, `when_command`, `list_command`, `done_command`, `rm_command`,
  `restore_command` take `(argv, stdin, now, settings)`.
- Parsers take the command name: `top_parser(command: str)`, `add_parser(command)`,
  `when_parser(command)`, `list_parser(command)`, `done_parser(command)`, `rm_parser(command)`,
  `restore_parser(command)`, `read_when_words(argv, command)`.
- `exits.finish(command: Callable[[], int], stdout: TextIO, program: str) -> int`.
- `cli/time_zone.py` is removed (its rule moves to `service/time_zone.py`).
- `render`: `format_dash_title_hint(command, word)`, `format_unknown_time_zone(command, value)`,
  `format_version(command, version)`, `format_task_in_bin(command, ids)`,
  `format_removed(command, outcome)`; new:

```python
def format_unreadable_configuration(program: str, error: str) -> str:
    """The line for a configuration file tq cannot use: ``<program>: <error>. Reinstall <program>.``"""
```

  Example: `tq: cannot read the configuration file /…/tq/config.toml: it does not exist. Reinstall tq.`

Every existing message keeps its exact words: where it had `tq`, it now has the configured
command, which is `tq`.

### D9 Checked copies and the literal-version test

`tests/unit/test_configuration_copies.py` reads the file with `tomllib` and checks:

- `pyproject.toml`: `project.name` and the one key of `project.scripts` equal
  `names.command`; `project.dynamic` is `["version"]`; `tool.hatch.version.path` is
  `src/tq/config.toml`; `project` has no `version`; `tool.hatch.version.pattern`, applied
  to `config.toml`, matches exactly once and its group equals `project.version` as
  `tomllib` reads it (ADR-22 rule 5; architect F-03).
- The version, as a whole token (not inside a longer dotted number), appears in no file
  `git ls-files` lists except `src/tq/config.toml` and the records of the past: `uv.lock`,
  `openspec/changes/archive/`, `BACKLOG.md`, `docs/team/`, `qa/LOG.md`, `qa/DEFECTS.md`.
- Anchored copies, each a pattern with one group that must equal the configured value:

| File | Pattern (group in brackets) | Value |
|---|---|---|
| `openspec/specs/task-capture/spec.md` | `SHALL use (HH:MM) local time when a due value gives a date but no time` | default due time, `HH:MM` |
| `README.md` | `A date with \*\*no time\*\* gets \*\*(HH:MM)\*\*` | default due time |
| `openspec/specs/task-completion/spec.md` | `SHALL accept up to (\d+) task IDs in one \`done\` command` | max IDs |
| `openspec/specs/task-removal/spec.md` | `SHALL accept up to (\d+) task IDs in one \`rm\` or \`restore\` command` | max IDs |
| `openspec/specs/failure-reporting/spec.md` | `keeps it for longer than (\w+) seconds` | busy timeout: an English word for a whole number from one to ten, digits otherwise (a value of 11 is written `11`) |
| `README.md` | `Tasks are kept in \`([^\`]+)\` inside the data directory` | database file |
| `README.md` | `under \`~/.local/share/([^/\`]+)/\`` | data directory |

- In the source (`src/tq`, not docstrings), no string constant names the command as a
  word, the data directory, the database file or the version (an AST scan).

The behavior and e2e tests take every expected value from the file through
`tests/support/configuration.py`: `configured_settings() -> Settings` (cached; reads with
`ConfigurationFile().read()`). `World.run` passes it to `cli.main`; `World.db_path` uses its
names; the version step compares with `settings.version`.

### D10 The fitness rule (ADR candidate)

In `tests/unit/test_architecture_rules.py`: no module of `tq` outside `tq.storage` imports
`os`, `pathlib`, `zoneinfo`, `importlib`, `tomllib`, `configparser`, `shutil` or `glob`,
calls the builtin `open`, or uses an attribute named `environ`, `environb` or `getenv`.
One allowance: `tq.cli.exits` may import `os` and use only `os.devnull`, `os.open`,
`os.dup2`, `os.close` and `os.O_WRONLY`, to redirect a closed output (process plumbing,
not data; `os.close` added in BUILD, test engineer F-01: `_silence` closes the handle it
opens). The
implicit `.astimezone()` stays (interview, 1), and a second check keeps it where it is: a
call `.astimezone()` with no arguments appears only in modules under `tq.domain` and in
`tq.render`, with a sample `cli` module that breaks it (ADR-22 rule 3; architect F-02).
The start-up import test (RK-01)
keeps passing: `importlib.metadata` is no longer imported at all.

### D11 QA scenarios

`scripts/qa_lib/` replaces `<version>` in a scenario's expected output with
`project.version` from `src/tq/config.toml` (read with `tomllib`; scripts are not `tq`).
`qa/scenarios/70-settle.md` QA-062 expects `tq <version>`. `qa/README.md` names the
placeholder.

### D12 Changes from VERIFY (these override D5, D8 and D10 where they differ)

Each line names the finding that asked for it.

1. **Message opening** (UX F-04): `ConfigurationError`'s message is
   `cannot use the configuration file {file}: {problem}` ("read" suggested an access fault
   for value problems).
2. **Not valid TOML** (UX F-03, code review F-03): the problem is
   `it is not valid TOML, <tomllib's message with its first letter in lower case>`, for
   example `it is not valid TOML, invalid value (at line 1, column 11)`; bytes that are not
   UTF-8 give the fixed problem `it is not valid TOML, it is not UTF-8 text`.
3. **Busy timeout** (code review F-02): `inf` and `nan` are refused with the same problem
   text (`tuning.busy_timeout_seconds must be a number above 0`): the value must be finite.
4. **The reinstall advice** (code review F-01, UX F-05): the line is
   `<program>: <error>. Reinstall <package>.`, where `<program>` is the last `/`-separated
   part of `sys.argv[0]`, or `<package>` when that part is empty, and `<package>` is the
   name of the Python package `tq.cli` belongs to (`__name__.split(".")[0]` in
   `cli/__init__.py`; `test_configuration_copies.py` already checks that the project name
   equals the configured command). New signature:
   `format_unreadable_configuration(program: str, package: str, error: str) -> str`.
   Example: `tq: cannot use the configuration file /…/tq/config.toml: it does not exist. Reinstall tq.`
5. **Parameter names** (code review F-06): a parameter that holds the program's name is
   called `program`, never `command` (which elsewhere means a subcommand such as `add`, or the
   callable `exits.finish` runs): `top_parser(program)`, `add_parser(program)`,
   `when_parser(program)`, `list_parser(program)`, `done_parser(program)`,
   `rm_parser(program)`, `restore_parser(program)`, `read_when_words(argv, program)`,
   `_ids_parser(program, command, description)`, `format_dash_title_hint(program, word)`,
   `format_unknown_time_zone(program, value)`, `format_version(program, version)`,
   `format_task_in_bin(program, ids)`, `format_removed(program, outcome)`,
   `ensure_schema(connection, program)`, `NotADatabaseError(database, program)`. Positional
   calls do not change. `Settings.command` keeps its name (it mirrors `names.command`).
6. **One value or the whole `Settings`** (architect F-02; ADR-22 rule 6 reworded): a
   function or class that uses one configured value takes that value; one that uses two or
   more, or keeps them for later calls, takes the whole `Settings`. So
   `data_directory(environment: Environment, folder: str) -> Path` (it uses only the folder
   name); `database_path(environment, settings)` stays (folder and file).
7. **Home folder from the mapping** (prompt audit, seen in passing): `Environment.data_home`
   uses `HOME` from its mapping when that is set and not empty, else `Path.home()`; so a
   test mapping decides the home folder too.
8. **Zone file that cannot be checked** (architect F-01): `ZoneDatabase.knows` treats an
   `OSError` from checking a zone file path (for example `PermissionError` on a folder the
   user may not enter) as "not a usable zone file", so the name counts as unknown and the
   usual warning follows; storage raises no `OSError` there.
9. **Fitness for the settings flow** (architect F-03): `load_settings` is called only in
   `cli/__init__.py`, inside a function; `ConfigurationFile` is named only in
   `storage/configuration.py` and `service/settings.py`; no module of `tq` imports
   `functools.cache`, `functools.lru_cache` or `functools.cached_property`.
10. **Mypy against the floor** (architect F-04): `[tool.mypy] python_version = "3.11"`, and a
    test that it equals the floor in `requires-python`.

After G2 (the user chose "fix" for the second-round findings):

11. **Any parse failure is one line** (code review rerun F-01, major): the TOML clause catches
    `ValueError` (`TOMLDecodeError` is one; `tomllib` lets `int`'s 4300-digit limit through as
    a plain `ValueError`), after the not-UTF-8 clause. Problem: `it is not valid TOML,
    <message with lower-case first letter>`, for example `it is not valid TOML, exceeds the
    limit (4300 digits) for integer string conversion: …`.
12. **A huge busy timeout** (code review rerun F-02, major): the value is converted with
    `float()` first, and an `OverflowError` means "not a number above 0"; then
    `math.isfinite(seconds) and seconds > 0`.
13. **Unreadable file** (UX rerun F-01): any other `OSError` gives `it cannot be read, <the
    system's reason with lower-case first letter>`, for example `it cannot be read, permission
    denied`.
14. **Not UTF-8** (UX rerun F-02): the problem is `it is not valid TOML, its bytes are not
    UTF-8 text`.
15. **An unreadable zone file** (architect rerun F-02): `ZoneDatabase.knows` also treats an
    `OSError` from loading a zone by name (`zoneinfo.ZoneInfo`) as unknown.
16. **Rename** (code review rerun F-03): `domain/due` `_too_far(shown, program)`.

## Package tree (changed parts)

```
src/tq/
  __init__.py            package docstring (COMMAND_NAME removed)
  config.toml            NEW: version, names, tuning values (D1)
  cli/__init__.py        run (loads settings), main(argv, stdin, now, settings)
  cli/time_zone.py       REMOVED (rule moves to service/time_zone.py)
  domain/settings.py     NEW (domain): Settings, a frozen value
  service/settings.py    NEW (application): load_settings()
  service/time_zone.py   NEW (application): unknown_time_zone(), judge_time_zone()
  storage/environment.py NEW (persistence): Environment
  storage/zone_database.py NEW (persistence): ZoneDatabase
  storage/configuration.py NEW (persistence): ConfigurationFile, ConfigurationError
```

Dependency rules unchanged (ADR-04): `cli` → `render`, `service`, `domain`; `service` →
`storage`, `domain`; `storage` → `domain`. New rule (D10): only `storage` reads the
process's surroundings. Modules stay at 200 lines or less.

## Test strategy

- **Unit** (`tests/unit/`): the three storage classes with injected mappings and temporary
  files (every problem row of D5, a bool refused as a number, the default path looked up
  when called); `judge_time_zone` with a fake-free `ZoneDatabase` on the real system (the
  existing `test_time_zone.py` cases move there); `format_unreadable_configuration`; the
  checked copies and the literal-version test (D9), each with a sample that must fail; the
  fitness rule (D10) with a sample module that breaks it. Existing unit tests change their
  calls to the new signatures, taking `configured_settings()`.
- **Behavior** (`tests/features/`): `program_help.feature` "Version shown" reads
  `tq <version>`; `failure_reporting.feature` gains "Missing configuration file reported",
  "Unparsable configuration file reported" and "Configuration file without a version
  reported": the step points `tq.storage.configuration.CONFIGURATION_FILE` (monkeypatch)
  at a missing file, a file holding `version = ` (not valid TOML) or a copy without
  `version`, sets `sys.argv[0]` to `tq`, and runs `cli.run()` in-process, catching its
  `SystemExit`; each checks that standard error is exactly one line and that the data
  location holds nothing. Every other scenario runs unchanged through `World.run`.
- **End-to-end** (`tests/e2e/`): `tq --version` prints `tq ` and the configured version; a
  real command still works with the file in place. A damaged file is not tested end to end
  (the installed file is the repository's own); the behavior layer covers it.
- **Gates:** ruff (lint and format, `--no-cache`) for style and bugs; mypy strict on `src/`
  and `scripts/` for the new signatures; pytest with 100% branch coverage of `src/` and
  `scripts/` (ADR-18), so every problem row of D5 needs a test.
- **Start-up (RK-01, QS-06):** measure `tq list` on an empty database, 50 runs, median and
  p95, before and after, with the installed command; record both in QS-06's measure. The
  new work at start is importing `tomllib` and reading one small file.

## Estimate

Counts: 5 task groups before integration (Lead floor; new modules; the settings flow; QA
runner; Lead copies and docs), 6 maker runs (3 test-engineer runs, 3 software-engineer
groups); about 80 files (25 source, 40 tests counting the 29 of the UP017 fix, 15 docs and
configuration); 4 scenarios added or changed; 12 new public functions or classes;
reviewers: code, architecture (structural, TRIGGER expected), UX (messages), QA, prompt
audit (the rules files); a decision draft; no risk rated high.

Size: **large** (5 groups, more than 20 files, a decision draft).

Comparable changes: settle-add-and-due-behavior (large, 75 files, 33.92 USD, 67 min),
fix-database-errors (42 files, 24.84 USD), speed-up-change-turnaround (39 files, 19.52 USD).
Range: 25 to 50 USD (widened above settle-add-and-due-behavior for one more maker run and
the test edits across every layer); 70 to 160 minutes from G1 to G2.

## Risks

- **This change, likelihood medium, impact medium:** the settings flow touches every
  layer and most test files at once; a maker run may grow past its lane budget. Mitigation:
  group the work by layer (storage and domain first, then service and presentation), and
  let `configured_settings()` keep each test edit to one argument.
- **RK-05 (new, in the register), likelihood low, impact medium:** a missing or damaged
  packaged configuration file disables every command until reinstall. Mitigation: the
  one-line message (failure-reporting), the e2e run with the installed file (ADR-22).
- **RK-01 (existing), likelihood low, impact medium:** a TOML read at every start slows
  start-up. Mitigation: measure before and after (test strategy), record in QS-06; this
  change is RK-01's review trigger ("a change adds work before command dispatch").
- **This change, likelihood low, impact low:** hatchling's version pattern or `uv lock`
  behaves differently with a dynamic version. Mitigation: the Lead builds the wheel and
  checks `tq --version` in the e2e run before BUILD.
