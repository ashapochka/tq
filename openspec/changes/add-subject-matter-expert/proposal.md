# Proposal

## Why

The team can review a product change's specs and code, but nobody on it knows how other task
trackers solve a feature, so a proposal can miss a known approach or a known pitfall (B-155).
B-155 asks for a reusable agent, `subject-matter-expert`, that consults on the product's
domain, with domain skills written from sourced research and evals first (`skill-authoring`).
The user's constraint: the agent is team core with no project fact (ADR-17), while its domain
skills belong to the project, so the agent reads them from where the repository map names them.
At the interview the user widened the scope: a `/consult` command, a review of a product
change's delta specs, and feedback on every product feature or defect-fix demo.

## What Changes

1. **A new team-core agent, `subject-matter-expert`** (`.claude/agents/subject-matter-expert.md`):
   a read-only consultant on the product's domain. Tools: Read, Grep, Glob, WebSearch,
   WebFetch. Model opus, effort medium. Frontmatter skills: `findings-format`, `work-record`.
   It reads the project's domain skills, which the repository map names (the mechanism is the
   decision drafted in this change, item 6), not a fixed list. Three modes:
   - `consult`: a question, a change's intent, or backlog items. It says how other task
     trackers solve it, the approaches and their trade-offs, the pitfalls, a recommendation,
     and its sources.
   - `spec`: a product change's delta specs against domain practice; findings.
   - `demo`: the transcript of a product feature's or a defect fix's demo; the feedback a
     seasoned user of task trackers would give; findings.
   It searches safely, by the stack evaluator's rules. It writes no file.
2. **Four project domain skills** (the project adapter, not the team core), written at BUILD
   from sourced research, in `.claude/domain-skills/` (ADR-40): `task-scheduling`, `task-management-methods`, `task-notifications`,
   `task-tracker-market`. Each is in the Lead's own words with no verbatim quotes (so no
   licence files), lists its sources (URL and fetch date) and gives the date of its research,
   so the agent knows how old its facts are.
3. **A command `/consult`** (`.claude/commands/consult.md`): starts the agent in mode consult
   with the user's question.
4. **The lifecycle** (`change-lifecycle`) starts the agent at four points, for a product
   change only (one whose delta specs or code touch the product's specs or source):
   - PROPOSE, before the interview: consult on the intent; its answer shapes the questions
     and the proposal.
   - PROPOSE step 5, beside `/spec-review`: mode spec on the delta specs.
   - VERIFY: the Lead runs the demo on a throwaway data directory before G2 (a fast-lane
     defect fix included) and starts mode demo on its transcript. Findings are triaged by the
     findings policy; ideas for new features go to the backlog. The G2 Demo section uses
     that transcript.
   - GROOM: mode consult on the product items a grooming places, before the plan brief.
5. **Records**: the roster (Roles, Skills, RASI column, Tiers row: checker, opus, medium, no
   raise), the map (the agent, the command, the domain skills), the team core's role groups
   (`ROLE_GROUPS` in `scripts/team/team_lib/time_analysis.py`: the agent joins "reviewers"),
   and tests.
6. **One decision record**, ADR-40 (proposed), drafted by `/architect decide` in this change:
   where a project's domain skills live and how a core agent finds them.
7. **Evals first** (`skill-authoring`): one evals plan covers the agent, the four skills and
   the command; `evals.md` in the change folder.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` and its specs do not change (`skip_specs: true`).

## Impact

- Backlog: B-155
- Tests (test engineer): `tests/records/unit/test_team_profile.py`,
  `tests/records/unit/test_team_docs.py`, `tests/team/unit/test_time_analysis.py`,
  `tests/shared/unit/test_structure_map_shared.py`,
  `tests/tooling/unit/team/test_structure_keys.py`, `tests/support/map_key_checks.py`.
- Devops engineer: `scripts/team/team_lib/time_analysis.py`.
- Lead: the agent, the four skills, the command, `evals.md`, `docs/team/roster.md`,
  `.claude/skills/change-lifecycle/SKILL.md`, `.claude/skills/skill-authoring/SKILL.md` (the
  loader bullet), `STRUCTURE.md`, `.claude/domain-skills/README.md`, ADR-40 and the decision
  index, a Consequences line each in ADR-17 and ADR-38; RK-42 to RK-44 in the risk register.
- Not changed: the product, its specs, the gate command, the KPI record (the new role takes
  the time box `other`, 20 minutes).

## Assumptions

- "Product change" is as defined in What Changes, item 4.
- A fast-lane defect fix gets the demo step.
- The agent is a checker for the guardrails (opus); its findings follow the findings policy.
- The new agent is not loaded in this session (L-37), so its runs in this change are
  general-purpose stand-ins on its tier (it has no hooks).
- The domain skills may name the product, being adapter files.
