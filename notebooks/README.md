# Notebooks

The agent team's analytics, as an executable Jupyter notebook (B-114, ADR-33).

- `team-analytics.ipynb`: costs, work, estimates, team time and suite time, sixteen charts
  in five sections. It reads only the committed records in `docs/team/`: the cost ledger
  (`agent-runs.csv`), the work records (`work-records.csv`), the estimates record
  (`estimates.md`), the time records (`agent-times.csv`, `lead-calls.csv`) and the suite
  times (`test-times.csv`, `qa-times.csv`).

The notebook is committed with its outputs, so its charts show without running it. Its
cells only call `scripts/team_lib` (the numbers, standard library only) and
`scripts/team_charts.py` (the charts, matplotlib): both are type-checked and fully covered
by the gates. A gate test runs the notebook on a small snapshot of records
(`tests/fixtures/team-records/`).

## Open it

In VS Code, open `team-analytics.ipynb` and pick the project's `.venv` as the kernel (after
`uv sync`). Jupyter Lab is not installed.

## Refresh it

Each retro refreshes the records and the notebook (`team-retro`, step 1), and so can anyone
on request:

```
uv run python scripts/agent_costs.py harvest     # the ledger, work and time records
uv run python scripts/suite_times.py tests       # one serial test run, about 2 minutes
uv run python scripts/suite_times.py qa          # every QA scenario alone, about 4 minutes
uv run python scripts/run_notebooks.py           # runs the notebook in place
```

Then commit the records and the notebook together. The runner fails on a cell error or a
stderr output, names the cell, and writes nothing for a failed notebook. It cleans the run's
metadata, so the same records give the same file. `--records DIR` runs it on other records
(an absolute path reaches the kernel as `TEAM_RECORDS`), and `--out DIR` writes the result
elsewhere.
