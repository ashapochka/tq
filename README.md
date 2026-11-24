# tq

A minimalist command-line task tracker. Tasks are stored in a SQLite database
under `~/.local/share/tq/` (or `$XDG_DATA_HOME/tq/`). Keep that location on the
Linux filesystem, not under `/mnt/c`: the Windows mount has weaker file locking
and `tq` refuses to use it.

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
