# Design

## Context

See proposal.md for motivation. Facts about the project currently live in three places: `openspec/config.yaml` (`context`, about 624 tokens, injected only by OpenSpec commands), the README (usage, gates, architecture tree), and the specs (observable behavior). Claude Code documentation says: root `CLAUDE.md` loads every session and survives `/compact`; `.claude/rules/*.md` with `paths:` frontmatter load when matching files are read or edited; files are concatenated, and contradictions may be resolved arbitrarily; target under 200 lines; it is context, not enforcement.

## Goals / Non-Goals

**Goals:**
- Every session, subagent and ordinary edit sees the conventions that apply to it.
- One home per fact, so nothing contradicts.
- Capture the lessons learned so far where a new session will see them.
- Turn the repeated manual README-tree check into a test.

**Non-Goals:**
- Settings, hooks, permission rules (for example asking before `tq add`): a separate decision.
- Any change to specs, `src/`, dependencies or behavior.
- Importing the README with `@path`: imports cost the same context as pasting.

## Decisions

**Where each fact lives.** Decision test, in order: observable behavior goes to a spec; needed on every task goes to `CLAUDE.md`; needed only for some files goes to a path rule; the reason for a choice goes to design/archive; anything a tool can check goes to a test, lint rule or hook, with prose only for the why. Nothing needs to move out of the specs: they contain no implementation detail.

**Layout.**

```
CLAUDE.md                          ~50 lines, every session
.claude/rules/architecture.md      paths: src/tq/**              layers, SOLID, docstrings, size limits, type: ignore reasons
.claude/rules/testing.md           paths: tests/**               three layers, contract-first, red-for-the-right-reason, hermetic TZ/XDG, table widths
.claude/rules/storage.md           paths: src/tq/storage/**      WAL, BEGIN IMMEDIATE, AUTOINCREMENT, migrations, /mnt refusal
.claude/rules/dates.md             paths: src/tq/domain/due/**   pure parse_due, UTC, ambiguity refused, 09:00 default
.claude/rules/openspec.md          paths: openspec/**            MODIFIED keeps all scenarios, unique scenario names, traceability
openspec/config.yaml               context trimmed to pointers; rules and operations kept
README.md                          unchanged except one pointer line; remains the single copy of the tree
```

Rejected: one large `CLAUDE.md` (loads everything every time, over the size target); keeping `config.yaml` context as is (invisible outside OpenSpec commands, and a second copy that can drift); duplicating the tree into rules (drift).

**`config.yaml`.** The `context` block is replaced by a few lines that state the stack in one sentence and point to `CLAUDE.md`. `rules` (per artifact) and `operations` stay: OpenSpec injects them exactly when an artifact is written. The apply guidance that duplicates a rule is kept only where it is operation-specific.

**Safety rule.** `CLAUDE.md` states that the real database `~/.local/share/tq/tq.db` holds the user's data: never run `tq add` or write there unless asked; experiments use `XDG_DATA_HOME=$(mktemp -d)`. This is advisory only; enforcement is deferred to the permissions decision.

**Lessons recorded:** use `--no-cache` for ruff gates (stale cache hid an import-order failure); tests must not depend on the machine zone (fixtures pin TZ and XDG); a MODIFIED requirement cannot drop or rename a scenario; scenarios that only assert absence must be made red for the right reason with a positive line; derive expected table padding from column widths; no `type: ignore` without a written reason.

**README-tree test.** `tests/unit/test_readme_tree.py` parses the fenced tree under "Architecture" in `README.md` and compares the set of module paths with the `.py` files under `src/tq/`. It lists missing and extra paths in the failure message. It uses a strict parser: a path is a first token ending in `.py` or `/` at the indentation of its tree level; wrapped description lines are ignored. Standard library only, no new dependency, in the unit layer. Its behavior is covered by small tests of the parser on inline samples, so the checker itself cannot silently check nothing (same guard as `test_every_layer_has_source_files`).

**Quality gates.** The new test falls under the existing tools: ruff check and format, mypy strict (tests are type-checked as the project configures), pytest with branch coverage and the 90% floor (`src/` only, unaffected). No new abstraction is introduced. The test is a function plus a helper, no class.

**Verification of the docs.** Rules are checked by reading, and by a `/doctor prompt-audit` run on the result (Claude Code 2.1.283 or newer; 2.1.331 installed). Each file stays under 200 lines; `CLAUDE.md` targets about 50.

## Risks / Trade-offs

- [Drift between `CLAUDE.md`, rules and README] → one home per fact; `CLAUDE.md` points to the README tree instead of copying it; the tree test catches the one duplicated structure.
- [Path rules may not load when only Grep or Glob touches a file; the docs do not say] → keep the essential, always-needed items in `CLAUDE.md`; rules hold file-specific detail only.
- [`CLAUDE.md` growing back] → size target, and periodic `/doctor prompt-audit`.
- [Instructions are not enforcement] → the real-database rule remains advisory until the permissions decision is made.
- [Trimming `config.yaml` removes context from OpenSpec commands] → the pointer lines name `CLAUDE.md`; verified by running `openspec instructions` and reading the result.
