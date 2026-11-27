# Tasks

## 1. The format tests first

- [x] 1.1 Add checkers in a new `tests/unit/test_team_profile.py` (test_team_docs.py was already 362 lines; shared helpers moved to `tests/support/team_files.py`, corrected during apply), each first tested on a sample that breaks it:
  - the profile has its sections (Product, Running safely, Gates, Paths, Scripts, Test layers), and every path and script it names exists; the project terms are derived from them (design.md);
  - every `.claude/skills/*/SKILL.md` has `name` and `description` frontmatter;
  - every skill is listed in some agent's `skills:` or named by the lifecycle skill;
  - every agent's `skills:` entry names an existing skill;
  - no agent or skill contains a project term (whole word, case-sensitive, `hooks:` skipped);
  - every reviewer agent's report section names the `findings-format` skill;
  - no skill given through `skills:` has `allowed-tools`;
  - `findings-format` names blocker, major and minor, and auto-fix, backlog and escalate, and maps crash, wrong and rough;
  - the project-term set taken from the profile is not empty.

  Run `uv run pytest tests/unit/test_team_docs.py` and confirm the new tests fail because the profile and skills are missing and the agents still name `tq`.

## 2. The profile and the skills

- [x] 2.1 Write `docs/team/profile.md` from facts in `CLAUDE.md`, `README.md`, `qa/README.md`, `.claude/rules/testing.md` and the commands, quoting rather than inventing. Run the profile tests until they pass.
- [x] 2.2 Write the eight skills (`findings-format`, `spec-writing`, `tdd-red-green`, `mutation-spot-check`, `review-checklist`, `exploratory-testing`, `architecture-decisions`, `docs-sync`). Each is at most about 60 lines and generic, with no project terms. Move the procedures in, rather than copying them: the mutation steps from the lifecycle skill, the spec rubric from `spec-reviewer.md`, the exploration rules from `qa-engineer.md`, and the ADR format points from `.claude/rules/adr.md` (the rule keeps what is checked; the skill gets how to write one). Run the skill tests.

## 3. Generic agents and lifecycle

- [x] 3.1 Rewrite the five agents. Each keeps its role, rubric, tools, `model` and `effort`, gains `skills:`, reads the profile for project facts, and reports in `findings-format`. Replace project facts with profile references, for example "the product's command (profile: Product)" and "the QA runner (profile: Scripts)". Keep the QA engineer's hook unchanged. Run `uv run pytest tests/unit/test_team_docs.py tests/unit/test_team_profile.py` until the coupling tests pass.
- [x] 3.2 Update `.claude/skills/change-lifecycle/SKILL.md` to reference the profile and the new skills instead of naming scripts and paths, and move its mutation and findings-format sections into those skills. Update `docs/team/roster.md` with each role's skills. Run the team-doc tests.
- [x] 3.3 Run `/doctor prompt-audit` on the changed agent and skill files (ADR-13 asks for it when an agent definition changes beyond its tier). Apply the in-scope fixes and list the rest in G2.

## 4. Records

- [x] 4.1 ADR-17 is written as `proposed` at G1. Re-trigger B-26 to "after Stage 2 is archived". Run `uv run pytest tests/unit/test_arch_docs.py tests/unit/test_backlog.py`.

## 5. Integration

- [x] 5.1 Run every gate in `CLAUDE.md` and report exact counts.
- [x] 5.2 Run the `code-reviewer` agent on the change's diff and triage it. This is its first run as a generic agent, so compare its report shape with the previous change's.
- [x] 5.3 Run `/architect review add-team-profile` (no TRIGGER is expected, since nothing changes under `src`) and `/qa add-team-profile`, the scripted pass, which is a smoke test that the generic QA engineer still runs. Report both exactly.
- [x] 5.4 Harvest the costs and write `acceptance.md` as G2, with ADR-17 under "Decisions for you".
