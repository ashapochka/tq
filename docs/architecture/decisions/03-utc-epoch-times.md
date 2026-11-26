# ADR-03 Times are stored as UTC seconds and shown in local time
- status: accepted
- date: 2026-11-24
- origin: add-task-command

## Context

Due, creation, completion and removal moments must survive time zone and
daylight-saving changes.

## Decision

Every stored time is an integer count of whole seconds since the Unix epoch, in
UTC (`storage/epoch.py` converts both ways). Conversion to local time happens only
at the edges: when the user types a time and when a time is displayed. Inside the
domain, times are timezone-aware datetimes.

## Options considered

No alternatives were recorded.

## Consequences

- Sub-second precision is dropped.
- Days and weeks added to a due time keep the local clock time across
  daylight-saving changes (`.claude/rules/dates.md`), so that rule lives in the
  parser, not in storage.
- An unknown `TZ` silently means UTC; this is recorded as an open observation
  (B-21).
