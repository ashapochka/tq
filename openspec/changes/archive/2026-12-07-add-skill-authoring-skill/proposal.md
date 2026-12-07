# Proposal

## Why

The team improves itself by editing skills and agents (ADR-30), but no skill tells the
writer how to write one to the standard. `prompt-audit` only checks an edit afterwards.
B-144 asks for a core skill that says how to write a skill, an agent file or a command file,
evals first; the user ranked it first at research-team-skills' G2. The method comes from the
research of that change (`openspec/changes/archive/2026-12-07-research-team-skills/research.md`,
Area A) and from Anthropic's skill-creator and plugin-dev (skill-development,
agent-development, command-development).

## What Changes

- **A new core skill, `skill-authoring`** (`.claude/skills/skill-authoring/SKILL.md`, under
  200 lines). It says how to write a skill (frontmatter, size, reference files, no project
  fact in a core skill), an agent file (name, description, fewest tools, model and effort
  from the roster's tiers, skills, a body with inputs, lane, report format and work record),
  a command file (description, argument-hint, allowed-tools, a body of directives with
  `$ARGUMENTS`), and how to write the text itself. It requires evals first for a new or
  rewritten skill, agent or command file: 3 realistic prompts run by subagents with and
  without it (or old against new), only assertions that tell the two apart, results in the
  change folder as `evals.md`. A small edit skips the evals. There is no eval suite or runner.
- **About 8 short verbatim quotes** from the two sources, each marked with its source's
  short name, with the licence files in the skill's folder: `LICENSE.txt` (the Apache-2.0
  text, "Copyright 2026 Anthropic, PBC.", as in skill-creator's folder) and `NOTICE.md` (each
  source's URL, fetched 2026-12-07, the passages quoted, and that they are excerpts placed
  among the team's own text, as Apache-2.0 section 4(b) asks of modified files). Both sources
  are Apache-2.0: plugin-dev's LICENSE file is the Apache License 2.0; research.md said MIT,
  and this proposal corrects it.
- **Loaders** (every agent that edits team files, the user's interview choice): the Lead
  through a pointer in `change-lifecycle` (Starting a change); the prompt-auditor lists the
  skill in its `skills:` frontmatter and judges a new or rewritten file against it; the
  drafter reads it by path only when its brief asks for the text of a skill, agent or command
  file, so its other runs do not grow (the roster's by-path form, ADR-21). The makers write no
  team instruction files and do not load it.
- **A self-eval**: this change runs the method on the new skill itself (3 prompts: a new
  skill, a new agent, a new command), results in `evals.md`.
- **Records tests**: four unit tests pin the wiring and the licence files (a fifth, added at
  review, refuses the literal arguments placeholder in a skill: design, Test strategy).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` and its specs do not change (`skip_specs: true`).

## Impact

- Backlog: B-144
- Tests (test engineer): `tests/records/unit/test_team_docs.py`.
- Lead: `.claude/skills/skill-authoring/SKILL.md`, `LICENSE.txt` and `NOTICE.md` in that
  folder; `evals.md` in the change folder; `.claude/agents/prompt-auditor.md`,
  `.claude/agents/drafter.md`; `docs/team/roster.md` (Skills table);
  `.claude/skills/change-lifecycle/SKILL.md` (Starting a change); `STRUCTURE.md` (the
  `.claude/skills/` entry).
- Not changed: the product, its specs, the scripts, the gate command, the package tree.
  The standard's size and description checks are B-147 (check-skill-standard), not this
  change. No ADR: the rules live in the skill, and the evals-first rule is the user's
  interview choice.

## Assumptions

- "Every agent that edits team files" means the Lead, the prompt-auditor and the drafter,
  as listed under What Changes.
- The skill's descriptions keep the team's form (what, then "Use when ..."), as research.md's
  Comparison decided.
- An edited agent file takes effect from the next session (L-37), so the edited drafter and
  prompt-auditor may run their old text in this session; said at G2.
