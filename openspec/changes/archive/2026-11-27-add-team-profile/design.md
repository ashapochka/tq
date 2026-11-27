# Design

## Context

See proposal.md and ADR-17 (proposed). Facts that shape the design:

- Five agents (60 to 93 lines) and the lifecycle skill (165 lines). The QA engineer, spec reviewer, architect and lifecycle name `tq`, its scripts and its paths. The QA engineer's `hooks:` names `scripts/claude_guard.py`, which holds `tq`'s real-data path and runner command.
- Claude Code subagent frontmatter supports `skills:`, which preloads the named skills into the agent. This was checked against the documented key list in `tests/unit/test_team_docs.py`.
- Commands must keep literal `allowed-tools` patterns, so they stay project-bound (ADR-17).
- Scripts are at 78% branch coverage (measured 2026-11-26). B-26 is not part of this change.

## Goals / Non-Goals

**Goals:**
- An agent or skill file can be copied to another OpenSpec + Claude Code project unchanged. A test proves that no declared project term remains.
- One findings format across all reviewers, so that G2 needs no conversion.
- Procedures written once, as skills.

**Non-Goals:**
- Changing what any agent judges or which tools it has.
- Changing tiers.
- Changing commands beyond pointing at the profile where useful.
- A plugin package.
- Stage 3 agents.

## Decisions

**Profile format.** `docs/team/profile.md` has `##` sections: Product, Running safely, Gates, Paths, Scripts and Test layers (no Project terms section: the terms are derived, corrected during apply). Entries are Markdown bullets with backticked values, so a test can extract paths, scripts and terms:
- "Paths" entries are `role: path` and must exist.
- "Scripts" entries are `role: command` with a script path that must exist.
- "Project terms" are derived by the test from the Product name, the command, and the script file names. A section listing them by hand would drift.

**Core text uses role words, not names.** For example: "the product's command", "the QA runner", "the candidates script for the architect", "the source folders (profile: Paths)". Each agent's first instruction becomes: read `docs/team/profile.md`, then `CLAUDE.md` and the rules.

**Skills.** These follow from ADR-17:
- each skill is one `SKILL.md`, at most about 60 lines, with `name` and `description` frontmatter and no `allowed-tools`;
- each is preloaded through the agents' `skills:` lists, and the Lead loads them by name from the lifecycle skill.

The procedures move rather than copy:
- the mutation steps leave the lifecycle skill;
- the spec rubric leaves `spec-reviewer.md`, which keeps only a pointer and its categories;
- the exploration rules leave `qa-engineer.md`;
- the ADR "how to write" goes to `architecture-decisions`, while `.claude/rules/adr.md` keeps the checked format.

Two concrete uses justify each skill:

| Skill | Uses |
|---|---|
| `findings-format` | 5 reviewers and the Lead |
| `mutation-spot-check` | code reviewer and Lead |
| `spec-writing` | Lead and spec reviewer |
| `review-checklist` | code reviewer, and the Lead when it reviews its own diff before VERIFY |
| `exploratory-testing` | QA engineer only (one use; kept as a skill so the QA agent stays generic and the procedure is reusable, corrected during apply) |
| `architecture-decisions` | architect and stack evaluator |
| `tdd-red-green` | Lead now, the builders in Stage 3 |
| `docs-sync` | Lead and code reviewer |

**Findings format** (`findings-format`):
- each finding: `F-nn | category | severity (blocker, major, minor) | confidence | where | evidence (quote) | why | proposal | mutation (optional)`;
- the class (auto-fix, backlog, escalate) is the Lead's, recorded in `acceptance.md`;
- QA defects keep their log format in `qa/DEFECTS.md`, and the report maps crash, wrong and rough to blocker, major and minor (ADR-17).

**Project-term test.**
- Terms are found as whole words, case-sensitively, in agent bodies, all frontmatter fields except `hooks:`, and skill bodies.
- The lifecycle skill counts as core. The commands are not checked.
- The test fails if the term set is empty.

**The QA hook stays** as it is: frontmatter `hooks:`, with `claude_guard.py` as an adapter script. No settings change.

**Test strategy.** The change is tooling, so only unit tests apply, in `tests/unit/test_team_docs.py`. Each checker is first tested on a sample that breaks it, then on the repository, as the existing file does. The behavior and end-to-end layers are untouched because `tq` does not change. Gates: ruff (`--no-cache`), mypy on `src/` (unchanged), pytest with the 90% branch floor, the traceability check and `openspec validate`.

**Prompt audit.** `/doctor prompt-audit` on the six agents, the lifecycle skill and the eight new skills. ADR-13 and ADR-17 require it, because agent definitions change beyond tier and skill edits count as agent edits.

**ADR:** ADR-17 (proposed), written at G1 from the `/architect decide` draft.

## Risks / Trade-offs

- [Generic prompts lose precision.] The profile supplies every concrete fact, and task 5.3 runs the generic QA engineer as a smoke test. The next retro compares finding counts and shapes before and after.
- [The project-term test is a floor.] Facts without a declared term, such as "the user is not a low-level specialist", are caught by the prompt audit, not the test.
- [A profile edit silently changes behavior.] Profile edits are listed at G2 (ADR-17).
- [Context cost.] Preloaded skills add tokens to every agent run. Skills stay short, and the ledger shows the effect per agent at the next retro.

## Migration Plan

There is no data. The agents are rewritten in place. Rollback is a revert.
