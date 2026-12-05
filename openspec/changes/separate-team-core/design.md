# Design

## Interview (2026-12-05)

Round 1
- How far to separate the core now? The user: a physical split (not a manifest only).
- One source for where things live (B-40)? The user: STRUCTURE.md carries the named keys the
  agents read on its entries; the profile keeps product, running safely, gates, script
  commands, build, notices and test layers; skills' "(profile: Paths)" citations point at the map.
- What a copy carries? The user: the formats (roster, prices, KPI record, skills, agents) and
  also the lessons record and the estimates record with their entries, as a starting history;
  the run records (ledger, work, time, defects, suite times, retro log, .retro) start empty.
- Reuse measure (B-121)? The user: an automated check on every gate run: a copy needs no edit
  to any core file (no core file names a project term; every team file classified).

Round 2
- What moves? The user: the records and the core scripts (into scripts/team/).
- Where the records go? The user: records/team/ at the repository root.
- Split the change? The user: two changes. separate-team-core (B-121, B-40, B-133) first,
  then the physical move with the copy classification (B-45).
- Where the profile lives? The user: it stays at docs/team/profile.md, the adapter a copy rewrites.

## Context

- ADR-37 (proposed) is the decision this change carries out; this design cites its rules
  (rule 2 the tag form, 3 sub-entries, 4 the key table, 5 the `many` keys, 6 the reader, 7 the
  profile's sections, 8 the citations) and does not repeat them.
- The profile's Paths section is `docs/team/profile.md:36-82`, 47 keys; the paragraph after it
  (lines 84-86) says what the QA engineer may read and who sets the lanes.
- The only script that reads the profile is `scripts/flow.py` (`report`), through
  `flow_steps.watched_paths`.
- The move of the team records and the core scripts is the next change, move-team-core (B-45);
  nothing here may block it (ADR-37 rule 9).

## Decisions

### D1 The quality driver

QS-15 and the attribute "Reusable team core" in `docs/architecture/drivers.md` are written
(the Lead). ADR-17, ADR-20 and ADR-30 each get one Consequences line citing QS-15 (the Lead);
ADR-17 also gets one line "Paths amended by ADR-37 (separate-team-core)", and ADR-30 one line
for its project-instructions sentence (ADR-37 Consequences).

### D2 The map's keys

The key table `STRUCTURE.md` carries under `## Keys` (ADR-37 rule 4). One row per key of the
profile's Paths section today, with the key name stripped of its parenthetical note (the
note goes in "What it is"). The column "Was" is for the reviewer and is not part of the map's
table. "guard roles" is dropped (rule 5): 47 profile keys, 46 map keys.

| Key | Count | What it is | Was |
|---|---|---|---|
| source | one | the product's code | `source` |
| scripts | one | every script, the team's and the product's | `scripts` |
| build files | many | the devops engineer's lane besides the scripts | `build files (the devops engineer's lane besides the scripts)` |
| draft files | many | the drafter's lane (ADR-34): changes in progress, backlog, work plan, estimates record and retro log (its five entries); archived changes left out | `draft files (the drafter's lane, ADR-34)` |
| guard scripts | many | outside every maker's lane; each entry says its guard role (the "guard roles" prose) | `guard scripts (outside every maker's lane)` |
| check scripts | many | in the devops engineer's lane; each also carries watched at G2 | `check scripts (in the devops engineer's lane, watched at G2)` |
| user-visible text | many | what the UX reviewer checks; the notebooks' rendered outputs count through the `notebooks/` entry (L-60) | `user-visible text (what the UX reviewer checks)` |
| tests | one | every test | `tests` |
| architecture tests | one | the fitness tests of the architecture | `architecture tests` |
| user docs and package tree | one | the user's documentation and the package tree | `user docs and package tree` |
| project instructions | one | the project's always-loaded instructions | `project instructions` |
| conventions | one | the detailed conventions, loaded by the files they match | `conventions` |
| testing conventions | one | how tests are written | `testing conventions` |
| spec-authoring rules | one | how specs are written | `spec-authoring rules` |
| decision format | one | how decisions are written | `decision format` |
| specs | one | the behavior contract | `specs` |
| spec-review accepted list | one | findings the user declined | `spec-review accepted list (findings the user declined)` |
| spec-review reports and calibration key | one | the spec-review reports and the calibration key | `spec-review reports and calibration key` |
| changes in progress | one | the OpenSpec changes being worked | `changes in progress` |
| archived changes | one | the archived changes, a sub-entry outside the draft lane (rule 5) | `archived changes` |
| backlog | one | the deferred work | `backlog` |
| work plan | one | the order of the changes | `work plan` |
| decisions | one | one file per architecture decision | `decisions` |
| decision index | one | the table of decisions | `decision index` |
| quality drivers | one | the quality attribute scenarios | `quality drivers` |
| architecture health log | one | the log of architecture reviews | `architecture health log` |
| risk register | one | the register of risks | `risk register` |
| QA folder | one | the QA engineer's folder | `QA folder` |
| QA scenarios | one | the QA scenarios | `QA scenarios` |
| defect log | one | the QA defects | `defect log` |
| QA run log | one | the QA runs | `QA run log` |
| QA format | one | the format of the QA files | `QA format` |
| QA charters and corner-case classes | one | the charters and the classes of corner case | `QA charters and corner-case classes` |
| QA areas | one | the scenario tags (areas) | `QA areas (scenario tags)` |
| QA scratch space | one | the QA engineer's scratch space | `QA scratch space` |
| team folder | one | the team's folder | `team folder` |
| estimates record | one | the estimates and their actuals | `estimates record` |
| retro log | one | the retros' log | `retro log` |
| KPI record | one | the KPIs, their targets and each role's time box (B-117) | `KPI record (the KPIs, their targets and each role's time box; B-117)` |
| defects record | one | harvested from the defect log, for the KPIs | `defects record (harvested from the defect log, for the KPIs)` |
| time records | many | harvested agent and Lead-call times | `time records (harvested)` |
| suite times | many | the suites' times, measured at retros | `suite times (measured at retros)` |
| notebooks | one | the Lead's, outside every maker's lane (ADR-33) | `notebooks (the Lead's, outside every maker's lane; ADR-33)` |
| notebook test fixtures | many | the fixtures of the notebooks' tests | `the notebook's test fixtures` |
| kernel tests | many | their rows in the test times record are the notebooks' cost to the gate (ADR-33); its files are listed, one entry each | `kernel tests (their rows in the test times record are the notebooks' cost to the gate; ADR-33)` |
| watched at G2 | many | the paths whose maker edits the G2 report lists (B-37) | `watched at G2 (maker edits listed, B-37)` |

The "What it is" wording for the rows above is a first draft for the Lead (D2's table is the
reviewer's check of the key names and counts; the wording is the Lead's to fix).

Three entries as they read in the map, with one indented sub-entry:

```
- `scripts/run_gates.py` (keys: check scripts, watched at G2): the gate command ...
- `docs/architecture/risks.md` (key: risk register): the risk register ...
- `openspec/changes/` (keys: changes in progress, draft files): the changes in progress ...
  - `openspec/changes/archive/` (key: archived changes)
```

### D3 The reader

`scripts/team_lib/repo_map.py` (ADR-37 rule 6), standard library only:

- `MAP_PATH = Path("STRUCTURE.md")`
- `map_keys(text: str) -> dict[str, tuple[str, ...]]`: reads every entry line of the form of
  ADR-37 rule 2, top-level or indented two spaces, and returns each key with its paths in map
  order. A line that holds `(key: ` or `(keys: ` and does not match the form raises
  `ValueError` with the message `line <n>: a key tag that does not parse: <the line>`.
- `<n>` counts from 1, as an editor does; `<the line>` is the line without its line ending.
- Corrected during apply (code review F-08): a line that is not an entry and holds `(key` or
  `(keys` followed by a colon or a space raises too, so `(keys watched at G2)` is caught; map
  prose never writes `(key ` or `(keys `.

### D4 The report task

`flow.py report` reads the watched paths with `map_keys` from `STRUCTURE.md`
(`repo_map.MAP_PATH`). `flow_steps.watched_paths` is removed.

- When the map lacks the key "watched at G2", it prints to stderr
  `flow report: STRUCTURE.md lists no path under the key "watched at G2"` and exits 2 (a key
  exists only through an entry's path, so a key with no path cannot occur; corrected during
  apply, code review F-07).
- When `STRUCTURE.md` cannot be read, it prints to stderr
  `flow report: cannot read STRUCTURE.md: <the error's reason>` and exits 2 (added during apply,
  code review F-02).
- When `map_keys` raises `ValueError`, it prints to stderr
  `flow report: STRUCTURE.md: <the ValueError's message>` and exits 2.

### D5 The profile

The Paths section goes. Seven fixed sections remain (ADR-37 rule 7): Product, Running safely,
Gates, Scripts, Build and environment, Notices, Test layers. Its opening (lines 3-8 today)
and the paragraph after Paths (lines 84-86) say that the map holds where things live. Every
repository path the profile still names (the Scripts section, the Test layers folders, the
hook file) is an entry in the map, which FT-2 checks. The opening no longer names a test that
checks Paths.

### D6 The citations

The 81 citations of "(profile: Paths)" and similar wordings in 21 core files (agents and
skills) become `(map: KEY)` (ADR-37 rule 8). Each edited skill named in an agent's `skills:`
list counts as an agent edit: one prompt audit runs over the citation diff (ADR-17, ADR-13).
The guard docstrings (`scripts/guard_makers.py`, `scripts/guard_draft.py`: "not read from the
profile" becomes "the map") and RK-26's mitigation text ("the check scripts watched at G2",
now in the map) are the Lead's.

### D7 The tests fold

How the tests fold together is ADR-37's FT-1 and FT-2.

- `tests/tooling/unit/team/test_repo_map.py` (new): samples of `map_keys` (D3).
- `tests/shared/unit/test_structure_map_shared.py` takes the real-repository checks: FT-1,
  FT-2, the profile complete and true, the minimum watched set, and the risk-register and
  estimates-record keys.
- `tests/shared/unit/test_team_profile_shared.py` is deleted; its checks move to the file
  above.
- `tests/records/unit/test_team_profile.py` keeps the term, skill and findings checks and the
  profile-section samples.
- `tests/support/profile_checks.py` keeps `sections` and `profile_problems`, with the seven
  sections; `WATCHED_KEY` and `watched_paths` go.
- `tests/support/structure_checks.py` gains the key-table and count checks, calling
  `map_keys`.
- `tests/support/maker_checks.py`, `tests/shared/unit/test_maker_lanes_shared.py`,
  `tests/shared/unit/test_lane_ops_shared.py` and `tests/shared/unit/test_flow_shared.py`
  read keys with `map_keys` and compare sets, not order. `tests/tooling/unit/test_maker_lanes.py`
  follows (group 2: they read the profile's Paths, which group 2 removes).
- `test_the_draft_guard_is_the_last_guard_script_in_the_profile` is dropped (order has no
  meaning, ADR-37 Consequences).
- The project-instructions test of `tests/records/unit/test_team_docs.py` moves to a new
  `tests/shared/unit/test_team_docs_shared.py`, because it imports the reader (ADR-36
  decision 6).

### D8 Report names (B-133)

A second report of the same day and scope ends `-r2`, `-r3`. In
`tests/records/unit/test_spec_review_records.py`:

- `REPORT_NAME` takes `(?:-r\d+)?` instead of `(?:-\d+)?`.
- its sample `2026-11-28-all-2.md` becomes `2026-11-28-all-r2.md`.
- a new sample: a scope ending in `-2` is accepted (`2026-12-04-close-spec-review-findings-2.md`
  titled `# Spec review: close-spec-review-findings-2, 2026-12-04`).

The Lead renames the 9 numbered reports in `docs/reviews/spec-review/` (`-2` to `-r2`, `-3`
to `-r3`) with `git mv`, retitles `2026-12-04-close-spec-review-findings-2.md` with its real
scope, and edits step 4 of `.claude/commands/spec-review.md`.

## Package tree

```
scripts/
  team_lib/repo_map.py   # new: MAP_PATH, map_keys
  flow.py                # changed: report reads the map
  flow_steps.py          # changed: watched_paths removed
STRUCTURE.md             # changed: ## Keys, key tags, sub-entries
docs/team/profile.md     # changed: no Paths section
tests/
  tooling/unit/team/test_repo_map.py       # new
  shared/unit/test_structure_map_shared.py # changed (real-repository checks)
  shared/unit/test_team_docs_shared.py     # new
  shared/unit/test_team_profile_shared.py  # deleted
```

New abstraction: `repo_map.map_keys` has two uses: the `report` task of `flow.py`, and the
tests that read a key (the map, profile, lane, maker and flow checks of D7).

## Signatures

- `repo_map.MAP_PATH: Path`
- `repo_map.map_keys(text: str) -> dict[str, tuple[str, ...]]`
- `repo_map.watched_paths(path: Path = MAP_PATH) -> tuple[str, ...]` (added during apply, code
  review round 2 F-02): the paths under "watched at G2"; `ValueError` with D4's reasons, which
  `flow report` prints after `flow report: `.
- `flow.py report` (existing task): the two stderr messages and exit status 2 of D4.
- `profile_checks.sections`, `profile_checks.profile_problems`: kept (their signatures are
  unchanged).
- `structure_checks.key_table(text: str) -> dict[str, str]`: the map's `## Keys` table, each
  key with its count (`one` or `many`).
- `structure_checks.key_problems(text: str, root: Path) -> list[str]`: FT-1's problems, one
  message each, naming the key or the line (an empty list when the map is sound).
- `structure_checks.citation_problems(text: str, keys: set[str]) -> list[str]`: FT-2 for one
  core file's text: each `(map: ...)` key not in `keys`, and each `profile: Paths` or
  `profile's Paths` wording.

## Test strategy

- **Unit:** `tests/tooling/unit/team/test_repo_map.py` (new): `map_keys` on top-level and
  indented entries, one and several keys, order of paths, a line with no tag, a malformed tag
  (the exact message), an empty text. `tests/tooling/unit/test_flow.py`: `report` with the key
  missing, with no path, with a malformed tag (the two messages and exit 2), and with a good
  map. `tests/records/unit/test_team_profile.py` and `test_spec_review_records.py` samples.
- **Shared (real repository):** `tests/shared/unit/test_structure_map_shared.py` (FT-1, FT-2
  and the rest of D7), `test_team_docs_shared.py`, and the shared files that read keys.
- **Behavior (Gherkin) and end-to-end:** none; no product behavior changes.
- **Lint and types:** ruff (`--no-cache`) and mypy strict over `src/` and `scripts/`; the
  coverage floor of 100% of branches of `src/` and `scripts/` in the full gate.
- RK-17 (tests under parallel workers): the new and moved files keep `--dist=loadfile`
  grouping, as files.

## Estimate

Large, $24-44, 60-120 min from G1 to G2. Drivers: 3 task groups, three test-engineer runs, one
devops run, the Lead's edits under one prompt audit, about 45 files (21 core files with
citations, about 12 test files, the map, the profile, 3 ADRs, 9 renames). Comparables:
add-devops-engineer (large, 47 files, $26.06, 34 min), split-test-sets (medium, 83 files,
$25.76, 48 min), move-tests-into-areas (large, 235 files, $17.51, 38 min).

## Risks

- RK-37 (low/medium, in the register): a key tag the map reader cannot parse drops a path from
  what the team watches. Mitigation: `map_keys` raises on a malformed tag, `flow report` stops
  with exit 2, and FT-1 parses every tagged line.
- This change, low/medium: a rewritten citation points an agent at the wrong key. FT-2 checks
  that every key exists; the prompt audit reads the citation diff.
- This change, low/low: two records tests join the shared set (RK-08).
