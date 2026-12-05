# Design

## Interview (2026-12-05)

Round 1
- Which scripts move to `scripts/team/`? The user: only the clean core (team_lib, the notifier
  with notify_lib, agent_costs, agent_args, agent_kpis, run_notebooks, team_charts,
  review_notebook). The mixed scripts (guards, lane fingerprint, flow tasks, run_gates,
  review_diff, suite_times) stay in `scripts/` until a later change makes them read the map.
  That is move-team-scripts' scope, not this change's.
- Split B-45? The user: in two, move-team-records first, then move-team-scripts.
- How does the core check know the core files? The user: by a new map key, `team core`, on
  their entries in `STRUCTURE.md` (chosen over a folder list in the test).
- What a copy carries? The user: recorded only: an ADR amending ADR-17's "the core is copied
  unchanged" sentence, and the `team core` key, checked on every gate run. No copy script
  until the first real copy (L-46).

Carried from separate-team-core's interview: the records move to `records/team/` at the root;
the profile stays at `docs/team/profile.md`; a copy carries the formats (roster, prices, KPI
record) and the lessons and estimates records with their entries, and starts the run records
empty.

## Context

- ADR-37 (accepted or proposed at the time of this change) makes `STRUCTURE.md` the one map;
  core files cite keys, `(map: KEY)`. Moving a path edits its map entry, not the core files,
  except where a core file names a path literally (D5).
- ADR-38, "What a copy of the team core carries" (proposed, drafted by the architect in
  parallel), is the decision this change carries out. It amends ADR-17's "the core is copied
  unchanged" and settles the items of ADR-37 rule 9 that were "out of reach".
- `scripts/team_lib/repo_map.py` has `MAP_PATH` and `map_keys` (the tests read keys with it); `scripts/team_lib/records.py`
  resolves record paths (`path(name)`, `default_records()`, the `TEAM_RECORDS` variable).
- move-team-scripts (B-139) follows and must not be blocked.

## Decisions

### D1 The move

With `git mv`, from `docs/team/` to `records/team/`: `agent-runs.csv`, `work-records.csv`,
`agent-times.csv`, `lead-calls.csv`, `defects.csv`, `test-times.csv`, `qa-times.csv`,
`retro-log.md`, `.retro`, `retro/`.

Staying in `docs/team/`: `profile.md`, `roster.md`, `prices.json`, `kpis.md`, `lessons.md`,
`estimates.md`.

History is not edited: archived changes, accepted ADRs, retro-log entries, backlog Done items,
the lessons record's evidence, `qa/LOG.md`, spec-review reports.

### D2 The map

`STRUCTURE.md`:

- A new top-level entry `records/` and a sub-entry `records/team/` (key: run records), with the
  moved files as its sub-entries, each keeping its keys (cost ledger, work records, time
  records, suite times, defects record; draft files and retro log on the retro log), and two
  new `one` keys: `retros covered` on `records/team/.retro` and `retro material` on
  `records/team/retro/` (ADR-38 rule 3).
- `team core` is tagged on `.claude/agents/`, `.claude/skills/`, `docs/team/roster.md`,
  `docs/team/prices.json`, `docs/team/kpis.md`, `docs/team/lessons.md` and
  `docs/team/estimates.md` (ADR-38 rule 1). Never on the profile, the map or anything under
  `records/team/` (rule 2).
- Two more `one` keys: `lessons record` on `docs/team/lessons.md` (D6 b leaves the records with
  entries out by their keys), and `OpenSpec configuration` on `openspec/config.yaml` (a core
  skill cites it, D6 b).
- The `## Keys` table gains these rows, after `suite times`:

| Key | Count | What it is |
|---|---|---|
| run records | one | the folder of the run records; a copy starts it empty (ADR-38) |
| retros covered | one | the archives the retros covered |
| retro material | one | each retro's own material, such as R-07's charts |
| team core | many | the files and folders a copy of the core carries (ADR-38) |
| lessons record | one | what the team learned, and why (ADR-20) |
| OpenSpec configuration | one | the OpenSpec schema, project context and per-artifact rules |
| team docs test | one | the test that keeps the roster equal to the agent files and checks the team records' formats (added at VERIFY, code review F-06) |

- The "Kinds of record" table's paths are updated.
- The structure map's test lists the folders that may hold sub-entries in one constant,
  `CONTAINERS` in `tests/support/structure_checks.py:13`
  (`(".claude", "docs", "openspec", "qa", "scripts", "src", "tests")`): it gains `"records"`.
  `tests/shared/unit/test_structure_map_shared.py` and
  `tests/records/unit/test_structure_map.py` use it through that module.

### D3 The map names the two homes; one module reads them (ADR-38 rule 5)

Amended at G2 at the user's request: a path in code is not reusable, so a copy whose folders
lie elsewhere would edit Python. The map is the project's one record of where things live
(ADR-37), and `lane_ops.py` and `flow_steps.py` already read it at run time, so
`scripts/team_lib/records.py` reads both folders from it:

- `RUN_RECORDS_KEY = "run records"` and `CARRIED_RECORDS_KEY = "team folder"`, module
  constants (the keys, not the paths). `RUN_RECORDS` and `CARRIED_RECORDS` go.
- `map_folder(key: str, map_path: Path | None = None) -> Path`: the one path the map gives
  under `key`, relative to the repository root, without its trailing `/`. `map_path` defaults
  to `<repository>/STRUCTURE.md`. Raises `ValueError` with one of these messages (`<map>` is
  the map's path):
  - `cannot read <map>: <reason>` (from `repo_map.read_keys`);
  - `<map>: line <n>: a key tag that does not parse: <line>` (from `repo_map.read_keys`);
  - `<map>: the key "<key>" names no path`;
  - `<map>: the key "<key>" names <n> paths; it must name one`.
- `default_records() -> Path`: `<repository>/map_folder(RUN_RECORDS_KEY)`.
- `default_carried() -> Path`: `<repository>/map_folder(CARRIED_RECORDS_KEY)`.
- `path(name: str) -> Path` (kept): a run record: the `TEAM_RECORDS` folder when set, else
  `default_records()`.
- `carried_path(name: str) -> Path` (new): a carried record or format (`estimates.md`,
  `kpis.md`, `prices.json`): the `TEAM_RECORDS` folder when set (the notebook test's flat
  fixture folder, `tests/fixtures/team-records/`, keeps holding both kinds), else
  `default_carried()`.
- `records_dir(environ, default: Callable[[], Path]) -> Path` calls `default` only when
  `TEAM_RECORDS` is unset or empty (corrected during apply); `load` is unchanged; the module
  docstring says the map names each kind's folder.
- `scripts/team_lib/repo_map.py` gains `read_keys(path: Path = MAP_PATH) -> dict[str,
  tuple[str, ...]]`: the map's keys read from `path`, raising `ValueError` with the two read
  messages above; `watched_paths` uses it, with its messages unchanged.

A mistyped tag fails the map's gate tests first. A script run on a map it cannot read stops
through its parser's error, exit 2, with the `ValueError`'s message on one line after the
usage (`<prog>: error: <message>`), never a traceback: `agent_costs.py`'s `parse` calls
`agent_args.hidden_paths() -> dict[str, Path]` (the module constant `HIDDEN_PATHS` goes);
`suite_times.py` and `run_notebooks.py` read the map inside `main`'s parser building
(`suite_times.py` reads it once with `--out` and twice without: its default goes through
`default_records()`, which the default-file tests replace); `architecture_candidates.py`
catches the decisions scan's `ValueError` in `main` (second review round, F-01). A test
snapshot never reads the map, since `records_dir` calls its default only when
`TEAM_RECORDS` is unset. `agent_kpis.py`'s header names the KPI record it read
(`KPIs of <change> (targets: <path>)`, the path relative to the repository when it lies in
it, else as given). FT-4 checks that the `team core` record entries lie
in the `team folder` path. The guard scripts keep their written roots (ADR-37; B-139).
Since the team scripts read the map at run time, `scripts/gate_sets.py` maps a change to
`STRUCTURE.md` to the records and tooling sets (ADR-36, amended by ADR-38; second review
round, F-02, the user's choice). Corrected at the amendment's review (code review F-01 to
F-06, and the second round's F-01 to F-07).

### D4 The scripts use that module

No script names `docs/team` or `records/team` for a team record; help texts that show a
default folder build it from `records.map_folder` (corrected during apply: UX review F-01
and F-02, code review F-09; at G2, the map names the folders).

- `scripts/agent_costs.py` and `scripts/agent_args.py`: `agent_args.hidden_paths()` takes
  the ledger, work records, agent times, lead calls and defects from
  `records.default_records()`, and prices and kpis from `records.default_carried()`
  (corrected during apply: it was the constant `HIDDEN_PATHS`); the `TEAM` constant goes. The defect log and `PLAN.md` stay as
  they are (adapter paths, move-team-scripts' business). Its docstring names the folders by
  the module, not by path.
- `scripts/suite_times.py`: its defaults are `records.default_records() / "test-times.csv"` and
  `/ "qa-times.csv"`; its `--out` help text says `the file to write (default:
  records/team/test-times.csv or records/team/qa-times.csv)`, built from `map_folder`.
- `scripts/run_notebooks.py`: `--records` defaults to `None`. When it is not given, `_execute`
  leaves `TEAM_RECORDS` out of the kernel's environment, so the notebook's `records.path` and
  `records.carried_path` resolve the two homes; when given, the folder is checked and passed as
  today (the flat fixture folder). The `is_dir` check and its "no records folder" message
  (lines 139-141) apply only to a given folder; `--records` shows `metavar="DIR"` and the help `one folder
  holding every record, such as a test snapshot (default: records/team and docs/team)`, built
  from `map_folder`; the module docstring names the run records folder and the carried
  records folder, and the profile's Scripts line says "default: the run records' folder and
  the carried records' folder (ADR-38)".
- `notebooks/team-analytics.ipynb`: the load cell reads `estimates.md` and `kpis.md` with
  `records.carried_path`. `notebooks/README.md` names the new folder.
- `scripts/arch_lib/decisions.py` (line 24): the scan for ADR mentions covers the two
  folders that the scanned root's own map names (`root / records.map_folder(key, root /
  "STRUCTURE.md")` for each key, `*.md` in each), so the retro log stays scanned and a copy
  is scanned by its own layout (corrected during apply, second review round, F-03).
- `scripts/gate_sets.py`: `records/` joins the records area's prefixes (today a `records/...`
  path is unknown and selects every area); `STRUCTURE.md` selects the records and tooling
  areas (D3).
- Module docstrings of `scripts/team_lib/` that name `docs/team` for a moved record are
  updated.

### D5 The guard and the docs (the Lead's lane)

- `scripts/guard_draft.py`: the retro log's path becomes `records/team/retro-log.md`, in
  `DRAFT_FILES` (line 21) and in the refusal message (line 29).
- Core files that name a moved record literally cite its key instead, `(map: KEY)` (ADR-37
  rule 8, ADR-38 rule 6): `.claude/skills/team-retro/SKILL.md` lines 8, 14, 67, 70;
  `.claude/skills/change-lifecycle/SKILL.md` lines 29, 557; `.claude/agents/drafter.md` line
  53; `docs/team/roster.md` lines 162-163; `docs/team/kpis.md` line 63. The adapter files
  follow the move with the new path: `docs/team/profile.md` line 47 and `CLAUDE.md` if it names
  one.
- The lessons record's `applied in` paths that name a moved file are updated (the existing
  check finds them); its evidence text is history and stays.
- The edited agents and skills get one prompt audit over their diff at VERIFY.

### D6 The core check (QS-15; ADR-38 rules 6 and 7)

One reader, `tests/support/map_key_checks.py`, gives the core files: the files under the
`team core` key's paths, a file entry itself and a folder entry's `*.md` and `*.json` files at
any depth, in sorted order. The two hand-written `core_files()` in
`tests/records/unit/test_team_profile.py:268` and
`tests/shared/unit/test_structure_map_shared.py:108` go (architect F-03); the term check reads
the map now, so its real-repository test moves to `tests/shared/unit/` (ADR-36 decision 6).
On every gate run:

- (a) **FT-3, core by key.** The project-term check (ADR-17; terms from the profile's Product
  and Scripts) and FT-2's citation check read every core file, the estimates record's rows
  and the lessons record included. The key holds at least the agents, the skills, the
  roster, the prices, the KPI record, the lessons record and the estimates record; no
  `team core` path is the profile, the map or under the `run records` path.
- (b) **FT-5, the stricter form** (ADR-37 rule 9's second item, ADR-38 rule 6), over the core files
  except those under the `lessons record` and `estimates record` keys (records with entries,
  whose text is history): a backticked token that contains a `/` and equals a map key's path,
  or lies under one (the key's path ends in `/` and the token starts with it), is a problem
  unless it equals or lies under a `team core` path, or is `STRUCTURE.md` or
  `docs/team/profile.md`.
  Message, one per token: `<name>: names <token>, the map's "<key>"; cite the key` (the first
  key in map order whose path matches). Prose paths without backticks are not checked (the
  core writes paths in backticks). The 21 tokens it finds today (counted at PROPOSE) are fixed
  in this change by citing keys, or by naming the thing without its path:
  - `.claude/agents/drafter.md` 52-53: `openspec/changes/`, `openspec/changes/archive/`,
    `docs/team/retro-log.md` (keys: changes in progress, archived changes, retro log);
  - `.claude/agents/devops-engineer.md` 101: `scripts/` (key: scripts);
  - `.claude/agents/code-reviewer.md` 24: `.claude/rules/` (key: conventions);
  - `.claude/skills/team-retro/SKILL.md` 14, 52, 67, 70: `.retro`, a records test, the retro
    log (keys: retros covered, tests, retro log);
  - `.claude/skills/change-lifecycle/SKILL.md` 29, 140, 458, 528, 557: `.retro`, `qa/`, the
    acceptance report's folder, `openspec/config.yaml` (keys: retros covered, QA folder,
    changes in progress, OpenSpec configuration);
  - `docs/team/roster.md` 113, 157, 158, 162, 163: a records test, the QA runner's library,
    `qa/areas.json`, R-07's charts, the retro log (keys: tests, QA areas, retro material,
    retro log; the QA runner through `(profile: Scripts)`);
  - `docs/team/kpis.md` 9, 14: the analytics notebook and the KPI record's reader (key:
    notebooks; the reader named as "the team tools' KPI reader", which move-team-scripts
    brings into the core).
- (c) **FT-4, run records apart.** Every entry with a key of ADR-38 rule 3 lies under the
  `run records` path; the `team core` record entries lie in the `team folder` path, which
  `records.map_folder` reads; no agent or skill contains the `run records` path. A sample with a literal `.retro` path fails.
- (d) **A copy starts empty.** `agent_costs.py harvest` into an empty run-records folder writes
  each run record it owns with its header (a guard test if it already does).
- (e) **The two homes.** A `records.py` unit test: with `TEAM_RECORDS` unset, `estimates.md`
  and `kpis.md` resolve under `docs/team` and `agent-runs.csv` under `records/team`; with it
  set, all three resolve under it.
- QS-15's measure text in `docs/architecture/drivers.md` reads: the check covers the entries
  the map's `team core` key carries (the agents, the skills and the carried records today;
  the core scripts from move-team-scripts).

### D7 The decision

ADR-38 (proposed), "A copy of the team core carries its formats, its lessons and its
estimates; the run records live apart in `records/team/`": the architect's draft, with rule 6
widened by the Lead to ADR-37's stricter form over every core file but the records with
entries (B-45's decision of 2026-12-05), and rule 8's first deferred item narrowed to the core
scripts accordingly. It amends ADR-17 (what a copy carries), ADR-20 point 7 and ADR-37 rule 9,
each by one Consequences line. Its RK-38 draft (a copy's carried estimates rows count in the
new project's first KPI windows; medium/low) is proposed for the register at G2.

## Package tree

```
records/team/            # new folder: the run records moved from docs/team/
  agent-runs.csv  work-records.csv  agent-times.csv  lead-calls.csv  defects.csv
  test-times.csv  qa-times.csv  retro-log.md  .retro  retro/
docs/team/               # profile.md roster.md prices.json kpis.md lessons.md estimates.md
scripts/
  team_lib/records.py    # changed: map_folder and its two keys, default_carried, carried_path
  team_lib/repo_map.py   # changed: read_keys
  agent_args.py          # changed: hidden_paths
  agent_kpis.py          # changed: the header names the KPI record read
  architecture_candidates.py  # changed: a broken map ends in a parser error
  agent_costs.py  suite_times.py  run_notebooks.py  gate_sets.py  # changed: use records.py
  arch_lib/decisions.py  # changed: scans both homes
tests/support/map_key_checks.py  # changed: core_files, term_checked, core_path_problems
```

New abstractions: `carried_path` has two uses (the notebook's load cell for `estimates.md`
and `kpis.md`); `default_carried` has three (`agent_costs.py`, the decisions scan,
`carried_path`); `core_files` has two (the term check and the citation check, which today
keep two hand lists).

## Signatures

- `records.RUN_RECORDS_KEY: str`; `records.CARRIED_RECORDS_KEY: str`;
  `records.map_folder(key: str, map_path: Path | None = None) -> Path`;
  `repo_map.read_keys(path: Path = MAP_PATH) -> dict[str, tuple[str, ...]]`;
  `records.default_records() -> Path`; `records.default_carried() -> Path`;
  `records.path(name: str) -> Path` (kept); `records.carried_path(name: str) -> Path`.
- `run_notebooks.main(argv: list[str] | None = None) -> int` with `--records` default `None`.
- `map_key_checks.core_files(keys: dict[str, tuple[str, ...]], root: Path) -> list[Path]`.
- `map_key_checks.path_checked(keys: dict[str, tuple[str, ...]], root: Path) -> list[Path]`:
  the core files minus those under `lessons record` and `estimates record`.
- `map_key_checks.core_path_problems(text: str, name: str, keys: dict[str, tuple[str, ...]])
  -> list[str]` (D6 b's message).

## Test strategy

- **Unit:** `tests/tooling/unit/team/test_records.py` (the two homes, `carried_path`, the
  `TEAM_RECORDS` override), the cost, suite times, notebook-runner options, gate sets and
  decisions-scan tests with `tmp_path` folders; `tests/tooling/unit/team/test_structure_keys.py`
  (samples of D6 b and FT-4's literal check).
- **Shared (real repository):** `tests/shared/unit/test_structure_map_shared.py` (the
  `records/` container, the new keys, FT-3, D6 b, FT-4); the term check's real-repository test
  moved to `tests/shared/unit/` from `tests/records/unit/test_team_profile.py`;
  `test_team_docs_shared.py` and `test_configuration_copies.py` follow the moved paths.
- **Records unit:** `tests/records/unit/test_team_docs.py`, `test_structure_map.py` follow the
  moved paths and the sample map.
- **Behavior (Gherkin) and end-to-end:** none; no product behavior changes.
- **Lint and types:** ruff (`--no-cache`) and mypy strict over `src/` and `scripts/`; the
  coverage floor of 100% of branches of `src/` and `scripts/` in the full gate.
- RK-17: new and edited files keep `--dist=loadfile` grouping.

## Estimate

Large, $20-38, 50-110 min from G1 to G2. Drivers: 3 task groups, three test-engineer runs, one
devops run, the Lead's edits (the move, the map, 7 core files with citations, the guard, the
notebook, ADR-38) under one prompt audit, about 45 files (10 renames, about 14 test files, 7
scripts, 7 core files, the map, 4 architecture records). Comparables: separate-team-core
(large, 83 files, $22.01, 38 min), move-tests-into-areas (large, 235 files, $17.51, 38 min),
delegate-lead-drafting (large, 40 files, $26.40, 40 min).

## Risks

- RK-38 (medium/low, added to the register): a copy's carried estimates rows count in the
  new project's first KPI windows. Mitigation: ADR-38 defers the boundary to the copy script
  at the first real copy; the adopting project's first retro reviews the carried rows.
- This change, medium/low: the stricter path check finds more than the 21 tokens counted at
  PROPOSE (a skill edited meanwhile, a token form the count missed), so group 3 grows. The
  count used the check's own rule; a larger finding is fixed the same way, by citing keys.
- This change, low/medium: a reader of a moved record the inventory missed keeps the old path
  and recreates the file in `docs/team/`, splitting a record across two folders. FT-4 and the
  "no run record left in the team folder" test catch it at the gate; VERIFY's full gate runs
  the harvest's tests.
- This change, low/low: between task 1.1 (the move) and run A's green, the scripts' defaults
  still name `docs/team`; group 1's green is checked only after the devops run.
