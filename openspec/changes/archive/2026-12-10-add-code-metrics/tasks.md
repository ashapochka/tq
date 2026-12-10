# Tasks

Backlog items: every group serves B-186. In groups 2 and 3 the test engineer writes the tests
(tasks 2.2, 3.1), the devops engineer makes them green (tasks 2.3, 3.2); the Lead writes groups 1
and 4. Each module stays under 200 lines.

## 1. The map and the record (Lead, first)

- [x] 1.1 `STRUCTURE.md`, as design.md D3 says: two rows in the Keys table (`metric areas`,
  many, "the folders the code metrics measure, one row each (ADR-44)"; `code metrics record`,
  one, "the code metrics: one dated row per area per run (ADR-44)"); the key `metric areas` on
  the existing entries `src/`, `scripts/` and `tests/`; a new entry
  `records/team/code-metrics.csv` (key: code metrics record) under `records/team/`.
- [x] 1.2 `records/team/code-metrics.csv`: the header line of design.md D2 alone, so the map
  entry names an existing file and the makers' gate runs pass the map tests.
  - Paths that need map entries now: `records/team/code-metrics.csv` only. The new code files
    lie under entries that already cover them (`scripts/team/`, `tests/team/`,
    `tests/shared/`, `tests/team/fixtures/`). `scripts/team/code_metrics.py` gets its entry
    with the profile's line in task 4.1, since an entry for a file that does not exist yet
    fails the map test, and a profile line would fail the profile test before the script exists.
  - Run: `uv run pytest tests/shared tests/records -q --tb=line -rf`.

## 2. The measuring and the `record` action (devops engineer, test engineer, devops engineer)

- [x] 2.1 The dependency (devops engineer, in the same run as 2.3, after the test engineer's 2.2, since group 1's map keys fail the shared key-table test until 2.2 updates it): `uv add --dev radon`; confirm that
  `uv run python -m radon raw -j scripts/team` and `uv run python -m coverage json --help` work in
  the project environment, report radon's and coverage's versions; if radon fails there, stop and
  report (the fallback is the Lead's call, ADR-44).
  - Code: `pyproject.toml`, `uv.lock`.
  - Design: D1.
  - Run: `uv run python scripts/run_gates.py --changed`.
- [x] 2.2 Tests, as design.md D1 to D6 say (test engineer).
  - Tests: `tests/team/unit/test_code_metrics_measure.py` (`measure_areas`, `read_coverage`,
    `tool_versions`); `tests/team/unit/test_metrics_record.py` (`make_row`, `read_rows`,
    `write_rows`, `COLUMNS`); `tests/team/unit/test_metrics_compare.py` (`format_comparison`);
    `tests/team/unit/test_code_metrics_command.py` (`main` with `record`: rows written, the
    printed text, the errors, the hidden options); `tests/team/unit/test_copy_core.py`
    (extended: the copy writes the record as its header alone; the map skeleton lists
    `metric areas` under `## To fill in` and carries `code metrics record`);
    `tests/shared/unit/test_code_metrics_shared.py` (new: the real map's `metric areas` are
    `src/`, `scripts/` and `tests/`, and the record's header equals `COLUMNS`);
    `tests/shared/unit/test_structure_map_shared.py` (`RUN_RECORD_KEYS` gains
    `code metrics record`; `EXPECTED_KEYS` gains `code metrics record` (one) and `metric areas`
    (many), which group 1 added to the map, so this test passes now and is named `--passing`). Each test checks:
    - radon's figures for the fixture tree, per area, against literals counted by hand: `files`
      (an empty file counted), `functions` (a nested closure counted, a class not, a method
      counted), `lines`, `code`, `logical`, `comments`, `multiline_strings`, `blank`, `cc_mean`
      and `cc_max` (an `assert` counted), `mi_mean` and `mi_min`; an area with no function has
      `cc_mean` and `cc_max` None; an area with no file has `mi_mean` and `mi_min` None; a file
      with a syntax error gives `MetricsError` `radon failed: <path>: <radon's error>`;
    - radon run as the interpreter's module (`sys.executable -m radon`): a fake interpreter that
      prints a message on standard error gives `radon failed: <first line that is not blank>`,
      and one that prints nothing and exits 2 gives `radon failed: exit status 2`;
    - an area whose folder does not exist gets no row; with none existing, `none of the metric
      areas exists (key: metric areas)`;
    - the coverage counts per area from a `.coverage` the test writes with coverage.py's data API:
      each count summed over the files under `<area>/`, an area with no file in the report
      (`tests`) absent from the result, `branch_percent` computed (covered / branches x 100, 1
      decimal; `100.0` for 0 branches);
    - the refusals, each with its exact text: no `.coverage`; `.coverage` older than the newest
      `.py` of a measured area (the text names that file, relative, with `/`), and not refused
      when only a `tests/` file is newer; coverage's own failure (`coverage failed: <first
      line>`);
    - `make_row` with counts None leaves `statements` to `branch_percent` and `coverage` empty;
    - `write_rows` then `read_rows` gives the same rows; the file's text has D2's header, floats
      with 2 decimals, empty cells empty; a wrong header or a short row raises `ValueError`;
      a missing file has no rows;
    - `format_comparison`: the exact text for a previous run (changes `(+12)`, `(-3)`, `(0)`,
      floats `(+0.02)`, `(-0.10)`, `(+0.00)`), the `-` cell with no change, the `with uncommitted
      changes` wording, the first-rows wording with no change shown, the alignment (left `area`,
      the others right, two spaces between, no trailing space), derived from the cell widths;
    - `main(["record", ...])` on a copy of the fixture tree with `--repo`, `--record`, `--now`:
      one row per area in map order appended and the record sorted by `time`; the printed
      comparison against the previous run (the last row before this `time`, any `source`) and
      `Wrote 3 rows to <record>.`; `--change` given and by default `adhoc`; `--no-coverage`
      gives empty coverage cells and no coverage refusals; `tree_changes` `yes` after an
      uncommitted edit under an area and `no` on a clean tree (a temporary git repository);
      `commit` is the 40-character HEAD; the refusals of D6 print their exact text on
      standard error, exit 1, and leave the record unchanged; the map without `metric areas`
      gives `code_metrics: the map names no metric areas (key: metric areas)` (prefix
      corrected during apply: VERIFY, UX F-01);
      `--change` or `--no-coverage` with `backfill` is a usage error (exit 2);
    - the copy: a copy of this repository's core (`copy_core`'s test fixtures) holds
      `code-metrics.csv` with only its header line.
  - Reuse: `team_support.git_repo.git()` for the temporary repository; the fixtures folder
    pattern of `tests/team/fixtures/` (new: `tests/team/fixtures/metrics-tree/`, the small
    tree of design.md Test strategy); the existing helpers and fixture builders of
    `tests/team/unit/test_copy_core.py`; `tests/support/map_key_checks.py`'s readers for the
    shared tests; `capsys` for the printed text.
  - Design: D1, D2, D3, D4 (`record`), D5, D6.
  - Signatures: `code_metrics.MetricsError(Exception)`; `AreaFigures` (files, functions, lines,
    code, logical, comments, multiline_strings, blank, cc_mean, cc_max, mi_mean, mi_min);
    `CoverageCounts` (statements, statements_covered, branches, branches_covered);
    `measure_areas(root: Path, areas: Sequence[str]) -> dict[str, AreaFigures]`;
    `metrics_coverage.read_coverage(root: Path, areas: Sequence[str], recorded:
    Sequence[str] = ()) -> dict[str, CoverageCounts]` and `CoverageCounts` in
    `metrics_coverage`, `MetricsError`, `run_tool` and `tool_versions() -> tuple[str, str,
    str]` in `metrics_tools` (corrected during apply: VERIFY, code review F-01, architect
    F-01, D10); `metrics_record.COLUMNS: tuple[str, ...]`;
    `RunStamp` (time, change, source, commit, tree_changes, python, radon, coverage);
    `MetricsRow` (the 26 columns); `make_row(stamp: RunStamp, area: str, figures: AreaFigures,
    counts: CoverageCounts | None) -> MetricsRow`; `read_rows(path: Path) -> list[MetricsRow]`;
    `write_rows(path: Path, rows: Sequence[MetricsRow]) -> None`;
    `format_comparison(current: Sequence[MetricsRow], previous: Sequence[MetricsRow]) -> str`;
    `code_metrics.main(argv: Sequence[str] | None = None) -> int` (the script, with `record`).
    The modules are `team_lib.code_metrics`, `team_lib.metrics_record`,
    `team_lib.metrics_compare` and the script `code_metrics`.
  - Red: each test fails on a missing module or name. The refusal tests of a missing or
    older `.coverage` each have a twin with fresh data that fails before the code.
  - Run: `uv run pytest tests/team/unit/test_code_metrics_measure.py
    tests/team/unit/test_metrics_record.py tests/team/unit/test_metrics_compare.py
    tests/team/unit/test_code_metrics_command.py tests/team/unit/test_copy_core.py
    tests/shared/unit/test_code_metrics_shared.py
    tests/shared/unit/test_structure_map_shared.py -q --tb=line -rf`.
- [x] 2.3 Code (devops engineer), as D1 to D6 say. Makes 2.2 pass.
  - Code: `scripts/team/team_lib/code_metrics.py`, `scripts/team/team_lib/metrics_record.py`,
    `scripts/team/team_lib/metrics_compare.py`, `scripts/team/code_metrics.py` (`record` only
    now: `backfill` is a recognised action that group 3 fills in; until then it is refused with
    a usage error, and group 3 replaces that); `scripts/team/team_lib/core_copy.py` and
    `skeletons.py` only if 2.2's copy tests show the copy needs a change (design.md D3 expects
    none).
  - Design: D1, D2, D3, D4, D5, D6.
  - Signatures: as 2.2.
  - Run: `uv run python scripts/run_gates.py`.

## 3. The backfill and the chart data (test engineer, devops engineer)

- [x] 3.1 Tests, as design.md D4 (`backfill`) and D7 say (test engineer).
  - Tests: `tests/team/unit/test_metrics_backfill.py` (`archived_changes`, `backfill` and
    `main(["backfill", ...])`); `tests/team/unit/test_metrics_analysis.py` (`run_labels`,
    `code_metric_panels`); `tests/team/unit/test_team_charts.py` (extended: `trends`); the
    fixture `tests/team/fixtures/team-records/code-metrics.csv` (4 runs of 3 areas, the first a
    backfill run with empty coverage cells, one area absent from one run). Each test checks:
    - on a temporary git repository: `archived_changes` returns each archived folder with the
      commit that first added it and its committer time in UTC with `Z`, in name order, the name
      without its `YYYY-MM-DD-` prefix (a name without one stays whole); a folder git has no
      commit for is left out; a git failure gives `git failed: <first line>`;
    - `backfill` measures each change at its commit (the figures of the tree at that commit,
      not of the working tree), writes one row per present area, `source` `backfill`,
      `tree_changes` `no`, `time` the commit's, coverage cells empty; an area absent at that
      commit gets no row and is not counted; a change already in the record with a row of
      its name, of any source, is skipped and counted (corrected during apply: VERIFY, code
      review F-04); the record is rewritten sorted by `time`, rows of `record` source kept;
      the returned `(measured, already, rows)`; a second run writes nothing (`(0, n, 0)`);
    - `main(["backfill"])` prints exactly `Backfilled <n> archived changes (<m> already in the
      record): <r> rows written to <record>.`, singular for one (corrected during apply:
      VERIFY, UX F-04);
    - `run_labels` gives the change of each run in time order (a run is one `(time, change)`);
      `code_metric_panels` gives the panels of D7 in order with a line per area, `None` for a run
      with no row for the area and for an empty cell, and the statements and branches panel
      holds only the areas with coverage cells; reading the fixture through `TEAM_RECORDS`
      (`records.load("code-metrics.csv")`);
    - `trends` returns a figure with one axes per panel, a line per `(label, values)`, `None` as
      a gap (the line's data holds NaN there), the title, the legend, and one x position per
      label; it does not raise for one run.
  - Reuse: `team_support.git_repo.git()`; the fixture tree and the record fixtures of group 2;
    the existing tests of `bars` and `ranges` in `test_team_charts.py` for how a figure is
    inspected; `tests/team/fixtures/team-records/` and `TEAM_RECORDS` as the other analysis
    tests use them.
  - Design: D4, D7.
  - Signatures: `ArchivedChange` (name, commit, time);
    `archived_changes(root: Path, archive_dir: str) -> list[ArchivedChange]`;
    `backfill(root: Path, record: Path, areas: Sequence[str], archive_dir: str) -> tuple[int, int,
    int]`; `run_labels(rows: Sequence[Row]) -> list[str]`;
    `code_metric_panels(rows: Sequence[Row]) -> list[tuple[str, str, list[tuple[str, list[float |
    None]]]]]`; `team_charts.trends(title: str, labels: Sequence[str], panels: Sequence[tuple[str,
    str, Sequence[tuple[str, Sequence[float | None]]]]]) -> Figure`.
    The modules are `team_lib.metrics_backfill`, `team_lib.metrics_analysis`, `team_charts`.
  - Red: each test fails on a missing module or name; `main(["backfill"])` fails on group 2's
    refusal of the action.
  - Run: `uv run pytest tests/team/unit/test_metrics_backfill.py
    tests/team/unit/test_metrics_analysis.py tests/team/unit/test_team_charts.py -q --tb=line
    -rf`.
- [x] 3.2 Code (devops engineer), as D4 and D7 say. Makes 3.1 pass.
  - Code: `scripts/team/team_lib/metrics_backfill.py`, `scripts/team/team_lib/metrics_analysis.py`,
    `scripts/team/team_charts.py`, `scripts/team/code_metrics.py` (the `backfill` action).
  - Design: D4, D7.
  - Signatures: as 3.1.
  - Run: `uv run python scripts/run_gates.py`.

## 4. The lifecycle, the notebook and the record (Lead)

- [x] 4.1 `docs/team/profile.md`, `## Scripts`: the code metrics line of design.md D8; and the
  map entry `scripts/team/code_metrics.py` (key: watched at G2) beside `agent_costs.py`'s in
  `STRUCTURE.md`, as `scripts/team/agent_costs.py`'s entry has it. Run: `uv run pytest tests/shared tests/records -q
  --tb=line -rf`.
- [x] 4.2 The notebook: the "Code metrics" section of design.md D7 in
  `notebooks/team-analytics.ipynb` (one markdown cell, one code cell with `trends`), then the
  notebook runner (profile: Scripts) in place; UX review of its look (L-60). Run: `uv run
  python scripts/team/run_notebooks.py`, then `uv run pytest tests/team -q --tb=line -rf`.
- [x] 4.3 `close.md` and `team-retro` step 1, as design.md D8 says (the exact sections are named
  there); the prompt audit of `close.md`, `team-retro` and `propose.md` (ADR-30 rule 4).
- [x] 4.4 Backfill the real record: `uv run python scripts/team/code_metrics.py backfill`
  (minutes: radon runs once per archived change), read the printed line and spot-check the
  first and last rows; `records/team/code-metrics.csv` goes in the change's commit at CLOSE.
- [x] 4.5 Docs that list the team scripts: `notebooks/README.md` (names the records refresh
  commands) gains the code metrics command if it lists the others; check `README.md` and
  `STRUCTURE.md`'s Kinds of record table for a row to add (`Code metrics` | the record |
  `scripts/team/code_metrics.py`, at every CLOSE).
- [x] 4.6 ADR-44: status `accepted` at G2 (file and the decisions index), RK-52 stays open.
- [x] 4.7 Integration checks: a `code-reviewer` pass on the change's diff, the
  architecture review when `scripts/architecture_candidates.py` prints `TRIGGER`, the UX review
  of the notebook's look and the printout, and the triaged findings. Run: `uv run python
  scripts/run_gates.py`.
