# Proposal

## Why

Stage 2 of the agent team (B-27, staged plan approved on 2026-11-26). The five agents and the lifecycle skill still carry this project inside them. The QA engineer is "the QA engineer for `tq`" and runs `scripts/qa_run.py`; the architect reads `src/tq/`; the lifecycle skill names `tq`'s scripts and paths. So the team cannot be lifted into another project without rewriting every file. The procedures the agents follow, such as how to review a diff, how to write a scenario that can fail, or how to run a mutation, are repeated inside agent prompts or exist only in this conversation, and cannot be shared between roles. Each agent also reports findings in its own shape, which the Lead converts by hand at every G2.

## What Changes

- **A project profile**, `docs/team/profile.md`: the one file that holds the project facts the team needs. It has fixed sections:
  - the product (name, command, one-line description);
  - how to run it safely, including the throwaway data directory and the real-database warning;
  - the gate commands;
  - where things live: specs, changes, backlog, ADRs, drivers, health log, QA folder, team folder, and the source and test locations, which the QA engineer must not read (ADR-12);
  - the product's helper scripts per role (team tooling such as `agent_costs.py` is part of the core, not the profile);
  - the test layers.

  A test checks that the sections exist and that every path and script it names exists.
- **A reusable core and a project adapter.**
  - The **core** is the agents and the skills. They name no project facts and read the profile instead.
  - The **adapter** is the profile, the slash commands (whose `allowed-tools` must name exact scripts), `CLAUDE.md`, `.claude/rules/`, the OpenSpec specs, the product scripts and the hook scripts. An agent's `hooks:` command is the one place core text may name an adapter script.
  - A test keeps the core free of project terms taken from the profile's sections: the product name, the command and the product scripts. The test fails if that set is empty, matches whole words case-sensitively, and skips `hooks:` frontmatter. It is a floor; the prompt audit catches facts that no term names.
- **Shared skills**, each a short `SKILL.md` under `.claude/skills/`, given to agents through the `skills:` frontmatter field and used by the Lead:

  | Skill | For | Holds |
  |---|---|---|
  | `findings-format` | all reviewers, the Lead | the one findings shape: severities blocker, major and minor (QA's crash, wrong and rough map onto them, and an open crash still blocks archive), the classes auto-fix, backlog and escalate, and the fields |
  | `spec-writing` | Lead, spec-reviewer | observable scenarios that can fail; the spec reviewer's rubric becomes its checklist |
  | `tdd-red-green` | Lead (builders in Stage 3) | see it fail for the right reason, smallest green, refactor under green |
  | `mutation-spot-check` | code-reviewer, Lead | how to propose a mutation, and how to run one safely (bytecode, restore) |
  | `review-checklist` | code-reviewer | correctness, error paths, contract drift, readability for a non-specialist reviewer |
  | `exploratory-testing` | qa-engineer | charters, corner-case heuristics, minimal repro, defect writing |
  | `architecture-decisions` | solution-architect, stack-evaluator | ADR writing, options tables, turning a rule into a fitness test |
  | `docs-sync` | Lead | what a change must update in user docs and the package tree |

- **The agents become generic.** Their role and rubric stay; project facts move to the profile, procedures move to skills, and the report sections move onto `findings-format`. The lifecycle skill drops its project specifics the same way.
- **Format tests** (in a new `tests/unit/test_team_profile.py`, with shared helpers in `tests/support/team_files.py`):
  - the profile's sections, paths and scripts exist;
  - every skill has valid frontmatter and is used by at least one agent or the lifecycle;
  - every `skills:` entry names an existing skill;
  - agents and skills contain no project term the profile declares.
- **A decision record**, ADR-17 (proposed): the team is a reusable core plus a project adapter. It was drafted with `/architect decide` at Opus / medium for $0.45. It also states that skills carry procedure, never tools; that the profile grants nothing; that a skill edit counts as an agent edit for the prompt audit; and that ADR-12, ADR-13 and ADR-15 stand unchanged.
- Out of scope:
  - B-26 (scripts under the coverage gate). Measured today at 78% branch coverage, it is a testing job of its own, so it is re-triggered to "after Stage 2".
  - The Stage 3 builder and UX agents (B-28).
  - Packaging the core as a plugin.
  - Any change to `tq`'s code, specs or database.

## Capabilities

### New Capabilities
<!-- None: tooling and process only. The change sets skip_specs: true. -->

### Modified Capabilities
<!-- None. -->

## Impact

- New: `docs/team/profile.md`; eight skills under `.claude/skills/`; ADR-17.
- Edited:
  - the five agent files: generic text, `skills:` lists, and reports on the shared format, with `model` and `effort` unchanged;
  - the lifecycle skill: project facts replaced by profile references;
  - `docs/team/roster.md`: which skills each role uses;
  - `tests/unit/test_team_docs.py`;
  - `BACKLOG.md`: B-27 completes, and B-26 is re-triggered.
- Agent definitions change beyond `model` and `effort`, so ADR-13 asks for a prompt audit. It runs as `/doctor prompt-audit` on the changed agent and skill files before G2.
- **Risk:** generic prompts can lose precision. The QA engineer especially relies on concrete commands. Mitigation: the profile gives the concrete facts, and the first `/qa` and code-review runs after this change are compared with this change's runs in the next retro.
- No settings, hooks or permissions change. The QA engineer's existing hook stays as it is.
