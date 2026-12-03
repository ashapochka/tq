# Proposal

## Why

The user asked to "make all project stats and analytics reports and charts into executable
jupyter notebooks to improve both visualization and reproducability" (B-114). Today the
cost and work reports are text tables from `scripts/agent_costs.py`, and the estimates are a
hand-kept table. R-07's eight time charts came from one-off scripts whose data stayed in a
session scratchpad, so nobody can draw them again. Retro R-08 is where these reports are
used next, so this change lands before it.

## What Changes

- **Time records, harvested**: `agent_costs.py harvest` also writes two committed records
  from the session transcripts. `docs/team/agent-times.csv` holds one row per agent run
  (start, end, minutes). `docs/team/lead-calls.csv` holds one row per Lead command of a
  known kind (gate run, QA pass, red check and so on), with its seconds, including commands
  run in the background. Like the cost ledger, their rows outlive Claude Code's transcript
  cleanup.
- **Suite times, measured**: a new `scripts/suite_times.py`. `tests` runs the test suite
  once serially and writes `docs/team/test-times.csv` (one row per test: layer, area,
  seconds). `qa` times every QA scenario one by one through the QA runner's library and
  writes `docs/team/qa-times.csv`. A retro runs both.
- **Chart data in `scripts/team_lib`**: standard-library functions read the records
  (including the estimates table) and return the numbers each chart draws. They are
  type-checked and fully covered like every script (ADR-18). The records folder is
  `docs/team`, or the absolute path in `TEAM_RECORDS`.
- **One notebook, `notebooks/team-analytics.ipynb`** (the user at G1), with five sections:
  costs, work, estimates, team time (R-07's charts 1-3) and suite time (R-07's charts 4-8).
  It is thin: each of its 16 charts is one line calling a typed, covered chart helper
  (`scripts/team_charts.py`, the only module that imports matplotlib) on a `team_lib`
  result. Its PNG outputs are committed to git.
- **The notebook runner**: a new `scripts/run_notebooks.py` executes notebooks with
  nbclient on an ipykernel kernel. It fails on a cell error or a stderr output, cleans the
  run's metadata so the same records give the same bytes, and writes them in place
  or into a folder. A retro runs it on `docs/team` and commits the outputs.
- **The gate**: a test runs every notebook on a small fixed snapshot of records under
  `tests/fixtures/` into a temporary folder, and checks that every committed notebook is
  clean. ADR-26's pytest arguments do not change.
- **Dependencies**: `nbclient`, `ipykernel` and `matplotlib` join the `dev` group. The
  product stays standard-library only at run time (ADR-01).
- **R-07's scripts retire**: the five chart and timing scripts give way to the notebook.
  `startup.py`, the start-up measurement of RK-01, stays.
- **The retro** refreshes the suite times and the notebook, and commits them with the
  ledger.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The notebook is team tooling; `tq` and its specs do not change.

## Impact

- Backlog: B-114
- Related, not completed: B-117 (the team's KPIs, the next change, reported in this
  notebook); B-98 (split-test-sets, which may read `test-times.csv`); B-113 (publishing,
  where the GitHub view of the committed charts is checked first).
- Decision: ADR-33 (proposed), from the `/stack` comparison and its spike. It extends
  ADR-01 (dev dependencies only), ADR-18 (logic in covered scripts) and ADR-26 (no change
  to the gate's arguments).
- Tests (test engineer): new `tests/unit/team/` (`test_team_times.py`, `test_records.py`,
  `test_analysis.py`, `test_time_analysis.py`, `test_suite_times.py`,
  `test_run_notebooks.py`, `test_team_charts.py`); `tests/unit/test_agent_costs.py`; new
  `tests/unit/test_notebooks.py`; new fixtures `tests/fixtures/team-records/` and
  `tests/fixtures/notebooks/`.
- Code (devops engineer): `scripts/agent_costs.py`, `scripts/team_lib/transcripts.py`; new
  `scripts/team_lib/times.py`, `records.py`, `estimates.py`, `analysis.py`,
  `time_analysis.py`; new `scripts/suite_times.py`, `scripts/run_notebooks.py` and
  `scripts/team_charts.py`;
  `pyproject.toml`, `uv.lock`.
- Lead: new `notebooks/` (the notebook and a README); the records' first harvest and
  measurement; `docs/team/retro/R-07/` (the README, the five scripts deleted);
  `.claude/skills/team-retro/SKILL.md`; `docs/team/profile.md`; `STRUCTURE.md`;
  `README.md`; ADR-33 and the decision index; `docs/architecture/risks.md`; `BACKLOG.md`;
  `PLAN.md`.
- Not changed: the product, its specs, the gate command, the agents' files, `CLAUDE.md`.

## Assumptions

- The Lead writes the notebook: `notebooks/` lies outside every maker's lane, and no guard
  changes. Their logic is in `team_lib`, in the devops engineer's lane.
- The session transcripts in `~/.claude/projects/` still hold the runs since the first
  sessions in late November, so the first harvest fills the time records back. Runs whose
  transcripts are gone have no time row.
- A Lead command started in the background ends when the task notification carrying its
  tool-use id arrives. A background command with no such notification gets no seconds.
- The kernel is the project's virtual environment's `python3` kernelspec, which ipykernel
  installs. The spike found no other on this machine.
- R-07's charts are not drawn again for R-07's window: the notebook draws the latest window
  of changes. R-07's SVGs and page stay as the record.
