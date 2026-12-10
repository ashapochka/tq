# Proposal

## Why

B-186: the user asked to "regularly compute standard code metrics (LOC, complexity, number of
files, % of coverage, etc.) using standard code analysis/metric computation tools", so that
growth and complexity show as trends. Today the team has costs, times and KPIs per change but no
figure for the size or the complexity of the code itself: the gate's `fail_under = 100` keeps the
branch percentage at 100 at every passing gate, and ruff's C901 cap (8) counts less than the
standard definition, so neither shows a trend.

## What Changes

- **A metrics script in the team core**, `scripts/team/code_metrics.py`, with two actions:
  `record` measures the working tree and appends one dated row per area (`src`, `scripts`,
  `tests`) to a new run record, `records/team/code-metrics.csv`, then prints the comparison with
  the previous run; `backfill` writes one row per archived change from git history, at the commit
  that archived it, without coverage.
- **The figures** per area: files, functions, lines (total, code, logical, comments, multi-line
  strings, blank), cyclomatic complexity (mean and maximum), maintainability index (mean and
  minimum), and the coverage counts (statements and branches, measured and covered, and the
  branch percentage), with the Python, radon and coverage versions. They come from radon (a new
  `dev` dependency) and from coverage.py's JSON report of the gate's own `.coverage` file; no
  second test run (ADR-44, proposed in this change).
- **The areas come from the repository map**: a new key `metric areas`, set on the entries
  `src/`, `scripts/` and `tests/`, and a new key `code metrics record` on the record's entry.
- **The lifecycle**: CLOSE writes a row after the archive (`close.md`); the retro's gathering
  returns the change between the first and last row of its window (`team-retro` step 1); the
  profile's Scripts list names the command.
- **The notebook**: `notebooks/team-analytics.ipynb` gains a "Code metrics" section: one markdown
  cell and one figure of trend lines per area. The chart data come from a new module
  `team_lib/metrics_analysis.py`, the drawing from `team_charts.py`.
- **Documentation**: ADR-44 (the tools and the record), RK-52 in the risk register (both drafted
  before this proposal).

`tq` itself does not change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The metrics script is team tooling; `tq` and its specs do not change (`skip_specs: true`).

## Impact

- Backlog: B-186
- Decision: ADR-44 (new, `proposed` until G2), RK-52 (new).
- Tests (test engineer): `tests/team/unit/` (six new files and two extended), `tests/shared/unit/`
  (one new file and one extended), the fixtures `tests/team/fixtures/metrics-tree/` and
  `tests/team/fixtures/team-records/code-metrics.csv`; at VERIFY also
  `tests/shared/unit/test_team_adoption_shared.py` (new), `tests/support/map_key_checks.py`,
  `tests/tooling/unit/test_notebooks.py` and `tests/team/team_support/metrics_tree.py`.
- Code (devops engineer): `scripts/team/code_metrics.py`, `scripts/team/team_lib/code_metrics.py`,
  `metrics_record.py`, `metrics_compare.py`, `metrics_backfill.py`, `metrics_analysis.py`, and
  at VERIFY `metrics_coverage.py` and `metrics_tools.py` (D10), `scripts/team/team_charts.py`;
  `pyproject.toml` and `uv.lock` (radon).
- Lead: `STRUCTURE.md`, `records/team/code-metrics.csv` (its header, then the backfilled rows),
  `docs/team/profile.md`, `notebooks/team-analytics.ipynb` and `notebooks/README.md`,
  `close.md`, `propose.md` (L-75), `team-retro` step 1, `team-adoption` step 3 (radon), ADR-44
  and its status, the decisions index, RK-52, the lessons record (L-75), and `PLAN.md` and
  `BACKLOG.md` (this change in progress; B-191 parked at G1).
- Not changed: the product, its specs, the gate command.

## Assumptions

- The script runs under `uv run`, so `sys.executable` is the project's environment and carries
  radon and coverage.
- `.coverage` is the combined data file the gate command's run leaves in the project root
  (ADR-44, Context).
- Metrics are measured on the working tree, not on the last commit; a row records whether the
  tree had uncommitted changes under a measured area.
- Light-lane fixes get no row of their own: their code shows in the next change's row (D9).
