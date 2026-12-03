# Design: notebook-analytics

## Interview

Asked 2026-12-03, three rounds:

- **Where:** `notebooks/` at the repository root; the logic in `scripts/team_lib`.
- **Outputs:** committed with their outputs (charts show on GitHub), not stripped.
- **Gate:** a test executes every notebook against a small fixed data snapshot.
- **Time data:** the harvest commits derived CSVs; the notebooks never read the transcripts.
  Test and QA timings come from a measuring command and are committed too.
- **Refresh:** at each retro, and on request; not at every CLOSE.
- **Charts:** static images.
- **Text reports:** kept; `agent_costs.py report` and `work` stay for G2, and the notebooks
  add the trends.
- **Scope:** all eight R-07 charts here, including the measuring command for the test and QA
  times (the user accepted the higher estimate).

At G1 (2026-12-03) the user asked why five notebooks rather than one with sections, its code
kept small by the library; they approved "apply with one notebook": one notebook
`notebooks/team-analytics.ipynb` with five sections, and every chart drawn by a typed,
covered helper `scripts/team_charts.py`, so each chart cell is one line (D6, D9).

## Context

- The ledger `docs/team/agent-runs.csv` (one row per run and model; Lead sessions have change
  `session`), the work records `docs/team/work-records.csv` (findings as `F-01:minor ...`,
  record `yes`, `missing` or `malformed`) and the estimates record `docs/team/estimates.md`
  (one Markdown table row per archived change, a dash for "not recorded") are written by
  `scripts/agent_costs.py harvest` and by the Lead at CLOSE.
- `team_lib.transcripts.runs` walks `~/.claude/projects/<repo folder>/`: `*.jsonl` are Lead
  sessions, `*/subagents/agent-<id>.jsonl` are agent runs with a `.meta.json` beside them
  (`agentType`, `description`). Every transcript line carries a `timestamp` (ISO 8601, UTC,
  `Z`). A Lead tool call is an `assistant` record with a `tool_use` block (`id`, `name`,
  `input`); its result is a later `user` record with a `tool_result` block whose
  `tool_use_id` matches. A background Bash call (`input.run_in_background` true) answers at
  once; its end is the task notification that holds `<tool-use-id>ID</tool-use-id>`. A
  transcript writes it in one of three forms, depending on when it arrives (seen in this
  change's own session): a `queue-operation` record (`operation` `enqueue`) with the text in
  `content`; an `attachment` record of type `queued_command` with the text in
  `attachment.prompt`; or a `user` record whose `message.content` is the text as a string.
  Records of type `api-request-blob` carry no timestamp.
- R-07's one-off scripts (`docs/team/retro/R-07/scripts/`) show what the charts need:
  `r07_times.py` (agent runs and Lead calls from transcripts, `kind_of`), `r07_qa_times.py`
  (each QA scenario timed through `qa_lib`), `r07_charts.py` (the eight charts).
- ADR-33 (proposed) settles the tools: nbclient on ipykernel, matplotlib PNG, the runner's
  clean-up and the fitness test, mypy's `untyped_calls_exclude`.
- Every script module stays within 200 lines and every function within the complexity limit
  (`tests/unit/test_architecture.py`, ruff `C901` at 8); coverage is 100% of branches of
  `scripts/` (ADR-18); every warning is an error.

## Decisions

### D1 The time records and the harvest

`agent_costs.py harvest` also writes two records, with the same file handling as the ledger
(`team_lib.csvfile`: a header check on read, an atomic write).

`docs/team/agent-times.csv`, one row per agent run (not Lead sessions), key `run_id`:

```
run_id,date,change,agent,start,end,minutes
```

`start` and `end` are the first and last `timestamp` in the run's transcript, as written
there; `date` is the UTC day of `end`; `minutes` is `end - start` in minutes with two
decimals (`f"{m:.2f}"`). A transcript with no timestamped line gives no row.

`docs/team/lead-calls.csv`, one row per Lead Bash call of a known kind, key `call_id` (the
tool-use id):

```
call_id,session,date,change,kind,start,seconds,mode
```

- `kind` is `kind_of(command)`, the first rule that matches, else no row:

  | Kind | A simple command of the command (below) that |
  |---|---|
  | `fixes` | runs `flow.py fixes` |
  | `gates` | runs `run_gates.py`, or `flow.py green` |
  | `qa pass` | runs `flow.py qa-start`, `flow.py qa-end`, or `qa_run.py` |
  | `red check` | runs `flow.py red` |
  | `review diff` | runs `flow.py verify`, or `review_diff.py` |
  | `cost report` | runs `flow.py report`, or `agent_costs.py` |
  | `targeted tests` | runs pytest: it starts with `pytest`, `uv run pytest`, or `<python> -m pytest` |
  | `openspec` | has the first word `openspec` |
  | `install` | starts with `uv tool install` |
  | `commit` | starts with `git commit` |

  A simple command is a piece of the command split at `;`, `&&`, `||`, `|` and line ends,
  with its leading spaces and any `VAR=value` words removed. It runs a script when, after an
  optional `uv run` and an optional `<python>` word, its first word is the script's name or
  a path ending `/<name>`; for `flow.py <task>`, the next word is the task. `<python>` is a
  word `python`, `python3`, or a path ending `/python` or `/python3`. A command that only
  mentions a script or a tool (`cat openspec/changes/...`, `grep -n run_gates.py README.md`,
  a commit message that names `qa-end`) is of no kind. (The first harvest on the real
  transcripts, at this change's BUILD, counted 1,045 commands that only mention the
  `openspec/` folder and 324 that only mention pytest; the code review found the same for
  the script rows, corrected during apply.)

- `change` is the change named by the latest `[name]` prefix of a tool call's
  `description` in the session up to and including this call, `adhoc` names ignored;
  `adhoc` before any.
- `mode` is `background` when `input.run_in_background` is true, else `foreground`.
  `seconds` (one decimal) runs from the call's record to its `tool_result` (foreground) or,
  for a background call, to the first later timestamped line of the transcript whose raw
  text holds `<tool-use-id>ID</tool-use-id>` (any of the three forms above; the call's own
  immediate `tool_result` does not hold it); empty when that end is missing.
- `start` is the call's `timestamp`; `date` its UTC day.

Merging keeps rows whose transcript is gone and replaces a row by its key; rows sort by
`(date, key)`. The harvest's output gains one line after today's first:

```
timed <n> agent runs and <m> Lead calls
```

A write failure of either file prints `cannot write the time records: <error>; the ledger
and the work records were written, so run harvest again to finish` and exits 3 (as today's
work-records failure).

`transcripts.runs` is split so the harvest walks the files once per purpose:

- `transcripts.files(project: Path) -> Iterator[TranscriptFile]`, where `TranscriptFile` is a
  frozen dataclass `(path: Path, run_id: str, agent: str, change: str)`: sessions first
  (`agent` `lead`, `change` `session`), then subagents, in today's order. `runs(project,
  repo)` becomes `read_run` over `files(project)`, unchanged in what it yields.

`team_lib/times.py` (new):

- `AGENT_TIMES_HEADER: list[str]`, `LEAD_CALLS_HEADER: list[str]` (as above)
- `kind_of(command: str) -> str | None`
- `agent_time(file: TranscriptFile) -> Row | None`
- `lead_calls(file: TranscriptFile) -> list[Row]`
- `merge(existing: list[Row], new: list[Row], key: str) -> list[Row]`
- Unreadable lines are skipped, as `read_run` does; a missing file gives no row.

New hidden options of `agent_costs.py` (like `--ledger`): `--agent-times PATH` and
`--lead-calls PATH`, defaulting to the two files above.

`team_lib/harvest.py` (new; the harvest's body moved out of `agent_costs.py` for its size,
corrected during apply): `timing`, `Harvested`, `collect(project, repo, prices)`, and
`harvest(files: HarvestFiles) -> int`, where `HarvestFiles` is a frozen dataclass `(repo:
Path, home: Path, ledger: Path, records: Path, agent_times: Path, lead_calls: Path, prices:
Path)` that `agent_costs.py` builds from its options, so the library does not read the
script's option names (architecture review F-05). It prints the harvest's lines and
returns its exit status, as above; the harvest is its one caller.

### D2 The records folder and the estimates record

`team_lib/records.py` (new):

- `RECORDS_VARIABLE = "TEAM_RECORDS"`
- `records_dir(environ: Mapping[str, str], default: Path) -> Path`: the variable's value
  when it is an absolute path; `default` when it is unset or empty; a relative value raises
  `ValueError("TEAM_RECORDS must be an absolute path, not '<value>'")`.
- `default_records() -> Path`: `<repository>/docs/team`, from the module's own location.
- `path(name: str) -> Path`: `records_dir(os.environ, default_records()) / name`.
- `load(name: str) -> list[Row]`: reads the CSV record `path(name)` with the header its
  first line gives (the notebooks' one entry point for CSV records). A missing file raises
  `FileNotFoundError` naming the path (not an empty list: a chart must not draw empty
  silently); `OSError` and `ValueError` propagate with the file named.

`team_lib/estimates.py` (new):

- `Estimate`, a frozen dataclass: `change: str` (the archive name without its
  `YYYY-MM-DD-` prefix), `archived: str`, `size: str | None`, `groups: int | None`,
  `files: int | None`, `cost_low: float | None`, `cost_high: float | None`,
  `cost: float | None`, `minutes_low: int | None`, `minutes_high: int | None`,
  `minutes: int | None`.
- `read_estimates(path: Path) -> list[Estimate]`: the rows of the one table whose header is
  the record's (`| Change | Archived | Size | Groups | Files | Estimate USD | Actual USD |
  Estimate min | Actual min |`), in order. A cell holding only `-` or `–` is `None`; a range
  is `<low>-<high>`. A row with another number of cells, or a cell that is neither a dash, a
  number nor a range where one is expected, raises `ValueError("<path>: line <n>: <reason>")`.

### D3 The chart data

Pure functions over the rows the readers return. A chart's label order is part of its
contract: the largest first, unless stated.

`team_lib/analysis.py` (new):

- `actual_costs(estimates: list[Estimate], last: int) -> list[tuple[str, float]]`: the last
  `last` estimates with an actual cost, in archive order, as `(change, cost)`.
- `last_changes(estimates: list[Estimate], last: int) -> dict[str, int]`: the window: the
  last `last` estimates with actual minutes, in archive order, change to G1-to-G2 minutes.
- `cost_by(rows: list[Row], field: str) -> list[tuple[str, float]]`: the ledger's
  `cost_usd` summed by `field` (`agent` or `model`); rows without a cost count 0.
- `DAY_LEGEND = ["Lead sessions", "agents"]`
- `cost_per_day(rows: list[Row]) -> list[tuple[str, list[float]]]`: `(date, [lead,
  agents])` by date order, the stacks of `DAY_LEGEND`; `lead` is the rows with agent `lead`.
- `runs_by_record(records: list[Row]) -> list[tuple[str, dict[str, int]]]`: per agent, the
  count of runs by `record` (`yes`, `missing`, `malformed`), the most runs first.
- `findings_by_severity(records: list[Row]) -> list[tuple[str, dict[str, int]]]`: per agent
  with at least one finding, the count by severity (`blocker`, `major`, `minor`, `nit`, as
  written).
- `as_stacks(counts: list[tuple[str, dict[str, int]]]) -> tuple[list[str], list[tuple[str,
  list[float]]]]`: the keys (by total, largest first; ties by name) and, per label in the
  given order, its counts in that key order (0 where absent): the shape `team_charts.bars`
  stacks.
- `estimate_outcomes(estimates: list[Estimate]) -> dict[str, dict[str, int]]`: for `cost`
  and `minutes`, how many estimates with both a range and an actual came in `below`,
  `inside` (bounds included) and `above` the range.
- `outcome_lines(estimates: list[Estimate]) -> list[str]`: one line per measure of
  `estimate_outcomes`, `<measure>: <below> below, <inside> inside, <above> above`, `cost`
  first (the notebook prints them; corrected during apply, from a `for` loop in a cell).
- `ranges(estimates: list[Estimate], measure: str, last: int) ->
  list[tuple[str, float, float, float]]`: `(change, low, high, actual)` for `cost` or
  `minutes`, the last `last` with all three, in archive order.

`team_lib/time_analysis.py` (new):

- `ROLE_GROUPS: dict[str, tuple[str, ...]]`, in this order: `makers` (`test-engineer`,
  `software-engineer`, `devops-engineer`), `reviewers` (`spec-reviewer`, `code-reviewer`,
  `solution-architect`, `ux-reviewer`, `prompt-auditor`), `QA engineer` (`qa-engineer`).
- `minutes_by_role(times: list[Row], changes: list[str]) -> list[tuple[str, float]]`: agent
  minutes summed by `agent` over the runs of those changes.
- `minutes_per_change(times: list[Row], window: Mapping[str, int]) ->
  tuple[list[str], list[tuple[str, list[float]]]]`: the roles present (by total, largest
  first) and, per change of the window in its order, labelled `<change> (<minutes> min
  G1-G2)`, the minutes per role in that role order.
- `where_time_goes(times: list[Row], calls: list[Row], changes: list[str]) ->
  list[tuple[str, float]]`, in minutes, largest first, with these labels: `makers`,
  `reviewers`, `QA engineer`, `other agents` (every other agent), `gate runs` (calls of
  kind `gates`), `QA passes and fixes runs` (kinds `qa pass` and `fixes`). Calls without
  seconds count 0.
- `test_time_by(rows: list[Row], field: str, top: int) -> list[tuple[str, float]]`: the
  test times summed by `layer` or `area`, the `top` largest.
- `slowest(rows: list[Row], label: str, top: int) -> list[tuple[str, float]]`: the `top`
  rows with the most `seconds`, labelled by the field `label` (`test` or `id`).
- `qa_time_by_area(rows: list[Row], top: int) -> list[tuple[str, float]]`: QA seconds per
  area (a scenario counts in each of its areas; one without areas counts as `none`).

### D4 The suite times

`scripts/suite_times.py` (new): `uv run python scripts/suite_times.py {tests,qa} [--out
FILE]`.

- `tests` runs `<python> -m pytest --durations=0 --durations-min=0 -n 0 --no-cov -q -p
  no:cacheprovider` in the repository and writes `docs/team/test-times.csv`:
  `test,layer,area,seconds`, one row per test (setup, call and teardown summed), the most
  seconds first, seconds with three decimals. `layer` is the second path part (`unit`,
  `features`, `e2e`); `area` is R-07's: `unit/<folder>` for a test in a folder under
  `tests/unit/`, `features/<name>` for `tests/features/test_<name>.py`, else the path's
  second and third parts without `.py`.
- `qa` installs `tq` once through `qa_lib.files.install_tq` (ADR-32's 2-second wait included),
  loads the scenarios with `qa_lib.files.load_scenarios`, runs each alone through
  `qa_lib.runner.run_scenarios` with a 60-second timeout, and writes
  `docs/team/qa-times.csv`: `id,title,areas,seconds,outcome`, in scenario order, `areas`
  the scenario's tags sorted and joined by spaces, seconds with two decimals, `outcome` the
  result's status.
- Output on success: `wrote <n> rows to <path> (<s> s in all)`, exit 0. A passing test run
  whose output has no durations: `the test run gave no durations; nothing was written`,
  exit 1.
- A test run that fails: `the test run failed (exit <n>); nothing was written`, exit 1. The
  test run has a timeout of 1800 s; one that runs past it: `the test run timed out after
  1800 s; nothing was written`, exit 1.
  Errors reading or writing: `cannot <read the QA scenarios|write <path>>: <error>`, exit 3.
  An install of `tq` that fails (`install_tq` raises `subprocess.CalledProcessError`,
  `qa_lib`'s `SandboxError` or `OSError`): `cannot install tq: <error>`, exit 3, nothing
  written.
- Public: `parse_durations(text: str) -> dict[str, float]`, `layer_of(test: str) -> str`,
  `area_of(test: str) -> str`, `test_rows(durations: dict[str, float]) -> list[Row]`,
  `main(argv: list[str] | None = None) -> int`.

### D5 The notebook runner

`scripts/run_notebooks.py` (new): `uv run python scripts/run_notebooks.py [--records DIR]
[--out DIR] [NAME ...]`.

- `NAME` is a notebook's file name in `notebooks/`, with or without `.ipynb`; none means
  every `notebooks/*.ipynb`, sorted. A hidden `--notebooks DIR` (tests) replaces the folder,
  and a hidden `--timeout SECONDS` (tests; default 120) the per-cell timeout, which the
  timeout message then names.
- `--records` (default `docs/team`) is made absolute and given to the kernel as
  `TEAM_RECORDS`. `--out` writes the notebooks there; without it, in place.
- Each notebook runs in its own `python3` kernel through `nbclient.NotebookClient`, its
  folder as working directory, a timeout of 120 s per cell.
- Per notebook it prints `ran <name> in <s> s` (one decimal), or one of:
  - `<name>: cell <n> failed: <ename>: <evalue>` (a cell error; `n` counts from 1 over all
    cells);
  - `<name>: cell <n> wrote to stderr: <the first line>`;
  - `<name>: cell <n> timed out after 120 s` (a cell that runs past the timeout; the kernel
    is shut down and the run goes on with the next notebook).
  - `<name>: the kernel died in cell <n>` (the kernel exits during a cell, nbclient's
    `DeadKernelError`);
  - `<name>: cannot start the kernel: <error>` (`jupyter_client`'s `NoSuchKernel`, or a
    `RuntimeError` from a kernel that does not answer at start, before any cell started); a
    `RuntimeError` after a cell started is `<name>: cell <n> failed: RuntimeError: <error>`.
  Each of these counts the notebook as failed, and the run goes on with the next notebook.
  In a stderr output, the lines that start `Matplotlib is building the font cache` are
  removed; an output left empty is dropped from the outputs, and one with other lines is a
  failure naming its first other line (ADR-33). A failed notebook is not written.
- Last line: `notebooks run: <n>, failed: <m>`; exit 1 when `m` > 0, else 0. A name with no
  notebook: `no notebook named '<name>' in <folder>`, exit 2, before any run. A records
  folder that does not exist: `no records folder <path>`, exit 2. An `--out` folder that does
  not exist: `no output folder <path>`, exit 2. All three are checked before any run.
- The written notebook is `clean(notebook)` dumped as
  `json.dumps(notebook, indent=1, sort_keys=True, ensure_ascii=False) + "\n"`.
- `clean(notebook: dict[str, Any]) -> dict[str, Any]`: removes every cell's
  `metadata.execution`; sets `metadata.kernelspec` to `{"display_name": "Python 3
  (ipykernel)", "language": "python", "name": "python3"}` and `metadata.language_info` to
  `{"name": "python"}`. Pure: returns a new dict.
- `problems(notebook: dict[str, Any]) -> list[str]`, the committed-notebook check, one line
  each, in cell order:
  `cell <n>: execution metadata`, `cell <n>: no id`, `cell <n>: error output`,
  `cell <n>: stderr output`, `cell <n>: output type <mime> not allowed` (allowed:
  `text/plain`, `text/markdown`, `image/png`; stdout streams), then `kernelspec not pinned`,
  `language_info not pinned`. Also, per code cell, `cell <n>: a <statement> statement` for
  each top-level compound statement: a loop, a branch, `with`, `try`, `match` or a
  definition, `try/except*` included (`<statement>` the `ast` class name in lower case, such
  as `for`, `if`, `functiondef`, `trystar`); `cell <n>: an import of <module>` for each
  imported top-level module outside the standard library, `team_lib` and `team_charts`; and
  `cell <n>: not plain Python (line <k>)` for a code cell that does not parse (an IPython
  magic, `!cmd`), with no other statement line for it; ADR-33 rule 1. `clean` and `problems` live in `team_lib/notebook_rules.py`
  (standard library only) and `run_notebooks` re-exports them (corrected during apply, for
  the module's size).
- `main(argv: list[str] | None = None) -> int`.
- mypy: `untyped_calls_exclude = ["nbformat"]` in `pyproject.toml` (ADR-33 rule 6).

### D6 The notebook

One notebook, `notebooks/team-analytics.ipynb`, written by the Lead (the user at G1). It
starts with a Markdown cell (the title; the records it reads; a table of contents of the five
sections; `uv run python scripts/run_notebooks.py` to refresh), then one setup cell:

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd().parent / "scripts"))
import team_charts
from team_lib import analysis, records, time_analysis
from team_lib.estimates import read_estimates

WINDOW = 8  # the retro's window of changes
```

then one loading cell (each record read once: `runs`, `work`, `estimates`, `times`, `calls`,
`tests`, `qa`, and `window = analysis.last_changes(estimates, WINDOW)`), then
five sections. Each section is a Markdown heading with one or two sentences on what it
answers, and per chart one code cell that assigns a `team_charts` call (a stacked chart's
cell first assigns its `as_stacks` keys and stacks); every code cell holds only imports,
assignments and expressions, no loop, branch or definition (ADR-33 rule 1, checked by
`problems`). For example
`fig = team_charts.bars("Agent cost by role, all runs (USD)", analysis.cost_by(runs,
"agent"), "USD")`, so each chart is one `image/png` output. The charts, in order:

| Section | Charts (titles) |
|---|---|
| Costs | `Actual cost per change, last <WINDOW> (USD)`; `Agent cost by role, all runs (USD)`; `Cost per day: Lead sessions and agents (USD)` (stacked); `Cost by model, all runs (USD)` |
| Work | `Agent runs by role and work record` (stacked); `Findings by role and severity` (stacked) |
| Estimates | `Cost: estimate range and actual, last <WINDOW> (USD)`; `Minutes from G1 to G2: estimate range and actual, last <WINDOW>`; then a cell printing `analysis.outcome_lines(estimates)`, one per line |
| Team time | `Agent minutes by role, last <WINDOW> changes`; `Agent minutes per change, by role` (stacked; each label `<change> (<minutes> min G1-G2)`); `Where the time goes: <total> min of G1 to G2 over <n> changes` |
| Suite time | `Test time by layer (one serial run, s)`; `Test time by area: the 15 slowest (s)`; `The 15 slowest tests (s)`; `QA time by area: the 14 slowest (s)`; `The 12 slowest QA scenarios (s)` |

Sixteen charts. The runner stays general (`NAME ...`), so a later notebook (B-117's KPIs, if
they outgrow a section) needs no runner change.

`notebooks/README.md` says what the notebook shows, the records it reads, how to open it (in
VS Code with the project's `.venv` as the kernel; Jupyter Lab is not installed), and how to
refresh it (D7).

### D9 The chart helper

`scripts/team_charts.py` (new): the one module that imports matplotlib (`matplotlib.pyplot`
and `matplotlib.figure.Figure`; matplotlib ships its types). Every chart is a horizontal bar
chart, labels top to bottom in the order given, the value axis labelled with `unit`.

- `bars(title: str, rows: Sequence[tuple[str, float]], unit: str, *, stacks:
  Sequence[tuple[str, Sequence[float]]] | None = None, legend: Sequence[str] | None = None,
  note: str = "") -> Figure`: one bar per row; with `stacks` (and `rows` empty), one stacked
  bar per label, one segment per `legend` entry, and a legend; `note` is a small line under
  the chart. A stack whose length differs from the legend's raises `ValueError("stack
  '<label>' has <n> values for <m> legend entries")`.
- `ranges(title: str, rows: Sequence[tuple[str, float, float, float]], unit: str) ->
  Figure`: per label a bar from `low` to `high` (the estimate) and a dot at the actual, with
  a legend `estimate range`, `actual`.
- A legend sits outside the plot, to its right (`loc="upper left"`, `bbox_to_anchor=(1.01,
  1)`), so it never covers a bar; `ranges`' legend lists `estimate range`, then `actual`.
- A label longer than 60 characters is drawn as `…` and its last 59 characters, so a long
  test id keeps its test name and the layout fits (the first refresh on the real records
  showed a 109-character test id that `tight_layout` could not fit, a stderr warning). The
  rows' labels and the legend's entries are cut the same way; values are not changed.
- Both make the figure with `plt.subplots`, size it to the number of labels (width 8 in,
  height 1.2 + 0.35 per label), call `tight_layout` and return it; the inline backend shows
  it once at the cell's end.
- Tests draw with the `Agg` backend and read the returned figure (title, labels in order,
  bar count and widths, legend texts, the note); no image comparison.

### D7 Refreshing at a retro

`team-retro` step 1 becomes: harvest (today), then `uv run python scripts/suite_times.py tests`
and `qa`, then `uv run python scripts/run_notebooks.py`; the notebook's charts are read in
the retro, and the records and the notebook are committed with the retro's other records. The
first refresh is this change's (group 4): the real records harvested and measured, and the
notebook run on them and committed.

### D8 R-07's scripts

`build_page.py`, `r07_charts.py`, `r07_qa_times.py`, `r07_times.py` and `svgbars.py` are
deleted. `startup.py` stays (RK-01's start-up method, not a chart). The R-07 README says the
notebook replaces them and that the deleted scripts are in git history at this change's
parent commit.

## Test strategy

- Unit only: this is team tooling; there is no behavior or end-to-end layer for it (as
  build-notifier). Each `team_lib` function gets tests on small row lists built in the test;
  the transcript readers on JSONL files written with the helpers of
  `tests/unit/test_agent_costs.py` (`response`, `write_jsonl`, `add_subagent`,
  `add_session`), moved to `tests/support/` if two files need them.
- The runner is tested on tiny notebooks under `tests/fixtures/notebooks/` (one that passes,
  one that raises, one that writes to stderr, one that writes the font-cache line, one
  committed sample that breaks every `problems` rule), executed for real: each takes about
  1.3 s. The gate runs each test file on one worker (`--dist=loadfile`), so the runner's
  kernel tests are spread over several files of at most about three kernel starts each,
  and a test reuses a module fixture's run where it can rather than start its own (the
  first G2 measurement: the gate's median grew by 11.9 s with them in one file; corrected
  during apply).
- `team_charts` is tested in-process on the `Agg` backend (D9); every figure is closed
  after its test.
- `tests/unit/test_notebooks.py`: `notebooks/` holds exactly `team-analytics.ipynb` (and its
  README); `problems` finds nothing in it; it runs on the snapshot
  `tests/fixtures/team-records/` (every record of D1, D2 and D4, a few rows each) into
  `tmp_path` with exit 0, and its written copy holds 16 `image/png` outputs and the two
  `cost:`/`minutes:` lines. One kernel; the gate's growth is measured at G2 (ADR-33: more
  than 5 s on the median goes to the user).
- Tools: ruff (lint and format, `--no-cache`; it covers `.ipynb` by default; `notebooks/**`
  gets the docstring-rule exception of `scripts/**`), mypy strict on `scripts/` (the one
  `untyped_calls_exclude`), coverage 100% of branches of `scripts/` (ADR-18). The notebook
  is not type-checked or covered: its logic is in `team_lib` and `team_charts` (ADR-33
  rule 1).

## Package tree

```
notebooks/                    (new; the Lead's)
  README.md
  team-analytics.ipynb
scripts/
  agent_costs.py              harvest writes the time records (D1)
  run_notebooks.py            (new, D5)
  suite_times.py              (new, D4)
  team_charts.py              (new, D9)
  team_lib/
    transcripts.py            files() and TranscriptFile (D1)
    times.py                  (new, D1)
    harvest.py                (new, D1; moved out of agent_costs.py)
    kinds.py                  (new, D1; kind_of, moved out of times.py for its size)
    notebook_rules.py         (new, D5; clean and problems)
    records.py                (new, D2)
    estimates.py              (new, D2)
    analysis.py               (new, D3)
    time_analysis.py          (new, D3)
docs/team/
  agent-times.csv  lead-calls.csv  test-times.csv  qa-times.csv   (new records)
tests/unit/team/              (new)
tests/fixtures/team-records/  tests/fixtures/notebooks/            (new; the notebooks
  ok, fails, stderr, font-cache, broken, slow, dies, and interpreter, which prints the
  kernel's sys.executable)
```

Dependency rules: `team_lib` imports only the standard library and other `team_lib`
modules; `suite_times.py` also imports `qa_lib`; only `run_notebooks.py` imports `nbclient`
and `nbformat`; only `team_charts.py` imports `matplotlib`; the notebook imports `team_lib`
and `team_charts`. New abstractions: `TranscriptFile` has two uses (the cost runs and the
time records); `team_charts.bars` has fourteen and `ranges` two (D6).

## Estimate

Counts: 4 task groups and an integration group; maker runs: 2 test-engineer, 3
devops-engineer, the Lead's notebook and docs; about 48 files (14 new script and test
modules, 2 changed, 1 notebook, about 12 fixture files, 4 records, about 12 docs and team
files, 5 scripts deleted); no scenario; about 32 new public functions; reviewers: code,
prompt audit (the retro skill and the profile), architecture if the candidates script
triggers, the QA pack; a decision draft (ADR-33). Size: **large** (4 groups, over 20 files).

Comparable: speed-up-qa (5 groups, 55 files, $26.80, 63 min), add-devops-engineer (3, 47,
$26.06, 34 min), polish-cli-wording (7, 82, $28.23, 96 min). Their range is $26-28 and 34-96
min; widened for three devops runs, real kernels in the tests and the first real harvest and
measurement (the QA times take about 4 minutes, the serial test run about 2): **$28-48,
60-130 min** from G1 to G2. The `/stack` run and the spike were PROPOSE. One notebook
instead of five (G1) trades four notebooks for the chart helper and its tests: the range
stands.

## Risks

- **RK-29 (new, register):** If a Jupyter or pyzmq upgrade in the lock makes the kernel
  print a warning, start slowly or fail to start, then the gate fails or slows for a reason
  outside the code, for the team's turnaround. Likelihood medium, impact medium. Mitigation:
  reduce: the runner's message names the cell and the stderr line; the gate's growth is
  measured at G2 and at each retro against ADR-33's 5 s; the dependencies are pinned by the
  lock. Owner: devops engineer. Review: a lock upgrade, or a gate run that fails in
  `test_notebooks.py` with no code change. Links: ADR-33, ADR-26, B-114.
- This change: the gate's pytest run grows by the notebook's kernel and the runner's
  fixture kernels on their workers (about 2-3 s for the notebook); low/medium, measured at
  G2.
- This change: the first harvest of the time records reads every transcript twice more;
  low/low, measured at G2 (today's harvest time against the new one).
- This change: the cell JSON of the notebook is hard to review; medium/low; accepted,
  Jupytext is ADR-33's fallback when the reviewer asks.
