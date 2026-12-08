# Proposal

## Why

The estimates run high. Over the two newest KPI windows of 8 changes, the median ratio of
actual cost to the middle of its estimated range is 0.66 and then 0.62, and of actual time
0.50 and then 0.31. research-team-skills (rank 3) counted 42 estimated changes: cost fell
below its range 21 times, inside 19 and above 2; time fell below 20 times, inside 16 and
above 6. Nothing feeds this back: `effort-estimation` has no step that shifts a range, and
`team-retro` does not count the misses. A bias that a script can count belongs in a script
(B-148, idea from progressive-estimation, MIT).

## What Changes

- **A new module** `scripts/team/team_lib/estimate_bias.py` counts, per window of 8 changes,
  how often the actual cost and time fell below, inside and above the estimate's range, and
  the median ratio of actual to the range's middle; it also derives a correction factor when
  the bias holds in the two newest windows (design D1).
- **A new action** `bias` of the agent costs script prints that table and the two correction
  lines (D2).
- **Skill and record edits** (the Lead's lane): `effort-estimation` multiplies new ranges by
  the estimates record's `Correction` line; `team-retro` runs `bias`, sets `Correction` and
  carries the table into the retro log; `docs/team/estimates.md` gains the `Correction`
  line; the profile's Scripts line names `bias` (D3).
- **Unit tests** of the module and the action (D4).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` and its specs do not change (`skip_specs: true`).

## Impact

- Backlog: B-148
- Tests (test engineer, one run): `tests/team/unit/test_estimate_bias.py`,
  `tests/team/unit/test_agent_costs_bias.py`.
- Code (devops engineer): `scripts/team/team_lib/estimate_bias.py`,
  `scripts/team/agent_kpis.py`, `scripts/team/agent_costs.py`, `scripts/team/agent_args.py`.
- Lead: `.claude/skills/effort-estimation/SKILL.md`, `.claude/skills/team-retro/SKILL.md`,
  `docs/team/estimates.md`, `docs/team/profile.md`.
- Not changed: the product, its specs, `src/`, the gate command; no ADR.

## Assumptions

The interview of 2026-12-08 (before the unattended run, L-53, L-70) asked one question: how
the retro gets the misses and the ratio. The user chose "A script prints them" over "skill
text only". Everything else is an assumption.

- A1 The windows are the KPI table's (8 changes, oldest first, counted back from the newest),
  so the bias table and the KPI table number their windows alike.
- A2 The thresholds 0.80 and 1.25 (a bias of a fifth below or a quarter above) and the
  conservative factor (the ratio closer to 1 of the two newest windows) are the Lead's
  choice; the retro's judgment can override the factor.
- A3 Only rows with both an actual and an estimate range count in a window.
- A4 The correction applies from the next estimate on; past estimates are not rewritten.
- The Lead passes G1 and G2 under L-70 (unattended run).
