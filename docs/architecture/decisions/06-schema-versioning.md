# ADR-06 The schema version lives in the database; migrations only add
- status: accepted
- date: 2026-11-24
- origin: task-priority, add-done-and-rm

## Context

The tool is installed once and upgraded in place, and the database holds the user's
real tasks.

## Decision

The schema version is `PRAGMA user_version`, set from `SCHEMA_VERSION`. Upgrades are
the numbered `_MIGRATIONS` list; each step is a tuple of statements that only adds
to the schema, and runs in the same transaction as the version bump, so an
interrupt leaves the old version and the next open retries. A database from a newer
`tq` is refused with a message and never modified.

## Options considered

No alternatives were recorded.

## Consequences

- Opening a database, even for `tq list`, can upgrade it, so experiments use a
  throwaway data directory (`CLAUDE.md`).
- A step that removes or rewrites data is not allowed by this rule; it would need
  its own decision.
- `announced_utc` was created before it was used so the notifications change needs
  no migration (add-task-command).
