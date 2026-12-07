# ADR-41 A core command copies the team core by its map key, writes the adapter's skeletons from the source's own map and profile, and marks where the carried estimates rows end with a `copy boundary` row that the one estimates reader honours
- status: accepted
- date: 2026-12-07
- origin: add-team-adoption-skill

## Context

- ADR-38 rule 8 deferred "the copy script and how a copy marks where the carried estimates
  rows end, so the new project's KPI windows start after them" to the first real copy
  (RK-38); ADR-39 rule 10 repeats "the copy script (ADR-38 rule 8)".
- At add-team-adoption-skill's PROPOSE interview (2026-12-07) the user decided: (1) a core
  script copies the paths under the map's `team core` key into a target project folder;
  (2) when a target path already exists it refuses by default, and `--force` replaces those
  files; (3) it also writes adapter skeletons, a profile with its required sections and a
  map with its keys, starts the domain skills folder with its README only (ADR-40 rule 4)
  and the run records empty (ADR-38 rule 4); (4) the copy writes a boundary marker into the
  carried estimates record: the KPIs and the retro's figures count only the rows after the
  last marker, while the estimating Lead still uses every row as a comparable. A core
  skill, `team-adoption` (B-145), walks the adopter through the rest; it is outside this
  record.
- The core is the entries tagged `team core` (ADR-38 rule 1). The core finds its root by
  the map's fixed name (`repo_map.repository_root`, ADR-39 rule 5); locations come from map
  keys (ADR-38 rule 6, ADR-39 rule 9, FT-D).
- Core folders hold files that must not travel (`__pycache__/` under `scripts/team/` and
  `tests/team/`); the map says caches are not tracked.
- The estimates record has one reader, `read_estimates` (`scripts/team/team_lib/estimates.py`):
  it reads the first table whose header is `HEADER`, stops at the first line that does not
  start with `|`, and raises `ValueError` on a malformed row. Its only caller is the
  analytics notebook, which feeds `kpis.windows` and the `analysis` charts. The
  `effort-estimation` skill reads the record as Markdown.
- The profile's sections are fixed by `PROFILE_SECTIONS` (`tests/support/profile_checks.py`),
  adapter test code the core may not import (ADR-39 rule 4). The labels the harvest reads
  from the profile's Scripts section are core: `kinds.SCRIPT_LABELS` (FT-F).
- The map's `## Keys` table (ADR-37 rule 4) is read only by
  `tests/support/map_key_checks.key_table`; the core reader `repo_map` reads only entry tags.
- The run records' formats: each CSV's first line is its header; `retro-log.md`'s heading
  and format note come before its first `## ` entry; `.retro` holds archive names; `retro/`
  holds retro material (ADR-38 rule 4). The suite-times headers are written by an adapter
  script, so the core holds no constant for every header.
- The checks of the map, the profile and the project terms live in `tests/shared/` and
  `tests/support/`, which are adapter and do not travel; a copy's test harness is still
  deferred (ADR-39 rule 10).
- Hypothesis H1, not verified when drafted: `kpis.windows`, the `analysis` functions and
  `team_charts` handle an empty estimates list, so the notebook runs in a new project whose
  record ends in a marker. The first task group confirms it with a unit test.
- Drivers: QS-15 first (the copy itself, no core file edited for it); QS-09 and QS-10
  through the KPI windows and the estimate comparables; QS-03 must hold (new modules at 200
  lines or less, plain code). Left out: the product scenarios; `src/tq` is untouched.

## Decision

1. **Where it lives.** The copy is a core command, `scripts/team/copy_core.py`, run as
   `uv run python scripts/team/copy_core.py TARGET [--force]`. Its work sits in three library
   modules: `scripts/team/team_lib/core_copy.py` (which files and the plan, with the
   existing-paths refusal), `scripts/team/team_lib/core_target.py` (the other checks of the
   target, and the writing) and `scripts/team/team_lib/skeletons.py` (the profile and map
   skeletons and the empty run records). It lies under `team core`, so it travels, and an adopting project can copy
   onward with it.
2. **The source** is the repository the command lives in:
   `repo_map.repository_root(Path(__file__).resolve().parent)`, with no `--source` option. It
   reads the map there through `repo_map.read_keys`, using the keys `team core`, `run
   records`, `team folder`, `domain skills` and `estimates record`, and the `## Keys` table through `key_table`,
   which moves from `tests/support/map_key_checks.py` into `repo_map` (test support then
   imports it). A missing or empty key, or a map that cannot be read, stops the command with
   a one-line error and exit 2 (ADR-38 rule 5).
3. **Which files.** It copies the files git tracks under each `team core` path
   (`git -C <source> ls-files -z -- <paths>`), with their working-tree content; untracked and
   ignored files are never copied. When `git status --porcelain --untracked-files=no -- <paths>` lists anything (a tracked file
   changed; untracked files are not copied, so they give no warning),
   it copies anyway and prints one warning line on standard error with the count and the
   first path. A tracked file missing from the working tree (deleted, not yet staged) is left
   out and counted in that warning. A source that is not a git work tree (the message carries
   git's first error line), a git call that does not answer within its time limit, or no
   `git` on the path, gives exit 2. Git runs without the inherited `GIT_DIR`,
   `GIT_INDEX_FILE` and `GIT_WORK_TREE`, which would redirect it.
4. **The target** must be an existing folder. The command refuses with exit 2, writing
   nothing, when the target is missing or not a folder; when it equals the source root, lies
   under it or holds it; or when any path it would write already exists and `--force` is not
   given (the error names the count and the first path), or, even with `--force`, when a
   path it writes as a file is a folder in the target or a parent it needs as a folder is a
   file there. Every path is checked before anything is written; the target is checked before
   the map is read. A write that still fails (a permission, a full disk) stops the copy with
   one line naming the path, the reason and how many files were already written, exit 2. With `--force` it replaces exactly the paths it writes and prints
   each one it replaced. It never deletes a target file it does not write.
5. **What it writes**, at the same relative paths as in the source:
   1. the `team core` files (rule 3);
   2. the run records: for each file git tracks directly in the source's `run records`
      folder, a `.csv` keeps its first line, a `.md` keeps its lines before its first `## `
      heading, and any other file is created empty; subfolders are not created. This gives
      ADR-38 rule 4's outcome (CSV headers, the retro log's heading and format note, an
      empty `.retro`, no `retro/`) with no list in code;
   3. the domain skills folder (map: domain skills) with the source's `README.md` only
      (ADR-40 rule 4);
   4. the profile skeleton at `docs/team/profile.md`: a fixed core heading and intro, then
      one `## ` section for each `## ` heading of the source's profile, in order, each
      holding `- to fill in`; the Scripts section instead holds one line per label of
      `kinds.SCRIPT_LABELS`, `- <label>: to fill in`;
   5. the map skeleton at `STRUCTURE.md`: a fixed core heading and intro that states the
      entry form (ADR-37 rule 2); the source's `## Keys` section verbatim; a `## Team core`
      section holding every source entry line, sub-entries included, whose path is (or lies
      under) a folder root of the `team core`, `run records`, `domain skills` or `team folder`
      keys and is a file the copy writes or a folder that holds one (rules 5.1 to 5.5), with its tags and
      description, among them the `team folder` entry and its sub-entries; an entry for a
      folder the copy does not create (such as the retro material) is not carried;
      and a `## To fill in` section listing each table key no copied entry carries, as
      `- KEY (COUNT): WHAT IT IS`, with no backticked path, so the map reader sees no entry;
   6. the boundary marker (rule 6) in the copied estimates record (map: estimates record).

   The skeletons' fixed texts are string constants in a core module, so the project-term
   check and FT-D read them like any core code.
6. **The boundary marker** is one row of the estimates table,
   `| copy boundary | YYYY-MM-DD | – | – | – | – | – | – | – |`, dated the copy's day, appended
   after the table's last row. A Change cell of exactly `copy boundary` marks a row as a
   marker; its other cells are not read. `COPY_BOUNDARY = "copy boundary"` and
   `append_boundary(text: str, day: date) -> str` live in `team_lib/estimates.py` beside the
   reader. A copy of a copy appends a second marker.
7. **Who honours it.** `read_estimates` returns the rows after the last marker: at a marker
   row it empties its list and goes on; with no marker it returns every row, as before. Every
   script and notebook cell that reads the record through it counts only the adopting
   project's own changes. The Lead's estimates use every row: `effort-estimation` says that a
   `copy boundary` row is not a change and the rows above it stay comparables, and the
   estimates record's head describes the marker. No second reader is added until one is
   needed.
8. **Out of reach:** the adoption walk-through (the `team-adoption` skill, B-145); the
   adapter files a copy edits by hand (the gate tools' configuration of ADR-39 rule 1,
   `scripts/core_path.py`, the notebook, the commands, the rules, the settings' hooks); a
   copy's test harness for the map, profile and term checks (ADR-39 rule 10, RK-46);
   removing target files an earlier copy left; packaging the core (ADR-17).

## Options considered

| Question | Option | Why not, or why chosen |
|---|---|---|
| Whether to build | Keep ADR-38 rule 8's deferral: copy by hand, following a skill | The user chose a script at this change's PROPOSE interview |
| Where | A project script in `scripts/` | It would not travel: the adopting project could not copy onward |
| Where | **A core command in `scripts/team/` with two `team_lib` modules (chosen)** | It travels and reads only map keys and the fixed names; the split keeps each module within QS-03's 200 lines (RK-19) |
| Source root | A `--source DIR` option | One use; the command lives in the core it copies, and `repository_root` already finds it |
| Which files | A folder walk that skips a list of caches | The skip list drifts, and untracked scratch files would travel |
| Which files | `git archive HEAD -- <paths>` | Silently drops uncommitted edits and needs an unpack step; a warning is clearer |
| Which files | **`git ls-files` under the `team core` paths, warning on a dirty core (chosen)** | Exactly what the repository tracks; a warning rather than a refusal, so the shared test can copy the real tree while a change edits the core |
| Target | Create a missing target folder | A mistyped path would create a stray project |
| `--force` | Replace only the core files, never the skeletons, run records or carried records | Safer for a re-copy into an adopted project, but the user chose "`--force` replaces those files" (RK-45) |
| `--force` | **Replace every conflicting path the copy writes, listing each one (chosen, the user's choice)** | Simple and complete; the listing shows what was replaced |
| Empty run records | A header constant per record in the core | The suite-times headers belong to an adapter script; the list would be partial and drift |
| Profile skeleton | Move `PROFILE_SECTIONS` into a core module | Moves a test constant into the scripts for one use; the source profile's headings are already kept equal to it |
| Map skeleton | Placeholder entries with fake paths for every uncarried key | Core commands would fail later on a missing file instead of a missing key |
| Map skeleton | Copy the whole source map | It carries this project's adapter paths, which the adopter must find and delete |
| Marker form | An HTML comment line inside the table | It ends the table, in rendering and in `read_estimates` |
| Marker form | A second table under its own heading | The drafter and `effort-estimation` would have to say which table to append to |
| Marker form | A new Project column | Changes `HEADER`, every row and every estimates test |
| Marker form | A cut-off date in the KPI record, or the carried rows in a separate file | A second place that says where the history ends |
| Marker form | **A table row whose Change cell is `copy boundary` (chosen)** | One table; the reader changes by one branch; a space cannot occur in a change name |
| Reader | A flag `read_estimates(path, after_boundary=True)` | No script needs the whole history |

## Consequences

- Easier: a copy is one command; its file list is the `team core` key and git's index; the
  skeletons follow the source's map and profile; the adopting project's KPIs start at its own
  first change; the `## Keys` table gets one core reader.
- Harder: the core runs `git` as a subprocess, so core tests build a sample repository in
  `tmp_path`; `--force` can replace an adopted project's own profile, map, lessons and
  estimates (RK-45); the target has none of the map, profile and term checks until it writes
  its own (RK-46); a carried history is invisible in the notebook by design.
- Must change now (add-team-adoption-skill): the command and its two modules;
  `COPY_BOUNDARY`, `append_boundary` and the reset in `team_lib/estimates.py`; `key_table`
  moved into `repo_map`; a map sub-entry for `scripts/team/copy_core.py`; a profile Scripts
  line for the core copy; one sentence in the estimates record's head and one in
  `effort-estimation`.
- Fitness tests, each first seen failing:
  - FT-H, a real copy (`tests/shared/unit/test_copy_core_shared.py`): the library copies this
    repository into `tmp_path`; the files under each `team core` path equal `git ls-files` of
    it; the profile skeleton's sections equal `PROFILE_SECTIONS` and its Scripts labels
    `kinds.SCRIPT_LABELS`; the skeleton map's key table equals the source's and its `team
    core` value the source's; every table key is carried by a copied entry or listed under
    `To fill in`; `read_estimates` on the copy returns `[]`, and on the source the same rows
    as before; every copied CSV run record is the source's first line; `.retro` is empty,
    `retro/` absent, and the retro log has no `## ` line; the domain skills folder holds
    `README.md` only; no project term of the source profile appears in either skeleton.
  - FT-I, refusals and file choice (`tests/team/unit/test_copy_core.py`, a sample repository
    in `tmp_path`): a missing target, a file target, a target inside the source and one
    holding it each exit 2 and write nothing; an existing path without `--force` exits 2 and
    leaves the target unchanged; `--force` replaces it and lists it; an untracked file and a
    `__pycache__` file are not copied; a dirty core gives the warning line; a map without
    `team core` exits 2 with the one-line error.
  - FT-J, the marker (`tests/team/unit/`): two markers give the rows after the last; a marker
    as the last row gives `[]`; no marker gives every row; a marker with odd cells is still a
    marker; `append_boundary` puts the row after the table's last row and before any text
    below it, and its output reads back as `[]`.
  - H1's test: the KPI windows, the analysis functions and the charts on an empty list.
  - FT-D and the term check cover the new core modules with no change.
  - Not seen by tests: whether the adopter fills the skeletons truthfully, and whether a
    `--force` run replaced content the adopter wanted; the `team-adoption` skill and the
    adopting project's first retro cover those.
- Amendments, one Consequences line each: ADR-17, "the `team core` entries are copied
  unchanged" reads "... copied unchanged by the core command `scripts/team/copy_core.py`,
  which also writes the adapter's profile and map skeletons to fill in (ADR-41)"; ADR-37,
  rule 6's one reader also gives the `## Keys` table (`repo_map.key_table`, ADR-41); ADR-38,
  rule 4: a copy is made by `scripts/team/copy_core.py`, which creates the run records from
  the source's tracked ones by kind of file and appends a `copy boundary` row to the
  estimates record, and rule 8's second item is settled (ADR-41); ADR-39, rule 10's last
  item (the copy script) is settled by ADR-41, its first (a copy's test harness) stays
  deferred (RK-46); ADR-40, rule 4: the copy writes the folder's `README.md` from the
  source's (ADR-41).
- QS-15's measure gains: the copy itself is `scripts/team/copy_core.py`, checked by FT-H on
  every gate run; the first real copy is still the field check.
- Judged against the drivers: sensitivity points S-1, the `team core` key's value and git's
  index decide what travels (QS-15); S-2, the exact Change cell `copy boundary`, shared by
  writer and reader through one constant, decides every KPI window in the adopting project
  (QS-09, QS-10); S-3, the source profile's headings and `kinds.SCRIPT_LABELS` shape the
  profile skeleton (QS-15, RK-40). Trade-offs: T-1, `--force` replacing every conflict
  against keeping an adopted project's own records (the user's choice, with the listing and
  RK-45); T-2, a dirty-core warning rather than a refusal; T-3, the reader cutting at the
  marker for every caller against a scripted view of the whole history, which no driver
  asks for. Risks: RK-45, RK-46, and H1 until its test passes. Non-risks: the marker cannot
  collide with a change name; with no marker this project's notebook and KPIs are unchanged;
  the skeleton texts are term-checked as core code; no new configuration file or map key.
- Deferred: a copy's test harness for the map, profile and term checks (the adopting
  project's first gate run, RK-46); pruning target files an earlier copy left (a re-copy
  that leaves a removed core file behind).
