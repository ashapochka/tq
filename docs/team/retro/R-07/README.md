# R-07 time analysis

The charts of retro R-07 (`docs/team/retro-log.md`, entry R-07) and how they were made. The
user asked for them on 2026-12-02 (L-53's evidence); B-114 rebuilds this as executable
notebooks.

- `01-…08-*.svg`: the eight charts. `r07-time-analysis.html`: the same charts on one page
  (also published as a private artifact for the user).
- `scripts/`: the one-off scripts, kept as the record (not part of the gates' coverage, and
  linted with a written exemption until B-114):
  - `r07_times.py SINCE OUT_DIR`: agent runs (per role and change) and the Lead's tool calls,
    from the session transcripts in `~/.claude/projects/<project folder>/`;
  - `r07_qa_times.py OUT_CSV` (run from the repo root with `uv run python`): every QA scenario
    timed one by one through `scripts/qa_lib`, the runner unchanged;
  - `startup.py EXE DATA_HOME RUNS ROUNDS ARGS...`: the start-up measurement of
    check-hook-startup (RK-01's method; `WARMUP` sets the warm-up runs);
  - `svgbars.py`: plain-Python SVG bar charts; `r07_charts.py DATA_DIR OUT_DIR`: the eight
    charts and `summary.json`; `build_page.py`: the HTML page.
- The other inputs were one serial `pytest --durations=0 -n 0 --no-cov` run (`durations.txt`)
  and the QA runner's and the gates' own timing lines, collected from the transcripts and
  background task outputs (`runs_measured.csv`); those data files stayed in the session
  scratchpad.
