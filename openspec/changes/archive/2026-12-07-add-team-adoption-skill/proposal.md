# Proposal

## Why

ADR-17 says another project copies the team core and rewrites the adapter, and ADR-38 says
what a copy carries, but no skill walks a project through it and no command does the copy.
B-145 asks for the skill: copy the core, write the profile and the map, start the records,
run the first gates and the first retro. At this change's PROPOSE interview the user also
chose a copy command (ADR-38 rule 8 had deferred it to the first real copy, RK-38), so the
change makes a decision that outlives it: ADR-41 (proposed, drafted by the solution
architect).

## What Changes

- **A core command, `scripts/team/copy_core.py`**, with two library modules,
  `scripts/team/team_lib/core_copy.py` and `scripts/team/team_lib/skeletons.py` (ADR-41
  rules 1 to 5). It copies the git-tracked files under the map's `team core` paths into a
  target project folder, refuses a target path that exists unless `--force` is given, and
  writes the adapter's skeletons: a profile with its sections, a map with its keys, the
  domain skills folder with its README only, and empty run records.
- **A boundary marker in the estimates record** (ADR-41 rules 6 and 7): the copy appends a
  `copy boundary` row; `read_estimates` returns only the rows after the last marker, so the
  KPIs and the retro's figures start at the adopting project's own first change, while
  `effort-estimation` still uses every row as a comparable. `COPY_BOUNDARY` and
  `append_boundary` join the reader in `team_lib/estimates.py`.
- **`key_table` moves into the core** (`team_lib/repo_map.py`), so the command reads the
  map's `## Keys` table; test support imports it from there.
- **The git test helper moves** from `tests/support/git_repo.py` to
  `tests/team/team_support/git_repo.py`, because the core's tests now drive git in `tmp_path`
  and a core test may not import `tests/support/`.
- **A new core skill, `team-adoption`** (`.claude/skills/team-adoption/SKILL.md`, under 300
  lines), written evals first with `skill-authoring`: nine steps from the copy to the first
  retro, each naming its check, with defaults for the open points of ADR-39 rule 10 (what a
  copy's `tests/conftest.py` must give `tests/team`, which shared checks to port, where the
  KPI windows start for carried rows). `change-lifecycle` names it in one line as its loader.
- **A dry run**: a sonnet stand-in follows the skill to adopt the core into a small sample
  git project in the scratchpad and reports each step that failed or was unclear.
- **Records tests**: a records test that `change-lifecycle` names `team-adoption`; the
  fitness tests FT-H, FT-I, FT-J and H1's test of ADR-41; the samples of `key_table` move
  with it.
- **Amendments** of ADR-17, 37, 38, 39 and 40 (one line each) and QS-15's measure
  (ADR-41, Consequences); RK-38 closes at archive; RK-45 and RK-46 are the architect's
  proposals, taken at G2.
- **Two backlog items** found while drafting: B-157 (which checks travel with the core) and
  B-158 (prune target files an earlier copy left).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` and its specs do not change (`skip_specs: true`).

## Impact

- Backlog: B-145
- Tests (test engineer, two runs): `tests/team/unit/test_records.py`,
  `tests/team/unit/test_repo_map.py`, `tests/team/unit/test_kpis.py`,
  `tests/team/unit/test_analysis.py`, `tests/team/unit/test_team_charts.py`,
  `tests/team/unit/test_copy_core.py`, `tests/shared/unit/test_copy_core_shared.py`,
  `tests/records/unit/test_team_docs.py`; the moves of `tests/support/git_repo.py` and its
  importers, and of `key_table`'s samples (design D3, D4).
- Devops engineer: `scripts/team/team_lib/estimates.py`, `scripts/team/team_lib/repo_map.py`,
  `scripts/team/copy_core.py`, `scripts/team/team_lib/core_copy.py`,
  `scripts/team/team_lib/skeletons.py`, and `kpis.py`, `analysis.py` or
  `scripts/team/team_charts.py` only if H1 needs a fix.
- Lead: `.claude/skills/team-adoption/SKILL.md`; `evals.md` in the change folder;
  `.claude/skills/change-lifecycle/SKILL.md`, `.claude/skills/effort-estimation/SKILL.md`,
  `docs/team/estimates.md` (head), `docs/team/profile.md` (Scripts), `STRUCTURE.md`,
  `.claude/rules/testing.md` (the helper's path), the amendment lines of ADR-17, 37, 38, 39
  and 40 and `docs/architecture/drivers.md`, and the roster if it lists the Lead's skills.
- Not changed: the product, its specs, the package tree of `src/`, the gate command.

## Assumptions

- The two new backlog items, B-157 and B-158, are named in the plan as not yet placed.
- A records-area importer of the moved helper (`tests/records/unit/test_structure_map.py`)
  cannot import `team_support` by the area rule, so its git tests move to the shared area
  (design D4).
- The nine steps of the skill (design D5) are the brief's outline, not a spec; the Lead
  writes the text at BUILD.
- The test engineer's work is split into two runs (design, Test strategy) because the files
  exceed about 8.
- The core-copy tests need `git` on the path, as the existing tooling tests do.
