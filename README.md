# tq

A minimalist command-line task tracker. Tasks are stored in a SQLite database
under `~/.local/share/tq/` (or `$XDG_DATA_HOME/tq/`). Keep that location on the
Linux filesystem, not under `/mnt/c`: the Windows mount has weaker file locking
and `tq` refuses to use it.

## Usage

```
tq add write report                      # no quotes needed around the title
tq add call dentist --due +2h            # due in two hours
tq add stand-up --due 09:00              # due at the next 09:00
tq add review --due "2026-12-01 14:30"   # due at an exact date and time
tq add call dentist -p high              # a high priority task
tq add -p h call dentist --due +2h       # options may come before or between the title words
tq add                                   # asks "Title:" and reads the line as typed
```

**Title.** All words that are not options are joined with single spaces. The
shell still interprets some characters before `tq` sees them (`' " ; & | ( ) * ? < > $ #`
and, in an interactive bash, `!`), so a title that contains them needs quotes,
or use plain `tq add` and type the title at the prompt. A title that starts with
a dash goes after `--`: `tq add -- -5 degrees`.

**Due time (`--due`).** One of:

| Form | Meaning |
|---|---|
| `YYYY-MM-DD HH:MM` | that local date and time |
| `+30m`, `+2h`, `+1d` | that long from now (`+1d` keeps the clock time across daylight-saving changes) |
| `HH:MM` | the next time the clock shows it: today if still ahead, otherwise tomorrow |

A time that is not in the future is refused, and so is anything not in this table.

**Priority (`-p` / `--priority`).** One value: `high`, `medium` or `low`, or the
first letter (`h`, `m`, `l`), or a number (`1`, `2`, `3`, where 1 is the most
urgent), in any letter case. The default is medium. The confirmation shows the
priority only when it is not medium: `added #4  call dentist  [high]`.

Priority is not written inline in the title (such as `!!` or `#1`) because an
interactive shell would act on those characters first: `!` triggers history
expansion and `#` starts a comment, so `tq` would never see them. Counted
flags such as `-pp` are not supported either.

**Data.** Tasks are kept in `tq.db` inside the data directory. The database
carries a schema version; an older database is upgraded in place the first time
the new `tq` opens it (version 2 added the priority column, and earlier tasks
become medium priority). A database made by a newer `tq` is refused, never
modified.

## Development

The project uses [uv](https://docs.astral.sh/uv/). Every check below is a hard
gate: all of them must pass before a change is considered done.

| What | Command |
|---|---|
| Install dependencies | `uv sync` |
| Lint | `uv run ruff check` |
| Formatting | `uv run ruff format --check` |
| Types | `uv run mypy` |
| All tests, with coverage (fails under 90%) | `uv run pytest --cov` |
| One layer of tests | `uv run pytest -m unit`, `-m behavior` or `-m e2e` |
| Spec-to-test traceability | `uv run python scripts/check_traceability.py` |
| Install the command on your PATH | `uv tool install .` |

Tests come in three layers, chosen by folder:

- `tests/unit/` (marker `unit`): one piece in isolation.
- `tests/features/` (marker `behavior`): Gherkin scenarios, one per scenario in
  the OpenSpec specs, run in-process with a controlled clock.
- `tests/e2e/` (marker `e2e`): the installed `tq` command run as a real
  subprocess. These tests need `uv tool install` to work, so they run slower.

Work is specified with [OpenSpec](https://github.com/Fission-AI/OpenSpec) under
`openspec/`. The scenarios in a spec are the contract: each has a Gherkin
scenario of the same name, and the traceability check fails if one is missing.
Tests are written, and seen failing, before the code that makes them pass.

## Architecture

The code is split by concern into four layers. Dependencies point inward only:
`cli` -> `service` -> `domain`, with `service` also using `storage`, and
`storage` using `domain`.

```
src/tq/
  __init__.py          COMMAND_NAME, the one place the name "tq" lives
  cli.py               PRESENTATION: arguments, the "Title:" prompt, printing, exit codes
  service.py           APPLICATION: TaskService (one method per user action), open_task_service()
  domain/              DOMAIN: rules that stay true whatever the storage or screen
    __init__.py          package marker
    task.py              Task (frozen value object) and validate_title()
    priority.py          Priority (high=1, medium=2, low=3) and parse_priority()
    due.py               parse_due(): pure function from text and "now" to a UTC moment
    errors.py            TqError and its subclasses; every user-facing error derives from it
  storage/             PERSISTENCE: everything that touches the disk
    __init__.py          package marker
    paths.py             data_directory(), database_path(); refuses /mnt/ locations
    task_store.py        TaskStore: owns the SQLite connection; add() writes one task
```

Dependency rules (checked by `tests/unit/test_architecture.py`):

- `domain` uses the standard library only and does no I/O: no `print`,
  `input`, `sys`, `os` or `sqlite3`.
- `storage` imports `domain` and may use `sqlite3`, `os` and `pathlib`. It
  never imports `service` or `cli`.
- `service` imports `domain` and `storage`. It does not import `cli`,
  `argparse` or `sys`.
- `cli` is the only place that reads arguments or stdin, prints, or exits. It
  imports `service` and `domain` (for the `Task` type, the error classes and the
  accepted-forms help text), never `sqlite3` or `tq.storage`.

Where state lives: objects hold state (`TaskStore` owns the connection,
`TaskService` holds its store, `Task` is a frozen value). Transformations are
plain functions (`parse_due`, `validate_title`).

Guardrails against over-abstraction: no abstract base class, `Protocol`,
factory or registry until two concrete uses exist; no single-method stateless
classes; no inheritance to share code; modules stay under about 200 lines and
functions under about 25.

Every public module, class, function and method has a Google-style docstring
stating its purpose, arguments, return value, errors raised and anything the
caller must guarantee.
