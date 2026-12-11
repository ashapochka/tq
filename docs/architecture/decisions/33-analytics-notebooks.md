# ADR-33 The team's analytics are Jupyter notebooks run by nbclient, with matplotlib PNG charts and cleaned outputs committed at retros
- status: accepted
- date: 2026-12-03
- origin: notebook-analytics

## Context

- B-114: the user asked to "make all project stats and analytics reports and charts into
  executable jupyter notebooks to improve both visualization and reproducability". Today the
  cost and work reports are text tables from `scripts/agent_costs.py`, the estimates are a
  hand-kept table (`docs/team/estimates.md`), and R-07's eight charts came from one-off
  scripts in `docs/team/retro/R-07/scripts/` whose data stayed in a session scratchpad, so
  they cannot be drawn again.
- The user's answers at notebook-analytics' interview (2026-12-03) fix the requirements:
  notebooks in `notebooks/` at the root; committed with their outputs; re-executed on the
  real records and re-committed at each retro, or on request; static charts; executed by a
  test in the gate against a fixed data snapshot; the time data harvested into committed
  CSVs rather than read from the transcripts; the text reports of `agent_costs.py` kept for
  G2; all eight R-07 charts rebuilt.
- ADR-01: the product has no runtime dependency; the `dev` group may grow. ADR-18: the
  source and the scripts are fully branch-covered and type-checked strict; the notebooks
  are neither, so their logic must live in `scripts/team_lib`. ADR-26: the gate's pytest
  arguments and `testpaths` are fixed by fitness tests; every warning is an error.
- The `/stack` comparison of 2026-12-03 (the `stack-evaluator` run of notebook-analytics,
  sources fetched that day) weighed the options below against QS-03, QS-04, QS-05 and the
  team-turnaround driver, and asked for a spike.
- The spike (2026-12-03, a scratch project on this machine's CPython 3.13 with nbclient
  0.11.0, nbformat 5.11.1, ipykernel 7.4.0, jupyter-client 8.10.0, matplotlib 3.11.2,
  numpy 2.5.5): no warning reached the pytest process under `filterwarnings = ["error"]`;
  three cleaned runs of one notebook on the same records were byte-identical (one PNG
  chart, 40 KB); one notebook took 1.2-1.3 s with the kernel start; the virtual
  environment grew by about 170 MB; mypy strict reports one `no-untyped-call` for
  `nbformat`'s functions (the package ships `py.typed`); the kernel's coverage data
  arrived in one run of two, and left no file outside the data folder; a records path
  relative to the repository fails, since the kernel runs in `notebooks/`; the first run on
  a cold matplotlib cache failed once on a stderr output that a rerun did not repeat
  (likely matplotlib's "building the font cache" message, logged after 5 s); the kernel
  prints one log line about TCP transport outside pytest's capture.

## Decision

1. **Format and place.** Notebooks are `.ipynb` files (nbformat 4, every cell with an id)
   in `notebooks/`; the analytics are one notebook with a section per topic (the user at
   notebook-analytics' G1). Every computation lives in `scripts/team_lib`, standard library
   only, returning plain data (lists, tuples, dataclasses). Every chart is drawn by
   `scripts/team_charts.py`, the one typed and covered module that imports matplotlib. A
   code cell holds no compound statement (no loop, branch, `with`, `try`, `match` or
   definition): imports, assignments and expressions calling `team_lib` and
   `team_charts`. Fitness tests check that `team_lib`
   imports only the standard library, that no other script imports matplotlib, and (the
   runner's committed-notebook check, rule 5) the cells' statements.
2. **Data.** Notebooks read only committed records: the CSV and Markdown files of the
   records folder. The folder is `docs/team` unless the environment variable
   `TEAM_RECORDS` names an absolute path; a relative value is refused. The transcripts are
   read only by `agent_costs.py harvest`, which writes the time records too.
3. **Execution.** `nbclient` and `ipykernel` run the notebooks, through one script,
   `scripts/run_notebooks.py`: each notebook in its own kernel (`python3`, the project's
   virtual environment; a test asserts that a cell's `sys.executable` is the runner's), with the notebooks folder as working directory, a per-cell
   timeout, and `TEAM_RECORDS` set. It fails on a cell error and on any stderr output
   except matplotlib's font-cache message, and writes the cleaned notebook (rule 5) in
   place or into an output folder. The retro runs it on `docs/team`; the gate's test runs
   it on a snapshot under `tests/fixtures/` into a temporary folder, never into
   `notebooks/`. ADR-26's arguments do not change.
4. **Charts.** matplotlib, inline PNG, default fonts. Outputs hold only `text/plain`,
   `text/markdown` and `image/png`, plus stdout streams.
5. **Committed outputs.** The runner removes each cell's `metadata.execution` and pins the
   notebook's `kernelspec` and `language_info` to fixed values, and writes JSON with sorted
   keys, one-space indent and a final newline. Execution counts stay. A fitness test checks
   every committed notebook (no execution metadata, no error or stderr output, only the
   allowed output types, every cell with an id, the pinned metadata) and is shown to fail
   on a broken sample.
6. **Typing.** mypy's `untyped_calls_exclude = ["nbformat"]`, with this record as the
   reason; no other override.

## Options considered

Scored by the `stack-evaluator` (1-5 per driver; weights QS-03 3, QS-04 2, QS-05 2,
turnaround 1; the most is 40).

| Part | Option | Total | Why not |
|---|---|---|---|
| Execution | **nbclient on ipykernel, one runner (chosen)** | 31 | |
| Execution | `nbconvert --execute` | 30 | The same engine with the HTML template stack; added when an HTML export is wanted |
| Execution | nbmake (pytest plugin) | 25 | Collects `.ipynb` itself, so the gate needs a path or a new `testpaths`, which ADR-26's fitness tests forbid; no release since 2024-12; needs a second tool to write outputs |
| Execution | papermill | 25 | Many more dependencies; writes timestamped metadata that would need stripping |
| Execution | text reports and one-off scripts (today) | 25 | Fails the requirement; R-07's data was lost |
| Charts | **matplotlib, PNG (chosen)** | 30 | |
| Charts | hand-written SVG in `team_lib` (R-07's `svgbars.py`) | 27 | Every chart type becomes the project's own code; GitHub's rendering of SVG outputs unverified |
| Charts | seaborn | 27 | matplotlib plus pandas, whose types need stubs under mypy strict |
| Charts | altair with vl-convert | 25 | JavaScript by default; a 33.5 MB native wheel |
| Charts | plotly with kaleido | 19 | Kaleido v1 needs an installed Chrome; JavaScript by default |
| Outputs | **the runner cleans metadata, a fitness test keeps it (chosen)** | 36 | |
| Outputs | Jupytext pairing (`.py` beside each `.ipynb`) | 33 | Two files per notebook and a sync check; the fallback if the reviewer finds cell JSON hard to read |
| Outputs | nbstripout `--keep-output` as a git filter | 30 | Set up per clone outside the repository |
| Outputs | nbdime as git diff driver | 23 | Per machine; GitHub's support unverified |
| Outputs | commit as executed | 21 | Timing and version metadata change on every run |

## Consequences

- R-07's charts and the team's trends are drawn again from committed records by one
  command; the same records give the same bytes. R-07's chart scripts retire.
- A broken notebook fails the gate. The gate's pytest run grows by its kernel tests: the
  notebook's run on the snapshot and the runner's own tests, about 10 kernel starts and
  about 15 s on one worker under coverage at notebook-analytics' build, before its review
  rounds added kernel tests (the serial sum in the test times record at its G2: 27.0 s) (the spike's 1.3 s
  counted one notebook). They are spread over several test files so the gate's workers
  share them. At notebook-analytics' G2 the gate's median grew by 7.0 s (32.3 s to 39.4 s,
  3 runs each), which the user accepted; more than 5 s of further growth goes to the user,
  and B-123 cuts the kernel starts.
- The virtual environment grows by about 170 MB (matplotlib, numpy, the kernel stack); the
  lock held an older numpy for Python 3.11 (until 2026-12-11, when the floor rose to 3.13
  and `uv lock` dropped the markers below 3.13: raise-python-floor, B-190).
- One notebook starts one kernel in the gate, not one per topic; a failing cell holds back
  the whole refresh, which the gate's run on the snapshot catches first.
- The reviewer reads notebook cells as JSON, and each chart as one long changed line at a
  retro; about 30-80 KB of PNG per chart per retro in the history.
- The kernel's coverage data may or may not arrive; `team_lib` is covered by its own unit
  tests, so the gate does not depend on it.
- Deferred: nbconvert (when an HTML export is wanted), Jupytext (when the reviewer asks at
  a retro), checking the GitHub view (at publish-on-github, B-113).
