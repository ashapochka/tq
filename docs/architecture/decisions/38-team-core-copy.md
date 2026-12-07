# ADR-38 A copy of the team core carries its formats, its lessons and its estimates; the run records live apart in `records/team/` and a copy starts them empty
- status: accepted
- date: 2026-12-05
- origin: move-team-records

## Context

- ADR-17 (Consequences): "On another project, the adapter is rewritten (profile, commands,
  hook scripts, rules, specs) and the core is copied unchanged." Its core then included
  `agent-runs.csv`, `.retro` and `retro-log.md`, so "unchanged" would bring this project's run
  history along.
- ADR-20 point 7 left out "which other `docs/team` records a new project starts empty
  (backlog)". ADR-37 rule 9 left out "where the team records live" and "whether a core file may
  name a concrete path at all (QS-15's stricter check, the later move's)".
- `docs/team/` holds three kinds of file side by side:
  - the adapter: `profile.md`;
  - formats and records with entries: `roster.md`, `prices.json`, `kpis.md`, `lessons.md`,
    `estimates.md`;
  - run records, written by harvests, retros and timing runs: `agent-runs.csv`,
    `work-records.csv`, `agent-times.csv`, `lead-calls.csv`, `defects.csv`, `test-times.csv`,
    `qa-times.csv`, `retro-log.md`, `.retro`, `retro/`.
- The run records name the product: `test-times.csv` 160 times, `work-records.csv` 59,
  `qa-times.csv` 5, `retro-log.md` once, and the R-07 charts in `retro/` (search
  `\btq\b|qa_run\.py|architecture_candidates\.py`, 2026-12-05). `roster.md`, `kpis.md`,
  `estimates.md` and `prices.json` have no hit.
- The term check and the map-citation check each list the core files by hand, in two copies of
  `core_files()` (`tests/records/unit/test_team_profile.py:268`,
  `tests/shared/unit/test_structure_map_shared.py:108`): the agents, the skills and
  `lessons.md`.
- Core files name run records by literal path: `change-lifecycle` and `team-retro` name
  `docs/team/.retro`; `team-retro` and `drafter.md` name `docs/team/retro-log.md`. At
  move-team-records' PROPOSE, 21 backticked tokens in the agents, the skills, the roster and
  the KPI record named a path a map key carries.
- The folder of the team records is fixed in three scripts: `scripts/team_lib/records.py`
  (`default_records()`, overridden by `TEAM_RECORDS`), `scripts/agent_costs.py` (`TEAM`) and
  the defaults of `scripts/suite_times.py`. The notebook reads the carried records
  (`estimates.md`, `kpis.md`) through the same folder as the run records, and its fixture
  `tests/fixtures/team-records/` holds both kinds in one folder.
- Core files name the profile (`docs/team/profile.md`) and the map (`STRUCTURE.md`) literally,
  in 9 agents and 3 skills. ADR-37 rule 1 already makes the map's name and place fixed by the
  core.
- The user's decisions (separate-team-core's PROPOSE interview, B-45, and move-team-core's,
  2026-12-05), fixed inputs:
  - the run records listed above move to `records/team/` at the repository root;
  - the profile stays at `docs/team/profile.md`;
  - a copy carries the formats (roster, prices, KPI record), the lessons record and the
    estimates record with their entries, and starts the run records empty;
  - the core files are known by a map key `team core` on their entries, not by a folder list;
  - no copy script is built until the first real copy;
  - QS-15's check covers the record formats with ADR-37's deferred stricter form now, and the
    core scripts in move-team-scripts.
- Drivers: QS-15 (served first), QS-09 and QS-10 (the harvest, the notebook and the gate keep
  working). Left out: the product attributes and QS-03, since `src/tq` is untouched.

This record amends ADR-17 (what a copy carries), ADR-20 point 7 and ADR-37 rule 9; it changes
no other record's sentences.

## Decision

1. **What the core is.** The core is the set of map entries that carry the key `team core`, a
   `many` key in `STRUCTURE.md`'s key table. Today it is on `.claude/agents/`,
   `.claude/skills/`, `docs/team/roster.md`, `docs/team/prices.json`, `docs/team/kpis.md`,
   `docs/team/lessons.md` and `docs/team/estimates.md`. The core scripts join in
   move-team-scripts. No test or script keeps its own list of core files.
2. **Not core.** The profile, the map, every other adapter file ADR-17 and ADR-37 name, and
   every entry under `records/team/` never carry `team core`.
3. **The run records live in `records/team/`.** The map entry `records/team/` carries the key
   `run records`. Each run record keeps or gains its own key: cost ledger, work records, time
   records, defects record, suite times, retro log, and two new `one` keys, `retros covered`
   (`.retro`) and `retro material` (`retro/`).
4. **What a copy carries.** It copies the `team core` entries with their content: the roster,
   the prices and the KPI record as formats, the lessons record and the estimates record with
   their entries. It creates `records/team/` with each run record holding only its format (a
   CSV's header row, `retro-log.md`'s heading and format note, an empty `.retro`, no `retro/`),
   and copies nothing else from `records/team/`. The adapter is rewritten, as ADR-17 says.
5. **The map names the two homes; one module reads them.** The map's `run records` key names
   the run records' folder and its `team folder` key the carried records' folder;
   `scripts/team_lib/records.py` reads both from the map at run time (`map_folder`), and every
   script resolves a team record through it; `agent_costs.py` and `suite_times.py` stop
   building their own paths, and no script that reads a team record writes either folder's
   path. A copy whose folders lie elsewhere edits the map, not code. A script that cannot
   read the map stops with a one-line error naming it (exit 2), not a traceback. The guard
   scripts still write their roots, kept equal to the map by a test (ADR-37); whether they
   read the map too is move-team-scripts' question (B-139). `TEAM_RECORDS`, when set, overrides both homes, so
   a test snapshot stays one folder.
6. **How core files name locations.** A core file cites a location as `(map: KEY)`. A
   backticked path in a core file may be only the map (`STRUCTURE.md`), the profile
   (`docs/team/profile.md`), or a path that equals or lies under a `team core` entry. Any other
   backticked path that equals a map key's value, or lies under a folder one names, is a
   finding of the gate. The records with entries (the lessons record and the estimates record)
   are exempt: their text is history and evidence and may name any path of the project they
   come from, and the adopting project's first retro reviews them (ADR-20 point 6).
7. **What QS-15's check covers.** The project-term check (ADR-17) and the map-citation check
   (ADR-37 FT-2) read every file under a `team core` entry, through one reader of the map: the
   KPI record, the roster, the prices and the estimates record with its rows join the agents,
   the skills and the lessons record. The literal-path check of rule 6 reads the same files
   but the records with entries. The core scripts join when move-team-scripts tags them.
8. **Out of reach:** rule 6 for the core scripts (move-team-scripts); the copy script and how a
   copy marks where the carried estimates rows end, so the new project's KPI windows start
   after them (the first real copy; RK-38); whether the team's tests travel and where they
   live (move-team-scripts); the key vocabulary's wording beyond rule 3.

## Options considered

| Option | Why not |
|---|---|
| Keep ADR-17's sentence: copy the core unchanged, run records included, in `docs/team/` | A copy brings this project's history (the product's name 225 times in the run records) and fails QS-15's term check once the check reads them. The user chose to move the run records and start them empty |
| Keep the run records in `docs/team/` and list in a test which files a copy empties | Three kinds of file in one folder, separated only by a list that the map also describes (B-40's double writing). The user chose `records/team/` |
| Name the core by a folder list in the tests (as the two `core_files()` do today) | The list is written twice and drifts from the map. The user chose the `team core` key |
| The two folders as constants in `records.py`, tied to the map's keys by a fitness test (the first draft) | A path in code is not reusable: a copy whose folders lie elsewhere would edit Python, and the map would be a second place naming them. The map is already read at run time (`lane_ops.py`, `flow_steps.py`), and a mistyped tag fails the map's gate tests first and stops a harvest with the line named. The user chose the map at G2 |
| A separate configuration file for the two folders | A second record of where things live beside the map, needing its own test to agree with it (ADR-37) |
| Literal folder paths left in each script (`records.py`, `agent_costs.py`, `suite_times.py`) | Three places must change together at every move. One module is plainer for the reviewer |
| Move `estimates.md` and `kpis.md` to `records/team/` too, so the notebook keeps one folder | They are carried records with entries or formats, and the user's split puts them with the core. The notebook's one-folder need is met by `TEAM_RECORDS` overriding both homes (rule 5) |
| Two override variables, one per home | Every notebook test and snapshot would set two variables for one folder. Nothing needs the homes apart in a test |
| Retarget the literal run-record paths in agents and skills to `records/team/...` | Cheaper today, but the next move edits the skills again, each edit needing a prompt audit (ADR-17). It breaks ADR-37's "a move edits map entries, not skills" |
| Forbid only literal run-record paths in agents and skills, and defer the general rule (the architect's draft) | Leaves 15 backticked adapter paths in the core (the QA folder, the OpenSpec configuration, a records test), each an edit for a copy, against QS-15; B-45's decision put ADR-37's stricter form over the record formats in this change |
| Apply the literal-path rule to the records with entries too | Lessons evidence and estimate rows are history; rewriting them misstates it, and ADR-20's `applied in` lines must name paths |
| Leave the estimates and KPI records out of the term check | The estimates rows travel, so a product name in them would travel unseen, against QS-15's "no core file names this project". They pass today with no hit |
| Name the profile by a map key, e.g. `(map: project profile)` | Possible, but 12 core files read the profile first, and the map itself cannot be found by a key. The user fixed the profile's place; two fixed entry points are simpler |
| Build a copy script now | The user deferred it to the first real copy |

## Consequences

- Easier: a copy's file list is one key lookup; the run history stays behind; a later move of
  a run record edits map entries only, not skills or scripts; the two
  `core_files()` copies collapse into one reader.
- Harder: the map becomes a run-time input of the team scripts, so ADR-36's selection maps a
  change to `STRUCTURE.md` to the records and tooling sets (ADR-36 amended).
- Harder: `records.py` gains a second home and callers choose `path` (run record) or
  `carried_path` (carried record); the carried estimates rows mix into the new project's KPI
  windows until a boundary is marked (RK-38); a change name containing the product's name
  would fail the term check through the estimates rows (none does today; such a change would
  be named without it); 21 backticked paths in the core are rewritten as key citations, under
  one prompt audit.
- Fitness tests, in `tests/shared/unit/test_structure_map_shared.py`, with samples in
  `tests/tooling/unit/team/test_structure_keys.py`:
  - FT-3, core by key: the term check and FT-2 take their files from the `team core` key; the
    key holds at least the agents, the skills, the roster, the prices, the KPI record, the
    lessons record and the estimates record; no `team core` entry is the profile, the map or
    under `records/team/`.
  - FT-4, run records apart: every entry with a key of rule 3 lies under the `run records`
    entry; the `team core` record entries lie in the `team folder` path; no agent or skill
    contains the `run records` path; a sample with a literal `.retro` path fails.
  - FT-5, literal paths (rule 6): every backticked path in the checked core files is the map,
    the profile or under a `team core` entry, or names no map key's value.
  - A `records.py` unit test: with `TEAM_RECORDS` unset, `estimates.md` and `kpis.md` resolve
    under `docs/team` and `agent-runs.csv` under `records/team`; with it set, all three resolve
    under it.
  - What the tests cannot see: whether a key sits on the right entry, and whether a carried
    record's history misleads the new project. Review and the adopting project's first retro
    cover those.
- Amendments, one Consequences line each: ADR-17, "the core is copied unchanged" reads "the
  `team core` entries are copied unchanged; the run records (`records/team/`) are not copied,
  and a copy starts them empty (ADR-38)"; ADR-20, point 7's first bullet is settled by ADR-38;
  ADR-37, rule 9's first item is settled by ADR-38, and its second for every core file but the
  scripts (ADR-38 rule 6).
- QS-15's measure (`docs/architecture/drivers.md`) reads: the check covers the entries the
  map's `team core` key carries (the agents, the skills and the carried records today; the
  core scripts from move-team-scripts).
- Deferred: the copy script and the estimates boundary (the first real copy); rule 6 for the
  core scripts (move-team-scripts).
- Judged against QS-15, QS-09 and QS-10: the sensitivity point is the map's `run records` and
  `team folder` entries, read by `records.py`, on which the harvest (QS-10's cost source) and the notebook (QS-09's KPIs) depend; the
  trade-off is one override variable for both homes, favouring simple tests (QS-09) over
  keeping the homes apart in tests; the term check over the carried records passes today with
  no hit (a non-risk); RK-38 is the risk.
- Amended by ADR-39 (move-team-scripts): rules 1 and 7's "the core scripts join" are done; rule 5's repository root comes from `repo_map.repository_root`; rule 6 applies to the core scripts in ADR-39 rule 9's form; rule 8's first and third items are settled.
- Amended by ADR-40 (add-subject-matter-expert): rule 4: a copy also creates the `domain skills` folder (map: domain skills) with its README only, and leaves this project's domain skills behind.
- Amended by ADR-41 (add-team-adoption-skill): rule 4: a copy is made by `scripts/team/copy_core.py`, which creates the run records from the source's tracked ones by kind of file and appends a `copy boundary` row to the estimates record; rule 8's second item (the copy script and the estimates boundary) is settled.
