# ADR-10 The data directory follows XDG and refuses /mnt
- status: accepted
- date: 2026-11-24
- origin: add-task-command

## Context

`tq` runs mainly under WSL, where `/mnt/c` goes through a network-style bridge with
weaker locking and fsync behavior, a known source of SQLite corruption.

## Decision

The data directory is `$XDG_DATA_HOME/tq/` when that variable is set, otherwise
`~/.local/share/tq/`. A resolved location under `/mnt` is refused with a message,
and nothing is created there. The tool never moves or migrates the file.

## Options considered

No alternatives were recorded.

## Consequences

- Tests and experiments redirect the data with `XDG_DATA_HOME`, which is also how
  the real database is protected (`CLAUDE.md`).
- The QA runner cannot yet set up a data path under `/mnt` to test the refusal
  (B-20).
- 2026-11-27: the folder name `tq` and the file name `tq.db` are configured values
  (`src/tq/config.toml`), and `XDG_DATA_HOME` is read through `storage.environment`
  (ADR-22).
