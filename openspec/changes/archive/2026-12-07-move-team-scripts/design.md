# Design

## Interview (2026-12-05)

Round 1
- The `Notification` hook in `.claude/settings.json` runs the moved `notify.py`? The user: edit
  the hook's command to `scripts/team/notify.py` (the user authorized this settings edit), with
  no shim at the old path.
- The guards' lane roots? The user: they keep their roots in code, kept equal to the map by the
  lanes test (`tests/shared/unit/test_maker_lanes_shared.py`); they do not read the map.
- Where do the core scripts' tests live? The user: a new area, `tests/team/` (chosen over
  deferring the question to the first copy, and over tagging the tooling folder).

Round 2
- What does `tests/team/` carry? The user: the `team core` key, so QS-15's checks read it; the
  fixtures and helpers only it uses move under it and are cleaned of product names.
- Which tests move? The user: only tests that check the core scripts in isolation; tests of this
  project's real records, settings or map stay in `tests/shared/`.
- Split the change? The user: no, one change.

## Context

- ADR-39's Context holds the facts: the flat import roots, the adapter code that imports moved
  modules, the core code that depends on the adapter, the literal locations, the checks that
  cannot see the move, and the size (4,416 moved lines, about 35 test files). It is not repeated
  here; each decision below carries out one or more of its rules and cites them.
- The model is move-team-records (archived 2026-12-05): groups by maker lane, group 1's red tests
  merged with group 2's green.

## Decisions

### D1 The move (ADR-39 rule 1)

With `git mv` (the devops engineer, ops lane), from `scripts/` into `scripts/team/`, with no
`__init__.py` in `scripts/team/`:

- `scripts/team_lib/` to `scripts/team/team_lib/`
- `scripts/notify.py` to `scripts/team/notify.py`
- `scripts/notify_lib/` to `scripts/team/notify_lib/`
- `scripts/agent_costs.py` to `scripts/team/agent_costs.py`
- `scripts/agent_args.py` to `scripts/team/agent_args.py`
- `scripts/agent_kpis.py` to `scripts/team/agent_kpis.py`
- `scripts/run_notebooks.py` to `scripts/team/run_notebooks.py`
- `scripts/team_charts.py` to `scripts/team/team_charts.py`
- `scripts/review_notebook.py` to `scripts/team/review_notebook.py`

`scripts/team_lib/__init__.py` moves with its package and keeps its place among the check inputs
(D3). The mixed scripts stay (proposal, Assumptions).

### D2 The import roots (ADR-39 rules 1 and 3)

- `pyproject.toml`, exactly as ADR-39 rule 1: pytest `pythonpath = ["tests", "tests/team",
  "scripts", "scripts/team"]`; mypy `mypy_path = "scripts/team"` (under `[tool.mypy]`, `files`
  unchanged); ruff `src = ["src", "tests", "tests/team", "scripts", "scripts/team"]` (`tests/team` corrected during apply, code review F-05: ruff counts `team_support` as first party, as pytest's `pythonpath` does); coverage `source`
  unchanged.
- `scripts/core_path.py` (an adapter module): a constant `CORE_ROOT = "scripts/team"` (the value
  FT-C compares) and `REPOSITORY = Path(__file__).resolve().parents[1]` (an adapter file may
  count parents); on import it runs `sys.path.insert(0, str(REPOSITORY / CORE_ROOT))` when that
  string is not already in `sys.path`. Its docstring says why it exists (ADR-39 rule 3, QS-03).
- The bootstrap line, exactly as ADR-39 rule 3, first among the first-party imports of
  `scripts/architecture_candidates.py`, `scripts/flow.py`, `scripts/suite_times.py`,
  `scripts/review_diff.py` and `scripts/qa_run.py` (it imports `qa_lib.defects`, which imports the core parser since D6; found at group 3):
  `import core_path  # noqa: F401 -- puts the team core on sys.path (ADR-39)`
- `notebooks/team-analytics.ipynb`: the first cell inserts `scripts/team` into `sys.path`
  instead of `scripts` (the Lead, D4).
- A test of `core_path` (group 1): after the import `scripts/team` is the first `sys.path`
  entry; a second import does not add it again.

### D3 The guards and the command literals (ADR-39 rules 1, 2 and 3)

- `scripts/guard_moves.py` (Lead): a constant `CORE_ROOT = "scripts/team"` beside `SCRIPTS_ROOT`;
  `shadows_standard_library` and `shadows_a_script` check both roots: a target under
  `scripts/team/` is refused when its first part, cut at its first dot, is a standard-library
  module's stem, or the stem of a module or package directly under `scripts/team/` or of a
  `scripts/<stem>.py` (the flat names must not collide, rule 2; a file is refused unless it is
  that existing file itself, as today). Only a target's first part under a root is compared: a
  file inside an existing core package (`scripts/team/team_lib/x.py`) is not refused for its
  package's stem, while a new top-level `scripts/team/team_lib.py` beside the package is (run B's
  doubt, settled by the Lead). The docstrings say both roots.
- Literals become `scripts/team/...` (Lead, except the two ops-lane files): `guard_draft.py`'s
  `_AGENT_COSTS` and its help text (line 23); `flow.py`'s `COSTS` (ops lane); the allowed-tools
  and the three commands of `.claude/commands/deliver.md`; `openspec/config.yaml` (line 54);
  `CLAUDE.md` (the `notify.py` and `run_notebooks.py` commands); the profile's Scripts lines
  (agent costs and work, notebook runner, notifier).
- `scripts/lane_ops.py` (ops lane): `CHECK_INPUTS` names `scripts/team/team_lib/__init__.py` and
  `scripts/team/team_lib/repo_map.py` in place of lines 28-29, and also `scripts/core_path.py`:
  `flow.py` imports it at module level, so it runs inside every check (found at group 1's green,
  F-01 of the devops run); the map's `scripts/core_path.py` entry carries `check scripts` and
  `watched at G2`, and `test_maker_lanes_shared.py`'s `CHECK_SCRIPTS` names it.
- `gate_sets.py` and `run_gates.py`: the "tooling brings team" rule changes the `Test sets:` line
  (`tooling, team, shared`); `tests/shared/unit/test_coverage_gate.py`'s expected coverage and
  selections and `tests/tooling/unit/test_run_gates.py`'s expected lines follow (group 2's run B).
- `.claude/settings.json`: the `Notification` hook's command names
  `$CLAUDE_PROJECT_DIR/scripts/team/notify.py` (the user authorized this edit, Interview). A
  missed path would stop the notices without an error; FT-G checks that every script path a hook
  command names exists.

### D4 The map and the docs (ADR-39 rules 7 and 9; the Lead)

- `STRUCTURE.md`:
  - a new entry `scripts/team/` (keys: team core, team scripts) and, under it, the moved entries
    with their own sub-entries and keys unchanged (`watched at G2`, `check scripts`: the
    `team_lib/__init__.py` and `repo_map.py` lines);
  - a new entry `tests/team/` (key: team core) with its sub-entries (`unit/`, `team_support/`,
    `fixtures/`), and the moved test entries keep their keys (`kernel tests`, `notebook test
    fixtures`, `watched at G2`);
  - the Keys table gains the row `team scripts | one | the folder of the team core's scripts,
    the second flat import root (ADR-39)`;
  - the Kinds of record table's script paths (`scripts/agent_costs.py`, `scripts/run_notebooks.py`)
    become `scripts/team/...`; the entry lines of the moved scripts leave `scripts/`'s list.
- `docs/team/profile.md` Test layers and `.claude/rules/testing.md` gain the fifth area `team`
  with its rule (ADR-39 rule 7): a test in `tests/team` imports neither `tq`, nor a module
  directly under `scripts/`, nor `support`, and reads no file outside `tests/team/` and
  `tmp_path`; a test of a core script against the real map, profile, records or settings goes to
  `tests/shared/unit/<stem>_shared.py`; a tooling test may import a core module.
- `notebooks/README.md`: the commands and `scripts/team_lib` and `scripts/team_charts.py` become
  `scripts/team/...`.
- `docs/architecture/drivers.md`, QS-15's measure: "... the agents, the skills, the carried
  records, the core scripts and their tests (ADR-38, ADR-39)".
- One amendment line each in the Consequences of ADR-17, ADR-36, ADR-37 and ADR-38, worded as
  ADR-39's Consequences gives them.

### D5 The fifth test area (ADR-39 rules 7 and 8)

The test engineer moves the files (run A1, one run: a mechanical migration); the devops engineer
edits `gate_sets.py`. Layout: `tests/team/unit/`, `tests/team/team_support/` (imported as
`team_support.<module>`), `tests/team/fixtures/`; no `conftest.py` and no `__init__.py` is added.

**Moves to `tests/team/unit/`** (from `tests/tooling/unit/team/`, unless noted; these import only
core modules and their own helpers and read only `tmp_path`):
`test_analysis.py`, `test_kpi_records.py`, `test_kpis.py`, `test_lead_measures.py`,
`test_markdown.py`, `test_repo_map.py`, `test_team_charts.py`, `test_team_times.py` (its helper
import becomes `team_support.transcript_files`), `test_time_analysis.py`, the run-notebooks
tests `test_run_notebooks.py`, `test_run_notebooks_dead_kernel.py`,
`test_run_notebooks_kernel.py`, `test_run_notebooks_passing.py`,
`test_run_notebooks_stderr.py`, `test_run_notebooks_timeout.py` (helper import becomes
`team_support.notebook_runs`), `test_records.py` (its sample-map and `TEAM_RECORDS` tests), and
from `tests/tooling/unit/`: `test_work_records.py`.

**Mixed, split by run A1:**
- `tests/tooling/unit/team/test_records.py`: the tests that compare with the real map
  (`REPO_ROOT / "records" / "team"`, `docs/team`, lines 52, 56, 108-110, 141) go to
  `tests/shared/unit/test_records_shared.py`; the rest moves.
- `tests/tooling/unit/test_agent_costs.py`: `test_the_hidden_paths_come_from_the_two_record_homes`
  (line 44; it reads the real map) goes to the existing `tests/shared/unit/test_agent_costs_shared.py`;
  the rest moves, importing `team_support.transcript_files`.
- `tests/tooling/unit/team/test_run_notebooks_options.py`: its help-text test that expects
  `(default: records/team and docs/team)` (line 114) reads the real map and goes to
  `tests/shared/unit/test_run_notebooks_shared.py`; the rest moves.

**Stays outside, with the reason:**
- `tests/tooling/unit/team/test_structure_keys.py`: imports `support.map_key_checks`.
- `tests/tooling/unit/team/test_suite_times.py`: tests `suite_times.py`, an adapter script.
- `tests/tooling/unit/team/test_layer_marker.py`: tests the harness's marker (`tests/conftest.py`),
  not a core script.
- `tests/tooling/unit/test_notebooks.py`: reads this project's real notebook, `scripts/`
  tree and `notebooks/`; it imports the core's `run_notebooks`, the second exception of ADR-36
  decision 6. It also reads the `team-records` snapshot, which moves to
  `tests/team/fixtures/`: it stays in tooling (moving it to `tests/shared/` would run its kernel
  test with every test set) and reads the snapshot there, through `team_support.notebook_runs`.
  The tooling exception of ADR-39 rule 7 reads, in the testing rule: a tooling test may import a
  core module or a `team_support` helper, and read the core's fixtures (safe because tooling
  brings team, rule 8).
- `tests/tooling/unit/test_review_diff.py`: tests `review_diff.py`, an adapter script.

**Helpers and fixtures:** `tests/support/notebook_runs.py`, `transcript_files.py` and
`notify_env.py` move to `tests/team/team_support/` (`FIXTURES` in `notebook_runs.py` and `SCRIPT`
in `notify_env.py` follow the new places); `tests/fixtures/team-records/` and
`tests/fixtures/notebooks/` move to `tests/team/fixtures/`; `map_key_checks.py` stays in
`tests/support/`. No test under `tests/tooling/unit/qa/` imports `notebook_runs` or
`transcript_files` (the Lead's search, 2026-12-05: their only importers are the files listed
here).

**The notifier's tests** (9 files in `tests/tooling/unit/notify/`) move to `tests/team/unit/`
(the Lead's decision, from each helper's importers on 2026-12-05):
- `fake_http.py` (only the notifier's tests and `notify_env.py`) and `notifier_files.py` (the
  notifier's tests, `notify_env.py`, and `tests/shared/unit/test_no_secrets.py`, which then
  imports `team_support.notifier_files`; a shared test may) move to `tests/team/team_support/`.
- `fake_powershell.py` is also used by six product tests and steps (`steps_reminders.py`,
  `test_desktop.py`, `test_watch.py`, `test_reminder_service.py`, `test_watch_e2e.py`): it stays
  in `tests/support/` for the product, and a copy goes to `tests/team/team_support/` for the
  notifier's tests and `notify_env.py`. Two copies of 62 lines on purpose: the core travels
  without the product's helpers, and the product does not import the core's tests. The design
  accepts the duplicate; neither copy is edited in this change beyond its imports.
- `test_notify_heartbeat.py` lines 103-108 (no `tq` import in `scripts/notify_lib` and
  `notify.py`) is deleted: FT-A checks the same over all of `scripts/team/`. The test at
  `test_notify_watchdog.py` line 281, which reads the watchdog's source, moves to
  `tests/shared/unit/test_notify_sources_shared.py`.

**`scripts/gate_sets.py`** per ADR-39 rule 8:
- `AREAS = ("product", "tooling", "records", "team")`; `TEAM_PREFIXES = ("tests/team/",)`,
  matched before `TOOLING_PREFIXES`; a path under `tests/team/unit/` selects `team` alone, and one under `tests/team/team_support/` or `tests/team/fixtures/` selects `team` and `tooling` (tooling tests read them; code review F-01, corrected during apply). `scripts/team/` stays
  under the `scripts/` prefix of `TOOLING_PREFIXES`: the adapter scripts import the core, so a
  core change selects tooling, and with it team (ADR-39 rule 8).
- When `tooling` is selected, `team` is too (`select` adds it).
- `coverage_option` for the areas selected, exactly: `team` alone `--cov=scripts/team`; `team`
  and `product` `--cov=tq --cov=scripts/team`; `tooling` (with `team`) and `product` `--cov`;
  `tooling` (with `team`) alone `--cov=scripts`; `records` alone `--no-cov`. The signature
  `coverage_option(areas: frozenset[str]) -> str` cannot return two options: it becomes
  `coverage_options(areas: frozenset[str]) -> tuple[str, ...]`, and `pytest_argv` spreads it.
- `pytest_argv`'s area folders: `tests/product`, `tests/tooling`, `tests/records`, `tests/team`
  and always `tests/shared`.
- The gate command's `Test sets:` output line names `team` beside the others (D4); the profile's gate-command line, which only says that line exists, needs no edit.

### D6 The core's cut from the adapter (ADR-39 rules 4, 5 and 6; the devops engineer)

**The defect grammar.** `scripts/team/team_lib/defect_log.py` holds `HEADING`, `FIELD`, `Defect`
and `parse_defects(text: str) -> list[Defect]`, moved unchanged from `scripts/qa_lib/defects.py`.
`qa_lib/defects.py` keeps `blocking(defects: list[Defect]) -> list[Defect]` and imports `Defect`
and `parse_defects` from the core. `agent_kpis.py` imports `team_lib.defect_log.parse_defects`.

**The command kinds read the profile.** `team_lib/kinds.py` keeps the kind names, the task words
(`fixes`, `green`, `qa-end`, `qa-start`, `red`, `verify`, `report`), the `openspec`,
`uv tool install`, `git commit` and pytest rules, and names no script. New public names:

- `SCRIPT_LABELS: dict[str, tuple[str, ...]]`: each label with the kinds it serves, derived from the rules, in the order the rules first name them (corrected during apply, code review rerun F-04); the pairs:
  `gate command` to `gates`; `QA runner` to `qa pass`; `review diff` to `review diff`;
  `workflow tasks` to `fixes`, `gates`, `qa pack`, `qa pass`, `red check`, `review diff`,
  `cost report`; `agent costs and work` to `cost report`.
- `Rules = tuple[tuple[str, Callable[[str], bool]], ...]`.
- `script_names(profile: str) -> dict[str, str]`: for each label of `SCRIPT_LABELS` that the
  profile's `## Scripts` section has as a line `- <label>: ...`, the file name (`Path(token).name`)
  of the first `scripts/<path>.py` token of that line; a label with no line, or a line with no
  such token, is left out.
- `kind_rules(names: Mapping[str, str]) -> Rules`: the rules, in the order of the old
  `KIND_RULES`, built from the names; an alternative whose script is not in `names` is dropped,
  and a kind left with no alternative has no rule.
- `missing_labels(names: Mapping[str, str]) -> list[str]`: the labels of `SCRIPT_LABELS` not in
  `names`, in table order.
- `kind_of(command: str, rules: Rules) -> str | None` (the `rules` argument is new; `KIND_RULES`
  goes).

`times.py` takes the rules: `lead_calls(file: TranscriptFile, rules: Rules) -> list[Row]`
(`_Session` keeps them). `harvest.py` gains `read_rules(profile: Path) -> Rules`: it reads the
file, calls `script_names`, `missing_labels` and `kind_rules`, and for each missing label prints
once to standard error, exactly:

`harvest: warning: <profile> has no Scripts line labelled '<label>' that names a script; its calls (<kinds>) get no kind`

with `<profile>` the profile's path as given, and `<kinds>` the kinds the label serves, in `SCRIPT_LABELS` order, joined by `, ` (ADR-39's
`<kind>` written for a label that serves several). The harvest goes on. `harvest(files, read_defects)` becomes `harvest(files:
HarvestFiles, read_defects: Callable[[Path], list[csvfile.Row]]) -> int`, with `HarvestFiles`
gaining `profile: Path`, and calls `read_rules(files.profile)`; an unreadable profile joins the
existing read failure (exit 3), whose message becomes exactly "cannot read the profile, the
prices, the ledger, the work records, the time records or the defect log: <error>".

`agent_args.hidden_paths()` gains `"profile"`: `records.repository() / "docs/team/profile.md"`
(a path ADR-39 rule 9 exempts). `agent_costs.py` passes it through its hidden `--profile` option.

**The root.** `repo_map.repository_root(start: Path) -> Path`: the nearest ancestor of `start`
(`start` itself first) that holds a file `STRUCTURE.md`; raises `ValueError` with the text
`no STRUCTURE.md in <start> or any folder above it`. `records.REPOSITORY` goes; `records.py` gains
`repository() -> Path`: `repo_map.repository_root(Path(__file__).resolve().parent)` (the folder, so the error names a folder; UX F-04), the one call
that replaces the constant used by `agent_args.py`, `agent_kpis.py`, `agent_costs.py` and
`run_notebooks.py` (a function, so a missing map fails when a command runs, not at import). A command that cannot
find the root stops through its parser's error, exit 2, with the message on one line, as a broken
map does today. `Path(__file__).parents[` appears nowhere under `scripts/team/`: `agent_costs.py`'s
`ROOT` and `run_notebooks.py`'s `REPO` become `records.repository()`, called inside `main`.

**Locations from map keys.** `records.map_folder` becomes
`map_path(key: str, map_file: Path | None = None) -> Path`: the one path of a `one` key, relative
to the repository root, without its trailing `/`; `map_file` defaults to
`repository() / "STRUCTURE.md"`. It raises `ValueError` with the texts `map_folder` has today
(`<map>` is the map's path):
- `cannot read <map>: <reason>` and `<map>: line <n>: a key tag that does not parse: <line>`
  (from `repo_map.read_keys`);
- `<map>: the key "<key>" names no path`;
- `<map>: the key "<key>" names <n> paths; it must name one`.

`RUN_RECORDS_KEY` and `CARRIED_RECORDS_KEY` stay. `default_records()` and `default_carried()` call
`map_path`. `agent_args.hidden_paths()` takes `defect-log` from `map_path("defect log")` and
`plan` from `map_path("work plan")`, each joined to `repository()`. `run_notebooks.py`'s default
`--notebooks` folder is `repository() / map_path("notebooks")`. `kpi_outliers._test_cells` drops a
test id's first path part, whatever it is: `path.split("/", 1)[-1]` in place of
`path.removeprefix('tests/')`. A file name the core defines (`agent-runs.csv`, `work-records.csv`,
`agent-times.csv`, `lead-calls.csv`, `defects.csv`, `prices.json`, `kpis.md`) stays joined to the
folder the map gives; FT-D keeps each equal to an entry under that folder in the map.

**Docstrings and comments** under `scripts/team/` that name an adapter path say `(map: KEY)`:
`agent_costs.py` lines 21 and 26 (`qa/DEFECTS.md`: `(map: defect log)`; `PLAN.md`: `(map: work
plan)`), `team_lib/kpi_records.py` line 1, and each other backticked or plain token the literal
scan of D7 flags when it first runs. `kinds.py` and its docstring no longer name `qa_run.py`,
`flow.py`, `run_gates.py` or `review_diff.py`. The module docstring of `harvest.py` and the
profile's agent-costs line say that the harvest reads the profile.

### D7 QS-15's checks over the code (ADR-39 rule 9; the test lane)

All in `tests/support/` and the shared tests; the real-repository tests are in `tests/shared/unit/`.

- `map_key_checks.core_files(keys, root)` also takes `*.py` under a folder entry (rglob),
  skipping `__pycache__`; the term and citation checks read every core file, `tests/team/`
  included.
- `profile_checks.project_terms(text, keys=None)`: a profile script that lies under a `team core`
  entry is left out of the terms (its name is the core's own); `keys` is the map's keys, and
  without it every script counts, as today.
- `map_key_checks.code_path_problems(source: str, name: str, keys: dict[str, tuple[str, ...]])
  -> list[str]`: the syntax-tree scan of ADR-39 rule 9 (ii): every string constant, and every `/`
  chain of constants, whose joined text equals a map key's value or lies under a folder one names
  (`STRUCTURE.md`, `docs/team/profile.md` and paths under `team core` entries exempt); one message
  per hit, in the form of `core_path_problems`: `<name>: names <path>, the map's "<key>"; cite
  the key`. It is not applied to `tests/team/`.
- The fitness tests and where each lives:

| Test | File | Checks | Green when |
|---|---|---|---|
| FT-A | `tests/shared/unit/test_test_areas.py` | no module under `scripts/team/` imports `tq` or a module directly under `scripts/`; none under `tests/team/` imports `tq`, such a module or `support` | group 3 (`agent_kpis.py` imports `qa_lib`); the sample tests pass at once |
| FT-B | `tests/shared/unit/test_test_areas.py`, `tests/shared/unit/test_test_layout.py`, `tests/tooling/unit/test_guard_makers.py` | the two roots share no stem and neither names a standard-library module; FT-8 lists both roots' modules; the move guard refuses a shadowing target under `scripts/team/`; the layout knows area `team` | group 1 (guard: group 2) |
| FT-C | `tests/shared/unit/test_structure_map_shared.py` | the map's `team scripts` value equals pytest `pythonpath`, mypy `mypy_path`, ruff `src`, `core_path.CORE_ROOT`, the folder the notebook's first cell inserts and `guard_moves.CORE_ROOT` | group 2 |
| FT-D | `tests/shared/unit/test_structure_map_shared.py` | rule 9's scans over `scripts/team/**/*.py` find no adapter location; no `parents[` follows `__file__` there; each core-defined file name in `hidden_paths()` is an entry under its map folder | group 3 |
| FT-E | `tests/shared/unit/test_team_profile_shared.py` | the term check reads the `.py` files under `team core` entries, with terms that leave out core scripts | group 3 |
| FT-F | `tests/shared/unit/test_team_profile_shared.py` | every label `kinds.py` reads is a Scripts label of the real profile whose line names an existing script; a sample profile missing a label gives the warning and no kind | group 3 |
| FT-G | `tests/shared/unit/test_claude_settings.py` | every script path a hook command names exists | group 2 |

The samples that prove each check fails (a core module importing the adapter, a literal adapter
path, a profile missing a label, a hook naming a missing script) pass as soon as the helper is
written; the real-repository tests are red until the group in the last column.

## Package tree

```
scripts/
  core_path.py                       # new: puts scripts/team on sys.path
  team/                              # new folder, no __init__.py: the moved core scripts
    team_lib/  notify.py  notify_lib/  agent_costs.py  agent_args.py  agent_kpis.py
    run_notebooks.py  team_charts.py  review_notebook.py
    team_lib/defect_log.py           # new: the defect grammar
    team_lib/kinds.py  harvest.py  times.py  records.py  repo_map.py  kpi_outliers.py  # changed
  qa_lib/defects.py                  # changed: imports the parser from the core
  gate_sets.py  flow.py  lane_ops.py  guard_moves.py  guard_draft.py  # changed
  architecture_candidates.py  suite_times.py  review_diff.py          # changed: the bootstrap line
tests/
  team/                              # new fifth area
    unit/  team_support/  fixtures/
  support/map_key_checks.py  profile_checks.py                        # changed
```

New abstractions: `core_path.py` has five callers (the five entry scripts); `defect_log.py` has
two (`agent_kpis.py`, `qa_lib/defects.py`); `kind_rules` and `script_names` have one caller each
(`harvest.read_rules`) and are separate because the profile reading and the rule building are
tested apart; `repository()` has four callers (`agent_args`, `agent_kpis`, `agent_costs`,
`run_notebooks`); `code_path_problems` has two uses (the real tree and its samples).

## Signatures

- `core_path.CORE_ROOT: str`; `core_path.REPOSITORY: Path`.
- `guard_moves.CORE_ROOT: str`.
- `gate_sets.coverage_options(areas: frozenset[str]) -> tuple[str, ...]` (replaces
  `coverage_option`); `gate_sets.AREAS: tuple[str, ...]`; `gate_sets.TEAM_PREFIXES: tuple[str, ...]`.
- `team_lib.defect_log.Defect`; `team_lib.defect_log.parse_defects(text: str) -> list[Defect]`.
- `kinds.SCRIPT_LABELS`; `kinds.script_names(profile: str) -> dict[str, str]`;
  `kinds.kind_rules(names: Mapping[str, str]) -> Rules`;
  `kinds.missing_labels(names: Mapping[str, str]) -> list[str]`;
  `kinds.kind_of(command: str, rules: Rules) -> str | None`.
- `times.lead_calls(file: TranscriptFile, rules: Rules) -> list[Row]`.
- `harvest.read_rules(profile: Path) -> Rules`; `HarvestFiles.profile: Path`.
- `repo_map.repository_root(start: Path) -> Path`; `records.repository() -> Path`;
  `records.map_path(key: str, map_file: Path | None = None) -> Path`.
- `map_key_checks.core_files(keys, root) -> list[Path]` (now with `*.py`);
  `map_key_checks.code_path_problems(source: str, name: str, keys: dict[str, tuple[str, ...]])
  -> list[str]`; `profile_checks.project_terms(text: str, keys: dict[str, tuple[str, ...]] | None
  = None) -> set[str]`.

## Test strategy

- **Unit, `tests/team/unit/`:** the moved core tests; the new ones of group 3 (the defect parser,
  the kinds and the warning, `repository_root`, `map_path`, `hidden_paths`, the notebook runner's
  default folder, `kpi_outliers`), all on `tmp_path` folders and sample maps and profiles.
- **Unit, `tests/tooling/unit/`:** `core_path`, `gate_sets`, `flow`, the shadow tests of the move
  guard, `guard_draft`.
- **Shared (real repository), `tests/shared/unit/`:** FT-A to FT-G, the layout test, the lanes
  and lane-ops tests, the tests split out of the moved files (`test_records_shared.py`,
  `test_agent_costs_shared.py`, `test_run_notebooks_shared.py`).
- **Behavior (Gherkin) and end-to-end:** none; no product behavior changes.
- **Lint and types:** ruff (`--no-cache`) and mypy strict over `src/` and `scripts/`, with the
  second root; the coverage floor of 100% of branches of `src/` and `scripts/` in the full gate;
  H3: `tests/team` alone covers 100% of `scripts/team`.
- RK-17: moved files keep `--dist=loadfile` grouping; a moved test owns its files under `tmp_path`.

## Estimate

Large, $34-60, 90-180 min from G1 to G2. Drivers: about 110 files touched (the move of 9 scripts
or packages, about 35 test files, 3 helpers and 2 fixture folders, the map, the guards, the docs),
4 task groups, 5 test-engineer runs, an ADR with 7 fitness tests. Comparables: move-team-records
(large, $30.32, 81 min, 84 files, 4 groups), notebook-analytics (large, $36.72, 95 min, 70
files), move-tests-into-areas (large, $17.51, 38 min, 235 moved files).

## Risks

- RK-39 (low/medium, ADR-39): two flat import roots collide or one shadows a standard-library
  module. Mitigation: FT-B and the move guard (rule 2); added to the register at G2.
- RK-40 (low/medium, ADR-39): a renamed profile Scripts label silently drops a command kind from
  the Lead-call KPIs. Mitigation: the harvest warns once per missing label; FT-F checks every
  label against the real profile; added to the register at G2.
- This change, low/high: a missed hook path silently stops the notices. Mitigation: FT-G checks
  every script path a hook command names; the Lead checks one notice at G2.
- This change, medium/medium: H1 to H3 (tool behaviour unconfirmed) stall group 1. Mitigation:
  group 1's first green run confirms them; the fallback for H2 is hatch `dev-mode-dirs`
  (ADR-39 Deferred).
- This change, low/low: between group 1 and group 3, FT-A's real-tree test is red
  (`agent_kpis.py` still imports `qa_lib`); group 1's green names it.
