# Proposal

## Why

The gate's pytest line takes about 45 s (two full runs on 2026-12-05: 44.9 s and 46.9 s wall;
5171 tests), past the 30 s trigger of ADR-26 decision 3. Every maker run and every `green` run
pays it. The area folders (`tests/product`, `tooling`, `records`, `shared`) exist since
move-tests-into-areas, and a set run is much shorter. Measured on 2026-12-05 with
`--numprocesses=auto --dist=loadfile`:

| Run | Wall | Tests | Coverage |
|---|---|---|---|
| `tests/product tests/shared` with `--cov=tq` | 25.2 s | 2340 | 100% of tq |
| `tests/tooling tests/shared` with `--cov=scripts` | 30.2 s | 2859 | 100% of scripts |
| `tests/records tests/shared` with `--no-cov` | 5.3 s | 710 | not measured |

So a change that touches one area can run one set and still reach the coverage floor of that
area. This change builds the selector and the opt-in run (B-98).

## What Changes

1. **The area rule for tests that read two areas, and the moves it needs** (RK-35, design D1): a
   test lies in the area of the files it reads at run time; one that reads two areas moves to
   `tests/shared/unit/`, which runs with every set.
2. **A test-set selector** (`scripts/gate_sets.py`, new): from the changed files it picks the
   areas, and builds the pytest command for them (D2).
3. **An opt-in `--changed` option of the gate command** (`scripts/run_gates.py`): it runs only
   the selected sets. A plain run stays full (D3).
4. **The workflow tasks** (D4): the `green` task and the makers' gate runs use `--changed`;
   `verify` gains a full gate step first; `fixes` and every plain run stay full.
5. **The maker guard admits the new command** (D5): the makers' agent files, the lifecycle
   skill, the profile and the `deliver` command say so.
6. **A new decision**, ADR-36 (proposed): "A plain gate run stays full; `--changed` runs only
   the test sets the working tree's changes select, for the makers and `green`; VERIFY and
   `fixes` run the full gate". It supersedes ADR-26 at CLOSE, carrying its decisions 1 and 4,
   and adds a fitness test of the area rule by imports (FT-8).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is a tooling change (`skip_specs: true`): `tq` and its specs do not change.

## Impact

- Backlog: B-98. Risks: RK-35.
- Decision: ADR-36 (proposed) supersedes ADR-26 at CLOSE.
- Tests (test engineer, three runs: A and B move, C writes): the moved files of design D1;
  `tests/tooling/unit/test_gate_sets.py` (new); `tests/tooling/unit/test_run_gates.py`,
  `test_flow.py`, `test_guard_makers.py`; `tests/shared/unit/test_coverage_gate.py`.
- Devops engineer: `scripts/gate_sets.py` (new), `scripts/run_gates.py`, `scripts/flow.py`,
  `scripts/flow_qa.py`.
- Lead: `scripts/guard_makers.py`, `.claude/agents/{software,devops}-engineer.md`,
  `.claude/skills/change-lifecycle/SKILL.md`, `docs/team/profile.md`,
  `.claude/commands/deliver.md`, `STRUCTURE.md`, `README.md` if it lists the scripts, ADR-36 and
  ADR-26 at CLOSE, RK-35.
- Out of scope: the `red` task, the QA pack, and the other gates (ruff, mypy, traceability and
  `openspec validate` run in full in every mode).
- Not changed: the product and its specs.

## Assumptions

- The collected test count is unchanged by the moves (`uv run pytest --collect-only -q`, before
  and after); the Lead records both.
- A moved file keeps its `--dist=loadfile` grouping (RK-17): the grouping is by file.
- `fail_under = 100` applies to whatever a set run measures; the three measurements above show
  each set reaches it.
