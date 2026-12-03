# Tasks

Backlog items: every group serves B-114. Two test-engineer runs: run A for groups 1 and 2,
run B for groups 3 and 4. The devops engineer makes groups 1 and 2 green in one run (merged:
group 2's new modules fail at import, which stops pytest's whole run, so neither group is
green alone), and group 3 in a second run, while group 4's test stays red; the Lead makes
group 4 green (`notebooks/` and the docs lie outside every maker's lane).

## 1. Time records and the harvest (test engineer run A, then devops engineer)

- [x] 1.1 Tests, as design.md D1 says.
  - Tests: new `tests/unit/team/test_team_times.py` (`kind_of`'s table, rule order and no-match;
    `agent_time` from first and last timestamps, no row without one, a missing file;
    `lead_calls`: foreground seconds to the `tool_result`, background seconds to the task
    notification, empty seconds without it, the change from the latest `[name]` prefix with
    `adhoc` ignored, calls of no known kind left out, unreadable lines skipped; `merge` by key,
    kept rows, sort order); `tests/unit/test_agent_costs.py` (`files()` and `TranscriptFile`,
    `runs()` unchanged; harvest writes both records with merged rows, the `timed ...` line,
    the write failure's message and exit 3).
  - Reuse: `response()`, `write_jsonl()`, `project()`, `add_subagent()`, `add_session()`,
    `prices_file()`, `with_block()`, `tool_block()` of `tests/unit/test_agent_costs.py`
    (move what `test_team_times.py` needs to a new `tests/support/transcript_files.py`, and import it
    from both).
  - Design: D1.
  - Signatures: `team_lib.transcripts.TranscriptFile(path: Path, run_id: str, agent: str,
    change: str)`; `team_lib.transcripts.files(project: Path) -> Iterator[TranscriptFile]`;
    `team_lib.transcripts.runs(project: Path, repo: Path) -> Iterator[RunUsage]` (today's);
    `team_lib.times.AGENT_TIMES_HEADER: list[str]`; `team_lib.times.LEAD_CALLS_HEADER:
    list[str]`; `team_lib.times.kind_of(command: str) -> str | None`;
    `team_lib.times.agent_time(file: TranscriptFile) -> Row | None`;
    `team_lib.times.lead_calls(file: TranscriptFile) -> list[Row]`;
    `team_lib.times.merge(existing: list[Row], new: list[Row], key: str) -> list[Row]`;
    `agent_costs.main(argv: list[str]) -> int` with `--agent-times PATH` and `--lead-calls
    PATH`.
  - Red: each new test fails on a missing module, function or option, or on the records not
    written.
  - Run: `uv run pytest tests/unit/team/test_team_times.py tests/unit/test_agent_costs.py -q
    --tb=line -rf`.

- [x] 1.2 Code (devops engineer), as D1 says. Makes 1.1 pass.
  - Code: `scripts/team_lib/transcripts.py`, new `scripts/team_lib/times.py`,
    `scripts/agent_costs.py`, new `scripts/team_lib/harvest.py` (corrected during apply:
    the harvest moved out of `agent_costs.py` for its size).
  - Design: D1.
  - Signatures: as 1.1.
  - Run: `uv run python scripts/run_gates.py`.

## 2. The records folder, the estimates record and the chart data (test engineer run A, then devops engineer)

- [x] 2.1 Tests, as design.md D2 and D3 say.
  - Tests: new `tests/unit/team/test_records.py` (`records_dir`: absolute, unset, empty,
    relative refused with its message; `default_records`; `path`; `load` of a CSV with its own
    header, a missing file); `read_estimates` on a small table written in the test (ranges,
    both dashes, the date prefix dropped, a row with a wrong cell count or a bad number named
    by file and line); new `tests/unit/team/test_analysis.py` (each D3 function of
    `analysis`, with ties and empty input); new `tests/unit/team/test_time_analysis.py` (each
    D3 function of `time_analysis`: role groups, the `other agents` rest, calls without
    seconds, a scenario in two areas and one in none, `top`).
  - Reuse: none beyond `tmp_path`; rows are dicts built in the test.
  - Design: D2, D3.
  - Signatures: `team_lib.records.RECORDS_VARIABLE`; `team_lib.records.records_dir(environ:
    Mapping[str, str], default: Path) -> Path`; `team_lib.records.default_records() -> Path`;
    `team_lib.records.path(name: str) -> Path`; `team_lib.records.load(name: str) ->
    list[Row]`; `team_lib.estimates.Estimate` (fields as D2);
    `team_lib.estimates.read_estimates(path: Path) -> list[Estimate]`;
    `team_lib.analysis.actual_costs(estimates: list[Estimate], last: int) -> list[tuple[str,
    float]]`; `team_lib.analysis.cost_by(rows: list[Row], field: str) -> list[tuple[str,
    float]]`; `team_lib.analysis.last_changes(estimates: list[Estimate], last: int) ->
    dict[str, int]`; `team_lib.analysis.DAY_LEGEND: list[str]`;
    `team_lib.analysis.cost_per_day(rows: list[Row]) -> list[tuple[str, list[float]]]`;
    `team_lib.analysis.runs_by_record(records: list[Row]) -> list[tuple[str,
    dict[str, int]]]`; `team_lib.analysis.findings_by_severity(records: list[Row]) ->
    list[tuple[str, dict[str, int]]]`; `team_lib.analysis.as_stacks(counts:
    list[tuple[str, dict[str, int]]]) -> tuple[list[str], list[tuple[str, list[float]]]]`; `team_lib.analysis.estimate_outcomes(estimates:
    list[Estimate]) -> dict[str, dict[str, int]]`; `team_lib.analysis.ranges(estimates:
    list[Estimate], measure: str, last: int) -> list[tuple[str, float, float, float]]`;
    `team_lib.time_analysis.ROLE_GROUPS: dict[str, tuple[str, ...]]`;
    `team_lib.time_analysis.minutes_by_role(times: list[Row], changes: list[str]) ->
    list[tuple[str, float]]`; `team_lib.time_analysis.minutes_per_change(times: list[Row],
    window: Mapping[str, int]) -> tuple[list[str], list[tuple[str, list[float]]]]`;
    `team_lib.time_analysis.where_time_goes(times: list[Row], calls: list[Row], changes:
    list[str]) -> list[tuple[str, float]]`; `team_lib.time_analysis.test_time_by(rows:
    list[Row], field: str, top: int) -> list[tuple[str, float]]`;
    `team_lib.time_analysis.slowest(rows: list[Row], label: str, top: int) ->
    list[tuple[str, float]]`; `team_lib.time_analysis.qa_time_by_area(rows: list[Row], top:
    int) -> list[tuple[str, float]]`.
  - Red: each test fails on a missing module or function.
  - Run: `uv run pytest tests/unit/team/test_records.py tests/unit/team/test_analysis.py
    tests/unit/team/test_time_analysis.py -q --tb=line -rf`.

- [x] 2.2 Code (devops engineer), as D2 and D3 say. Makes 2.1 pass.
  - Code: new `scripts/team_lib/records.py`, `estimates.py`, `analysis.py`,
    `time_analysis.py`.
  - Design: D2, D3.
  - Signatures: as 2.1.
  - Run: `uv run python scripts/run_gates.py`.

## 3. The notebook runner, the chart helper, the suite times and the dependencies (test engineer run B, then devops engineer)

- [x] 3.1 Tests, as design.md D4, D5 and D9 say.
  - Tests: new `tests/unit/team/test_suite_times.py` (`parse_durations` summing setup, call
    and teardown; `layer_of`; `area_of`'s three cases; `test_rows`' order and format; `main
    tests` with the pytest run replaced by a fake that returns durations text, and with a
    failing exit; `main qa` with `install_tq`, `load_scenarios` and `run_scenarios` replaced by
    fakes; the output lines and exits); new `tests/unit/team/test_run_notebooks.py` (`clean`
    and that it does not change its input; `problems` on `tests/fixtures/notebooks/broken.ipynb`,
    every line of D5 in order, and none on a clean notebook; `main` on the fixtures: `ok` ran
    and written to `--out` with cleaned metadata and byte-identical on a second run,
    `fails` named with its cell and error and not written, `stderr` named with its line, the
    font-cache line dropped and not a failure, an unknown name and a missing records folder
    refused with exit 2, `TEAM_RECORDS` seen inside the kernel as the absolute path given);
    new `tests/unit/team/test_team_charts.py` (on the `Agg` backend, every figure closed:
    `bars`' title, labels top to bottom in the order given, widths, unit label and note;
    stacked bars with their legend; the stack-length error and its message; `ranges`' range
    bars, actual dots and legend; the figure height for the number of labels).
  - Fixtures (test engineer): new `tests/fixtures/notebooks/` with `ok.ipynb`, `fails.ipynb`,
    `stderr.ipynb`, `font-cache.ipynb` (prints the font-cache line to stderr) and
    `broken.ipynb` (a committed sample breaking every `problems` rule), each built as the
    smallest notebook that shows its case; corrected during apply: `slow.ipynb` (a cell
    past the timeout), and from the review round `dies.ipynb` (the kernel exits) and
    `interpreter.ipynb` (prints the kernel's `sys.executable`).
  - Reuse: `scenario()` and `fake_command()` of `tests/support/qa_fakes.py` for the QA
    scenarios.
  - Design: D4, D5, D9.
  - Signatures: `team_charts.bars(title: str, rows: Sequence[tuple[str, float]], unit: str,
    *, stacks: Sequence[tuple[str, Sequence[float]]] | None = None, legend: Sequence[str] |
    None = None, note: str = "") -> Figure`; `team_charts.ranges(title: str, rows:
    Sequence[tuple[str, float, float, float]], unit: str) -> Figure`;
    `suite_times.parse_durations(text: str) -> dict[str, float]`;
    `suite_times.layer_of(test: str) -> str`; `suite_times.area_of(test: str) -> str`;
    `suite_times.test_rows(durations: dict[str, float]) -> list[Row]`;
    `suite_times.main(argv: list[str] | None = None) -> int`;
    `run_notebooks.clean(notebook: dict[str, Any]) -> dict[str, Any]`;
    `run_notebooks.problems(notebook: dict[str, Any]) -> list[str]`;
    `run_notebooks.main(argv: list[str] | None = None) -> int`.
  - Red: each test fails on a missing module (`run_notebooks` also on `nbclient` not
    installed, `team_charts` on `matplotlib` not installed).
  - Run: `uv run pytest tests/unit/team/test_suite_times.py tests/unit/team/test_run_notebooks.py
    tests/unit/team/test_team_charts.py -q --tb=line -rf`.

- [x] 3.2 Code (devops engineer), as D4, D5, D9 and ADR-33 say. Makes 3.1 pass. It runs `uv
  add --dev nbclient ipykernel matplotlib` (a sync).
  - Code: new `scripts/suite_times.py`, `scripts/run_notebooks.py`, `scripts/team_charts.py`;
    `pyproject.toml`
    (the three dev dependencies; ruff's `notebooks/**` docstring exception; mypy's
    `untyped_calls_exclude = ["nbformat"]`); `uv.lock`.
  - Design: D4, D5, D9.
  - Signatures: as 3.1.
  - Run: `uv run python scripts/run_gates.py`.

## 4. The notebook, the records and the docs (test engineer run B, then Lead)

- [x] 4.1 Tests, as design.md D6 and the test strategy say (written in run B).
  - Tests: new `tests/unit/test_notebooks.py` (`notebooks/` holds exactly
    `team-analytics.ipynb` and `README.md`; `problems` finds nothing in the notebook; it runs
    on `tests/fixtures/team-records/` into `tmp_path` with exit 0, and the written copy holds
    16 `image/png` outputs and a stdout line starting `cost: ` and one starting
    `minutes: `).
  - Fixtures (test engineer): new `tests/fixtures/team-records/` with `agent-runs.csv`,
    `work-records.csv`, `estimates.md`, `agent-times.csv`, `lead-calls.csv`,
    `test-times.csv` and `qa-times.csv` in the headers of D1, D2 and D4, a few rows each,
    enough for every chart to draw at least two bars, and at least 2 changes in the window.
  - Reuse: `run_notebooks.main` and `run_notebooks.problems` (group 3).
  - Design: D6, test strategy.
  - Signatures: as 3.1.
  - Red: fails on the missing notebook (and on the missing runner before group 3 is green).
  - Run: `uv run pytest tests/unit/test_notebooks.py -q --tb=line -rf`.

- [x] 4.2 The notebook (Lead), as D6 says. Makes 4.1 pass.
  - Code: new `notebooks/team-analytics.ipynb`, `notebooks/README.md`.
  - Run: `uv run python scripts/run_gates.py`.

- [x] 4.3 The first refresh (Lead), as D7 says: `agent_costs.py harvest` (timed against
  today's), `suite_times.py tests` and `qa`, `run_notebooks.py` on `docs/team`; the notebook
  committed with its outputs, the four new records with it. The gates pass after it.

- [x] 4.4 Docs (Lead): `.claude/skills/team-retro/SKILL.md` step 1 (D7);
  `docs/team/profile.md` (Paths: `notebooks/`, the four records; Scripts: the runner and the
  suite times; watched at G2: `tests/unit/test_notebooks.py`, `scripts/run_notebooks.py`);
  `STRUCTURE.md`; `README.md` (development: the notebooks); `docs/team/retro/R-07/README.md`
  and the five scripts deleted (D8); ADR-33 and the index; RK-29 in
  `docs/architecture/risks.md`.

## 5. Integration checks

- [x] 5.1 `/qa notebook-analytics` and an exact report of its results (the product is
  unchanged: the pack).
- [x] 5.2 `/architect review notebook-analytics` (it stops by itself when nothing structural
  changed), and its report if it ran.
- [x] 5.3 A `code-reviewer` pass on the change's diff, a `prompt-auditor` pass on the edited
  skill and profile, and the triaged findings.
- [x] 5.4 The gate's pytest time against the parent commit (median of 3 runs each, ADR-33's
  5 s), and the harvest's time against today's, in G2.
