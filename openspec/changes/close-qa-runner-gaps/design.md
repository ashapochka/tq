# Design

## Interview

Asked on 2026-11-28, one round:

- **Scope.** B-20 holds about fifteen parts, and the plan row named only the headline ones
  (lock, `/mnt`, sandbox imports, `commits:` lines, area map). The user chose all of B-20
  in this change.
- **Where the `/mnt` refusal is specified.** The user chose to move it to failure-reporting
  as its own requirement, with an `add` and a `list` scenario in the one-line `tq: `
  format, and to drop it from task-capture.

## Context

The QA runner is `scripts/qa_run.py` with its library `scripts/qa_lib/`: `transcript.py`
parses scenario files into `Scenario` and `Command` objects, `sandbox.py` builds each
scenario's throwaway world and runs one command, `runner.py` runs and judges whole
scenarios, `explore.py` runs a scratch file without judging, and `files.py` loads the
scenario files. QA runs `tq` only through this runner (ADR-12; the QA guard,
`scripts/claude_guard.py`, allows every runner option except `--tq`).

Today `@env` collects every line of a scenario into one dictionary that applies to all its
commands, and the last line for a name wins. `@stdin` turns `\n` into a new line and
strips the value. A standard-error line is `! text`, so an empty one is `! ` with a
trailing space. `sandbox.prepare` imports `support.old_database` from `tests/` through
`sys.path`, which is why `pyproject.toml` sets `mypy_path = "tests"`.

The `/mnt` refusal is in `src/tq/storage/paths.py`. It already raises one error for every
command, and the command line prints it as one `tq: ` line:
`tq: The data directory /mnt/x/tq is under /mnt, where Windows drives are mounted and
SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem,
such as ~/.local/share.` No source changes in this change.

## Decisions

### D1 The spec move

OpenSpec refuses a MODIFIED requirement that drops a scenario (`.claude/rules/openspec.md`).
So task-capture REMOVES "Durable and atomic storage" and ADDS "Stored tasks survive
interrupts and crashes" with the same three scenarios under the same names. failure-reporting
ADDS "A data location under /mnt is refused" with the moved scenario (same name, THEN in
the one-line format) and three new ones: "Listing from a Windows mount refused", "Data
location linked to a Windows mount refused" and "Empty title reported although the data
location is on a Windows mount". The last two came from the spec review (F-01, F-03) and
state what `tq` does today, checked by hand: a link into `/mnt` is refused, a mistake in
`add` is reported first, and `when` and `--version` do not use the data location (the
requirement covers "every command that reads or changes the tasks"). A trial
archive on a scratch copy applied the move cleanly. It put the renamed requirement at the
end of task-capture, so at archive the Lead moves the block back to where its predecessor
stood, between "Display times in local time" and "Named days as dates". The move changes
no text.

Tests (test engineer):

- Move the Gherkin scenario "Data location on a Windows mount refused" from
  `tests/features/task_capture.feature` to `tests/features/failure_reporting.feature`,
  with the spec's new THEN and AND lines, and add the three new scenarios.
  `tests/features/test_failure_reporting.py` binds that file.
- A GIVEN step `the data location is a symbolic link to a folder under \`/mnt/c\`` makes
  a link in the test's temporary folder that points at `WINDOWS_MOUNT_LOCATION` and sets
  the data home to the link. The THEN step `nothing is created at the folder the link
  points to` checks that `WINDOWS_MOUNT_LOCATION` does not exist. Existing steps for the
  `tq: A title is required.` line and `exits with status 1` are reused where they match.
- A THEN step in `tests/support/steps_failures.py`: `the command prints one line starting
  \`tq: \` that names the data location and tells the user to set \`XDG_DATA_HOME\` to a
  folder on the Linux filesystem`. It checks that standard error is exactly one line, that
  it starts with `tq: `, that it contains the data location the GIVEN step set
  (`WINDOWS_MOUNT_LOCATION` in `tests/support/steps_common.py`, followed by the data
  folder) and the words `XDG_DATA_HOME` and `Linux filesystem`. The step `exits with a
  non-zero status` and the step for "nothing is created at that location" are reused where
  they exist. The old THEN step ("prints an error telling the user to set ...") goes if
  nothing else uses it.
- All four scenarios pass on the current code: these are tests that close a coverage gap.
  Red is shown by the mutations M1 and M2 (D7).
- End-to-end: `tests/e2e/test_add_e2e.py` keeps its `/mnt` test. Add a `tq list` one in
  `tests/e2e/test_failures_e2e.py` that checks the same line and that nothing is created,
  with a throwaway path directly under `/mnt` as the add test uses.

### D2 Old-database builders move to `scripts/qa_lib/old_database.py`

The module moves whole, with the same public names: `VERSION_1_SCHEMA`,
`VERSION_2_SCHEMA`, `EARLIER_TITLES`, `build_version_1_database(db_path: Path) -> None`
and `build_version_2_database(db_path: Path) -> None`. Its docstring becomes: "Build a
task database exactly as an earlier version of tq made it. The QA runner's `@db v1` and
`@db v2` and the upgrade tests use these files, made by hand, so that neither depends on
the current code." `sandbox.py` imports it at the top of the module, and the `sys.path`
insertion goes. The test engineer points the eight importers (`tests/support/steps_lifecycle.py`,
`tests/support/steps_priority.py`, `tests/e2e/test_priority_e2e.py`,
`tests/e2e/test_done_rm_e2e.py`, `tests/unit/storage/test_task_store.py`,
`tests/unit/storage/test_task_store_lifecycle.py`,
`tests/unit/storage/test_task_store_migration.py`, `tests/unit/storage/test_old_database.py`)
at `qa_lib.old_database` and deletes `tests/support/old_database.py`. Red: `No module named
'qa_lib.old_database'`. The Lead then removes `mypy_path = "tests"` and its comment from
`pyproject.toml`.

Why scripts and not tests: the runner is a script, and a script that imports test code
makes the type-check gate search `tests/`. Tests may import scripts: they already import
`qa_lib` (`pytest`'s `pythonpath` holds `scripts`).

### D3 The scenario format (`transcript.py`)

New and changed fields:

```python
DB_KINDS = {"v1", "v2", "new", "corrupt", "empty", "newer", "directory"}
SIGNALS = ("INT", "TERM", "HUP", "KILL")


@dataclass
class Command:
    ...  # existing fields unchanged
    env: dict[str, str] = field(default_factory=dict)  # @env settings in force for it
    lock_seconds: float | None = None  # @lock N
    keep_wal: bool = False  # @keep-wal
    signal: str | None = None  # @signal NAME N: one of SIGNALS
    signal_after: float = 0.0  # ... and N


@dataclass
class Scenario:
    ...  # existing fields unchanged; `env` now holds only
    # the settings before the first command
    data_under_mnt: bool = False  # @data-under-mnt


def unescape_stdin(value: str, where: str) -> str:
    """Turn an @stdin value's escapes into the characters they stand for.

    ``\\n`` is a new line, ``\\t`` a tab, ``\\\\`` one backslash and ``\\xHH`` the
    character with hexadecimal code HH (``\\x07``, or ``\\x20`` for a space).

    Raises:
        ScenarioError: On any other backslash sequence, naming ``where``.
    """
```

Rules:

- `@env KEY=value` before the scenario's first command goes into `Scenario.env` and into
  every command's `env`. After a command, it goes into the `env` of every later command
  only. A later line for the same name replaces the earlier one from that point on. Each
  `Command.env` is the whole set of settings in force for that command.
- `@stdin` is stripped as today, then unescaped with `unescape_stdin`, then gets its final
  new line. A whitespace-only line is written with escapes, such as `@stdin \x20\x20`.
- `!` alone and `! <BLANK>` are an empty standard-error line, as `! ` is.
- `@lock N`: N matches `\d+(\.\d+)?` and is above 0. `@signal NAME N`: NAME is one of
  `SIGNALS` and N matches `\d+(\.\d+)?`. `@keep-wal` and `@data-under-mnt` take no value. A
  bad value gets the existing "unknown directive or bad value" error.
- `@lock`, `@keep-wal` and `@signal` apply to the next command, as `@stdin` does.
- Refused when parsing (each a `ScenarioError`):
  - a command that is run with `@parallel` and has `@lock`, `@keep-wal` or `@signal`:
    `{where}: @lock, @keep-wal and @signal cannot apply to a command run with @parallel`
    (`where` is the command's line);
  - `@data-under-mnt` together with `@db` or `@readonly`:
    `{where}: @data-under-mnt cannot be combined with @db or @readonly` (`where` is the
    heading's line);
  - an unknown escape in `@stdin`:
    `{where}: unknown escape {sequence!r} in @stdin; write \n, \t, \\ or \xHH`, where
    `sequence` is the two characters read (a backslash and the next one), so `\q` in a
    file is shown as `'\\q'`.

The module docstring lists every directive, as it does today.

### D4 Running the new directives (`sandbox.py`, `runner.py`, `explore.py`)

```python
NEWER_SCHEMA_VERSION = 1000
"""The user_version of the @db newer database: far above any version tq has made."""


def database_path(data: Path) -> Path:
    """The task database under a data home: ``data / "tq" / "tq.db"``."""


def data_home(root: Path, scenario: Scenario) -> Path:
    """Where a scenario's XDG_DATA_HOME points.

    ``root / "data"``; for @data-under-mnt, ``/mnt/tq-qa-<root's name>``, a path that
    does not exist and that an ordinary user cannot create (``/mnt`` is owned by root).
    """


def build_env(root: Path, data: Path, settings: dict[str, str]) -> dict[str, str]:
    """The environment for one command: private paths, UTC, then ``settings``.

    Raises:
        SandboxError: If ``settings`` sets a variable that isolates the sandbox.
    """


def prepare(scenario: Scenario, data: Path, tq: Path, env: dict[str, str]) -> None:
    """As today, plus: ``empty`` writes a zero-byte file; ``newer`` makes an SQLite file
    with no tables and ``PRAGMA user_version = NEWER_SCHEMA_VERSION``; ``directory`` makes
    a directory at the database's path. For @data-under-mnt it creates nothing at all."""


def created_under_mnt(scenario: Scenario, data: Path) -> str | None:
    """For @data-under-mnt: ``"tq created {data}, which is under /mnt"`` if ``data``
    exists after the commands, else None. Nothing under /mnt is ever deleted."""


@contextmanager
def held_write_lock(db: Path, seconds: float) -> Iterator[None]:
    """Hold a write lock on ``db`` for ``seconds``, released on time even while the block runs.

    Corrected during apply (code review F-01, QA R-17 observation 1): the lock used to be
    released only when the block ended, so a command waiting for it could never get it.
    On entry: start a holder thread that connects, runs ``BEGIN IMMEDIATE``, tells the
    caller the lock is taken (a ``threading.Event``), sleeps ``seconds``, and closes the
    connection (which releases the lock). Entry returns only once the lock is taken, or
    raises what the thread met. On exit: wait for the thread to end, so whatever follows
    the block starts only after the release.

    Raises:
        SandboxError: If ``db`` does not exist (checked before connecting, so nothing is
            created), or ``"cannot hold a write lock on {db}: {error}"`` when SQLite
            refuses (``sqlite3.Error``, such as a file that is not a database). Nothing
            is slept when the lock was never taken.
    """


@contextmanager
def kept_write_ahead_log(db: Path) -> Iterator[None]:
    """Leave the writes made inside the block in ``db``'s write-ahead log.

    On entry: connect and hold a read transaction (``BEGIN``, then a read of
    ``sqlite_master``), so the block's writer is not the last connection and its writes
    stay in ``tq.db-wal``. On exit: read the bytes of ``tq.db``, ``tq.db-wal`` and
    ``tq.db-shm`` (those that exist), roll back and close (which may copy the log into
    the file and delete it), then write the bytes back.

    Raises:
        SandboxError: If ``db`` does not exist; ``"{db} is not in write-ahead-log mode"``
            when ``PRAGMA journal_mode`` is not ``wal`` (an empty or newer file: a reader
            would then block tq's switch to WAL and fake a busy error); and
            ``"cannot keep the write-ahead log of {db}: {error}"`` when SQLite refuses
            (``sqlite3.Error``). Corrected during apply (code review F-02).
    """


def exit_status(returncode: int) -> int:
    """A process's exit status as a shell shows it: 128 plus the signal's number when a
    signal ended it (a negative ``returncode``), else ``returncode``."""


def run_command(
    command: Command, tq: Path, env: dict[str, str], cwd: Path, data: Path, timeout: float
) -> tuple[int, list[str], list[str]]:
    """Run one scenario command without a shell, applying its @stdin, @stdout-closed,
    @lock, @keep-wal and @signal.

    The lock (or the kept log) is set up before the command starts. With @signal, the
    named signal is sent ``signal_after`` seconds after the start if the command is still
    running. The exit status is ``exit_status`` of the process's return code.

    Raises:
        subprocess.TimeoutExpired: If it does not finish in ``timeout`` seconds.
        SandboxError: If @lock or @keep-wal finds no usable task database (none yet,
            SQLite refused, or not in write-ahead-log mode; corrected during apply).
    """
```

The `SandboxError` messages of the two context managers, with the command's line:

- `line {command.line}: @lock needs a task database, and there is none yet; start with @db or a command that creates one`
- `line {command.line}: @keep-wal needs a task database, and there is none yet; start with @db or a command that creates one`

`run_command` adds the line (it knows the command): it checks that the database exists
before entering either context manager and raises the message above (corrected during
apply). Any other
`SandboxError` from them (SQLite refused, not in write-ahead-log mode) is raised as
`line {command.line}: @lock: {message}` or `line {command.line}: @keep-wal: {message}`
(corrected during apply, code review F-02).

`runner._run_one` gets the data home from `data_home`, prepares with `build_env(root, data,
scenario.env)`, builds each command's environment with `build_env(root, data,
command.env)` (parallel commands too), and after the commands, when nothing else failed,
takes `created_under_mnt` as the problem. A `SandboxError` while running is the
scenario's problem, as it is now while preparing. `explore.explore` does the same,
printing `[tq created {data}, which is under /mnt]` as its last line when
`created_under_mnt` reports it, and a `SandboxError` as `[{message}]` after the command,
going on with the next command. That includes a refused `@env` setting after a command:
the command's environment is built inside the same `try` (corrected during apply, code
review F-03), so `[a scenario may not set PATH]` follows that command and the output of
the earlier commands is kept.

Readability corrections during apply (code review F-06 to F-08):

- Each name is imported from the module that holds it, in scripts and tests alike;
  `sandbox.py` and `transcript.py` re-export nothing.
- `_spawn` makes the closed-output pipe only for `@stdout-closed`, and a timer only for
  `@signal` (`_signal_timer` returns `threading.Timer | None`).
- The `@stdin` escape pattern says in a comment why it ends in `.?` (to catch every bad
  escape, a lone trailing backslash included), and the `\xHH` form is matched by a named
  group, not by its length.

### D5 Runner modes (`qa_run.py`)

- `--list` joins the mutually exclusive modes, with the help text `list every scenario and
  its file`. It reads the scenarios and prints one line each, in file order,
  `{source}: {id} {title} [{tags joined by ", "}]`, then
  `{n} scenarios in {m} files`. It installs nothing and exits 0.
- `--explore FILE` on a file with no scenario prints to standard error
  `qa_run: no scenarios found in {FILE}; a scenario starts with a heading such as "## QA-900 Title [tag]"`
  and exits 2. It reads the file before installing `tq`, so this answer is quick
  (corrected during apply, code review F-04).
- The module docstring's Usage lists `--list`.

### D6 Records and their checks

- `tests/unit/test_qa_files.py` (test engineer): `COMMITS_EXEMPT` and its uses go, so a
  defect fixed in an archived change without a `commits:` line fails the gate. Red: D-01,
  D-02, D-03, D-07, D-08 and D-09 are reported as needing `commits`. The tests of the
  exemption itself go with it.
- The same file gains a test that every file `git ls-files` lists is covered by a rule of
  the real `qa/areas.json`: `select([path], [], areas)` must not give the reason
  `{path} is not in areas.json: running everything`. Red: `PLAN.md` and
  `openspec/spec-review-accepted.md`. Also a test that every capability folder under
  `openspec/specs/` has an entry under `capabilities`. Red: `failure-reporting` and
  `program-help`.
- The Lead then adds `- commits: 8fe0610181c4abf4ddc9dc073171f978099c99ed` (the fix commit
  of fix-database-errors) after the `fixed-in` line of D-01, D-02, D-03, D-07, D-08 and
  D-09. To `qa/areas.json` it adds `"PLAN.md": []` and
  `"openspec/spec-review-accepted.md": []`, `"openspec/specs/.gitkeep": []` and
  `"src/tq/domain/__init__.py": []` (both found by the new test) under `paths`, and `"failure-reporting":
  ["errors", "storage"]` and `"program-help": ["args"]` under `capabilities`.
- D-09 stays `fixed` with `deferred: B-20` until QA verifies it in this change's `/qa`
  run. QA then sets `verified` and removes the `deferred` line.

### D7 Mutation checks (Lead)

- M1: in `src/tq/storage/paths.py`, write `Set TQ_DATA` for `Set XDG_DATA_HOME` in the
  refusal. Expected to fail the three failure-reporting refusal scenarios and the new `list`
  end-to-end test.
- M2: in the same message, drop `{directory}`. Expected to fail the three refusal
  scenarios (the location is no longer named).
- M2b: in `src/tq/storage/paths.py`, drop the check of `directory.resolve()`. Expected to
  fail "Data location linked to a Windows mount refused".
- M2c: in `src/tq/cli/`, open the store before checking `add`'s title. Expected to fail
  "Empty title reported although the data location is on a Windows mount" (and the
  existing "Empty title reported although the database is unusable").
- M3: in `held_write_lock`, skip the sleep on exit. Expected to fail the runner test that
  a following command starts only after the lock's time.
- M4: in `kept_write_ahead_log`, skip writing the bytes back. Expected to fail the test
  that the written task is in `tq.db-wal` and not in `tq.db` alone.

### D8 Docs (Lead)

- `qa/README.md`, scenario format: the new `@db` kinds, `@data-under-mnt`, `@lock`,
  `@keep-wal`, `@signal` with the 128-plus exit status, `@env`'s position rule, the
  `@stdin` escapes, `!` and `! <BLANK>`, and the `--list` mode in the command block.
- ADR-10: the Decision reads "`$XDG_DATA_HOME/tq/` when that variable is set to an
  absolute path (a relative value is ignored, as the XDG convention says)", and a
  consequence line `2026-11-28: the absolute-path condition, which the code always had,
  is written down (B-50).`
- `.claude/rules/storage.md`: "`$XDG_DATA_HOME/<data folder>/` when that is an absolute
  path, otherwise `~/.local/share/<data folder>/`".
- `README.md` line 4: "(or `$XDG_DATA_HOME/tq/` when that is an absolute path)".
- `STRUCTURE.md`: `scripts/qa_lib/` holds the old-database builders too. The
  `tests/support/` entry no longer names them, if it does.

## Package tree

```
scripts/qa_lib/
    old_database.py   new: moved from tests/support/old_database.py
    sandbox.py        starting states, environments, the /mnt check (re-exports the names below)
    process.py        new (group 4, for the 200-line limit): run_command, held_write_lock,
                      kept_write_ahead_log, exit_status
    locations.py      new (group 4): SandboxError, database_path, shared by sandbox and process
    transcript.py     the new directives (reading a file; re-exports the names below)
    model.py          new (group 3, for the 200-line limit): ScenarioError, Command, Scenario, Pending
    directives.py     new (group 3, same reason): the @-lines, unescape_stdin, DB_KINDS, SIGNALS
    runner.py         per-command environment, the /mnt check
    explore.py        the same, unjudged
scripts/qa_run.py     --list; --explore's empty-file message
tests/support/old_database.py   removed
```

No new abstraction beyond the two context managers. Each has one caller, `run_command`,
which serves both the runner and exploration; they exist so that set-up and clean-up
read as one block.

## Test strategy

- Unit (`tests/unit/qa/`): `test_transcript.py` (every directive, the position rule of
  `@env`, the escapes, the blank-error forms, each refusal with its message),
  `test_sandbox.py` (starting states, environments, the lock and the kept log against
  real SQLite, `exit_status`, the `/mnt` data home and check) and
  `test_run_directives.py` (the directives through `run_command`, the runner and
  exploration, with a fake `tq`: signals, a time zone changing partway, `SandboxError`
  while running), both new, with `test_runner.py` unchanged (corrected during apply);
  `test_qa_run_cli.py` (`--list`, `--explore` on an empty file).
  `tests/unit/test_qa_files.py` (D6). `tests/unit/storage/test_old_database.py` (moved
  import).
- Behavior: `tests/features/failure_reporting.feature`, four scenarios (D1).
- End-to-end: the `list` refusal (D1).
- Gates: ruff (check and format, `--no-cache`), mypy strict on `src/` and `scripts/`, 100%
  branch coverage of `src/` and `scripts/`, traceability, `openspec validate --all
  --strict`.

## Task groups

| Group | Implementer | Tests (test engineer run) |
|---|---|---|
| 1 Spec move | none (passes on current code; Lead's mutations M1, M2) | run A |
| 2 Builders move | software engineer, then Lead (`pyproject.toml`) | run A |
| 3 Scenario format and modes (D3, D5) | software engineer | run A |
| 4 Running the directives (D4) | software engineer | run B, after group 3 is green |
| 5 Records (D6) and docs (D8) | Lead | run A |

Groups 2 and 3 have one implementer and need none of each other's code, so they share
one software-engineer run. Group 4's tests build commands with group 3's fields, so they
are written after group 3 is green.

## Estimate

Counted: 5 task groups; maker runs 2 test-engineer, 2 software-engineer; about 33 files
(7 scripts, 15 tests, 11 docs and records, QA's scenario files not counted); 4 scenarios
(3 added, 1 moved), 2 requirements added and 1 removed; about 8 new public functions;
reviewers: code, architecture (likely: a new module under `scripts/`), UX (`README.md`),
prompt audit (`.claude/rules/storage.md`), QA with new scenarios; no decision draft; no
risk rated high. Size: large (5 groups, more than 20 files).

Comparable: fix-lead-commands (large, tooling and scripts, 3 groups, 26 files, $17.85, 24
min), settle-add-and-due-behavior (large, 5 groups, $33.92, 67 min),
route-external-reads-through-storage (large, 6 groups, $32.98, 57 min). Range from them
$18-34, widened for the UX review and a QA run with timed scenarios (a 6-second lock):
**$20-40, 30-75 min** from G1 to G2. It replaces the plan row's $25-45, 40-100 min.

## Risks

| Risk | Likelihood / impact | Exposure | Mitigation |
|---|---|---|---|
| If the timed directives (`@lock`, `@signal`) depend on how fast the machine is, then QA scenarios fail at random and waste reruns | medium / low | low | reduce: `@lock` waits for its whole time before the next command; scenarios that use `@signal` check the result with a later command and `[exit any]` (`qa/README.md` says so); owner: QA engineer |
| If SQLite copies the log into the file while `tq` closes despite the held reader, then `@keep-wal` leaves no log, and QA tests nothing | low / low | low | reduce: a unit test against real SQLite checks that the task is in the log and not in the file alone; owner: test engineer |
| If `tq`'s refusal broke, a `@data-under-mnt` scenario could write to a Windows drive | low / medium | low | avoid: the path is directly under `/mnt` (owned by root), never `/mnt/c`, and the runner only checks it, never deletes; owner: software engineer |

None outlives the change, so the risk register gains no entry.
