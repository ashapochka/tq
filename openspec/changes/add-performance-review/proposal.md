# Proposal

## Why

Retros judge the team's agents today from figures alone: runs, cost, findings accepted and
dismissed, time-box overruns. No step reads what an agent actually did in a run (its wrong
turns, repeated calls, missed shortcuts), no agent is asked to assess its own work, and the
Lead's costliest phases are read only as totals. B-156 asks for a performance review at the
retro: an independent evaluation from objective evidence, set against the agent's own
self-evaluation, ending in proposed changes to the agent's file, its skills or its scripts.
The review adds cost and time to every retro, so the retro moves from every 8 to every 10
archived changes (the user's addition at the interview).

## What Changes

- **A `performance-reviewer` agent** (a checker, opus / high, tools Read, Grep and Glob) and
  its core skill `performance-review`: it evaluates one subject from an evidence pack,
  blind, then compares its evaluation with the subject's self-evaluation and judges. It
  proposes changes, each with a target file and an estimate, and writes nothing.
- **A review step in every retro** (`team-retro`): for each agent that ran in 4 or more
  changes of the retro's window, and for the Lead, the reviewer evaluates and a run of the
  agent itself self-evaluates, both from the same evidence pack; accepted proposals become
  backlog items with estimates, placed at the grooming the retro ends with. Each cycle
  leaves one review record, `records/team/retro/R-nn/performance-review.md` (the retro material).
- **Retros and KPI windows of 10 changes** in place of 8, so each retro reads exactly one
  window (the KPI table, `bias`, the notebook).
- **Per-agent KPIs**: an `Owner` column on the KPI table, and a new table `## Agent KPIs`:
  findings kept (checkers), runs per task group (makers), overruns per role and cost per
  run per role. Their targets start as `-` (trends); the first cycle's baseline gives
  proposed targets at the grooming after it.
- **Three new actions of the agent costs script**: `roles` (the per-role KPI table),
  `trajectory` (a session transcript condensed to one line per tool call) and `sample`
  (which runs to condense, per role). The notebook's KPI section shows the per-role table.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling and procedure; `tq` and its specs do not change
(`skip_specs: true`).

## Impact

- Backlog: B-156.
- Decision: none drafted. The retro's cadence is a ritual setting recorded with the user's
  choice in the Rituals table, as its move from 4 to 8 was, and the review's method lives
  in its skill; neither changes the system's structure.
- Tests (test engineer): `tests/team/unit/test_agent_costs_bias.py`,
  `tests/team/unit/test_kpi_records.py`, `tests/team/unit/test_kpis.py`, new
  `tests/team/unit/test_role_kpis.py`, new `tests/team/unit/test_trajectory.py`, new
  `tests/team/unit/test_sample.py`, `tests/team/unit/test_agent_costs.py` (the new actions'
  options and errors), new `tests/records/unit/test_performance_review_records.py` (corrected during apply); fixtures under
  `tests/team/fixtures/team-records/`.
- Code (devops engineer): `scripts/team/team_lib/estimate_bias.py`,
  `scripts/team/team_lib/kpi_records.py`, new modules for the role KPIs, the condenser and
  the sampler under `scripts/team/team_lib/`, `scripts/team/agent_costs.py` and
  `scripts/team/agent_kpis.py` (or a new sibling module for the new actions, for size).
- Lead: new `.claude/skills/performance-review/SKILL.md` and `self-evaluation.md`; new
  `.claude/agents/performance-reviewer.md`; `.claude/skills/team-retro/SKILL.md` (the new
  step, renumbering and cadence), `.claude/skills/change-lifecycle/SKILL.md` (Rituals),
  `.claude/skills/effort-estimation/SKILL.md` if it names the window size,
  `docs/team/kpis.md`, `docs/team/roster.md`, `docs/team/profile.md`, `STRUCTURE.md`,
  `notebooks/team-analytics.ipynb`, `notebooks/README.md`, `BACKLOG.md`, `PLAN.md`; the
  evals record `openspec/changes/add-performance-review/evals.md`.
- Not changed: the product, its specs, the gate command, the archives, the retro log, the
  lessons record and `qa/LOG.md` (history).

## Assumptions

- A window is 10 consecutive rows of the estimates record counted back from the newest, as
  now with 8; past windows are recomputed from the records, so their columns change.
- "Ran in 4 or more changes" counts the distinct changes of the retro's window in which the
  agent has a run (the run records' `change`).
- The self-evaluation run is charged to the retro (no change name), on the agent's own tier.
- The first review cycle is R-nn of the retro after this change; this change writes no
  review record.
- A run's time box is the one `docs/team/kpis.md` lists for its role.
