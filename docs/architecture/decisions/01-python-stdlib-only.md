# ADR-01 Python with no runtime dependencies, managed with uv
- status: accepted
- date: 2026-11-24
- origin: initial exploration, add-task-command

## Context

`tq` is a small command-line task tracker that the user reviews and is not a
low-level specialist (`CLAUDE.md`). It may later run from a shell prompt hook, so
start-up time matters. The first exploration compared stacks and the user chose
Python.

## Decision

The runtime is Python, using only the standard library (`sqlite3`, `argparse`,
`datetime`). `pyproject.toml` declares no runtime dependency; development tools
(pytest, ruff, mypy) are a development-only dependency group. uv manages the
environment and the committed `uv.lock`, and `uv tool install .` installs the
finished command. uv is a development and installation tool; `tq` does not depend
on it.

## Options considered

| Option | Why not |
|---|---|
| Rust | Reviewability and speed of iteration favor Python (recorded in add-task-command) |
| Third-party CLI libraries (`typer`, `click`, `rich`) | Keep start-up near the interpreter baseline and avoid installing dependencies |
| pip with venv, instead of uv | One reproducible workflow was preferred |

## Consequences

- The schema and specs are language-neutral, so a rewrite stays possible if
  start-up time becomes a problem (add-task-command).
- Start-up was measured at about 28 ms for `tq --help` after the first version and
  about 36 to 43 ms later (on a noisier machine), with no module outside the standard library imported.
- Python 3.10 is the floor (`requires-python`), so there is no built-in TOML
  reader; project data files use JSON (`qa/areas.json`).
- `argparse` behavior comes with the choice, including accepting abbreviated
  options (`qa/DEFECTS.md`, D-06).
- 2026-11-27: the floor moved to Python 3.11, so the standard library reads TOML; the
  configuration file `src/tq/config.toml` uses it (ADR-22). Project data files of the
  tools may stay JSON.
