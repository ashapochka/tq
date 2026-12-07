# ADR-39 The team core's scripts live in `scripts/team/` as a second flat import root that imports nothing of the adapter; its tests live in a fifth test area, `tests/team/`; both carry `team core`
- status: accepted
- date: 2026-12-05
- origin: move-team-scripts

## Context

- ADR-38 rule 1: "The core scripts join in move-team-scripts". Rule 8 left to this change
  "rule 6 for the core scripts" and "whether the team's tests travel and where they live".
  ADR-37 rule 6 calls `repo_map.py` "core tooling that moves with the core scripts later".
- The user's decisions at move-team-scripts' PROPOSE interview (2026-12-05), fixed inputs:
  - `team_lib/`, `notify.py` with `notify_lib/`, `agent_costs.py`, `agent_args.py`,
    `agent_kpis.py`, `run_notebooks.py`, `team_charts.py` and `review_notebook.py` move to
    `scripts/team/`; the mixed scripts stay in `scripts/`;
  - the `Notification` hook runs the moved `notify.py`, with no shim;
  - the guards keep their lane roots in code, kept equal to the map by
    `tests/shared/unit/test_maker_lanes_shared.py`;
  - the core scripts' isolation tests move to a new area, `tests/team/`, which carries
    `team core`; tests of the real records, settings or map stay in `tests/shared/`;
  - one change.
- Every script import is a flat name today: pytest `pythonpath = ["tests", "scripts"]`, mypy
  `files = ["src", "scripts"]`, coverage `source = ["tq", "scripts"]`, ruff
  `src = ["src", "tests", "scripts"]`. A command runs as `uv run python scripts/<name>.py`, so
  its own folder is `sys.path[0]`; `guard_moves.py` relies on this.
- Adapter code that imports moved modules: `arch_lib/decisions.py` (`team_lib.records`),
  `flow_steps.py` (`team_lib.repo_map`, in a function), `flow.py` (`team_lib.transcripts`, in a
  function), `suite_times.py` (`team_lib.records`, `team_lib.csvfile`), `review_diff.py`
  (`review_notebook`), and the notebook's first cell, which puts `scripts` on `sys.path`.
- Core code that depends on the adapter: `agent_kpis.py` imports `qa_lib.defects.parse_defects`
  (`qa_lib` stays); `team_lib/kinds.py` classifies the Lead's commands by this project's script
  names (`flow.py`, `run_gates.py`, `qa_run.py`, `review_diff.py`), each a project term.
  `team_lib/notebook_rules.py` names only core modules.
- Literal locations in the core scripts: `agent_args.py` joins `REPOSITORY / "qa" / "DEFECTS.md"`
  (key `defect log`) and `REPOSITORY / "PLAN.md"` (key `work plan`); `run_notebooks.py` joins
  `REPO / "notebooks"` (key `notebooks`); `kpi_outliers.py` strips `"tests/"` (key `tests`); the
  root is found by counting parents (`records.py` `parents[2]`, `agent_costs.py` and
  `run_notebooks.py` `parents[1]`).
- Checks that cannot see the move (the architect's findings F-01 to F-03):
  `map_key_checks.core_files` reads only `*.md` and `*.json` under a folder entry;
  `core_path_problems` reads only backticked tokens; `profile_checks.project_terms` counts every
  script the profile's Scripts section names, the core scripts included; `guard_moves`'s shadow
  rules and FT-8's `script_modules` know only `scripts/` as an import root.
- Size: 4,416 moved lines, about 35 test files, four test helpers and two fixture folders.
- Hypotheses the first task group confirms with a test: (H1) mypy with `mypy_path =
  "scripts/team"` names `scripts/team/team_lib/records.py` as `team_lib.records` with no "found
  twice" error; (H2) ruff's import sorting accepts the bootstrap import first among first-party
  imports; (H3) `tests/team` alone covers 100% of `scripts/team`.
- Drivers: served first QS-15; must hold QS-09, QS-10, QS-11, QS-12, QS-03 and QS-05. Left out:
  the product scenarios, since `src/tq` is untouched.

This record amends ADR-17, ADR-36 (decisions 3, 5, 6 and 8), ADR-37 (rule 6, FT-2's file set)
and ADR-38 (rules 1, 5, 6, 7 and 8); it changes no other record's sentences.

## Decision

1. **The core is a second flat import root.** `scripts/team/` has no `__init__.py`; core
   modules keep their flat names and their own imports. A core command runs as
   `uv run python scripts/team/<name>.py`. The gate tools get the root as configuration:
   pytest `pythonpath = ["tests", "tests/team", "scripts", "scripts/team"]`, mypy
   `mypy_path = "scripts/team"`, ruff `src` gains `"tests/team"` and `"scripts/team"` (first party for the import order, as for pytest); coverage `source` is
   unchanged. These values are adapter build files.
2. **No two flat names collide.** No module or package directly under `scripts/team/` has the
   stem of one directly under `scripts/` or of a standard-library module.
   `guard_moves.shadows_standard_library` and `shadows_a_script` treat `scripts/team/` as a
   second root, written as a constant beside `SCRIPTS_ROOT` and kept equal to the map by a test.
3. **The adapter reaches the core through one bootstrap.** A new adapter module,
   `scripts/core_path.py`, puts `scripts/team` on `sys.path` once. Each adapter entry script
   that imports a core module, directly or through its own library, starts its first-party
   imports with `import core_path  # noqa: F401 -- puts the team core on sys.path (ADR-39)`:
   today `architecture_candidates.py`, `flow.py`, `suite_times.py`, `review_diff.py` and `qa_run.py` (through `qa_lib.defects`). The
   notebook's first cell inserts `scripts/team` instead of `scripts`. Adapter code may import
   core modules; core code never imports adapter code (rule 4).
4. **The core imports nothing of the adapter.** No module under `scripts/team/` imports `tq`
   or a module or package directly under `scripts/`.
   - The defect log's grammar (the `### D-nn title` heading, the `- key: value` fields) is the
     team's contract: `Defect` and `parse_defects` move to `scripts/team/team_lib/defect_log.py`;
     `qa_lib/defects.py` keeps `blocking` and imports the parser from the core. Where the log
     lives stays the adapter's (map: defect log).
   - The command kinds read the profile: `kinds.py` keeps the core's vocabulary (the kind
     names, the workflow task words, the `openspec`, `uv tool install` and `git commit` rules)
     and takes each script's file name from the profile's Scripts line with a fixed label
     (`gate command`, `QA runner`, `review diff`, `workflow tasks`, `agent costs and work`).
     The harvest's caller reads `docs/team/profile.md` and passes the built rules to
     `times.py`. A missing label makes the harvest warn once on standard error and leaves that
     kind unmatched; it does not stop the harvest.
   - `notebook_rules.ALLOWED_MODULES` stays: it names core modules only.
5. **The core finds the repository root by the map's fixed name.**
   `repo_map.repository_root(start: Path) -> Path` returns the nearest ancestor of `start` that
   holds `STRUCTURE.md` (ADR-37 rule 1), and raises `ValueError` when none does; the command
   stops with a one-line error and exit 2 (ADR-38 rule 5). `Path(__file__).parents[n]` does not
   appear under `scripts/team/`.
6. **Locations in the core scripts come from map keys** (ADR-38 rule 6 applied to code).
   `records.map_folder` becomes `records.map_path(key)`, the one path of a `one` key.
   `hidden_paths()` takes `defect-log` from `map_path("defect log")` and `plan` from
   `map_path("work plan")`; `run_notebooks.py` takes its default folder from
   `map_path("notebooks")`; `kpi_outliers` drops a test id's first path part, whatever it is.
   A file name the core defines (a run record's or a carried format's: `agent-runs.csv`,
   `work-records.csv`, `agent-times.csv`, `lead-calls.csv`, `defects.csv`, `prices.json`,
   `kpis.md`) may be joined to the folder the map gives; a test keeps each such name equal to
   an entry under that folder in the map.
7. **A fifth test area, `tests/team/`.** `tests/team/unit/` holds the core's tests, unit only;
   `tests/team/team_support/` the helpers only they use, imported as `team_support.<module>`
   through the `tests/team` pythonpath entry; `tests/team/fixtures/` the fixtures only they
   read. `notebook_runs.py`, `transcript_files.py` and `notify_env.py` move, with the
   `team-records/` and `notebooks/` fixtures; `map_key_checks.py` stays in `tests/support/`.
   The area rule: a test in `tests/team` imports neither `tq`, nor a module directly under
   `scripts/`, nor `support`, and reads no file outside `tests/team/` and `tmp_path`. A test of
   a core script against the real map, profile, records or settings goes to
   `tests/shared/unit/<stem>_shared.py`. A tooling test may import a core module or a `team_support` helper and read the core's fixtures (a second
   exception in ADR-36 decision 6, safe by rule 8's "tooling brings team").
8. **Test-set selection (ADR-36 decisions 3 and 5 amended).** The table gains the row
   `tests/team/` selects `team` (its `team_support/` and `fixtures/` select `team` and `tooling`, since tooling tests read them by rule 7), before the `scripts/`-and-`tests/tooling/` row, and the rule
   "when `tooling` is selected, `team` is too". Coverage: `team` alone `--cov=scripts/team`;
   `team` and `product` `--cov=tq --cov=scripts/team`; `tooling` (with `team`) and `product`
   `--cov`; `tooling` (with `team`) alone `--cov=scripts`; `records` alone `--no-cov`. The area
   folders are `tests/product`, `tests/tooling`, `tests/records`, `tests/team` and
   `tests/shared`, which still runs with every set.
9. **What QS-15's checks cover (ADR-38 rule 7 completed).** The map carries `team core` on
   `scripts/team/` and `tests/team/`, and a new `one` key, `team scripts`, on `scripts/team/`,
   the value `pyproject.toml`, `core_path.py`, the notebook and `guard_moves.py` write, kept
   equal to the map by a test. `core_files` also takes `*.py` under a folder entry. The term
   and map-citation checks read every core file, `tests/team/` included; project terms leave
   out a profile script that lies under a `team core` entry. The literal-path check reads the
   core scripts two ways: backticked tokens in docstrings and comments (FT-5), and string
   constants in the syntax tree and `/` chains of them whose joined text equals a map key's
   value or lies under a folder one names; `STRUCTURE.md`, `docs/team/profile.md` and paths
   under `team core` entries are exempt. It does not read `tests/team/`, whose samples are data.
10. **Out of reach:** a copy's test harness for `tests/team` (what `tests/conftest.py` gives it),
    the first real copy's question; packaging the core (ADR-17); the guards reading the map
    (the user kept their roots in code); the copy script (ADR-38 rule 8).

## Options considered

| Question | Option | Why not, or why chosen |
|---|---|---|
| Import roots | Keep the core scripts in `scripts/` | The user decided the move |
| Import roots | **A second flat root, gate-tool configuration and one adapter bootstrap module (chosen)** | No core import changes, so the core travels unchanged (QS-15); core commands run from their own folder; costs five bootstrap lines with a written reason (QS-03), one guard rule and one collision check |
| Import roots | Each adapter entry script does its own `sys.path.insert` | Four copies of the core's path instead of one, and `E402` on every import after the insert |
| Import roots | `scripts/team` as an importable package (`team.team_lib...`) | Rewrites the imports of every moved module and about 35 tests; core commands need `python -m` or a bootstrap anyway; the folder name is written into every core import, so a copy that names it differently edits code; `team` would merge with `tests/team/` as a namespace |
| Import roots | A uv workspace member, installed editable | Its own `pyproject.toml`, build backend and lock entries, and the same import rewrite; the editable install writes a `.venv` start-up file (ADR-31 rule 6, RK-27); packaging is what ADR-17 left out |
| Import roots | The root project's editable install adds `scripts/team` (hatch `dev-mode-dirs`) | Nothing at the import site shows why `team_lib` resolves (QS-03); a `.venv` start-up file becomes load-bearing (RK-27); the fallback if H2 fails |
| Repository root | Keep `Path(__file__).parents[n]` | Fixes the core's depth in code; a copy that places it elsewhere edits every counting module |
| Defect parser | Keep `agent_kpis` importing `qa_lib` | The core cannot run without one adapter module |
| Defect parser | **Move the parser into the core; `qa_lib` imports it (chosen)** | The KPI record (core) defines `escaped` and the QA engineer (core) writes the log; one parser, the dependency runs adapter to core |
| Defect parser | Inject the parser from an adapter module found by a fixed name | A plug-in seam with one use |
| Command kinds | Keep the table, `kinds.py` exempt from the term check | Fails QS-15's measure; a copy edits a core file |
| Command kinds | The table in an adapter Python module | Core imports adapter, against rule 4 |
| Command kinds | The table in a separate adapter data file | A second record of what the profile's Scripts section already names (ADR-37) |
| Command kinds | **Script names read from the profile's Scripts lines by fixed label (chosen)** | Project facts reach the core through the profile or a map key (QS-15); the labels become a contract, checked on every gate run |
| Literal paths | Left in the core scripts | Each is an edit for a copy (QS-15) |
| Literal paths | **Adapter locations by map key; core-defined record file names joined to map folders (chosen)** | `time records` and `suite times` are `many` keys, so a file cannot be picked by key; the file names are the core's formats, which a copy creates (ADR-38 rule 4) |
| Literal paths | A new `one` key per run-record file | Seven more keys for names the core already defines; the equality test gives the same safety |
| Test area | Core tests stay in `tests/tooling/unit/team/` | They do not travel with the core; the user chose `tests/team/` |
| Test area | `tests/team` as its own set with no "tooling brings team" | A tooling-only run's `--cov=scripts` would miss lines only `tests/team` covers: a false red, as in RK-36 |
| Test area | **Fifth area; `tests/team/` alone selects team; tooling brings team (chosen)** | Correct coverage in every narrowed run; the set exists for QS-15, not for speed |
| Check scope | The literal-path check over `tests/team` too | False hits on sample test ids and record names (ADR-36 Options, the same reason) |

## Consequences

- Easier: a copy takes `scripts/team/` and `tests/team/` unchanged and edits its map, its
  profile, its `pyproject.toml` lines, `core_path.py` and its notebook cell; the core runs with
  only its own folder on `sys.path`; QS-15's check covers the code, not only the prose.
- Harder: two flat import roots (rule 2, RK-39); the harvest reads the profile, so a renamed
  Scripts label drops a kind (RK-40); every tooling run still pays for the core's tests; five
  adapter entry scripts carry a bootstrap line.
- Fitness tests, each first seen failing on a sample that breaks it:
  - FT-A, the core imports nothing of the adapter (syntax tree): no module under
    `scripts/team/` imports `tq` or a module directly under `scripts/`; no module under
    `tests/team/` imports `tq`, such a module, or `support`.
  - FT-B, no shadowing: the two roots share no stem and neither names a standard-library
    module; FT-8 lists both roots' modules; the move guard refuses a shadowing target under
    `scripts/team/`.
  - FT-C, one core path: the map's `team scripts` value equals the entry in pytest
    `pythonpath`, mypy `mypy_path` and ruff `src`, the constant in `core_path.py`, the folder
    the notebook inserts and the guard's core-root constant.
  - FT-D, literal paths in code: rule 9's scans over `scripts/team/**/*.py` find no adapter
    location, and no `parents[` follows `__file__` there; each core-defined record file name in
    `hidden_paths()` is an entry under its map folder.
  - FT-E, terms over code: the term check reads the `.py` files under `team core` entries, with
    terms that leave out core scripts.
  - FT-F, the kinds contract: every label `kinds.py` reads is a Scripts label in the real
    profile whose line names an existing script; a sample profile missing a label gives the
    warning and no kind.
  - FT-G, settings: every script path a hook command names exists.
  - ADR-36's FT-4, FT-5 and FT-8 and the layout test extended by rules 7 and 8.
  - What the tests cannot see: a file a core test reads by a built path outside `tests/team`,
    and whether a profile label still means the same command. Review owns them.
- Amendments, one Consequences line each:
  - ADR-17: the core includes `scripts/team/` and `tests/team/`; the core imports nothing of the
    adapter (ADR-39).
  - ADR-36: decision 5 gains the `tests/team/` row and "tooling brings team"; decision 3 the
    `team` coverage options; decision 6 the `tests/team` rule and the tooling-imports-core
    exception; FT-4, FT-5 and FT-8 extended (ADR-39).
  - ADR-37: rule 6's "moves with the core scripts later" is done; FT-2 reads `.py` core files
    (ADR-39).
  - ADR-38: rules 1 and 7's "the core scripts join" are done; rule 5's root comes from
    `repo_map.repository_root`; rule 6 applies to the core scripts in rule 9's form; rule 8's
    first and third items are settled (ADR-39).
  - QS-15's measure: "... the agents, the skills, the carried records, the core scripts and
    their tests (ADR-38, ADR-39)".
- Deferred: a copy's test harness for `tests/team` (the first real copy); hatch
  `dev-mode-dirs` if H2 fails in the first task group.
- Judged against the drivers: sensitivity points are `sys.path` order and the two roots' names
  (S-1, QS-09 and QS-10), the profile's Scripts labels as the kinds contract (S-2, QS-11 and
  the Lead-call KPIs) and `repository_root` finding `STRUCTURE.md` (S-3, QS-10 and QS-15).
  Trade-offs: flat names plus a bootstrap import (QS-15, QS-09) against an import used only for
  its side effect (QS-03), leaning to QS-15 with the reason on the line; "tooling brings team"
  (correct coverage) against narrower runs (QS-09), leaning to correctness; the defect grammar
  becomes core while `qa/README.md`, an adapter file, describes it, kept together by
  `tests/records/unit/test_qa_records.py`. Risks: RK-39 and RK-40. Non-risks: the notebook's
  allowed modules are core; `~/.claude/projects` and the notifier's XDG paths name no map key's
  value; coverage `source` needs no change; the guards' roots stay in code under the lanes test.
- Amended by ADR-41 (add-team-adoption-skill): rule 10's last item (the copy script) is settled; its first (a copy's test harness) stays deferred (RK-46 when accepted; B-157).
