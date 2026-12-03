# Tasks

Backlog items: group 1 serves B-117; group 2 serves B-117 and B-124. Two test-engineer
runs: run A for group 1, run B for group 2. The devops engineer makes group 1 green; the
Lead makes group 2 green (`docs/team/kpis.md`, `notebooks/`, the skills and the docs lie
outside every maker's lane).

## 1. The KPI library and its commands (test engineer run A, then devops engineer)

- [x] 1.1 Tests, as design.md D1 to D5 say.
  - Tests: new `tests/unit/team/test_kpi_records.py` (`read_targets`, `read_time_boxes`,
    `plan_estimate`: rows, bounds, each refusal with its message and line, no table, the
    `other` row, a plan with two tables, an en dash, no row); new
    `tests/unit/team/test_kpis.py` (`windows`, each key of `measure`, `judge`, `show`,
    `table`'s exact lines, `outliers`, `outlier_tables`' exact lines, every line and
    fallback of `change_lines`); `tests/unit/team/test_team_times.py` (`flow.py qa-end` is
    `qa pack`; `flow.py qa-start` and `qa_run.py --check-defects` stay `qa pass`);
    `tests/unit/team/test_time_analysis.py` (`where_time_goes` counts `qa pack` in the QA
    group); `tests/unit/test_agent_costs.py` (the harvest's defects record, its read and
    write failures and the `copied` line; the `kpis` action with its options, the default
    G1, the usage error, a bad time, an unreadable record); `tests/unit/test_flow.py`
    (`report_steps` with and without a G1; `main` passes `--g1`).
  - Reuse: the transcript helpers of `tests/support/transcript_files.py` (`project()`,
    `add_session()`, `add_subagent()`, `prices_file()`); the step-checking helpers of
    `tests/unit/test_flow.py`; rows as dicts and `Estimate` values built in the test;
    `tmp_path` for record files.
  - Design: D1, D2 (the harvest part), D3, D4, D5.
  - Signatures: `team_lib.kpi_records.KPI_HEADER: list[str]`; `BOX_HEADER: list[str]`;
    `KEYS: tuple[str, ...]`; `UNITS: tuple[str, ...]`; `Target(key: str, name: str, unit:
    str, bound: str | None, value: float | None)`; `PlanEstimate(cost_low: float,
    cost_high: float, minutes_low: int, minutes_high: int)`; `read_targets(path: Path) ->
    list[Target]`; `read_time_boxes(path: Path) -> dict[str, int]`; `plan_estimate(path:
    Path, change: str) -> PlanEstimate | None`; `team_lib.kpis.Records(estimates:
    list[Estimate], runs: list[Row], times: list[Row], calls: list[Row], defects:
    list[Row])`; `windows(estimates: list[Estimate], size: int) -> list[list[Estimate]]`;
    `measure(records: Records, changes: list[Estimate], boxes: dict[str, int]) -> dict[str,
    float | None]`; `judge(target: Target, value: float | None) -> str`; `show(unit: str,
    value: float | None) -> str`; `table(records: Records, targets: list[Target], boxes:
    dict[str, int], size: int) -> list[str]`; `outliers(items: list[tuple[str, float]],
    factor: float, top: int) -> list[tuple[str, float, float]]`; `outlier_tables(times:
    list[Row], tests: list[Row], qa: list[Row], changes: list[str], factor: float, top:
    int) -> list[str]`; `change_lines(records: Records, change: str, targets: list[Target],
    boxes: dict[str, int], estimate: PlanEstimate | None, minutes: int | None,
    session_cost: float) -> list[str]`; `agent_costs.main(argv: list[str]) -> int` with
    the action `kpis` and the options `--g1`, `--g2`, `--kpis`, `--plan`, `--defects`,
    `--defect-log`; `flow.report_steps(change: str, base: str, session: str, watched:
    Sequence[str], g1: str | None = None) -> tuple[Step, ...]`; `flow.main` with `report
    ... --g1 TIME`.
  - Red: the two new modules fail at import (give them by path); the kind, the call
    group, the harvest's record and the `kpis` action and `--g1` fail on missing
    behavior.
  - Run: `uv run pytest tests/unit/team/test_kpi_records.py tests/unit/team/test_kpis.py
    tests/unit/team/test_team_times.py tests/unit/team/test_time_analysis.py
    tests/unit/test_agent_costs.py tests/unit/test_flow.py -q --tb=line -rf`.

- [x] 1.2 Code (devops engineer), as D1 to D5 say. Makes 1.1 pass.
  - Code: new `scripts/team_lib/kpi_records.py`, new `scripts/team_lib/kpis.py`, and (corrected
    during apply, split for the scripts' 200-line limit) new `scripts/team_lib/kpi_measure.py`,
    `scripts/team_lib/kpi_outliers.py`, `scripts/team_lib/kpi_lines.py`, `scripts/agent_args.py`,
    `scripts/agent_kpis.py`; `scripts/team_lib/harvest.py`,
    `scripts/team_lib/kinds.py`, `scripts/team_lib/time_analysis.py`,
    `scripts/agent_costs.py`, `scripts/flow.py`.
  - Design: D1 to D5.
  - Signatures: as 1.1.
  - Run: `uv run python scripts/run_gates.py`.

## 2. The KPI record, the notebook, the escape field and the team's procedure (test engineer run B, then Lead)

- [x] 2.1 Tests, as design.md D2 and D6 say.
  - Tests: `tests/unit/test_notebooks.py` (the written copy prints a line starting `| KPI
    | Target |` and one starting `Agent runs of the window`; the committed notebook has a
    `## KPIs` heading before `## Costs`); new fixtures
    `tests/fixtures/team-records/defects.csv` (a few rows, one escape) and
    `tests/fixtures/team-records/kpis.md` (D1's two tables); `tests/unit/test_qa_files.py`
    (the two `escaped` problems on sample blocks; none for D-13 without the field, nor for
    a D-14 with `none` or an archived change).
  - Reuse: the snapshot run fixture of `tests/unit/test_notebooks.py`; the sample-block
    helpers of `tests/unit/test_qa_files.py` (`_defect_problems` and the well-formed
    block of its tests).
  - Design: D2 (the field), D6.
  - Signatures: none new (the notebook calls group 1's names).
  - Red: the notebook tests fail on the missing section; the `escaped` checks are a
    boundary guard that passes on today's log (no D-14), shown red by a sample.
  - Run: `uv run pytest tests/unit/test_notebooks.py tests/unit/test_qa_files.py -q
    --tb=line -rf`.

- [x] 2.2 Lead: the record, the first harvest and the notebook. Makes 2.1 pass.
  - Code: new `docs/team/kpis.md` (D1); `uv run python scripts/agent_costs.py harvest`
    (writes `docs/team/defects.csv` and re-kinds the `qa-end` calls); the notebook's
    KPI section (D6) and a run of `uv run python scripts/run_notebooks.py`;
    `notebooks/README.md`.
  - Design: D1, D6.

- [x] 2.3 Lead: the procedure and the docs (`docs-sync`).
  - Code: `qa/README.md` (D2); `.claude/skills/change-lifecycle/SKILL.md` and
    `.claude/skills/team-retro/SKILL.md` (D7); `docs/team/profile.md`;
    `docs/architecture/drivers.md`; `STRUCTURE.md`.
  - Design: D2, D7.
  - Run: `uv run python scripts/run_gates.py`.

## 3. The notebook's presentation (the UX review after the user's look at G2, L-60; test engineer, devops engineer, then Lead)

- [x] 3.1 Tests, as design.md D4 (`target_text`, `table`, `outlier_tables`, `Markdown`),
  D5 (the `≤` targets in G2's lines) and D6 (the rendered outputs) say.
  - Tests: `tests/unit/team/test_kpis.py`, `tests/unit/team/test_markdown.py` (new),
    `tests/unit/test_agent_costs.py` (the KPI lines' targets), `tests/unit/test_flow.py`
    (if it pins a KPI line), `tests/unit/test_notebooks.py` (the written copy shows the
    KPI table and the outlier tables as `text/markdown`).
  - Reuse: the fixtures and builders of `tests/unit/team/test_kpis.py`,
    `tests/support/notebook_runs.py`.
  - Design: D4, D5, D6.
  - Signatures: `markdown.Markdown(lines: list[str])` with `.text`, `_repr_markdown_()`,
    `__repr__()`; `kpis.outlier_tables(times: list[Row], tests: list[Row], qa: list[Row],
    changes: list[str], factor: float, top: int) -> list[str]`; `kpis.table` and
    `kpis.target_text` unchanged in signature.
  - Run: `uv run pytest tests/unit/team/test_kpis.py tests/unit/team/test_markdown.py
    tests/unit/test_agent_costs.py tests/unit/test_flow.py -q --tb=line -rf`.

- [x] 3.2 Code (devops engineer), as D4 and D5 say. Makes 3.1 pass, except the notebook's.
  - Code: `scripts/team_lib/markdown.py` (new), `scripts/team_lib/kpis.py`,
    `scripts/team_lib/kpi_outliers.py`, `scripts/team_lib/kpi_measure.py`.
  - Design: D4, D5.

- [x] 3.3 Lead: the notebook's cells (D6), a run on the real records, `notebooks/README.md`,
  the retro's wording, and a second UX look at the rendered sections.
  - Design: D6, D7.
  - Run: `uv run python scripts/run_gates.py`.
