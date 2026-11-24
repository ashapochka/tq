# Proposal

## Why

A new Claude Code session starts blind: no `CLAUDE.md` or rules exist, so the project's conventions (layering, test-first workflow, gate commands) live only in `openspec/config.yaml`, which is seen only during OpenSpec commands. Ordinary edits, bug fixes and subagents never see them. Several mistakes were already paid for once (stale ruff cache, vacuous scenarios, writing to the real database) and are recorded nowhere durable.

## What Changes

- Add a root `CLAUDE.md` (about 50 lines, loaded every session): what the project is, gate commands (with `--no-cache`), workflow, a safety rule for the real database, a few lessons, pointers to the rules.
- Add five path-scoped rules in `.claude/rules/`: `architecture.md` (`src/tq/**`), `testing.md` (`tests/**`), `storage.md` (`src/tq/storage/**`), `dates.md` (`src/tq/domain/due/**`), `openspec.md` (`openspec/**`).
- Trim the `context` block of `openspec/config.yaml` to a few pointer lines; keep the per-artifact `rules` and the apply/archive guidance, which OpenSpec injects at the right moment.
- Add a unit test that checks the README architecture tree against `src/`, replacing the manual checks done so far.
- Each fact gets exactly one home; the README stays the single copy of the tree.
- Out of scope: settings, hooks, permission rules (a separate decision), any product behavior, any spec change.

## Where your code-structure rules go

The rules you set (layering, separation of concerns, functional decomposition, objects for state, SOLID without over-abstraction, docstrings, readable package structure) currently sit in the `context` block of `openspec/config.yaml`. They move as follows, each to one home:

| Rule today | New home | Loads |
|---|---|---|
| Layers (cli, service, domain, storage), inward-only dependencies, who may print, read args or touch the disk | `.claude/rules/architecture.md` | when Claude reads or edits `src/tq/**` |
| Functions for transformations, objects where state needs protecting, frozen value objects | `architecture.md` | same |
| SOLID "in a small way": one reason to change per module, dependencies passed through constructors, no inheritance for code reuse | `architecture.md` | same |
| No over-abstraction: no ABC, Protocol, factory or registry until two uses exist; no single-method stateless classes; modules about 200 lines or less, functions about 25 or less | `architecture.md` | same |
| Google-style docstrings on every public item; comments explain why, never what | `architecture.md` | same |
| Readable package tree, module names that state layer and job, README "Architecture" section kept in step with the code | `architecture.md` states the rule; README keeps the tree; the new unit test enforces they match | same |
| "Reviewer is not a specialist, prefer plain readable code" | `CLAUDE.md` (applies to every task) | every session |
| Lint gates with no unexplained suppressions | `CLAUDE.md` lists the commands; `architecture.md` states the `type: ignore` reason rule | every session / `src/tq/**` |
| Test-first, three test layers, contract-first | `.claude/rules/testing.md` (and `CLAUDE.md` one-line workflow) | when touching `tests/**` / every session |
| "Design must show the tree, layers and justify new abstractions" | stays in `config.yaml` `rules.design`, where OpenSpec injects it while a design is written | only when writing a design artifact |
| "Put code in the layer it belongs to; raise a forbidden import instead of adding it" | stays in `config.yaml` `operations.apply` | only during apply |

Enforcement stays where it is: layering is checked by `tests/unit/test_architecture.py`, formatting, types and docstrings by ruff and mypy. The rule files carry the reason and the judgment calls a tool cannot check (SOLID, over-abstraction, readability); they do not repeat what a tool already enforces beyond one line naming it.

## Capabilities

### New Capabilities
<!-- None: tooling and documentation only. -->

### Modified Capabilities
<!-- None: no spec-level behavior changes. The change sets skip_specs: true. -->

## Impact

- New files: `CLAUDE.md`, `.claude/rules/*.md` (5), one unit test file.
- Edited: `openspec/config.yaml` (`context` only), possibly one README line pointing to `CLAUDE.md`.
- No change to `src/`, specs, dependencies, or the database.
