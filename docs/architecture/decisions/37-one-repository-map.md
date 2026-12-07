# ADR-37 The repository map is the one place that says where things live; agents read it by named keys
- status: accepted
- date: 2026-12-05
- origin: separate-team-core

## Context

- Every path is written twice today. The Paths section of `docs/team/profile.md` names about
  50 keyed paths, and `STRUCTURE.md` describes the same paths again; its opening points to "the
  paths the agent team reads in `docs/team/profile.md`". B-40 (merged into B-45) records that
  every new file is described twice and the two can drift.
- Seven parsers read the profile's Paths, each with its own grammar:
  `tests/support/profile_checks.py` (`watched_paths`, the Paths loop of `profile_problems`),
  `tests/records/unit/test_team_profile.py` (`paths_entries`), `tests/support/maker_checks.py`
  (`PATH_ENTRY`, `profile_paths`), `tests/shared/unit/test_maker_lanes_shared.py`
  (`profile_line`), `tests/shared/unit/test_lane_ops_shared.py` (`CHECK_LINE`),
  `tests/records/unit/test_team_docs.py` (the project-instructions line) and
  `scripts/flow_steps.py` (`watched_paths`). A key's wording is load-bearing: the watched key
  is matched with its note, `watched at G2 (maker edits listed, B-37)`.
- The only script that reads the profile is `scripts/flow.py`: its `report` task takes the
  watched paths from it. When that line is renamed or missing, the G2 report silently lists no
  watched edits.
- Some keys are not one path: "watched at G2" lists about 65 paths, about 40 of them test files
  deeper than the map describes; "guard scripts", "check scripts", "build files", "time
  records", "suite times", "the notebook's test fixtures" and "user-visible text" are lists;
  "kernel tests" holds a glob in prose; "draft files" points to five other keys; "guard roles"
  is prose that no test or core file reads.
- The map's checker (`tests/support/structure_checks.py`) reads only top-level entries: lines
  that start `- ` and a backticked path, to depth one, or two inside the container folders.
- ADR-17 lists the profile's fixed sections; the profile has since gained "Build and
  environment" (ADR-31) and "Notices", which neither ADR-17 nor `PROFILE_SECTIONS` lists.
- The project-term check reads only the profile's Product and Scripts sections, not Paths.
- The user's decisions at separate-team-core's PROPOSE interview (2026-12-05): `STRUCTURE.md`
  is the one map and carries the named keys on its entries; the profile keeps Product, Running
  safely, Gates, Scripts, Build and environment, Notices and Test layers, and stays at
  `docs/team/profile.md`; a later change moves the team records to `records/team/` and the core
  team scripts to `scripts/team/`, which this decision must not block; the reusable team core
  is a quality driver (QS-15) whose measure is a check on every gate run.

This record amends ADR-17 (the profile's paths) and ADR-30 (the source of the "project
instructions" path); it changes no other record's sentences.

## Decision

1. **The map is `STRUCTURE.md` at the repository root.** The core fixes its name and place, as
   it fixes `.claude/skills/`. Its entries are adapter content: a copy rewrites them.
2. **A key is written right after the entry's path, before its description:**
   `` - `scripts/run_gates.py` (keys: check scripts, watched at G2): the gate command ... `` or
   `` - `docs/architecture/risks.md` (key: risk register): the risk register ... ``. The form
   is `^(  )?- `PATH`( \(keys?: NAME(, NAME)*\))?(:|$)`. A key name holds no comma,
   parenthesis or colon; explanatory notes leave the key name for the key table (rule 4).
3. **Paths deeper than the map's required depth are sub-entries**, indented two spaces under
   the entry that contains them; a sub-entry may omit its description. Each path has exactly
   one entry line in the map.
4. **A key table at the top of the map**, `## Keys`, with the columns
   `| Key | Count | What it is |`, lists every key. Count is `one` (exactly one entry carries
   it) or `many` (one or more do). A key's value is the paths of the entries that carry it, in
   map order; order has no meaning, and checks compare sets.
5. **Keys whose value is not one entry** are `many` keys tagged on each entry (watched at G2,
   guard scripts, check scripts, build files, time records, suite times, notebook test
   fixtures, user-visible text, kernel tests; a check script also carries watched at G2).
   "draft files" is a `many` key on its five entries; "archived changes" is its own sub-entry,
   outside the draft lane. "kernel tests" lists its files: a glob is not a key value. The
   notebooks' rendered outputs are user-visible text through the `notebooks/` entry, as the
   table's "What it is" says. "guard roles" stops being a key; its prose goes into the guard
   scripts' entries.
6. **One reader.** `scripts/team_lib/repo_map.py` gives
   `map_keys(text: str) -> dict[str, tuple[str, ...]]`, standard library only, core tooling
   that moves with the core scripts later. The `report` task of `scripts/flow.py` and every test
   that reads a key use it. `flow.py report` reads `STRUCTURE.md` and exits 2 with a message
   when "watched at G2" is missing or empty. The seven parsers above are removed.
7. **The profile** has seven fixed sections: Product, Running safely, Gates, Scripts, Build and
   environment, Notices, Test layers; no Paths. It may name a repository path where a fact needs
   one (a command, a test-layer folder), and every such path is an entry in the map. Its opening
   says that the map holds where things live.
8. **Citations.** A core file cites a location as `(map: KEY)`, or `(map: KEY, KEY)`.
   `(profile: Scripts)`, `(profile: Gates)` and the like stay. No core file says
   "profile: Paths" or "the profile's Paths".
9. **Out of reach:** where the team records live (the later move edits map entries only);
   whether a core file may name a concrete path at all (QS-15's stricter check, the later
   move's); the key vocabulary's wording beyond rule 2's form.

## Options considered

| Option | Why not |
|---|---|
| Keep the profile's Paths and `STRUCTURE.md`, with a test that every Paths value is a map entry | Every new path is still written twice (B-40), and the seven parsers stay; the user chose one map |
| Move the Paths lines unchanged into a `## Keys` section of `STRUCTURE.md` | Cheapest, but each path is still written twice in one file, against the user's "on its entries", and the 65-path watched line stays one unreadable line |
| Tags on entries for `one` keys, list lines for `many` keys | Two grammars for the reviewer and the reader; the list lines repeat paths that have entries |
| A machine file for the keys (TOML, as ADR-22's `config.toml`), the map pointing to it | A third file that says where things live; the reviewer reads Markdown; the user chose `STRUCTURE.md` |
| One reader in `tests/support/` and a small copy in `flow.py`, a test keeping them equal | Two grammars again, the drift this record removes; it would only spare two records tests a move to `tests/shared/` |

## Consequences

- A new path is written once. Moving a record (the later `records/team/` move) edits map
  entries, not skills, since skills cite keys. One reader replaces seven.
- The key table is the adapter checklist a copy of the core fills in: every `(map: KEY)` in the
  core names a key in it.
- The map grows, from about 155 to about 215 lines (estimated); the profile shrinks from about
  129 to about 80. Core files look a key up by searching for its tag rather than reading the
  whole map (QS-10).
- Keys lose their notes, and the 81 citations of the profile's Paths in 21 core files are
  rewritten; each edited skill named in a `skills:` list counts as an agent edit and needs a
  prompt audit (ADR-17, ADR-13): one audit run over the citation diff.
- Order is no longer kept: the tests that compared the guard scripts and the check inputs in
  order compare sets, and the test that the draft guard is the last guard script goes.
- Two records tests import the reader from `scripts/` and so move to `tests/shared/` under the
  area rule (ADR-36 decision 6): the project-instructions test and the risk-register and
  estimates key test; a small addition to RK-08.
- ADR-17's sentences this record amends (ADR-17 gets one Consequences line):
  - "The *adapter* is `docs/team/profile.md`, the slash commands, `CLAUDE.md`, ..." also
    includes `STRUCTURE.md`, the map.
  - "It has fixed sections: product ..., gates, paths (including the source and test
    locations), product scripts per role, and test layers." The sections are rule 7's seven;
    the paths move to the map's keys.
  - "It grants no tool, no write path, no tier and no authorization." This holds for the map's
    keys too; the guards still set the lanes (ADR-19, ADR-31).
  - "Agents read it for facts" reads "agents read the profile and the map for facts".
  - "its text forbids reading the source and test paths the profile names" reads "the map
    names (keys source, tests)".
  - "the profile's sections exist and every path and script it names exists" reads "the
    profile's seven sections exist and its scripts exist, and the map's keys are complete and
    true (FT-1)"; the project-term set stays taken from the profile.
  - "A profile edit can change agent behavior ... Profile edits are listed at G2." also covers a
    map edit that adds, removes or moves a key.
  - "the adapter is rewritten (profile, commands, hook scripts, rules, specs)" includes the map.
- ADR-30's sentence "`always-on` requires an `adapter:` sub-item whose path is the profile's
  "project instructions" path, read from the profile" reads "the map's `project instructions`
  key, read through the map reader".
- **FT-1, map keys** (`tests/shared/unit/test_structure_map_shared.py`; samples in
  `tests/tooling/unit/team/test_repo_map.py`): every tag names a key in the table and every
  table key is carried by an entry; a `one` key has exactly one entry, a `many` key at least
  one; no path has two entry lines; every line holding `(key: ` or `(keys: ` parses; every
  value exists.
- **FT-2, core citations** (shared): every `(map: ...)` key in the agents, skills and
  `docs/team/lessons.md` is in the table; no core file says `profile: Paths` or
  `profile's Paths`; the profile has exactly the seven sections, and every repository path it
  names is an entry in the map.
- The tests cannot see whether a key sits on the right entry or a description is true: that is
  left to review. RK-37 keeps the risk of a tag the reader cannot parse.
- Judged against QS-15 (the reusable team core), QS-09 and QS-10.
- Rule 9's first item (where the team records live) is settled by ADR-38 (move-team-records), and its second for every core file but the scripts (ADR-38 rule 6).
- Amended by ADR-39 (move-team-scripts): rule 6's "moves with the core scripts later" is done (`scripts/team/team_lib/repo_map.py`); FT-2 reads the `.py` core files too.
- Amended by ADR-41 (add-team-adoption-skill): rule 6's one reader also gives the `## Keys` table (`repo_map.key_table`, moved from the test support).
