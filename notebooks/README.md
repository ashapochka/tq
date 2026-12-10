# Notebooks

The agent team's analytics, as an executable Jupyter notebook (B-114, ADR-33).

- `team-analytics.ipynb`: the KPIs and the outliers, then costs, work, estimates, team time
  and suite time, then the code metrics, seventeen charts, in seven sections. It reads only
  committed records: from `records/team/`, the cost ledger (`agent-runs.csv`), the work
  records (`work-records.csv`), the time records (`agent-times.csv`, `lead-calls.csv`), the
  suite times (`test-times.csv`, `qa-times.csv`), the defects record (`defects.csv`, which the
  harvest copies from `qa/DEFECTS.md`) and the code metrics record (`code-metrics.csv`,
  written at every CLOSE, ADR-44); from `docs/team/`, the estimates record
  (`estimates.md`) and the KPI record (`kpis.md`, the KPIs' targets and each role's time
  box; B-117). `scripts/team/team_lib/records.py` names both folders (ADR-38).

The KPI section shows one table, a column per window of 10 changes, oldest first, under a
line that sums up the newest window; each retro copies it (the output's Markdown, which is
also its plain text in the file) into its retro-log entry. Its outlier tables name the
agent runs, tests and QA scenarios that take 3 times their median or more; each retro
places one or two fixes for the largest (B-124).

The notebook is committed with its outputs, so its charts show without running it. Its
cells only call `scripts/team/team_lib` (the numbers, standard library only) and
`scripts/team/team_charts.py` (the charts, matplotlib): both are type-checked and fully covered
by the gates. A gate test runs the notebook on a small snapshot of records
(`tests/team/fixtures/team-records/`).

## Open it

In a browser (on Windows too: WSL forwards `127.0.0.1` to the host), serve the folder with
Jupyter Lab, which `uv run --with` lays over the project's environment for this run only
(no change to `pyproject.toml` or the lock):

```
uv run --with jupyterlab jupyter lab --no-browser --ip=127.0.0.1 --port=8888 \
    --ServerApp.root_dir=notebooks
```

and open the `http://127.0.0.1:8888/lab?token=...` link it prints (`uv run --with jupyterlab
jupyter server list` prints it again). In VS Code, open `team-analytics.ipynb` and pick the
project's `.venv` as the kernel (after `uv sync`).

## Refresh it

Each retro refreshes the records and the notebook (`team-retro`, step 1), and so can anyone
on request:

```
uv run python scripts/team/agent_costs.py harvest     # the ledger, work, time and defects records
uv run python scripts/suite_times.py tests            # one serial test run, about 2 minutes
uv run python scripts/suite_times.py qa               # every QA scenario alone, about 4 minutes
uv run python scripts/team/run_notebooks.py           # runs the notebook in place
```

Then commit the records and the notebook together. The runner fails on a cell error or a
stderr output, names the cell, and writes nothing for a failed notebook. It cleans the run's
metadata, so the same records give the same file. `--records DIR` runs it on one folder
that holds every record it reads, run records and carried records together, such as the
test snapshot `tests/team/fixtures/team-records/` (an absolute path reaches the kernel as
`TEAM_RECORDS`), and `--out DIR` writes the result elsewhere.
