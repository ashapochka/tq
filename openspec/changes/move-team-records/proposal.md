# Proposal

## Why

ADR-17 puts the team's run records in the core folder `docs/team/` and says the core "is
copied unchanged", so a copy of the core would bring this project's runs and retros along
(B-45). The user's decisions at separate-team-core's PROPOSE interview (2026-12-05) were that
the run records move to `records/team/` at the root, the profile stays at
`docs/team/profile.md`, and a copy carries the formats and the lessons and estimates records
and starts the run records empty. separate-team-core made the map (`STRUCTURE.md`, ADR-37) the
one place that says where things live, so the move now edits map entries and the readers.

- The run records (cost ledger, work records, time records, lead calls, defects record, suite
  times, qa times, retro log, `.retro`, `retro/`) sit beside the formats in `docs/team/`, so
  nothing tells a copy which files to take and which to start empty.
- QS-15's check (the project-term check) covers agents and skills only; the roster, the
  prices and the KPI record are not checked, and ADR-37's deferred stricter form (no core file
  names a map key's value) is not checked at all.
- The scripts name `docs/team` literally for the records they read and write.

At this PROPOSE (2026-12-05) the user split B-45 in two: move-team-records (this change), then
move-team-scripts (B-139), which moves the clean-core scripts to `scripts/team/`.

## What Changes

1. **The move** (design D1): the run records go from `docs/team/` to `records/team/` with
   `git mv`; the formats and the carried records stay.
2. **The map** (D2): `records/` and `records/team/` entries; new keys `run records`,
   `team core`, `retros covered`, `retro material`, `lessons record` and `OpenSpec
   configuration`; the "Kinds of record" paths updated.
3. **Two homes in one module** (D3): `scripts/team_lib/records.py` reads the run records'
   folder and the carried records' folder from the map's `run records` and `team folder` keys
   (ADR-38 rule 5; amended at G2, the user's choice); `TEAM_RECORDS` still overrides both for a test snapshot.
4. **The scripts use that module** (D4): the cost script, the suite times script, the
   notebook runner, the notebook, the decisions scan and the gate sets follow.
5. **The guard and the docs** (D5): the draft guard's retro log path; the literal paths in
   skills, agents and team docs become `(map: KEY)`.
6. **The core check** (D6): QS-15's term check covers every file under the `team core` key
   (the roster, the prices, the KPI record and the estimates record join the agents, the
   skills and the lessons record), read from the map by one reader; the stricter path check
   over the core files except the records with entries; a copy starting empty works.
7. **A new decision**, ADR-38 (proposed): what a copy of the team core carries. It amends
   ADR-17's "the core is copied unchanged" and ADR-20 point 7, and settles ADR-37 rule 9's
   first item and its second for every core file but the scripts.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is a tooling and documentation change (`skip_specs: true`): `tq` and its specs do
not change.

## Impact

- Backlog: B-45 (revised: its scripts part is B-139, new). Risks: RK-38 (a copy's carried
  estimates rows count in the new project's first KPI windows), added to the register.
- Decisions: ADR-38 (proposed; accepted by the user's answer at a gate, ADR-15); ADR-17,
  ADR-20 and ADR-37 are amended by it. `docs/architecture/drivers.md` (QS-15's measure text).
- Tests (test engineer, three runs, one per group, in order): see `tasks.md` for the files of
  each run.
- Devops engineer: `scripts/team_lib/records.py`,
  `scripts/agent_costs.py`, `scripts/suite_times.py`, `scripts/run_notebooks.py`,
  `scripts/arch_lib/decisions.py`, `scripts/gate_sets.py`.
- Lead: the move, `STRUCTURE.md`, `scripts/guard_draft.py`, the citations in skills, agents
  and team docs, `notebooks/team-analytics.ipynb` and `notebooks/README.md`, the fixes to the
  roster and KPI record, ADR-38's index row, `BACKLOG.md`, `PLAN.md`.
- Out of scope: moving the clean-core scripts to `scripts/team/` (move-team-scripts, B-139);
  a copy script (no copy until the first real copy, L-46); the defect log and `PLAN.md` paths
  in `agent_costs.py` (adapter paths); history (archived changes, accepted ADRs, retro-log
  entries, backlog Done items, the lessons record's evidence, `qa/LOG.md`, spec-review
  reports) is not edited.
- Not changed: the product and its specs.

## Assumptions

- Every run record named in D1 exists in `docs/team/` today and moves whole, with its history.
- The lessons and estimates records stay in `docs/team/` and are carried with their entries.
- The notebook test's flat fixture folder `tests/fixtures/team-records/` keeps holding both
  kinds of file.
- ADR-38 is the architect's draft with one change by the Lead: rule 6 applies ADR-37's
  stricter form to every core file but the records with entries, as B-45's decision of
  2026-12-05 asked ("QS-15's check then covers ... the record formats (ADR-37's deferred
  stricter form)"); the architect had deferred it.
- The scripts read the two folders from the map's keys at run time (ADR-38 rule 5), as the
  interview's split option said ("every script reading their folder from the map's keys").
  The design first kept them as constants tied to the map by a test; at G2 the user chose the
  map, so a copy with another layout edits one map line and no code.
