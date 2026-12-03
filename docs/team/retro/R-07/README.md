# R-07 time analysis

The charts of retro R-07 (`docs/team/retro-log.md`, entry R-07) and how they were made. The
user asked for them on 2026-12-02 (L-53's evidence).

- `01-…08-*.svg`: the eight charts. `r07-time-analysis.html`: the same charts on one page
  (also published as a private artifact for the user).
- The one-off scripts that drew them (`r07_times.py`, `r07_qa_times.py`, `r07_charts.py`,
  `svgbars.py`, `build_page.py`) were retired by notebook-analytics (B-114, ADR-33): the
  notebook `notebooks/team-analytics.ipynb` draws the same eight charts again, from records
  committed in `docs/team/` (`agent-times.csv`, `lead-calls.csv`, `test-times.csv`,
  `qa-times.csv`), for the latest window of changes. The scripts are in git history before
  that change's commit (`git log -- docs/team/retro/R-07/scripts/`).
- `scripts/startup.py EXE DATA_HOME RUNS ROUNDS ARGS...` stays: the start-up measurement of
  check-hook-startup (RK-01's method; `WARMUP` sets the warm-up runs), not a chart.
- R-07's own data files stayed in that session's scratchpad, so its charts as drawn then
  cannot be drawn again; the notebook's charts are of later windows.
