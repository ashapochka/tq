# Design

## Context

Greenfield project: no code and no existing specs. Primary environment is WSL (Linux userland on a Windows host). See proposal.md for motivation. Constraints that shape the approach:

- CLI first and minimalistic.
- Stored data must be structured and protected from easy corruption.
- A later change will add terminal notifications through a shell prompt hook and a foreground `tq watch`. The hook runs on every prompt, so process startup time matters.
- The user is not a Rust developer and wants to be able to read and review the code, so the implementation is Python.

## Goals / Non-Goals

**Goals:**
- A small, readable Python codebase using only the standard library.
- Fast startup: no heavy imports on the `add` path.
- A storage layer that later features (list, done, notifications) can build on without a schema rewrite.

**Non-Goals:**
- Notifications, listing, completing or deleting tasks.
- Free-text date parsing.
- Multi-user or networked storage.

## Decisions

### Python with stdlib only (`sqlite3`, `argparse`, `datetime`)
Chosen over Rust for reviewability and speed of iteration. Chosen over third-party CLI libraries (`typer`, `click`, `rich`) to keep startup near the interpreter baseline and to avoid dependency installs. The schema and the spec are language-neutral, so a rewrite stays possible if startup time becomes a problem. "Stdlib only" applies to runtime: `pytest` is a development-only dependency (a `dev` dependency group) used for tests and is never imported by `tq` itself.

### uv for environment and dependency management
uv manages the virtual environment, the lockfile (`uv.lock`, committed) and the dev dependency group, and installs the finished tool with `uv tool install .`, which puts `tq` on the PATH in its own isolated environment. Chosen over pip plus venv for a single reproducible workflow. It is a development and installation tool only: `tq` has no runtime dependency on it. One thing to watch for the later prompt hook: a `uv tool` install runs `tq` through a small launcher script, so startup time should be measured through that installed command, not through `uv run`, which adds its own overhead.

### SQLite in WAL mode, one file at `~/.local/share/tq/tq.db`
Transactions give atomic writes, so a crash leaves a whole task or none. The path follows `XDG_DATA_HOME` when set. The file must be on the Linux filesystem: `/mnt/c` goes through a network-style bridge with weaker locking and fsync behavior, which is a known source of SQLite corruption. The tool does not move or migrate the file, and it refuses to start if the resolved data directory is under `/mnt/`, with a message explaining why. Alternative considered: JSONL files with write-then-rename. Rejected because it needs hand-built locking and gives weak queries.

Connection settings: `journal_mode=WAL`, `synchronous=FULL` (durability over speed, since the write rate is tiny), and a `busy_timeout` of a few seconds so two terminals writing at once wait instead of failing.

### Schema
```
tasks(
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  title         TEXT    NOT NULL CHECK (length(trim(title)) > 0),
  due_utc       INTEGER NULL,      -- Unix epoch seconds, UTC
  created_utc   INTEGER NOT NULL,
  announced_utc INTEGER NULL       -- reserved for the later notification change
)
PRAGMA user_version = 1
```
`AUTOINCREMENT` is deliberate: plain `INTEGER PRIMARY KEY` can reuse the ID of the most recently deleted row, which would break the "never reused" requirement once delete exists. Epoch integers avoid time zone and daylight-saving ambiguity; conversion to local time happens only at the input and display edges. `announced_utc` is created now, unused, so the notification change does not need a migration. `user_version` gives later changes a migration hook. The `CHECK` constraint means the database itself rejects an empty title even if a code path forgets to.

### Architecture: layers, packages and dependency rules
The code is split by concern into four layers. Each is a module or package whose name says what it is for, and dependencies point in one direction only: from the outside in.

```
src/tq/
  __init__.py          COMMAND_NAME constant (the one place the name "tq" lives)
  cli.py               PRESENTATION: argument parsing, the "Title:" prompt, printing, exit codes
  service.py           APPLICATION: TaskService, one method per user action (add_task)
  domain/              DOMAIN: rules that would stay true if the storage or the CLI changed
    task.py              Task (frozen value object), validate_title()
    due.py               parse_due(): pure function from text and "now" to a UTC moment
    errors.py            TqError and its subclasses; every user-facing error derives from it
  storage/             PERSISTENCE: everything that touches the disk
    paths.py             where the data directory is, and the /mnt/ refusal
    task_store.py        TaskStore: owns the SQLite connection; add() writes one task
```

Dependency rules (checked automatically, see below):
- `domain` imports the standard library only, and does no I/O: no `print`, `input`, `sys`, `os`, or `sqlite3`. It can be tested with plain values.
- `storage` imports `domain` and may use `sqlite3`, `os` and `pathlib`. It never prints or parses user text.
- `service` imports `domain` and `storage`. It contains the sequence of steps for a user action (validate the title, parse the due time, store the task) and nothing about how the command line or the database work.
- `cli` imports `service` and `domain` (the `Task` type, the error classes and the accepted-forms help text). It is the only place that reads arguments or stdin, prints, or calls `sys.exit`, and it turns any `TqError` into one stderr line and a non-zero exit code. It never imports `sqlite3` or `tq.storage`.

Where things live, in one rule each: state is held by objects, steps are functions.
- **Objects hold state and behavior together** where there is state to protect: `TaskStore` owns the database connection and its settings, and `TaskService` holds the store it was given. `Task` is a frozen dataclass: a value that cannot be changed after creation.
- **Functions do pure transformations**: `parse_due` and `validate_title` have no state and no side effects, take everything as parameters (including `now`), and are the easiest code to test and to read.

How the SOLID principles apply here, kept deliberately small:
- **Single responsibility:** each module above has one reason to change (the rules, the disk, the sequence of steps, or the screen).
- **Open/closed:** a new command (list, done) adds a `TaskService` method, a `TaskStore` method and a `cli` subcommand. It does not edit the existing `add` path.
- **Liskov and interface segregation:** there is no inheritance, so nothing to substitute wrongly. Each class exposes only the few methods its caller needs.
- **Dependency inversion:** `TaskService` receives its `TaskStore` through its constructor instead of creating one, so tests can pass a store on a temporary database. We do **not** add an abstract `Repository` interface now: there is one implementation, and Python's structural typing lets us add a `Protocol` later, in a small change, the day a second implementation or a test double truly needs one.

Guardrails against over-abstraction (also enforced in review):
- No abstract base class, `Protocol`, factory, registry or plugin mechanism until two concrete uses exist.
- No class with a single method and no state. Use a function.
- No inheritance to share code. Use composition or a plain function.
- A module stays roughly under 200 lines and a function under 25; cyclomatic complexity is capped (ruff `C901`, max 8).
- The reader test: from the tree above, a newcomer can say which file to open for "how is a due time parsed" or "where is the database set up" without searching.

### Interface documentation
Every public module, class, function and method has a docstring that states its purpose, its parameters, what it returns, what it raises, and any rule the caller relies on (for example, "`now` must be timezone-aware", "raises `DueTimeError` when the time is not in the future"). The format is Google style. Inline comments are reserved for explaining *why* something non-obvious is done, never *what* the next line does. Ruff's `D` (pydocstyle) rules fail the lint gate on a missing docstring in `src/`. The README's "Architecture" section carries the tree and dependency rules above, so the structure is documented where a newcomer will look first.

The CLI name `tq` is a single constant, `tq.COMMAND_NAME`, used for the entry point name and for user-facing messages. The `cli.main(argv, stdin, now)` function is the one test seam described under Test layers.

### Argument handling
`add` takes a variadic `title` positional plus `--due`. Title words are joined with single spaces. With no words, the CLI reads one line with `input("Title: ")`, which bypasses shell parsing. A title is trimmed. If it is empty, the command exits non-zero before touching the database.

### Due parsing rules
Evaluated in this order: relative `^\+(\d+)([mhd])$` with n ≥ 1, then time-only `^\d{2}:\d{2}$` (two-digit hour, as the spec's `HH:MM` says), then `^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$`. Anything else is an error listing the accepted forms. Time-only picks today if the result is strictly after `now`, otherwise tomorrow. Because "next occurrence" is not a past time, it is not an error. Absolute and relative results at or before `now` are errors. `+0m` fails the relative pattern's n ≥ 1 rule and is reported as a past-or-now time. Local time conversion uses the system time zone through `datetime.astimezone()`. For time-only and absolute inputs, a wall-clock time that does not exist (spring-forward gap) or is ambiguous (fall-back) is resolved with Python's default `fold=0` behavior; this is noted as a known edge, not special-cased.

### Contract-first, test-first development
The spec scenarios are the contract. Before any implementation, every `#### Scenario:` in `specs/task-capture/spec.md` is written as an executable Gherkin scenario with the same name, and all of them are seen failing. A traceability check (`scripts/check_traceability.py`) fails if any spec scenario has no Gherkin scenario of the same name, so the contract and the tests cannot drift apart. For each unit of implementation, its unit tests are written and seen failing first. If a test and the spec disagree, the spec is the authority; changing a scenario to make a test pass is not allowed without raising it with the user.

### Test layers
- **Unit** (`tests/unit/`, pytest): the `domain`, `storage`, `service` and `cli` pieces in isolation, with a fixed `now` and a temporary database, plus the architecture test. Includes the multi-process concurrency and kill-mid-write tests for storage, because those are the corruption guarantees.
- **Behavior** (`tests/features/`, Gherkin through `pytest-bdd`): one scenario per spec scenario, run in-process through `cli.main(argv, stdin, now)` so the clock is injected and time-dependent scenarios (such as "the local time is 08:00") are deterministic. `main` taking `argv`, `stdin` and `now` as parameters is the only test seam added to production code. There is no environment-variable or flag for faking time.
- **End-to-end** (`tests/e2e/`, pytest): the real `tq` installed with `uv tool install .`, run as a subprocess with a real clock and a temporary `XDG_DATA_HOME`. It checks what the other layers cannot: packaging, the entry point, real stdin and stderr, exit statuses, and real concurrent and interrupted processes. Deterministic time cases stay in the behavior layer, so end-to-end time inputs are built relative to the current time.

### Linting, typing and coverage
- **ruff** for linting and formatting (`ruff check`, `ruff format --check`), with rule families `E, F, I, B, UP, SIM, C4, PT, N, RUF`, plus `D` (docstrings, Google style, applied to `src/` only) and `C901` (complexity, max 8). One fast tool replaces flake8, isort and black, which keeps the setup small.
- **Architecture test** (`tests/unit/test_architecture.py`): reads the imports of every module under `src/tq` with the standard `ast` module and fails if a dependency rule from the Architecture section is broken, for example `domain` importing `sqlite3` or `cli` importing `tq.storage`. This keeps the layering true as the code grows, with no extra dependency.
- **mypy --strict** on `src/`, because the due-time and storage code is where wrong types turn into wrong times.
- **Coverage** with `pytest-cov`, branch coverage on `src/tq`, failing under 90% overall, with higher targets for the logic-heavy modules: 100% for `domain/due.py` and 95% for `storage/task_store.py`. Coverage is measured on the unit and behavior layers; the end-to-end subprocess runs are not counted. The percentage is a floor, not the goal: the traceability check and the layer split are what guarantee the behavior is tested.
- All of these are hard gates. A suppression comment (`# noqa`, `# type: ignore`) needs a written reason beside it.

### Measured startup
Measured on 2026-11-24 under WSL, through the command installed with `uv tool install` (not `uv run`), Python 3.13, 40 runs each, milliseconds as median / best / 90th percentile:

| What | ms |
|---|---|
| `python -c pass` (interpreter baseline) | 7.6 / 7.3 / 9.0 |
| `tq --help` | 28.0 / 26.6 / 29.4 |
| `tq add "..." --due +1h` (includes the database write) | 27.6 / 26.4 / 29.6 |

`python -X importtime` shows that importing `tq` costs about 14 ms in total, mostly the standard library's `argparse` (4 ms) and `re` (3 ms), and imports no module outside the standard library. The only third-party name that appears, `sitecustomize`, comes from this machine's Python installation, not from `tq`. So `tq add` costs roughly 20 ms more than an empty Python process, which is acceptable for the later prompt hook; a check that only reads the database can skip `argparse` if it ever needs to be faster.

### Implementation notes (what was built, where it refined this design)
- **Time and zones:** `parse_due` returns a UTC `datetime`; `Task.due` and `Task.created` are timezone-aware datetimes, and storage converts them to epoch seconds. Offsets in minutes and hours count elapsed time; `+Nd` keeps the local wall-clock time, so it stays correct across a daylight-saving change.
- **Composition:** `cli` may not import `storage`, so `service.open_task_service()` builds the real `TaskStore` on the default database path. `TaskStore(db_path)` takes the path, which lets tests use a temporary file.
- **Transactions:** the connection runs with `isolation_level=None` and every write uses an explicit `BEGIN IMMEDIATE` ... `COMMIT` through one private `_transaction` context manager (used by `add` and by schema creation), with rollback on any exception including Ctrl-C.
- **First-run race:** SQLite can refuse the switch to WAL mode at once with "database is locked" when several new processes open a new file together, ignoring the busy timeout. `TaskStore` retries that switch for as long as a write may wait. This was found by the end-to-end test (20 failures in 240 concurrent first runs) and is covered by deterministic and multi-process tests. A store that fails to open also closes its connection.
- **Command line:** `cli.main` dispatches on the first word by hand and parses the options of `add` with `parse_intermixed_args`, which is what lets options sit between title words (`tq add call --due +2h dentist`); argparse subparsers do not support that. `--` ends the options.
- **Confirmation line:** `added #<id>  <title>` followed by `  (due YYYY-MM-DD HH:MM)` in local time when there is a due time.
- **Crash test:** a temporary SQLite trigger on the child's own connection pauses it between INSERT and COMMIT, and the parent kills it with SIGKILL. With a single INSERT, SQLite's own atomicity already guarantees the outcome; the explicit transaction is there for the lock-first behavior and for the multi-statement writes that later changes will add.

## Risks / Trade-offs

- [Python startup of roughly 30–60 ms may feel slow in a prompt hook] → Keep imports minimal; the notification change can run the check in the background or reconsider the language.
- [User puts the data path under `/mnt/c` through `XDG_DATA_HOME`] → The startup check refuses `/mnt/` paths and explains why.
- [WSL clock drift after Windows sleep] → Not an issue for `add` itself, since it uses the current clock once. It is flagged for the notification change.
- [Spring-forward/fall-back edge cases for local times] → Accepted for now and documented. The stored UTC value is always unambiguous.
- [`synchronous=FULL` is slower per write] → Negligible at one insert per command.
