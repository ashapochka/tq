# Tasks

Backlog items: every group serves B-156. Two test-engineer runs: run A for group 1, run B
for group 2 (with the review record's records test, which passes by design). The devops
engineer makes groups 1 and 2 green (scripts under `scripts/team/`); the Lead does group 3
(skills, agents, records and the notebook lie outside every maker's lane). No delta specs (`skip_specs: true`).

## 1. Window 10 and the per-role KPIs (test engineer run A, then devops engineer)

- [x] 1.1 Tests, as design.md D1 to D4 say.
  - Tests: `tests/team/unit/test_agent_costs_bias.py` (the window is 10); 
    `tests/team/unit/test_kpi_records.py` (the Owner column, `read_agent_kpis`);
    `tests/team/unit/test_kpis.py` (window heading and legend at 10); new
    `tests/team/unit/test_role_kpis.py` (`findings_counts`, each measure, the table's exact
    lines, `-` cells, the `--window` error); `tests/team/unit/test_agent_costs.py` (the
    `roles` action, its option and errors); fixtures `tests/team/fixtures/team-records/kpis.md`
    (Owner column and `## Agent KPIs`) and a sample `acceptance.md` with a `## Reviews` table.
  - Reuse: the row and `Estimate` builders of `tests/team/unit/test_kpis.py`; the transcript
    and record helpers of `tests/team/team_support/`; `tmp_path` for record files.
  - Design: D1 (window), D2, D3, D4.
  - Signatures: `estimate_bias.WINDOW: int` (10); `kpi_records.AGENT_HEADER: list[str]`;
    `AGENT_KEYS: tuple[str, ...]`; `read_agent_kpis(path: Path) -> list[Target]`;
    `review_counts.findings_counts(acceptance_text: str) -> list[tuple[str, int, int]]`;
    `role_kpis.role_measures(records: Records, changes: list[Estimate], boxes: dict[str,
    int], reviews: dict[str, list[tuple[str, int, int]]]) -> dict[str, dict[str, float |
    None]]`; `role_kpis.role_table(records: Records, targets: list[Target], boxes: dict[str,
    int], reviews: dict[str, list[tuple[str, int, int]]], size: int, back: int) ->
    list[str]`; `agent_costs.main(argv: list[str]) -> int` with the action `roles` and
    `--window`.
  - Red: the window and Owner tests fail on missing behavior; `test_role_kpis.py` fails at
    import (give the new modules by path); the `roles` action fails as an unknown action.
  - Run: `uv run pytest tests/team/unit/test_agent_costs_bias.py
    tests/team/unit/test_kpi_records.py tests/team/unit/test_kpis.py
    tests/team/unit/test_role_kpis.py tests/team/unit/test_agent_costs.py -q --tb=line -rf`.

- [x] 1.2 Code (devops engineer), as D2 to D4 say. Makes 1.1 pass.
  - Code: `scripts/team/team_lib/estimate_bias.py`, `scripts/team/team_lib/kpi_records.py`,
    new `scripts/team/team_lib/review_counts.py`, new `scripts/team/team_lib/role_kpis.py`,
    `scripts/team/agent_costs.py`, `scripts/team/agent_kpis.py` (or a new
    `scripts/team/agent_roles.py` for the 200-line limit); the stale "8" in the docstrings
    and help of these files.
  - Design: D1 (the scripts' part), D2, D3, D4.
  - Signatures: as 1.1.
  - Run: `uv run python scripts/run_gates.py`.

## 2. The condenser and the sampler (test engineer run B, then devops engineer)

- [x] 2.1 Tests, as design.md D5 and D6 say.
  - Tests: new `tests/team/unit/test_trajectory.py`; new `tests/team/unit/test_sample.py`
    (with the Lead stretches); `tests/team/unit/test_lead_phases.py` (each stretch's session and times; `measures`' output
    unchanged); `tests/team/unit/test_agent_costs.py` (the `trajectory` and `sample` actions:
    options, `--out`, each error); new `tests/team/unit/test_agent_costs_trajectory.py` (the two actions); new
    `tests/records/unit/test_performance_review_records.py` (`review_problems(text: str) ->
    list[str]`, defined in the test module as the other records checks are, on sample
    records: the good record and one breaking sample per rule of D8; the real folder
    `records/team/retro/*/performance-review.md` (none yet) pass).
  - Reuse: the transcript helpers of `tests/team/team_support/` (a project, a session, a
    subagent transcript); the `lead_phases` builders of the existing phase tests;
    `tmp_path`.
  - Design: D5, D6.
  - Signatures: `trajectory.condense(path: Path, start: datetime | None = None, end:
    datetime | None = None) -> list[str]`; `sampler.subjects(runs: list[Row], since: str,
    minimum: int = 4) -> list[str]`; `sampler.picks(runs: list[Row], times: list[Row],
    role: str, boxes: dict[str, int], top: int = 5) -> list[tuple[str, str]]`;
    `sampler.Stretch(session: str, start: datetime, end: datetime, change: str, phase: str,
    cost: float | None)`; `sampler.lead_stretches(project: Path, since: str, top: int = 3, *,
    prices: dict[str, ModelPrice], rules: Rules) -> list[Stretch]`; `agent_costs.main` with the actions `trajectory` and `sample`.
    `Row` is `team_lib.csvfile.Row`.
  - Red: the two new modules fail at import; the actions fail as unknown;
    `test_performance_review_records.py` passes by design (`--passing`), proven able to fail by the
    Lead's mutation of its fixture.
  - Run: `uv run pytest tests/team/unit/test_trajectory.py tests/team/unit/test_sample.py
    tests/team/unit/test_agent_costs_trajectory.py tests/records/unit/test_performance_review_records.py -q
    --tb=line -rf` with `tests/team/unit/test_lead_phases.py`.

- [x] 2.2 Code (devops engineer), as D5 and D6 say. Makes 2.1 pass.
  - Code: new `scripts/team/team_lib/trajectory.py`, new `scripts/team/team_lib/sampler.py`,
    `scripts/team/team_lib/lead_phases.py`, `scripts/team/agent_costs.py`, `scripts/team/agent_args.py`, and a new `scripts/team/agent_trace.py` for the two actions' wiring, and a new `scripts/team/agent_report.py` for `report` and `work` moved out of `agent_costs.py` (`agent_costs.py` is at 199 of its 200 lines after group 1; corrected during apply).
  - Design: D5, D6.
  - Signatures: as 2.1.
  - Run: `uv run python scripts/run_gates.py`.

## 3. The skills, the agent, the retro and the records (Lead)

- [x] 3.1 Lead: the evals first (`skill-authoring`, Evals first), in
  `openspec/changes/add-performance-review/evals.md`: 3 prompts (one for the skill
  `performance-review`: an evaluation of a maker from a pack; one for `self-evaluation.md`:
  a checker evaluating itself; one for the agent file: a `compare` run with a given
  self-evaluation), the assertions (the sections, the blind rule, trajectory glitches cited
  by run and line, each proposal with a target file and an estimate), the baseline runs
  without the files, the runs with them, the grading, the revisions and the table of
  results. The runs use a cheaper tier than the writing. Design: D7.
- [x] 3.2 Lead: the new skill `.claude/skills/performance-review/SKILL.md` and its
  `self-evaluation.md`, and the agent `.claude/agents/performance-reviewer.md` (D7), to the
  evals' result. Run: `uv run python scripts/run_gates.py`.
- [x] 3.3 Lead: `team-retro` (the new step 6, the renumbering and every citation D8 lists,
  the cadence of D1) and `change-lifecycle` (the Rituals row and section 6, D1);
  `effort-estimation` if it names the window. Run: `uv run python scripts/run_gates.py`.
- [x] 3.4 Lead: `docs/team/kpis.md` (the Owner column, `## Agent KPIs`, the four "How each
  is measured" lines, the window of 10; D1, D3); `docs/team/roster.md`, `STRUCTURE.md`,
  `docs/team/profile.md` (D9); `copy_core`'s list if it needs the new files.
  Run: `uv run python scripts/run_gates.py`.
- [x] 3.5 Lead: the notebook's per-role table (`notebooks/team-analytics.ipynb`, D4), a run of
  `uv run --with jupyterlab python scripts/team/run_notebooks.py --out <scratchpad>` on the
  real records, `notebooks/README.md` (the window of 10 and the new table), `BACKLOG.md`,
  `PLAN.md`. Run: `uv run python scripts/run_gates.py`.

## 4. Integration checks

- [x] 4.1 `/qa add-performance-review` and an exact report of its results (the product is
  unchanged: the pack).
- [x] 4.2 `/architect review add-performance-review` (it stops by itself when nothing
  structural changed), and its report if it ran.
- [x] 4.3 A `code-reviewer` pass on the scripts' diff, a `prompt-auditor` pass on the new
  skill, its `self-evaluation.md`, the agent, `team-retro`, the roster and `kpis.md`, and
  the triaged findings.
