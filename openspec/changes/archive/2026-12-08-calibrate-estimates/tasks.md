# Tasks

Backlog item: B-148. The test engineer writes the tests of the module and the action (group
1); the devops engineer writes the module and the action (group 2); the Lead edits the skills
and records (group 3) and runs the integration checks (group 4).

## 1. Tests (test engineer; the devops engineer makes them green in group 2)

- [x] 1.1 The tests of `estimate_bias` (D4, first file).
  - Tests: `tests/team/unit/test_estimate_bias.py`.
  - Reuse: `est`-style row helper from `tests/team/unit/test_kpis.py`; `Estimate` from
    `team_lib.estimates`.
  - Design: D1, D4.
  - Signatures: `spread(window: list[Estimate], measure: str) -> Spread`;
    `correction(ratios: list[float | None]) -> float | None`;
    `bias_lines(estimates: list[Estimate], size: int = WINDOW) -> list[str]`; all in
    `team_lib.estimate_bias`.
  - Run: `uv run pytest tests/team/unit/test_estimate_bias.py tests/team/unit/test_agent_costs_bias.py -q --tb=line -rf`.
  - Red: the file fails at import (the module does not exist).
- [x] 1.2 The tests of the `bias` action (D4, second file).
  - Tests: `tests/team/unit/test_agent_costs_bias.py`.
  - Reuse: the `kpis` action tests and the `agent_kpis.repository` monkeypatch in
    `tests/team/unit/test_agent_costs.py`; pytest's `tmp_path`.
  - Design: D2, D4.
  - Signatures: `agent_costs.main(argv: list[str]) -> int` with `["bias", "--estimates", path]`;
    `bias_action(args: argparse.Namespace) -> int` in `agent_kpis`.
  - Run: as 1.1.
  - Red: the tests fail on the missing `bias` choice.

## 2. The module and the action (devops engineer)

- [x] 2.1 `estimate_bias.py` (D1). Makes 1.1 pass.
  - Code: `scripts/team/team_lib/estimate_bias.py`.
  - Design: D1.
  - Run: as 1.1.
- [x] 2.2 The `bias` action, its option and its registration (D2). Makes 1.2 pass.
  - Code: `scripts/team/agent_kpis.py`, `scripts/team/agent_costs.py`,
    `scripts/team/agent_args.py`.
  - Design: D2.
  - Run: as 1.1.

## 3. The skill and record edits (Lead)

- [x] 3.1 `effort-estimation` step 5 and its backlog-item section (D3).
- [x] 3.2 `team-retro` steps 1, 2 and 6 (D3).
- [x] 3.3 `docs/team/estimates.md` `Correction` line with the figures from the real output of
  `uv run python scripts/team/agent_costs.py bias`; `docs/team/profile.md` Scripts line (D3).
  - Run: `uv run python scripts/run_gates.py`.

## 4. Integration checks

- [x] 4.1 The `verify` task.
- [x] 4.2 A `code-reviewer` pass on the change's diff and a `prompt-auditor` pass (the change
  edits skill files), with the triaged findings.
- [x] 4.3 `/qa calibrate-estimates` (the product is unchanged: the pack only) and an exact
  report of its results.
- [x] 4.4 `/architect review calibrate-estimates`, only if the `verify` task prints TRIGGER (it printed none: no architecture review ran).
