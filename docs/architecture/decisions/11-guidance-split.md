# ADR-11 Project guidance is split between CLAUDE.md and path-scoped rules
- status: accepted
- date: 2026-11-24
- origin: add-claude-project-guidance

## Context

Claude Code sessions need the project's conventions, but a large file loads
everything every time and copies of a fact drift apart.

## Decision

A fact has one home, chosen in this order: observable behavior goes to a spec;
what every task needs goes to `CLAUDE.md`; what only some files need goes to a
path-scoped rule in `.claude/rules/`; the reason for a choice goes to a design or an
ADR; anything a tool can check goes to a test, lint rule or hook, with prose only for
the why. `openspec/config.yaml` keeps a short context and the per-artifact rules.
The README holds the single copy of the package tree.

## Options considered

| Option | Why not |
|---|---|
| One large `CLAUDE.md` | Loads everything every time and passes the size target |
| Keeping the full context in `openspec/config.yaml` | Invisible outside OpenSpec commands and a second copy that can drift |
| Copying the tree into the rule files | Drift; the README tree has a test |

## Consequences

- The rule files cite their decisions as `(ADR-nn)` once the decisions exist.
- The guidance files are checked with the prompt audit (`/doctor prompt-audit`),
  and a unit test keeps the README tree equal to the source files.
