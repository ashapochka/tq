# Proposal

## Why

Deferred work has nowhere to live. Decisions, spec debt, features, tooling follow-ups and one data fix are scattered across end-of-turn summaries, earlier messages and the "follow-up" lines of archived tasks, with no trigger for when to act and no moment when they are reviewed, so they pile up and some are forgotten. Draft OpenSpec changes are not an option: a proposal-only change makes `openspec validate --all --strict`, one of our gates, fail (checked in a scratch copy).

## What Changes

- Add `BACKLOG.md` at the repository root, a short list of open items. Each has an ID (`B-nn`), a kind, a **trigger** (when to act), an origin, a reason and a date. Closed items move to a Done section with the change that finished them, or the reason they were dropped.
- Seed it with the 13 items open today (listed in design.md).
- Add a unit test, `tests/unit/test_backlog.py`, that enforces the format (unique IDs, required fields, valid kinds and dates, a real trigger on every open item, Done entries that point at an archived change or give a reason) and that every `TODO` comment in code is written `TODO(B-nn)` and names an open item.
- Capture and review hooks, each stated once where it fires:
  - archive: `openspec/config.yaml` archive guidance asks for debt or deferrals the change created to be added, and for completed items to be closed;
  - propose: `openspec/config.yaml` gets a rule for the proposal artifact to check the backlog for items whose trigger matches;
  - spec review: `.claude/commands/spec-review.md` turns findings the user declines or defers into backlog items;
  - "later": a `CLAUDE.md` line says that anything the user postpones is added with a trigger before the end of the turn, and its ID is reported;
  - code: `.claude/rules/architecture.md` says `TODO`s must carry an ID.
- Out of scope: a listing script (only if the file passes about 20 items), automatic pruning by age (a review practice, see design.md), an external tracker (there is no remote), any change to `src/` or the specs.

## Capabilities

### New Capabilities
<!-- None: tooling and documentation only. The change sets skip_specs: true. -->

### Modified Capabilities
<!-- None. -->

## Impact

- New files: `BACKLOG.md`, `tests/unit/test_backlog.py`.
- Edited: `CLAUDE.md` (a few lines), `openspec/config.yaml` (one `proposal` rule, one `archive` guidance line), `.claude/commands/spec-review.md`, `.claude/rules/architecture.md`.
- No product code, no dependencies, no database change.
