# Design: add-code-metrics

## Interview

Asked at PROPOSE on 2026-12-10.

Round 1:
- Cadence: a row at every CLOSE, named after the change (not only at retros).
- Trend view: the script prints the comparison with the previous row, and the team-analytics notebook gets a metrics section with charts (UX review of its look, L-60).
- Coverage: record statements and branches measured and covered, and the %, read from the coverage data the gate run wrote (no second test run); the % alone would read 100 at every passing gate (fail_under = 100).
- History: backfill size and complexity from git history (no coverage).

Round 2:
- Tools: radon + coverage.py's JSON report (the stack evaluator's recommendation), but double-checked against its fallback (lizard + pygount) on actual runs; also look at non-Python options installable locally or system wide (scc, tokei, cloc). "The reliable quality of metrics with reasonable speed of execution is a priority."
- Backfill: one row per archived change, at the commit that archived it, named after it.
- Script home: the team core (`scripts/team/`), areas read from the map's keys.

## Context

B-186 asks to "regularly compute standard code metrics (LOC, complexity, number of files, % of
coverage, etc.) using standard code analysis/metric computation tools", so that growth and
complexity show as trends.

ADR-44 (proposed in this change; `docs/architecture/decisions/44-code-metrics-tools.md`) decides
the method: radon's JSON reports give lines, complexity and the maintainability index; coverage.py's
JSON report of the gate's own `.coverage` gives the coverage counts, with no second test run; one
row per area per run goes in a run record; the areas come from the map; a row is written at every
CLOSE and the earlier history is backfilled from git. This design holds the choices of the
script's code.

What the evidence says (the stack evaluator's comparison and the tools trial of 2026-12-10, both
cited in ADR-44):

- radon's `raw` is within 1% of a count made from the syntax tree in code and comment lines and
  exact in blank lines; no error or warning on Python 3.11, 3.13 and 3.14; about 2.3 s for the
  whole tree (three reports).
- lizard agrees with radon on complexity but for `assert` (radon counts it) and `finally`
  (lizard counts it). pygount, scc, tokei and cloc are each more than 2% off the reference on
  docstrings or blank lines in at least one area.
- The gate fails under 100% branch coverage of `src/` and `scripts/` (`fail_under = 100`), so the
  branch percentage reads 100 at every passing gate; the counts (statements, branches) are what
  move.
- ruff's C901 (cap 8) counts less than radon's definition (no comprehensions, boolean operators,
  ternaries or asserts; nested functions folded into their parent), so a function under the cap
  can show a radon complexity far above 8.

## Decisions

### D1 Tools

- radon runs as `[sys.executable, "-m", "radon", "raw" | "cc" | "mi", "-j", <area>, ...]` with the
  repository root as the working directory: the project's interpreter, so the Python version is
  the environment's. The JSON is parsed; output bytes are never compared (radon's `cc` output
  is not byte-stable, its parsed content is). One run of each report names every area; a file is
  put in its area by the first part of its path (the path starts with `<area>/`).
- Coverage runs as `[sys.executable, "-m", "coverage", "json", "--fail-under=0", "-q", "-o",
  <temporary file>]` with the repository root as the working directory, reading the `.coverage`
  of the gate's run. `--fail-under=0` because `coverage json` honours the project's
  `fail_under = 100` and would exit with an error on a partial run, whose figures the row is meant
  to show (branch percentage below 100).
- radon becomes a `dev` dependency (`uv add --dev radon`; the devops engineer; it brings mando and
  colorama). BUILD's first task confirms that `uv run python -m radon raw -j <a folder>` works
  in the project environment; if radon fails there, stop and report: the fallback (lizard and
  pygount) is the Lead's call (ADR-44).
- The versions in a row: `python` is `platform.python_version()`; `radon` and `coverage` are
  `importlib.metadata.version("radon")` and `("coverage")` of the same environment.

### D2 The record

`records/team/code-metrics.csv`, a run record (ADR-38), found through the records folder helper
(`records.path("code-metrics.csv")`, which honours `TEAM_RECORDS`), as the other team scripts
find theirs. One row per area per run, kept sorted by `time` (a stable sort: rows of one `time`
stay in the order written). The header, in this order (the tuple `COLUMNS`):

```
time,change,source,commit,tree_changes,area,files,functions,lines,code,logical,comments,multiline_strings,blank,cc_mean,cc_max,mi_mean,mi_min,statements,statements_covered,branches,branches_covered,branch_percent,python,radon,coverage
```

| Column | Content |
|---|---|
| `time` | UTC, ISO 8601 to the second with `Z`, e.g. `2026-12-10T16:05:00Z`; every row of one run has the same `time`; a backfill row takes its commit's committer time |
| `change` | the name given with `--change`, `adhoc` by default; a backfill row, the archived change's name |
| `source` | `record` or `backfill` |
| `commit` | the 40-character hash of HEAD (a backfill row: the archiving commit) |
| `tree_changes` | `yes` when the working tree had uncommitted changes, untracked files included, under a measured area at the run, else `no`; always `no` on backfill |
| `area` | the area's name: its path without the trailing slash (`src`, `scripts`, `tests`) |
| `files` | the `.py` files radon `raw` reports for the area, empty files included |
| `functions` | radon `cc` blocks of type function or method, nested closures included, classes excluded |
| `lines`, `code`, `logical`, `comments`, `multiline_strings`, `blank` | radon `raw`'s `loc`, `sloc`, `lloc`, `comments`, `multi`, `blank`, summed over the area's files |
| `cc_mean`, `cc_max` | the mean (2 decimals) and the maximum of the `complexity` of those function and method blocks |
| `mi_mean`, `mi_min` | the mean and the minimum (2 decimals) of radon `mi`'s index over the area's files |
| `statements`, `statements_covered`, `branches`, `branches_covered` | coverage.py's `num_statements`, `covered_lines`, `num_branches`, `covered_branches`, summed over the files whose path starts with `<area>/` |
| `branch_percent` | `branches_covered / branches * 100` with 1 decimal; `100.0` when the area has 0 branches |
| `python`, `radon`, `coverage` | the versions of D1 |

Empty cells: the coverage cells (`statements` to `branch_percent`, and `coverage`) are empty when
coverage is not measured: on backfill, with `--no-coverage`, and for an area that has no file in
coverage's report (`tests`). `cc_mean` and `cc_max` are empty when the area has no function;
`mi_mean` and `mi_min` are empty when it has no file (an empty cell reads as `None`).

A report entry of radon that holds an `error` key (a file radon could not parse) is a radon
failure (D6), not a row with a hole: `code_metrics: radon failed: <path>: <the entry's error>`,
the first such entry in path order (reliable figures first, the user's priority).

### D3 The areas and the map

- A new key `metric areas` (many) in `STRUCTURE.md`'s Keys table: "the folders the code metrics
  measure, one row each (ADR-44)". It is set on the existing entries `src/`, `scripts/` and
  `tests/`; an area's name is the path without its trailing slash. The script reads them with
  the map reader (`repo_map.read_keys(<repo>/STRUCTURE.md).get("metric areas", ())`), in map
  order, which is the order of the rows of a run.
- A new key `code metrics record` (one) on a new entry `records/team/code-metrics.csv`. The
  script finds the record through the records folder (as `hidden_paths()` does for the others),
  not through this key; the key lets the map, the copy and the tests name the file.
- The archive folder of `backfill` is the one path of the existing key `archived changes`
  (`records.map_path("archived changes", <repo>/STRUCTURE.md)`).
- The copy of the core (ADR-41) needs no code change, as `core_copy.py` and `skeletons.py` read
  today: `_other_files` takes every tracked file directly in the run records folder and writes
  `skeletons.empty_record(name, text)`, which keeps a CSV's header line and nothing else, so the
  new record is copied empty with its header; `map_skeleton` carries the entries of the written
  paths (the record's entry, with its key) and lists each key of the table that has no carried
  entry under `## To fill in` with its description, so `metric areas` (carried by `src/`,
  `scripts/` and `tests/`, which a copy does not carry) lands there for the adopting project to
  fill in. Group 2 adds tests that pin both (the copy writes the record as its header alone; the
  skeleton lists `metric areas` under `## To fill in` and carries `code metrics record`).
- The script's code names no area, no project path and no record path beyond the file name
  (`test_no_core_script_names_a_path_the_map_has_a_key_for`).

### D4 The command

`uv run python scripts/team/code_metrics.py <action>`, two actions:

- `record [--change NAME] [--no-coverage]`: measures the working tree, appends one row per area,
  prints the comparison (D5), exit 0. When the record already holds `record` rows of the same
  `change` (other than `adhoc`), they are replaced by this run's rows, and the comparison is
  against the previous run of another change (a rerun at CLOSE, after a gate run, must not leave
  two runs of one change; VERIFY, UX F-06). Only `record` rows of the change are replaced: a
  `backfill` row of the same name stays (round 2 code review F-04).
- `--help` says what each action does: `record: measure the working tree and print the
  comparison; backfill: one row per archived change from git history (takes minutes)`, and that
  `--change` defaults to `adhoc`; the module docstring's Usage names both actions (UX F-05).
- `backfill`: one row per archived change. The archived changes are the folders under the map's
  `archived changes` path, each with the commit that first added it:
  `git log --diff-filter=A --reverse --format='%H %cI' -- <folder>`, its first line (a folder
  git has no commit for is left out). The change's name is the folder name without its
  `YYYY-MM-DD-` prefix (a name without the prefix stays whole). The commit's tree for the areas is
  exported with `git archive <commit> -- <areas>` into a temporary folder (read with `tarfile`,
  into a folder made with `tempfile`, removed at the end) and measured there, without coverage;
  an area absent at that commit gets no row (the areas present are found first with `git ls-tree
  --name-only <commit> -- <areas>`, since `git archive` refuses an absent path). An archived
  change that already has a row of its name in the record, of any `source`, is skipped (a change
  recorded at its CLOSE is not measured again; VERIFY, code review F-04). The record is rewritten
  sorted by `time`. It prints, on standard output:
  `Backfilled <n> archived changes (<m> already in the record): <r> rows written to <record>.`
  (singular for one: `1 archived change`, `1 row`; UX F-04)
  where `<n>` counts the changes that got rows now (a change with no area at its commit gets
  none and is not counted), `<m>` those skipped and `<r>` the rows added;
  `<record>` is as D5's last line gives it. About 2.5 s of radon per archived change (the
  trial), so a backfill of the whole archive takes minutes.
- The hidden options, following `agent_args.py`'s pattern (defaults computed at parse time from
  the map, `help=argparse.SUPPRESS`; a map that cannot be read is a usage error through
  `parser.error`):
  - `--repo DIR`: the repository root (default `records.repository()`); the map is
    `<DIR>/STRUCTURE.md`, `.coverage` and the areas are under it, git runs there.
  - `--record FILE`: the record (default `records.path("code-metrics.csv")`).
  - `--now TIME`: the run's time, `YYYY-MM-DDTHH:MM:SSZ` (default: the current UTC time to the
    second), so a test fixes it.
- `--change` and `--no-coverage` belong to `record` and are refused with `backfill`
  (`parser.error`, as `kpis needs --change and --run` is). A map that cannot be read at parse
  time (none under `--repo`, or one the reader refuses) is a usage error, exit 2, as said
  above. Reading the record fails with a `ValueError` or `OSError`; a cell that should hold a
  number and does not is `<record>: data row <n>, column <name>: '<text>' is not a number`
  (`<n>` counting the data rows from 1; `<record>` as D5's last line shows it, relative to the
  repository root when under it; VERIFY, code review F-09, round 2 UX F-03). Either is printed as
  `code_metrics: <the error's text>`, exit 1.

### D5 The comparison `record` prints

The previous run is the last row of the record, in `time` order, whose `time` is before this
run's, with every row that has that row's `time` and `change` (any `source`). The text, for
`format_comparison(current, previous)`:

```
Code metrics of <change> at <first 7 of commit>[ with uncommitted changes], against <previous change> at <first 7 of its commit>:
area     files  functions  code lines  cc mean  cc max  mi mean  statements  branches  branch %
src      60 (0)  238 (+1)  2275 (+12)  2.50 (+0.02)  12 (0)  83.41 (-0.10)  1823 (+10)  328 (+2)  100.0
Wrote 3 rows to records/team/code-metrics.csv.
```

(That sample shows the cells, not the padding.) The rules:

- Line 1: as the sample; ` with uncommitted changes` is added when the current rows have
  `tree_changes` `yes`. With no previous rows it ends `, the first rows of the record:` instead
  of `, against ...:`, and no change is shown anywhere.
- Line 2, the header, holds these labels in this order: `area`, `files`, `functions`,
  `code lines`, `cc mean`, `cc max`, `mi mean`, `statements`, `branches`, `branch %`. Then one
  line per current row, in the order of the rows (the map's order).
- The cells of a row: `area` is the name; `files`, `functions`, `code lines` (the `code` column),
  `cc max`, `statements` and `branches` are whole numbers; `cc mean` and `mi mean` have 2
  decimals; `branch %` has 1 decimal. An empty cell is `-`.
- A change follows a number, after one space, in parentheses, when the previous rows have the
  same area and a number in that column: a whole number as `(+12)`, `(-3)` or `(0)`; a float as
  its signed difference with 2 decimals, `(+0.02)`, `(-0.10)`, `(+0.00)` (the difference of the
  two numbers rounded to 2 decimals; never `-0.00`). `branch %` shows no change. A `-` shows no
  change.
- Layout: the cells of a column are padded with spaces to the width of the longest of the column's
  label and its cells; the `area` column is left-aligned, every other one right-aligned; columns
  are joined by two spaces; no line ends with a space.
- The last line is printed by `main`, not by `format_comparison`: `Wrote <n> rows to <record>.`
  (`Wrote 1 row to ...` for one), or, when the run replaced rows of its change (D4),
  `Replaced <old> rows of <change> with <n> rows in <record>.` (singular for one),
  `<n>` the rows written in this run and `<record>` the record's path relative to the repository
  root when it lies under it, else as given (`--record`).

### D6 Errors

On standard error, one line, exit status 1. The team scripts' convention is a prefix naming the
command and a colon (`copy_core: ...`, `kpis: ...`, `trajectory: ...`, `notify: ...`) on standard
error; their exit statuses differ (most 1, `roles` 2 for a missing window): this script follows
`copy_core.py`, whose prefix is the module's name (`code_metrics:`, as argparse names it in its
own usage errors; VERIFY, UX F-01), and uses 1 for every refusal, 2 staying with argparse's usage errors. The texts,
exactly:

- `code_metrics: no coverage data (<data file>); run the gate command first, or give --no-coverage`
- `code_metrics: the coverage data (<data file>) is older than <path>; run the gate command first, or give --no-coverage`
  where `<path>` is the newest `.py` file, by modification time, under an area that coverage's
  report measures, written relative to the repository root with `/`, when it is newer than
  `.coverage`. (The areas coverage measures are known from the report, so the check follows
  `coverage json`; `tests` is never one of them.) `<data file>` is coverage.py's `data_file`
  setting under `[tool.coverage.run]` in the repository's `pyproject.toml` (read with `tomllib`),
  `.coverage` when the file or the setting is absent, written as the setting gives it; the
  command reads that file, passing it to coverage as `--data-file`, so that the environment's
  `COVERAGE_FILE` cannot make coverage read another (VERIFY, architect F-04, round 2 code review
  F-02; `.coveragerc` and `setup.cfg` are not read). A `pyproject.toml` that `tomllib` refuses
  is `code_metrics: pyproject.toml: <tomllib's message>` (the path relative to the repository
  root), exit 1 (round 2 code review F-01).
- `code_metrics: the coverage data (<data file>) is partial: it does not measure <what>; run the gate command first, or give --no-coverage`
  where `<what>` is the first, in sorted order, of: a `.py` file under an area the report
  measures that the report does not list (written as its path relative to the repository root
  with `/`; a full gate's report lists every one, empty ones included), or an area whose
  previous row in the record has coverage counts and that the report does not measure at all
  (`the area <area>`). A `--changed` gate run writes such partial data (VERIFY, code review
  F-01). This refusal's advice is its own: `run the full gate command (without --changed)
  first, or give --no-coverage` (VERIFY round 2, UX F-02).
- `code_metrics: radon failed: <first line of its standard error>`
- `code_metrics: coverage failed: <first line of its standard error>`
- `code_metrics: git failed: <first line of its standard error>`
- `code_metrics: the map names no metric areas (key: metric areas)`

The first three are checked only when coverage is wanted (not with `--no-coverage`, not in
`backfill`). A failed run writes no row and leaves the record as it was (the record is replaced
only whole, `csvfile.write_rows`). "The first line of its standard error" is its first line
that is not blank; when it has none, the text is `exit status <n>`, `<n>` the command's exit
status (`code_metrics: radon failed: exit status 2`). When standard error has no such line, the
first line of standard output that is not blank comes before that fallback: coverage.py prints
its own errors there (`code_metrics: coverage failed: Couldn't use data file ...`; VERIFY, code
review F-02). A metric area whose folder does not exist
in the tree gets no row in `record`, as in `backfill`; radon is run only on the areas that
exist, and with none, the run writes nothing and refuses with `code_metrics: none of the metric
areas exists (key: metric areas)`.

### D7 The notebook

A section "Code metrics" in `notebooks/team-analytics.ipynb` (the Lead's lane, ADR-33):

- One markdown cell saying what the figures are: radon's definitions; `assert` counts in the
  complexity; the branch percentage reads 100 at a passing gate, so the counts move; the
  backfilled rows have no coverage.
- One figure of line charts over the record's runs in time order, one chart per measure and a
  line per area: code lines; cc mean and cc max; mi mean; statements and branches measured
  (`src` and `scripts`, the areas that have coverage). A run without a row for an area (an area
  absent at that archived change) leaves a gap in its line.
- The panels, in this order, as `(title, unit, lines)`: `("Code lines (thousands)", "thousand
  lines", <a line per area, labelled with the area, its values the `code` column divided by
  1000>)`; `("Cyclomatic complexity (cc) per function", "cc", <two
  lines per area, `<area> mean` and `<area> max`>)`; `("Maintainability index (mean per file)",
  "index", <a line per area>)`; `("Coverage: statements and branches measured", "count", <two
  lines per area with coverage, `<area> statements` and `<area> branches`>)`. The figure's
  title is `Code metrics by area`. A panel with no line (the coverage panel while every row
  is a backfill row) keeps its place, title and unit, draws no legend and no y ticks, and
  shows the text `no data yet` in its middle; `trends` writes nothing to standard error (the notebook runner
  fails a cell that does, ADR-33).
- The chart data come from a new `scripts/team/team_lib/metrics_analysis.py` (it reads nothing
  itself: the notebook passes it `records.load("code-metrics.csv")`) and the drawing from
  `scripts/team/team_charts.py`, the one module that imports matplotlib.
- The notebook's test fixtures get a small `code-metrics.csv` in
  `tests/team/fixtures/team-records/` (4 runs of 3 areas, one backfill run without coverage).
- The section's rendered look gets a UX review before G2 (L-60), with the printout of D5.
  The x axis is the run's position in time order, labelled `change, oldest first` (VERIFY round 2, notebook UX F-01): every run has a minor tick, and at most 20 runs, evenly spaced, the newest always
  among them, a labelled major tick with its change name (`trends`, `MAX_TREND_TICKS = 20`;
  VERIFY, notebook UX F-01).
- Colours (VERIFY, notebook UX F-02): in every panel of a `trends` figure a line's colour is
  its group's, in the order groups are first seen across the panels (`C0`, `C1`, ...); a
  dashed line is drawn `--`, the others solid; `trends`' docstring states both (round 2 code
  review F-07). The data carry both (VERIFY round 2, architect
  F-02): a line is `(label, group, dashed, values)`; `code_metric_panels` gives the area as the
  group and marks the `<area> max` and `<area> branches` lines dashed; `trends` reads no label.

### D8 The lifecycle

The Lead writes these edits in BUILD (group 4):

- `.claude/skills/change-lifecycle/close.md`, `## 5. CLOSE`, in step 3 after the harvest (built
  there; step 2 holds the drafter's run until the rows are written, so no gate run overlaps it:
  VERIFY, prompt audit F-02), and step 6's list gains the record: "Write the
  code metrics row of this change after the archive: `uv run python scripts/team/code_metrics.py
  record --change <change-name>` (profile: Scripts). When it refuses about the coverage data
  (no coverage data, data older than a file, or partial data; its message says so), run the
  gate command (plain, profile: Scripts) and run it again; never give `--no-coverage` at CLOSE.
  Give the user its printed comparison, unchanged, in a code block in the CLOSE report." Step 6 commits the record with the others. The step comes after the
  archive, so the row's `commit` is the commit of step 1 (the change's code); `tree_changes` is
  `no` when that commit holds all the code of the change, and `yes` shows code left uncommitted.
- `.claude/skills/team-retro/SKILL.md`, `## Steps`, step 1: the gathering's list of what the
  drafter returns gains, "per area, the first and the last row of the window's code metrics
  (`records/team/code-metrics.csv`: the rows since the last retro's date) and the change between
  them (`code`, `functions`, `cc_mean`, `cc_max`, `mi_mean`, `statements`, `branches`)", and the
  sentence on what the Lead reads gains "the notebook's code metrics charts". The path is named by
  the map's key (`code metrics record`), not literally.
- `docs/team/profile.md`, `## Scripts`: one line, after the notebook runner's:
  `- code metrics: ` then the command `uv run python scripts/team/code_metrics.py` in code
  quotes, then, in brackets: `record [--change NAME] [--no-coverage]`, one dated row per
  area in the code metrics record from radon and the gate's coverage data, then the comparison
  with the previous run, at every CLOSE; `backfill`, one row per archived change from git
  history, without coverage; ADR-44.
  The profile's checks need this line to name an existing script and a map entry
  (`scripts/team/code_metrics.py`). A new label is not added to `kinds.SCRIPT_LABELS`: the
  harvest classifies no Lead call for it.

Because `change-lifecycle` and `team-retro` are skills, the prompt audit (ADR-30 rule 4) covers
`close.md`, `team-retro` and `propose.md`.

### D10 The measuring modules

VERIFY round 2, architect F-01: `team_lib/metrics_tools.py` holds the plumbing
  both measuring modules use (`MetricsError`, `run_tool`, `TOOL_TIMEOUT`, `tool_versions`);
  `team_lib/code_metrics.py` the radon figures, `team_lib/metrics_coverage.py` the coverage
  counts; no module re-exports a name, and no two import each other.

### D9 Out of scope

A complexity cap by radon's definition (a G1 question), a row for light-lane fixes (their code
shows in the next change's row), coverage of `tests/`.

## Package tree

```
scripts/team/
  code_metrics.py            new: the command: parse, record, backfill, errors
  team_charts.py             trends (new chart function)
  team_lib/
    metrics_tools.py         new: MetricsError, TOOL_TIMEOUT, run_tool, tool_versions (D10)
    code_metrics.py          new: AreaFigures, measure_areas (radon)
    metrics_coverage.py      new: CoverageCounts, data_file, read_coverage (coverage; D6, D10)
    metrics_record.py        new: RunStamp, MetricsRow, COLUMNS, make_row, read_rows, write_rows
    metrics_compare.py       new: format_comparison
    metrics_backfill.py      new: ArchivedChange, archived_changes, backfill
    metrics_analysis.py      new: run_labels, code_metric_panels
tests/team/
  fixtures/metrics-tree/     new: STRUCTURE.md and src/, scripts/, tests/ with a few .py files
  fixtures/team-records/code-metrics.csv   new: the notebook's fixture
records/team/code-metrics.csv                new: the record
```

New modules: each a single job; `format_comparison` has its own module so that
`metrics_record.py` (28 columns to read, write and build) stays under the 200-line limit (RK-19).
Radon's and coverage's reading were first one module; at VERIFY the coverage part moved to
`metrics_coverage.py` and the shared plumbing to `metrics_tools.py` (D10), so that no module
re-exports a name and none imports another that imports it. The module
`scripts/team/code_metrics.py` and `team_lib/code_metrics.py` share a name but not a package
(`code_metrics` against `team_lib.code_metrics`), as `agent_kpis.py` and `team_lib/kpis.py` do
not; test files carry distinct names (`test_code_metrics_command.py`, `test_code_metrics_measure.py`).
No new abstraction has fewer than two uses: `MetricsRow` is read by `record`, `backfill`, the
comparison and the analysis; `measure_areas` serves `record` and `backfill`.

## Signatures

`scripts/team/team_lib/metrics_tools.py` (D10) holds `MetricsError`, `TOOL_TIMEOUT`, `run_tool`
and `tool_versions`; `scripts/team/team_lib/metrics_coverage.py` holds `CoverageCounts`,
`data_file` and `read_coverage`; `scripts/team/team_lib/code_metrics.py` holds the rest below:

- `class MetricsError(Exception)`: a refusal; its message is the text printed after `code_metrics: `
  (all of D6's texts but the first part).
- `@dataclass(frozen=True) class AreaFigures`: `files: int`, `functions: int`, `lines: int`,
  `code: int`, `logical: int`, `comments: int`, `multiline_strings: int`, `blank: int`,
  `cc_mean: float | None`, `cc_max: int | None`, `mi_mean: float | None`, `mi_min: float | None`.
- `@dataclass(frozen=True) class CoverageCounts`: `statements: int`, `statements_covered: int`,
  `branches: int`, `branches_covered: int`.
- `measure_areas(root: Path, areas: Sequence[str]) -> dict[str, AreaFigures]`: runs radon's three
  reports in `root`; raises `MetricsError("radon failed: ...")`.
- `read_coverage(root: Path, areas: Sequence[str], recorded: Sequence[str] = ()) ->
  dict[str, CoverageCounts]`: the areas coverage measures only; `recorded` the areas whose
  previous row has counts; raises `MetricsError` for the coverage messages of D6 (no data, older
  than a file, partial, coverage failed, a refused `pyproject.toml`).
- `tool_versions() -> tuple[str, str, str]`: the Python, radon and coverage versions, in that order.

`scripts/team/team_lib/metrics_record.py`:

- `COLUMNS: tuple[str, ...]` (D2's header).
- `@dataclass(frozen=True) class RunStamp`: `time: str`, `change: str`, `source: str`,
  `commit: str`, `tree_changes: str`, `python: str`, `radon: str`, `coverage: str`.
- `@dataclass(frozen=True) class MetricsRow`: the 26 columns of D2, in order; whole-number columns
  `int`, `cc_mean`, `mi_mean`, `mi_min`, `branch_percent` `float | None`, `cc_max`,
  `statements`, `statements_covered`, `branches`, `branches_covered` `int | None`, the rest `str`
  (`coverage` is `""` when not measured).
- `make_row(stamp: RunStamp, area: str, figures: AreaFigures, counts: CoverageCounts | None) ->
  MetricsRow`: computes `branch_percent`; with `counts` None, the coverage cells and `coverage`
  are empty.
- `read_rows(path: Path, shown: str | None = None) -> list[MetricsRow]` (`shown`: the name its errors give the record, D4): a missing file has no rows; raises `ValueError`
  (through `csvfile.read_rows`) for a wrong header or a row with a wrong field count.
- `write_rows(path: Path, rows: Sequence[MetricsRow]) -> None`: header and rows (floats as D2's
  decimals, `None` as an empty cell), replacing the file whole (`csvfile.write_rows`).

`scripts/team/team_lib/metrics_compare.py`:

- `format_comparison(current: Sequence[MetricsRow], previous: Sequence[MetricsRow]) -> str`: D5's
  lines 1 to the last area line, joined by `\n`, with no trailing newline; `current` is not empty.

`scripts/team/team_lib/metrics_backfill.py`:

- `@dataclass(frozen=True) class ArchivedChange`: `name: str`, `commit: str`, `time: str` (UTC,
  `...Z`, converted from git's `%cI`).
- `archived_changes(root: Path, archive_dir: str) -> list[ArchivedChange]`: the folders under
  `root/archive_dir`, in name order, each with its first adding commit; raises
  `MetricsError("git failed: ...")`.
- `backfill(root: Path, record: Path, areas: Sequence[str], archive_dir: str) -> tuple[int, int,
  int]`: `(measured now, already in the record, rows written)`; rewrites the record sorted by
  `time`.

`scripts/team/team_lib/metrics_analysis.py`:

- `run_labels(rows: Sequence[Row]) -> list[str]`: the change name of each run, in time order (a
  run is one `(time, change)`), `Row` as `csvfile.Row`.
- `code_metric_panels(rows: Sequence[Row]) -> list[tuple[str, str, list[tuple[str, list[float |
  None]]]]]`: the panels of D7 as `(title, unit, lines)`, a line `(label, values)` with one value
  per run of `run_labels` (None for a run with no row for the area or an empty cell); the
  statements and branches panel leaves out an area with no coverage cell in any row.

`scripts/team/team_charts.py`:

- `trends(title: str, labels: Sequence[str], panels: Sequence[tuple[str, str, Sequence[tuple[str,
  Sequence[float | None]]]]]) -> Figure`: one chart per panel, a line per `(label, values)`, `None`
  as a gap, the x axis one position per entry of `labels`.

`scripts/team/code_metrics.py`:

- `main(argv: Sequence[str] | None = None) -> int`: 0 on success, 1 on a refusal (D6), usage
  errors through `parser.error` (exit 2).

## Test strategy

- Unit, in `tests/team/unit/` (area `team`, ADR-36; a test there reads only `tests/team/` and
  `tmp_path`): every rule of D1 to D6 with real radon and coverage runs on a small fixture tree
  (`tests/team/fixtures/metrics-tree/`, copied to `tmp_path`: a `STRUCTURE.md` with the keys
  `metric areas` and `archived changes`, and `src/`, `scripts/`, `tests/` with a few small
  `.py` files, one with a nested closure, a class with a method, an empty file, a comment, a
  docstring and an `assert`; the expected figures are literals counted by hand in the test).
  The fixture's `.py` files are not named `test_*` and pass ruff and mypy as the rest do.
- How the tests get coverage data: they write the `.coverage` of the copy with coverage.py's
  own data API (`coverage.CoverageData(basename=...)` with `add_arcs` for chosen lines and arcs
  of the fixture's files), not by running a traced subprocess, which the gate's own
  `pytest-cov` run would tangle with; then the real `coverage json` reads it. Tests of the
  stale refusal set modification times with `os.utime`.
- Backfill: tests on a temporary git repository built with `team_support.git_repo.git()`
  (commits with fixed committer dates through the environment, areas added at different commits,
  an area absent at the first, an archived folder added with its change, a skipped one).
- Shared (`tests/shared/unit/`): the real map has the key `metric areas` on `src/`, `scripts/`
  and `tests/`, and the record's header equals `COLUMNS`; the existing run-record key list
  gains `code metrics record`. The profile's own checks (every script it names exists and is a
  map entry) already cover its new line (task 4.1).
- Behavior and end-to-end: none; `tq` does not change.
- The notebook: the kernel tests run it on the fixtures (`tests/team/fixtures/team-records/`), so
  the new section needs the fixture csv; its rendered look is the UX reviewer's (L-60).
- Lint and types: ruff (with `--no-cache`) and mypy strict cover `scripts/` as before; coverage
  stays at 100% branches of `src/` and `scripts/`.

## Estimate

- Counts: 4 task groups; maker runs: 2 test-engineer, 2 devops-engineer; about 28 files; about 14
  new public functions; reviewers: code, architecture (the structural trigger is likely), UX for
  the notebook's look and the printout, prompt audit (`close.md`, `team-retro`, `propose.md`);
  a decision draft (ADR-44); risks rated high: none.
- Size: large.
- Comparables (the estimates record): speed-up-test-suite ($13.31, 46 min), add-team-kpis
  ($28.16, 90 min), notebook-analytics ($36.72, 95 min). Raw range $13-37 and 46-95 min.
- Correction (the record's `Correction` line): cost x0.66, time x0.50.
- Estimate: large, **$9-26, 25-50 min** from G1 to G2 (the high end widened by the notebook's UX
  review). Spent before G1: the stack evaluator and the tools trial.

## Risks

- RK-52 (medium likelihood, low impact): radon has no release since 2023-03; a Python upgrade can
  break it. In the risk register (`docs/architecture/risks.md`); mitigation: the versions in every
  row, the trial on 3.11, 3.13 and 3.14, the fallback of ADR-44.
- This change: a stale or partial `.coverage` at CLOSE gives wrong counts. Likelihood low, impact
  medium. Mitigation: the modification-time refusal (D6), and a branch percentage below 100
  shows a partial run.
- This change: the kernel tests grow with the notebook section. Likelihood low, impact low.
  Mitigation: RK-29's 5 s rule at the next retro.
- None rated high.
