# Design

## Interview

1. From the archived design of move-tests-into-areas (2026-12-04): top-level area folders; the
   makers' gate runs and the `green` task both run only the sets their changed files select; a
   full gate at VERIFY and in `fixes`; ADR-26 rule 2 amended in this change.
2. 2026-12-05, area rule (RK-35): the user chose to move the tests that read two areas (not to
   map record paths to the tooling set).
3. 2026-12-05, the gate command's default: the user chose that a plain run stays full, and a new
   opt-in option `--changed` runs only the selected sets; the makers, their agent files and the
   `green` task use it.

## Context

- ADR-26 runs the suite in parallel workers with `--dist=loadfile`; decision 3 names the area
  folders and a 30 s trigger. The gate's pytest line is about 45 s (5171 tests).
- Every gate run is full today. `scripts/run_gates.py` runs the gates of its own `GATES` tuple;
  the workflow tasks run the gate command through `flow_qa.GATES`, its argv
  (`uv run python scripts/run_gates.py`): `green` and `fixes` today, `verify` not yet.
- `fail_under = 100` in `pyproject.toml` applies to any pytest run with coverage.

## Decisions

### D1 The area rule

A test lies in the area of the files it reads at run time: the code it imports or runs, and the
files it opens or walks. Areas: product (`src/tq/`), tooling (`scripts/`, `notebooks/`),
records (the documents: `BACKLOG.md`, `PLAN.md`, `README.md`, `STRUCTURE.md`, `CLAUDE.md`,
`docs/`, `openspec/`, `qa/`, `.claude/`). Fixtures under `tests/fixtures/` or `tmp_path` and the
harness under `tests/support/` count as no area.

- A test that reads one area lies in that area's folder; one that reads two areas lies in
  `tests/shared/unit/`, which runs with every set.
- When only some tests of a file read two areas, those tests move to a new file
  `tests/shared/unit/<original stem>_shared.py` (for example `test_run_gates_shared.py`), with
  the helpers they need; the rest stay.
- A file whose every test reads two areas moves whole (`git mv`).
- A test that reads its own area's code, such as a guard test reading its guard's source, stays.

Starting list (the test engineer audits every file in `tests/tooling/`, `tests/records/` and
`tests/product/` against the rule and reports each addition):

- Tooling tests that read records:
  - `test_run_gates.py`: 1 test (the profile's Gates, :60);
  - `test_flow.py`: 1 (the profile, :496);
  - `test_lane_ops.py`: 1 (:13);
  - `test_maker_lanes.py`: about 12 (roster, profile, `.claude/agents`);
  - `test_maker_commands.py`: 1 (the agent files, :273);
  - `test_claude_settings.py`: all 5 (`.claude/settings.json`): moves whole;
  - `team/test_kpi_records.py`: 1 (`docs/team/kpis.md`, :190);
  - `test_agent_costs.py`: 1 (`docs/team/prices.json`, :300);
  - `test_architecture_candidates.py`: 1 (the real tree, :533);
  - `test_traceability.py`: 1 (the real repository);
  - `test_qa_files.py`: about 10 (`qa/`, `openspec/`, `BACKLOG.md`, `src/tq/config.toml`);
  - `qa/test_fake_clock.py`: 3 (`qa/areas.json`, `src/tq/**`, :364-380);
  - `qa/test_version_placeholder.py`: all (`src/tq/config.toml`): moves whole.
- Records tests that read code: `test_readme_tree.py` (`src/tq/`), `test_arch_docs.py` (the parts
  that read `scripts/**.py`), `test_team_profile.py` (the parts that check that scripts exist).
- Not moved: `test_notebooks.py` (`notebooks/` and scripts are both tooling),
  `team/test_records.py` (a path comparison, no read), the guard and notify tests that read their
  own script's source.

The collected test count is unchanged by the moves (`uv run pytest --collect-only -q`, before
and after).

### D2 The selector

New module `scripts/gate_sets.py` (a check script, the devops engineer's lane). Signatures:

- `AREAS: tuple[str, ...] = ("product", "tooling", "records")`
- `areas_for(path: str) -> frozenset[str]`: the areas one changed path (relative to the
  repository, `/`-separated) selects, by the first matching row:

  | Path | Areas |
  |---|---|
  | `scripts/qa_lib/old_database.py` | product, tooling (product tests import it) |
  | `src/tq/**`, `tests/product/**` | product |
  | `scripts/**`, `notebooks/**`, `tests/tooling/**` | tooling |
  | `BACKLOG.md`, `PLAN.md`, `README.md`, `STRUCTURE.md`, `CLAUDE.md`, `docs/**`, `openspec/**`, `qa/**`, `.claude/**`, `tests/records/**` | records |
  | anything else (`tests/shared/**`, `tests/conftest.py`, `tests/support/**`, `tests/fixtures/**`, `pyproject.toml`, `uv.lock`, `.gitignore`, any new path) | every area |

- `select(paths: Iterable[str]) -> frozenset[str]`: the union of `areas_for`; no paths at all
  selects every area.
- `changed_paths(root: Path) -> list[str] | None`: `git diff --name-only --no-renames HEAD` (staged and
  unstaged, both sides of a move) plus `git ls-files --others --exclude-standard`, sorted,
  without duplicates; run in `root`. When git fails (exits non-zero, as outside a repository or
  before the first commit; is missing, `OSError`; or hangs past its 30 s timeout,
  `subprocess.TimeoutExpired`), it returns `None`, and the run selects every area and says so
  (ADR-36 decision 4; code review F-02 and UX review F-02, VERIFY).
- `gate_sets.py` decides what the gate runs, so it is a check script (ADR-31): it joins the
  profile's check scripts and watched paths and `lane_ops.CHECK_INPUTS` (BUILD, task 3.2).
- `pytest_argv(areas: frozenset[str]) -> tuple[str, ...]`:
  - every area: exactly the gate's full pytest argv today
    (`uv run pytest --cov --numprocesses=auto --dist=loadfile`);
  - otherwise `uv run pytest`, then the coverage option, then `--numprocesses=auto
    --dist=loadfile`, then `tests/<area>` for each selected area in `AREAS` order, then
    `tests/shared`;
  - coverage option: product and tooling: `--cov`; product, with or without records:
    `--cov=tq`; tooling, with or without records: `--cov=scripts`; records only: `--no-cov`
    (records adds no measured code; test engineer run C's F-01).

`fail_under = 100` from `pyproject.toml` applies to whatever a set run measures (the
measurements in the proposal show each set reaches it).

### D3 The gate command's `--changed`

`uv run python scripts/run_gates.py [--logs DIR] [--changed]`.

- A plain run is unchanged, byte for byte in what it runs and prints.
- With `--changed`, the pytest gate keeps its name `pytest --cov` (its summary and TOTAL reading
  unchanged) and runs `pytest_argv(select(paths))`, `paths` being `changed_paths(cwd)` (every
  area when it is `None`); every other gate is unchanged.
- Before the gate lines it prints one line, exactly:
  - `Test sets: product, shared (selected by 4 changed files)`: the selected areas in `AREAS`
    order, then `shared`; `file` for one;
  - when the coverage option is narrowed, the parenthesis ends with its scope (UX review
    F-01, VERIFY): `; coverage of tq only` (`--cov=tq`), `; coverage of scripts only`
    (`--cov=scripts`), `; no coverage` (`--no-cov`); for example `Test sets: records, shared
    (selected by 2 changed files; no coverage)`; product and tooling together (`--cov`) add
    nothing;
  - `Test sets: all (selected by 12 changed files)` when every area is selected;
  - `Test sets: all (no changed files)` when git lists none;
  - `Test sets: all (git could not list the changed files)` when `changed_paths` returns
    `None` (UX review F-02).
- The option's help, exactly: `pytest runs only the test sets your uncommitted changes select;
  the other gates run in full` (UX review F-03).
- Exit statuses unchanged. The module docstring's usage line names `--changed`.

### D4 The workflow tasks

- `green` runs `uv run python scripts/run_gates.py --changed`: a new constant
  `CHANGED_GATES = (*GATES, "--changed")` beside `GATES` in `scripts/flow_qa.py`.
- `verify` gains a first step `gates`, the full gate command (`GATES`, no option); when it
  fails, `verify` stops before the review diff.
- `fixes` and `qa-end` are unchanged (full).
- The `red` task is unchanged.

### D5 The maker guard and the instructions (the Lead's lane)

- `scripts/guard_makers.py` admits exactly `uv run python scripts/run_gates.py --changed` beside
  the plain command, for every maker lane; the deny text names both.
- `.claude/agents/software-engineer.md` (:56, :66) and `.claude/agents/devops-engineer.md`
  (:66, :72, :87, :109): the makers run the gate command with `--changed`; their Bash tables
  list it (`tests/tooling/unit/test_maker_commands.py` checks the tables against the guard).
  No other agent file names the gate command (the test engineer and the drafter do not run it).
- The makers of this change's own BUILD still run the plain command: the guard admits
  `--changed` only after group 3, and an agent file edited in this session takes effect from
  the next one (L-37).
- `.claude/skills/change-lifecycle/SKILL.md` BUILD step 3 (the `green` task runs the sets) and
  VERIFY (the `verify` task now runs the full gate first); `docs/team/profile.md` Scripts (the
  gate command's `--changed`, the `verify` task's gate step); `.claude/commands/deliver.md:18`.
- ADR-36 (`docs/architecture/decisions/36-opt-in-test-sets.md`, proposed; the architect's draft,
  with the path-literal fitness test left out, see its Options). At CLOSE: ADR-36 accepted with
  `supersedes: ADR-26`, ADR-26 `superseded` with `superseded-by: ADR-36` (the records test
  needs both at once). Register changes proposed for G2: RK-35 (status mitigating, mitigation
  and links to ADR-36), RK-08 (mitigation, review: a set's `--changed` median above 30 s,
  links), RK-17 (links), and a new RK-36 (a narrowed run fails on coverage the full gate meets).
- The other citations ADR-36 names: `.claude/rules/testing.md` (the area wording, cited as
  ADR-36), `CLAUDE.md`'s `(ADR-26)` on the pytest gate line, and the profile's Gates.
- FT-8 (ADR-36 decision 8): `tests/shared/unit/test_test_areas.py` (new), the area rule by
  imports; written in run B, with the moves it finds.
- docs-sync: `STRUCTURE.md` (the new script), `README.md` if it lists the scripts.

### D6 Fitness tests (`tests/shared/unit/test_coverage_gate.py`)

- The plain `GATES` pytest argv stays full (existing tests unchanged).
- For every selection `pytest_argv` can get short of every area: it keeps `--numprocesses=auto`
  and `--dist=loadfile`, ends its paths with `tests/shared`, holds no `-k`, `-m`, `-p`, `--lf`
  or `--override-ini`, and its coverage option equals D2's table.
- `pytest_argv` of every area equals the plain gate argv.
- The `verify` and `fixes` tasks' gate steps run the gate command without `--changed`; `green`
  runs it with `--changed`.

## Package tree

```
scripts/
  gate_sets.py          # new: areas_for, select, changed_paths, pytest_argv
  run_gates.py          # changed: --changed
  flow.py  flow_qa.py   # changed: green, verify
  guard_makers.py       # changed (Lead): admits --changed
tests/
  tooling/unit/test_gate_sets.py   # new
  shared/unit/*_shared.py          # new files split from tests that read two areas (D1)
```

New abstraction: `gate_sets` has two uses, `run_gates.py` (the run) and the fitness tests of D6.

## Signatures

- `gate_sets.AREAS: tuple[str, ...]`
- `gate_sets.areas_for(path: str) -> frozenset[str]`
- `gate_sets.select(paths: Iterable[str]) -> frozenset[str]`
- `gate_sets.changed_paths(root: Path) -> list[str] | None`
- `gate_sets.coverage_option(areas: frozenset[str]) -> str`: the coverage option of D2's table, shared by `pytest_argv` and `run_gates.sets_line` (code review F-08, VERIFY)
- `gate_sets.pytest_argv(areas: frozenset[str]) -> tuple[str, ...]`
- `run_gates.py` option `--changed`; `run_gates.sets_line(areas: frozenset[str], paths: Sequence[str] | None) -> str`, the `Test sets:` line (named so that pytest never collects it, code review F-08); `flow_qa.CHANGED_GATES: tuple[str, ...]`

## Test strategy

- **Unit:** `tests/tooling/unit/test_gate_sets.py` (new): `areas_for` on every row of D2's table
  and the first-match order; `select` on a union and on no paths; `changed_paths` on a `tmp_path`
  git repository (staged, unstaged, untracked, a move, no duplicates); `pytest_argv` on every
  coverage case. `test_run_gates.py` for `--changed` and the `Test sets:` line (D3);
  `test_flow.py` for the `green` and `verify` steps (D4); `test_guard_makers.py` for the
  admitted command (D5); `tests/shared/unit/test_coverage_gate.py` for D6.
- **Behavior (Gherkin) and end-to-end:** none; no product behavior changes.
- **The moves (D1):** the collected count before and after is equal; the full gate passes.
- **Lint and types:** ruff (`--no-cache`) and mypy strict over `src/` and `scripts/`; coverage
  floor of 100% of branches of `src/` and `scripts/` in the full gate.
- RK-17 (tests under parallel workers): a moved or split file keeps its `--dist=loadfile`
  grouping.

## Estimate

Medium, $18-34, 50-100 min from G1 to G2: the plan row's estimate, unchanged. Drivers: three
task groups, three test-engineer runs (A and B in parallel), one devops run, the Lead's guard
and instruction edits under a prompt audit, about 30 files (16 test files split or moved, 4
scripts, 4 test files edited or new, about 7 instruction files). Comparables: move-tests-into-areas
(large by files, mechanical: $17.51, 38 min) and add-devops-engineer (a new script lane and
agent edits under a prompt audit: $26.06, 34 min).

## Risks

- RK-35 (open, medium/medium): reduced by D1's moves; VERIFY's full gate stays the backstop.
  Proposed at CLOSE: likelihood low, the mitigation "done in split-test-sets (D1); a new test
  placed against the rule is caught by VERIFY's full gate".
- This change, low/medium: a moved or split test is no longer collected, and a check silently
  stops running. Mitigation: the collected count before group 1 equals the count after it
  (task 3.3), and the full gate passes.
- This change, low/low: a later line of `src/tq` or `scripts` is covered only by another set's
  tests, so a set run fails where the full run passes. Measured 2026-12-05: each set reaches
  100% on its own. A false red is not the maker's to chase: the maker, then the Lead, runs the plain gate before anyone covers or removes a line (RK-36, ADR-36 Consequences).
