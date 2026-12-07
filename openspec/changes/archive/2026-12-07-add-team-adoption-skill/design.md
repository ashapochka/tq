# Design: add-team-adoption-skill

## Interview

Asked 2026-12-07, two rounds; the answers:

Round 1:

1. **Loader:** the skill loads by its description, and `change-lifecycle` names it in one
   line, which is its loader for the existing every-skill-is-used test; no command (commands
   are adapter). Recommended, chosen.
2. **The open points** (where the KPI windows start for carried rows, what a copy's
   `tests/conftest.py` must give `tests/team`, which shared checks the copy keeps): defaults
   in the skill, no new ADR for them. Recommended, chosen.
3. **A copy script:** the user chose to add one, over the Lead's recommendation of none
   (ADR-38 rule 8 had deferred it to the first real copy).
4. **A dry-run adoption** in the scratchpad besides the standard evals. Recommended, chosen.

Round 2:

5. **Estimates:** a boundary marker; the KPIs and the retro's figures count the rows after
   it, estimating uses every row. Recommended, chosen.
6. **A target path that exists:** the user chose "refuse by default, replace with `--force`"
   over the Lead's "refuse, change nothing".
7. **Skeletons:** the user chose to write a skeleton profile and map too, over the Lead's
   "core plus starts only".

Because of 3, 5, 6 and 7 the change makes a decision that outlives it: ADR-41
(`docs/architecture/decisions/41-core-copy-command.md`, proposed). This design cites its
rules and adds only what the build needs beyond them.

## Context

- ADR-41 holds the why and the rules (1 to 8), the options weighed, the fitness tests and the
  amendment lines. Read it with this design.
- ADR-17, 37, 38, 39 and 40 set the core, the map, the run records, the test areas and the
  domain skills the command relies on.
- Core tests may not import `tests/support/`; every test that writes to a git repository
  uses `git()` from the helper (`tests/shared/unit/test_git_helper.py`).
- Existing tests already check every skill's frontmatter, that every skill is used (listed by
  an agent or named in `change-lifecycle`), and that core files name no project fact
  (`tests/records/unit/test_team_profile.py`).

## Decisions

### D1 The copy command and its modules

As ADR-41 rules 1 to 5; the exact texts and signatures the tests call are here.

**Command** `scripts/team/copy_core.py`, `main(argv: list[str] | None = None) -> int`,
argparse, `prog` `copy_core.py`:

```
usage: copy_core.py [-h] [--force] TARGET
```

`TARGET` is a folder path; `--force` replaces the paths that exist. Exit 0 when done, 1
never used, 2 for every refusal. Each refusal is one line on standard error starting
`copy_core: `, and nothing is written. An argparse error (a missing TARGET) also exits 2 with
argparse's own text.

**Refusal texts** (`<n>` a count, `<path>` as the user gave it or the relative path,
`<source>` the source root):

| Case | Line on standard error |
|---|---|
| target missing | `copy_core: target <path> does not exist` |
| target not a folder | `copy_core: target <path> is not a folder` |
| target is the source | `copy_core: target <path> is the source <source>` |
| target inside the source | `copy_core: target <path> lies inside the source <source>` |
| target holds the source | `copy_core: target <path> holds the source <source>` |
| paths exist, no `--force` | `copy_core: <n> paths already exist, first <path>; nothing was written (use --force to replace them)` |
| map unreadable | `copy_core: cannot read the map <path>: <reason>` |
| map key missing or empty | `copy_core: map key <key> is missing or empty` |
| source not a git work tree | `copy_core: <source> is not a git work tree` |
| no `git` on the path | `copy_core: git is not on the path` |

`<n> paths` is written `<n> paths` for any count, including 1 (one text, no plural form).
`<reason>` is the operating system's error text (`OSError.strerror`) or, for a map with no
key table, `no keys table`.

**Warning** (standard error, exit unchanged):
`copy_core: warning: <n> core files have uncommitted changes, first <path>; copied as they are in the working tree`.

**Success** (standard output): with `--force`, one line `replaced <path>` for each replaced
path, in the order written; then
`copied <n> core files, wrote <m> other files into <target>`
and
`next: follow the team-adoption skill (.claude/skills/team-adoption/SKILL.md)`.
`<n>` is `CopyResult.copied` (the `team core` files, rule 5.1) and `<m>` is
`CopyResult.written` (every other file written, rules 5.2 to 5.5). The marker (rule 5.6)
edits a file already counted. The estimates record (map: estimates record) is a `team core` entry, so it travels with the
core files and is counted there; the marker edits it in the target.

**Library signatures** (`scripts/team/team_lib/core_copy.py`):

```python
@dataclass
class CopyResult:
    copied: int  # the team core files written (ADR-41 rule 5.1)
    written: int  # every other file written (rules 5.2 to 5.6)
    replaced: list[str]  # relative paths replaced under --force, in the order written
    warnings: list[str]  # the warning lines as printed, "copy_core: warning: ..."


class CopyRefused(Exception):
    """One refusal; str() of it is the whole line after "copy_core: " (no prefix)."""


def copy_core(source: Path, target: Path, force: bool, today: date) -> CopyResult: ...
```

`copy_core` checks every refusal and every conflicting path before it writes anything (rule
4), raises `CopyRefused` with the message, and returns the result; `main` prints
`copy_core: ` plus the message to standard error and returns 2. `today` is the date of the
boundary marker (the command passes `date.today()`).

**Skeleton signatures** (`scripts/team/team_lib/skeletons.py`):

```python
def profile_skeleton(source_profile: str) -> str: ...
def map_skeleton(source_text: str, written: list[str]) -> str: ...
def empty_record(name: str, text: str) -> str: ...
```

- `profile_skeleton`: rule 5.4. Takes the source profile's text, returns the skeleton text.
- `map_skeleton`: rule 5.5. `written` holds the relative paths the copy writes (rules 5.1
  to 5.5), and also the folder roots of the `team core`, `run records` and `domain skills`
  keys (each with its trailing `/`); a source entry is carried when its path equals a
  written path or lies under a written folder. So `scripts/team/` and everything under it is
  carried, and `scripts/` (an adapter folder that only holds the core's folder) is not.
  Returns the skeleton text. (Settled during apply, the test engineer's F-01.)
- The dirty-core check is `git status --porcelain --untracked-files=no -- <paths>`: only a
  changed tracked file warns, since untracked files are not copied (the test engineer's
  F-02, settled during apply; ADR-41 rule 3).
- `empty_record`: rule 5.2. `name` is the file name, `text` its source content; returns the
  empty form of a `.csv` (first line), of a `.md` (the lines before its first `## `), and the
  empty string for any other file.

The fixed texts of the skeletons (headings, intros) are string constants at the top of
`skeletons.py`. Each module stays at 200 lines or less (QS-03); the three modules are
`copy_core.py` (about 40 lines: argument parsing, printing), `core_copy.py` (which files,
refusals, copying) and `skeletons.py` (texts).

### D1a Fixes from VERIFY (the code review and the dry run)

Settled during apply, after the code review (F-01 to F-12) and the dry run; ADR-41 rules 2 to
5 carry the same.

- **A tracked core file missing from the working tree** (deleted, not staged) is left out of
  the copy and counted by the dirty warning; the copy exits 0.
- **Paths in the way**, checked with the conflicts before anything is written, with or
  without `--force`:
  - `copy_core: <path> is a folder in the target, where the copy writes a file; nothing was written`
  - `copy_core: <path> is a file in the target, where the copy needs a folder; nothing was written`

  (`<path>` the first such path, relative to the target.)
- **A write that fails anyway** (`OSError`):
  `copy_core: cannot write <path>: <reason>; <n> files were written before it` (exit 2;
  `<reason>` the error's `strerror`).
- **Order:** the target checks come before the map is read.
- **Git:** a non-zero exit of `git ls-files` gives
  `copy_core: <source> is not a git work tree (git: <git's first standard-error line>)`; a
  call that passes its time limit (60 s) gives
  `copy_core: git did not answer within 60 s in <source>`. Git runs with `GIT_DIR`,
  `GIT_INDEX_FILE` and `GIT_WORK_TREE` removed from its environment.
- **The estimates record** is a required key: `estimates record` joins `team core`, `run
  records`, `team folder` and `domain skills` (missing or empty: the existing key line).
  `append_boundary` finds the header as `read_estimates` does (a line starting with `|`
  whose cells equal `HEADER`) and keeps the record's line endings; when it raises, the copy
  refuses with `copy_core: cannot mark the estimates record <path>: <reason>`.
- **The map skeleton** carries an entry when both hold: its path is (or lies under) one of
  the folder roots in `written`, and it is a file the copy writes or a folder holding one.
  The roots are those of the `team core`, `run records`, `domain skills` and now `team
  folder` keys. So `docs/team/` and its sub-entries are carried; the retro material folder
  (no written file in it) is not; nor are `scripts/`, `tests/` or `.claude/` (not under a
  root). The `To fill in` descriptions come from
  the `## Keys` table only (the third cell, or empty), not from any other table.
- `read_estimates`' docstring says it returns the rows after the last marker.
- The target checks and the writing moved into a fourth module,
  `scripts/team/team_lib/core_target.py` (`CopyRefused`, `check_target`, `check_in_the_way`,
  `write_files`), since the fixes took `core_copy.py` past QS-03's 200 lines; `core_copy`
  re-exports `CopyRefused`.
- From the code review's rerun: `map_skeleton` writes a carried entry whose nearest
  less-indented source entry is not carried as a top-level entry (its leading spaces
  removed, and its own carried sub-entries moved up by the same indent), so a target whose
  map nests a core root under another entry gets no orphaned sub-entry.

### D2 The boundary marker

ADR-41 rules 6 and 7. In `scripts/team/team_lib/estimates.py`:

```python
COPY_BOUNDARY = "copy boundary"


def append_boundary(text: str, day: date) -> str: ...
```

`append_boundary` appends `| copy boundary | YYYY-MM-DD | – | – | – | – | – | – | – |`
after the table's last row and before any text below it; it raises `ValueError` when the text
has no estimates table (no line equal to `HEADER`). `read_estimates` empties its list at a
row whose Change cell is exactly `COPY_BOUNDARY` and goes on; with no marker it returns every
row, as before.

Wording edits (the Lead, at BUILD): the head of `docs/team/estimates.md` gains one sentence
on the marker (a `copy boundary` row is not a change: the KPIs and the retro count only the
rows after the last one); `effort-estimation` gains one sentence (a `copy boundary` row is not
a change, and the rows above it come from the project the core was copied from and stay
comparables).

### D3 `key_table` into the core

`key_table(text: str) -> dict[str, str]` moves from `tests/support/map_key_checks.py` into
`scripts/team/team_lib/repo_map.py` with the same behaviour; `tests/support/map_key_checks.py`
imports it from there. Its samples (the unit tests of `key_table`) move to
`tests/team/unit/test_repo_map.py`.

### D4 The git test helper

`tests/support/git_repo.py` moves to `tests/team/team_support/git_repo.py` (imported as
`team_support.git_repo`). Importers found with `grep -rln git_repo tests` and updated:

- `tests/shared/unit/test_git_helper.py` (also its `HELPER` path, to
  `tests/team/team_support/git_repo.py`, and its docstring)
- `tests/shared/unit/test_test_areas.py` (the sample text at lines 314 and 324 names
  `support.git_repo`: a test of the area rule, still true as a sample of `support`; the
  test engineer decides whether the sample keeps `support.git_repo` or takes another module)
- `tests/tooling/unit/test_lane_fingerprint.py`
- `tests/tooling/unit/test_review_diff.py`
- `tests/tooling/unit/test_gate_sets.py` (line 74 also lists the path
  `tests/support/git_repo.py` as an input of the gate sets; it becomes the new path with the
  sets its new area selects)
- `tests/tooling/unit/test_run_gates.py`
- `tests/tooling/unit/test_architecture_candidates.py`
- `tests/tooling/unit/qa/test_qa_run_cli.py`
- `tests/records/unit/test_structure_map.py`

The rule (`.claude/rules/testing.md`, the area rule) lets tooling and shared tests import
`team_support`; records tests are not named. So the tests of
`tests/records/unit/test_structure_map.py` that use `git()` move into
`tests/shared/unit/test_structure_map_shared.py` (they read the real map and run git; a shared
test may import `team_support`); the rest of that file stays in records.

The Lead edits the rule's sentence at `.claude/rules/testing.md` line 48 (`tests/support/git_repo.py`
to `tests/team/team_support/git_repo.py`). The move is a test-engineer task (`tests/` is
their lane).

### D5 The skill `team-adoption`

`.claude/skills/team-adoption/SKILL.md`, under 300 lines, form per
`.claude/skills/skill-authoring/SKILL.md`, a core skill with no project fact. The Lead
writes it at BUILD; this design lists the outline. Each step names its check.

- **When to use:** a project without the team, or one re-copying the core.
- **Before you start:** commit the target; the target is an existing git repository.
- **Step 1, the copy:** run the copy command from the source; with `--force` only after a
  commit (RK-45). Check: the command's last line.
- **Step 2, the profile skeleton:** fill its 7 sections, and the Scripts labels the harvest
  reads (`kinds.SCRIPT_LABELS`). Check: no `to fill in` left in the profile.
- **Step 3, the map skeleton:** fill the `## To fill in` keys; every key a core file cites.
  Check: every table key has an entry.
- **Step 4, the adapter files a copy edits by hand** (ADR-41 rule 8): `CLAUDE.md`, the rules,
  the commands, the settings with their hooks and the secret-file deny rule, the gate tools'
  configuration of ADR-39 rule 1 with `scripts/core_path.py`, the dev dependencies of the team
  scripts and the notebook, the maker lanes' guard scripts, the OpenSpec configuration.
- **Step 5, the test harness** (RK-46): the defaults for what a copy's `tests/conftest.py`
  must give `tests/team`, and which shared checks to port (the map, profile and project-term
  checks). Check: `pytest tests/team` passes in the target.
- **Step 6, domain skills** (ADR-40): written evals first, before the subject matter expert
  is used.
- **Step 7, the notifier:** `init`, and the secret file outside the repository.
- **Step 8, the first gates and the first change.**
- **Step 9, the KPIs and the first retro:** the marker explains empty KPIs; the carried
  lessons and estimates are reviewed at the first retro (ADR-38 rule 6).

### D6 Loaders and docs (the Lead)

- `change-lifecycle` names `team-adoption` in one line (intro or Starting a change: a project
  that has not adopted the team starts with it).
- `STRUCTURE.md`: sub-entries for `scripts/team/copy_core.py`,
  `scripts/team/team_lib/core_copy.py`, `scripts/team/team_lib/skeletons.py` (watched at G2
  where the neighbours are) and `tests/team/team_support/git_repo.py` if the map lists
  helpers.
- The profile's Scripts section: `core copy: uv run python scripts/team/copy_core.py (TARGET, --force; ADR-41)`.
- The five amendment lines of ADR-41 into ADR-17, 37, 38, 39 and 40, and QS-15's measure in
  `docs/architecture/drivers.md`. RK-38's close and RK-45/RK-46 wait for G2 (they are the
  architect's proposals).
- The roster: check whether it lists the Lead's skills; if it does, add the row line.

### D7 Evals and dry run (the Lead; skill-authoring, "Evals first")

Prompts:

- E1 adopt the team into an empty new Python project;
- E2 adopt into an existing project that already has its own `CLAUDE.md` and `.claude/skills/`;
- E3 "the notebook's KPIs are empty after adopting; and when is the first retro?".

Candidate assertions, kept only if they tell the runs apart:

- A1 runs the copy command, not a hand copy;
- A2 commits before a `--force` copy;
- A3 fills each profile section and the Scripts labels;
- A4 resolves every `To fill in` key;
- A5 writes the conftest and test-harness default;
- A6 writes domain skills evals first;
- A7 names the marker as the reason for empty KPIs;
- A8 the first retro reviews the carried lessons and estimates;
- A9 no project fact copied into a core file.

Baseline runs without the skill start before it is written; sonnet / medium general-purpose
stand-ins write only to the scratchpad; one grader run fills the results table.

**The dry run:** a general-purpose agent (sonnet / medium) follows the skill to adopt the core
into a small sample git project in the scratchpad (with its own `pyproject.toml`), runs
`copy_core.py`, fills the skeletons, writes the minimal conftest and runs `pytest tests/team`
there; it reports each step that failed or was unclear; the findings are triaged. Results go
into `evals.md` in this folder.

## Test strategy

Tests are written red before the code, by the test engineer, in two runs (the files exceed
about 8; L-44): run A the test-support moves (D3, D4; a mechanical migration, so its own
run), run B the new tests. Run A first, since run B's copy tests import
`team_support.git_repo`.

- **Unit, `tests/team/unit/`** (core, no `tq` import):
  - FT-J, the marker, in `test_records.py` beside the `read_estimates` tests: two markers
    give the rows after the last; a marker as the last row gives `[]`; no marker gives every
    row; a marker with odd cells is still a marker; `append_boundary` puts the row after the
    table's last row and before any text below it, its output reads back as `[]`, and it
    raises `ValueError` for a text with no table.
  - H1's test in `test_kpis.py`, `test_analysis.py` and `test_team_charts.py` as fits: the KPI
    windows, the analysis functions and the charts on an empty list.
  - D3's samples of `key_table` in `test_repo_map.py`.
  - FT-I in `test_copy_core.py` (a sample repository in `tmp_path` built with `git()`): the
    refusals, each by `main(argv)` with its exact line and exit 2; `--force`; an untracked
    file and a `__pycache__` file not copied; the dirty-core warning; a map without `team
    core`; the skeleton functions' outputs. Plus one subprocess test that the file runs as a
    command (`.claude/rules/testing.md`: a command's tests run it once as a command).
- **Shared:** FT-H in `tests/shared/unit/test_copy_core_shared.py`, a real copy of this
  repository into `tmp_path` as ADR-41 lists it.
- **Records:** in `tests/records/unit/test_team_docs.py`, `change-lifecycle` names
  `team-adoption`.
- Existing tests already check the new skill's frontmatter, that it is used and that core
  files name no project fact; FT-D and the term check cover the three new modules with no
  change.
- Behavior and end-to-end: none; `tq` does not change.
- Gates: ruff (`--no-cache`), mypy strict, 100% branch coverage of `src/` and `scripts/`
  (every branch of the three new modules and of `append_boundary` is tested), traceability,
  `openspec validate --all --strict`.
- Package tree: `src/` unchanged; `STRUCTURE.md` gains the sub-entries of D6. Abstractions:
  `core_copy` and `skeletons` each have one caller (`copy_core.py`) but the split keeps each
  module within QS-03's 200 lines (ADR-41 options, RK-19).

## Estimate

Size: large. Estimate: $25-50, 110-220 min from G1 to G2. Comparables: add-subject-matter-expert
$19.04 (large, 24 min), move-team-scripts $30.84 (67 min), add-skill-authoring-skill $12.51.
Drivers counted: 3 new core modules, 1 reader change, a helper move, one new skill with evals
and a dry run, 5 ADR amendment lines.

## Risks

- This change: the core tests now drive git in `tmp_path` under parallel workers. Likelihood
  low, impact low. Mitigation: the moved helper (D4).
- This change: `--force` scope, asked at G1 (RK-45, proposed by the architect).
- RK-46 (proposed): a copy runs without the map, profile and term checks until its own
  harness exists.
- H1 until its test passes. Likelihood low, impact medium.
- RK-38 closes at archive by ADR-41.
