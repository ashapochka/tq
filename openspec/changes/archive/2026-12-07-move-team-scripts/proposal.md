# Proposal

## Why

B-139 moves the clean-core scripts out of `scripts/` into `scripts/team/`. ADR-38 rule 1 says "the
core scripts join in move-team-scripts"; its rule 7 left the core scripts out of QS-15's check
until they move; its rule 8 left to this change "rule 6 for the core scripts" (locations from map
keys) and "whether the team's tests travel and where they live". ADR-37 rule 6 calls
`scripts/team_lib/repo_map.py` "core tooling that moves with the core scripts later".

- The core scripts sit among the adapter's, so nothing tells a copy which scripts to take; and
  four of them depend on this project: `agent_kpis.py` imports `qa_lib`, `team_lib/kinds.py` names
  this project's scripts, three scripts name adapter locations literally, and the root is found by
  counting parents. QS-15's check (ADR-38) reads prose only, so none of this is seen.
- The core scripts' tests are mixed in `tests/tooling/` with the adapter's, so they do not travel
  with the core either.

The user's decisions at this PROPOSE (2026-12-05) are in design `## Interview`; the architect's
decision that carries them out is ADR-39 (proposed).

## What Changes

Each item names the design section that carries out the ADR-39 rule in brackets.

1. **The move** (D1): `scripts/team_lib/`, `notify.py`, `notify_lib/`, `agent_costs.py`,
   `agent_args.py`, `agent_kpis.py`, `run_notebooks.py`, `team_charts.py` and `review_notebook.py`
   go to `scripts/team/` with `git mv`; no `__init__.py` there (ADR-39 rule 1).
2. **A second flat import root** (D2): `pyproject.toml` gains the root for pytest, mypy and ruff;
   a new adapter module `scripts/core_path.py` puts it on `sys.path`; five adapter entry scripts (four at G1; `qa_run.py` added during apply)
   import it first, and the notebook's first cell inserts `scripts/team` (rules 1 and 3).
3. **No shadowing** (D3): the move guard checks both roots (rule 2).
4. **The literal commands and paths** (D3): the guard's, the flow's, the command's, the
   configuration's, the profile's and the settings hook's command paths name `scripts/team/...`
   (rules 1 and 3; the user authorized the hook edit).
5. **The map and the docs** (D4): `STRUCTURE.md` entries for `scripts/team/` and `tests/team/`, a
   new key `team scripts`, the fifth test area in the profile and the testing rule, the
   amendment lines in ADR-17, ADR-36, ADR-37 and ADR-38 (rules 7 and 9).
6. **A fifth test area, `tests/team/`** (D5): the core scripts' isolation tests, their helpers and
   fixtures move there; the gate sets select it (rules 7 and 8).
7. **The core cut from the adapter** (D6): the defect grammar moves into the core, the command
   kinds read the profile's Scripts labels, the repository root comes from `STRUCTURE.md`, and
   locations come from map keys (rules 4, 5 and 6).
8. **QS-15's checks over the code** (D7): the term, citation and literal-path checks read the
   `.py` files of `team core` entries; seven fitness tests, FT-A to FT-G (rule 9).
9. **A new decision**, ADR-39 (proposed), accepted by the user's answer at a gate (ADR-15).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is a tooling and documentation change (`skip_specs: true`): `tq` and its specs do
not change.

## Impact

- Backlog: B-139. Risks: RK-39 (two flat import roots collide or shadow) and RK-40 (a renamed
  profile Scripts label silently drops a command kind), both proposed in ADR-39, added to the
  register at G2.
- Decisions: ADR-39 (proposed; amends ADR-17, ADR-36 decisions 3, 5, 6 and 8, ADR-37 rule 6 and
  FT-2's file set, ADR-38 rules 1, 5, 6, 7 and 8, each by one Consequences line).
  `docs/architecture/drivers.md`: QS-15's measure text.
- Test engineer: five runs (A1, A2, B, C1, C2), listed in `tasks.md`.
- Devops engineer: the move, `pyproject.toml`, `scripts/core_path.py`, the bootstrap lines,
  `scripts/gate_sets.py`, `scripts/flow.py`, `scripts/lane_ops.py` (group 1); the cut of the
  core from the adapter (group 3).
- Lead: `STRUCTURE.md`, the guards (`scripts/guard_moves.py`, `scripts/guard_draft.py`),
  `.claude/settings.json`, `.claude/commands/deliver.md`, `openspec/config.yaml`, `CLAUDE.md`,
  the profile, `.claude/rules/testing.md`, `notebooks/team-analytics.ipynb` and
  `notebooks/README.md`, `docs/architecture/drivers.md`, the amendment lines, `PLAN.md`.
- Out of scope: ADR-39 rule 10 (a copy's test harness for `tests/team`, packaging the core, the
  guards reading the map, the copy script). History is not edited: archived changes, accepted
  ADRs' bodies, the lessons record's evidence, the estimates records' rows, `qa/LOG.md`, the
  backlog's Done items.
- Not changed: the product and its specs.

## Assumptions

- ADR-39's hypotheses H1 (mypy with `mypy_path = "scripts/team"` names `team_lib.records` once),
  H2 (ruff's import sorting accepts `import core_path` first among first-party imports) and H3
  (`tests/team` alone covers 100% of `scripts/team`) are confirmed by group 1's first green run;
  if H2 fails the fallback is hatch `dev-mode-dirs` (ADR-39 Deferred).
- `scripts/team/review_notebook.py` stays in the core though its only caller is the adapter's
  `scripts/review_diff.py` (the user's list).
- The mixed scripts (the guards, `lane_ops.py`, `flow*.py`, `run_gates.py`, `review_diff.py`,
  `suite_times.py`, `architecture_candidates.py`, `qa_lib/`, `arch_lib/`) stay in `scripts/`.
