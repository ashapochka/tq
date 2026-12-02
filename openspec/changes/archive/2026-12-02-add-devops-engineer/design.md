# Design

## Interview

The PROPOSE interview, 2026-12-02, three rounds (the user's answers):

1. **Form:** a maker with its own write lane. Not an advisory checker, and not a checker
   now with a lane later.
2. **What it owns:** build and dependencies; install and environment; the gate and
   workflow scripts; Claude Code configuration. It only advises on the configuration,
   which stays the Lead's (answer 6).
3. **When it runs:** in BUILD, it turns red tests green for task groups on its paths. On
   call, it diagnoses and fixes environment trouble in its lane. The code reviewer reviews
   its diff at VERIFY. It is not a reviewer itself: a maker does not check.
4. **Tier:** sonnet / medium, like the software engineer. As a maker, it never runs above
   sonnet.
5. **Lane split:** product against tooling. The software engineer: `src/tq/` only. The
   devops engineer: all of `scripts/` except the guards, plus `pyproject.toml` and
   `uv.lock`.
6. **Guards:** the Lead keeps the guard scripts and `.claude/settings.json`. No maker
   writes the rules that guard it. The devops engineer may propose a guard or settings
   edit in its report. The Lead makes it, and changes settings only at the user's request
   (as today).
7. **Check scripts** (`lane_fingerprint`, the `flow` scripts, `run_gates`,
   `check_traceability`): in the devops lane, and listed at G2 as watched paths. The lanes
   catch accidents, not intent (ADR-19).
8. **Shell beyond the other makers':** sync and dev dependencies (`uv sync`, `uv lock`,
   `uv add --dev`, `uv remove --dev`); reinstall the installed `tq`; inspect processes
   (`ps`). Not the spec validation, which stays the Lead's.

At G1 (2026-12-02) the user answered "apply with your recommendations". They keep the
reinstall with ADR-31 rule 7's limit (only on the brief's allowance, on a tree that passed
the gates or for an install diagnosis, named at G2). They also keep the architect's
check-inputs sums.

## Context

- ADR-19 set two makers. The software engineer writes `src/tq/` and `scripts/` except the
  guard and gate scripts. The Lead keeps those, the configuration and the docs. The
  maker guard (`scripts/guard_makers.py`, 199 lines) holds the roots in code, not in the
  profile (ADR-17). A test checks that they equal the profile's paths
  (`tests/unit/test_maker_lanes.py`).
- The lane fingerprint (`scripts/lane_fingerprint.py`) knows two lanes, `test` and `code`.
  The workflow tasks (`scripts/flow.py`, 199 lines) save and check `code` by name in `red`
  and `green`.
- Scripts are held to 200 lines (`tests/unit/test_architecture.py`, `MAX_MODULE_LINES`).
  Two of the files to change are at 199 lines, so each needs a split.
- An agent defined in a session is not loaded until the next one, and a maker with hooks
  has no stand-in (L-37). This change builds the devops engineer but does not run it. The
  Lead builds the guard and gate scripts, and the test engineer writes their tests.

## Decisions

### D1 The lanes (amends ADR-19; ADR-31)

| Lane | Maker | Writes | Moves, deletes, ruff writes |
|---|---|---|---|
| `test` | test engineer | under `tests/` | under `tests/` |
| `code` | software engineer | under `src/tq/` | under `src/tq/` |
| `ops` | devops engineer | under `scripts/` except the guard scripts; `pyproject.toml`; `uv.lock` | under `scripts/` except the guard scripts |

- **Guard scripts** (no maker writes them; the Lead's): `scripts/claude_guard.py`,
  `scripts/guard_makers.py`, `scripts/guard_moves.py`, `scripts/guard_search.py`,
  `scripts/guard_shell.py`, `scripts/guard_ops.py`. In this order, they are
  `guard_makers.PROTECTED_SCRIPTS`.
- **Check scripts** (in the ops lane, and watched at G2): `scripts/check_traceability.py`,
  `scripts/run_gates.py`, `scripts/lane_fingerprint.py`, `scripts/flow.py`,
  `scripts/flow_steps.py`, `scripts/flow_red.py`, `scripts/flow_qa.py`, `scripts/lane_ops.py`.
- Constants in `scripts/guard_makers.py`: `TEST_ROOTS = ("tests",)`,
  `CODE_ROOTS = ("src/tq",)`, `OPS_ROOTS = ("scripts",)`,
  `OPS_FILES = ("pyproject.toml", "uv.lock")`, and `PROTECTED_SCRIPTS` as above.
- `MAKER_MODES = ("test-write", "code-write", "ops-write", "test-bash", "code-bash",
  "ops-bash")`.
- `ops-write` allows a file path whose real path is inside `scripts/` (not the folder
  itself, not a guard script, and not shadowing a standard-library module, as today),
  or equal to `<project>/pyproject.toml` or `<project>/uv.lock`.
- `code-write` allows a file under `src/tq/` only.
- The standard-library shadow check stays as it is. It applies to paths under `scripts/`,
  so `code-write` no longer meets it.

### D2 The devops engineer's shell (`scripts/guard_ops.py`, new guard script)

`ops-bash` allows everything `code-bash` allows, with the lane `OPS_ROOTS` and the guard
scripts protected: the gates with their reading options, the gate command with no
options, read-only git, one read-only search, `git mv`, `git rm` and `rm` inside the lane,
and ruff's fixes and formatting on paths inside the lane. It also allows these commands,
each as one plain command without shell operators. Any other option is denied, as in the
other modes:

| Command | Options allowed | Other words |
|---|---|---|
| `uv sync` | `--frozen`, `--locked`, `-q`, `--quiet` | none |
| `uv lock` | `--check`, `--locked`, `--upgrade-package`, `-q`, `--quiet` | allowed (package names) |
| `uv add` | `--dev` (required), `-q`, `--quiet` | at least one (package names) |
| `uv remove` | `--dev` (required), `-q`, `--quiet` | at least one (package names) |
| `uv tool install --reinstall .` | exactly these words | none |
| `ps` | any | any |

- A package word is a name with an optional version, never a path or a URL. It must match
  `guard_ops.PACKAGE = r"[A-Za-z0-9][A-Za-z0-9._-]*([<>=!~]=?[0-9][A-Za-z0-9.*+]*)?"`
  whole (`re.fullmatch`). This applies to `uv lock`'s, `uv add`'s and `uv remove`'s
  words (the architect, in passing).
- `uv add` without `--dev` is denied: the product has no runtime dependency (ADR-01).
  `ops-write` may still edit `pyproject.toml` directly, so D9 adds a fitness test.
- The devops engineer never runs `tq`: no mode allows it.

Signature: `guard_ops.ops_command_allowed(words: list[str]) -> bool`. It says whether
`words` is one of the devops engineer's own commands above, with only its allowed options.
The caller has already refused shell operators and split the command.

Constant: `guard_ops.OPS_COMMANDS`, the text the deny reason quotes:

```
uv sync (--frozen, --locked, -q), uv lock (--check, --locked, --upgrade-package, -q), uv add --dev or uv remove --dev with package names (-q), uv tool install --reinstall ., or ps
```

The deny reasons, exactly (`guard_makers.REASONS`; `_BASH` and `_PLAIN` as today):

- `code-write`: `The software engineer may only write files under src/tq/, never tests, scripts, specs, configuration or build files.`
- `ops-write`: `The devops engineer may only write files under scripts/, pyproject.toml and uv.lock, never the guard scripts, tests, source, specs or other configuration.`
- `code-bash`: `f"The software engineer {_BASH}src/tq/{_PLAIN}"`
- `ops-bash`: `f"The devops engineer {_BASH}scripts/ (never the guard scripts); {OPS_COMMANDS}{_PLAIN}"`
- `test-write` and `test-bash`: unchanged.

`claude_guard.decide` routes every name in `MAKER_MODES` already. Its module docstring
names the new modes.

### D3 The lane fingerprint (`scripts/lane_fingerprint.py`)

- `LANES` gains `"ops"`. Each lane is (roots, protected, guard start-up files):
  - `"test": (TEST_ROOTS, (), True)`
  - `"code": (CODE_ROOTS, (), True)`, which now guards all of `scripts/`
  - `"ops": (OPS_ROOTS + OPS_FILES, PROTECTED_SCRIPTS, False)`
- A root may be a file: git's exclusion `:!pyproject.toml` leaves it out the same way.
- The ops lane does not guard `.venv/` start-up files. `uv sync` and `uv add --dev` may
  write a dependency's `.pth`, and the environment is the ops lane's. The other two lanes
  still guard them.
- The command line: `save|check|restore test|code|ops <dir>`. The usage line in the
  docstring changes with it, and so does "only the Lead edits it": the file is now in the
  devops lane, watched at G2.
- Signature unchanged: `guarded_paths(lane: str, project: Path) -> list[str]`.
- **The check-inputs sums** (ADR-31 rule 5, the architect's F-02). `save ops` also writes
  `<dir>/checks.sums` in the `sha256sum` format, one line per file of
  `lane_ops.CHECK_INPUTS`, in that order. These are the eight check scripts of D1, then `pyproject.toml` and `uv.lock`. It prints a
  second line: `saved 10 check inputs in <dir>/checks.sums`. After the devops run, and
  before it trusts `green --lane ops`, the Lead runs `sha256sum -c --quiet
  <dir>/checks.sums` itself. That is coreutils, which no maker edits. For each failed line
  it reads `git diff -- <file>` before trusting the green report, whatever the group's
  `Code:` says.
- **The environment line** (ADR-31 rule 6, the architect's F-06). `save ops` also writes
  `<dir>/environment.sums`, the sha256 of each `.venv` start-up file. When those files
  differ, `check ops` and `restore ops` print, after their own lines and with their exit
  status unchanged:

  ```
  environment changed (not guarded in the ops lane):
    modified  .venv/lib/python3.12/site-packages/example.pth
  ```

  The kinds and the indentation are those of the `CHANGED outside` list. `restore` does
  not touch these files. The Lead matches each line with a sync or dependency change the
  run reported, and restores or escalates the rest by hand.
- **To stay within 200 lines**, the ops lane's extras live in a new check script,
  `scripts/lane_ops.py`:
  - `CHECK_INPUTS: tuple[str, ...]`;
  - `start_up_paths(project: Path) -> list[str]` (moved out of `guarded_paths`; the test
    and code lanes still add these paths);
  - `save_extras(project: Path, folder: Path) -> list[str]`, which writes both sums files
    and returns its printed lines;
  - `environment_lines(project: Path, folder: Path) -> list[str]`, the lines above, or
    `[]` when nothing changed or the folder holds no `environment.sums`.

### D4 The workflow tasks (`scripts/flow.py`, new `scripts/flow_qa.py`)

- `red TEST-FP-DIR MAKER-FP-DIR [--lane code|ops] [--passing ID]... ID...` checks the test
  lane, runs the red tests, and saves the lane named by `--lane` (default `code`) in
  `MAKER-FP-DIR`.
- `green MAKER-FP-DIR [--lane code|ops] [--save-test TEST-FP-DIR]` checks that lane, runs
  the gates, and optionally saves the test lane.
- Any other `--lane` value is a usage error (argparse, exit 2).
- Step names follow the lane: `fingerprint save ops`, `fingerprint check ops`.
- Signatures: `red_steps(test_fp: str, maker_fp: str, ids: Sequence[str], passing:
  Sequence[str], lane: str = "code") -> tuple[Step, ...]`; `green_steps(maker_fp: str,
  save_test: str | None, lane: str = "code") -> tuple[Step, ...]`.
- To stay within 200 lines, the QA and fix steps move to `scripts/flow_qa.py`: `PY`,
  `GATES`, `QA_RUN`, `REVIEW_DIFF`, `GIT_STATE`, `DEFECT_CHECK`, `qa_pack(since: str) ->
  Step` (today's `_qa_pack`), `fixes_steps`, `qa_start_steps` and `qa_end_steps`, with
  unchanged signatures. `flow.py` imports them, so `flow.fixes_steps` and the others stay
  importable where the tests use them.
- The docstrings of `flow.py`, `flow_steps.py` and `flow_red.py` drop "A guard script: only
  the Lead edits it." and say instead: "A check script: in the devops engineer's lane,
  watched at G2."

### D5 The devops engineer (`.claude/agents/devops-engineer.md`, new)

Frontmatter:

```
name: devops-engineer
description: Builds and keeps the project's build, dependencies, install and environment, and its gate and workflow scripts; turns a task group's failing tests green in its lane and, on call, diagnoses environment trouble (a hung or failing gate, a broken sync or install, a slow step). A maker that writes only scripts and build files (hook-enforced); use via the change-lifecycle skill's BUILD phase or when the Lead calls it in.
tools: Read, Grep, Glob, Bash, Write, Edit
model: sonnet
effort: medium
skills: [tdd-red-green, review-checklist, findings-format, build-and-environment, work-record]
hooks: PreToolUse: Bash -> claude_guard.py ops-bash; Write|Edit -> claude_guard.py ops-write
```

The body follows the software engineer's file, section by section:

- **Prompt:** the change name (or `adhoc`), the mode (`build` or `on call`); for build, as
  the software engineer's; for on call, the symptom, what runs and since when, the Lead's
  findings so far, and whether a sync or a reinstall is allowed.
- **What you read:** as the software engineer's, plus `build-and-environment` and the
  profile's Build and environment section.
- **What you do, build:** the software engineer's four steps. Every subprocess a script
  starts has a timeout. Every exit status is the one its docstring states. One line per
  step.
- **What you do, on call:** find the cause: look at the processes (`ps`) and how long each
  has run, and the gate's log. Name the cause, the evidence and a fix, and say in which
  lane the fix goes. A fix to a file needs red tests from the test engineer first: report
  it, and do not write it. You may run `uv sync` or `uv tool install --reinstall .` when
  the brief allows it. You never stop a process: the Lead does.
- **The lane:** what the hook allows and denies (D1, D2), in the software engineer's
  style, with its table of denied commands and one that works.
- **When a test looks wrong:** as the software engineer's.
- **Report:** build, as the software engineer's (Changed files, Gates, Widened, Disputes
  and gaps). On call: **Cause**, **Evidence**, **Fix proposed** (with its lane), **Done**
  (each sync or reinstall it ran, or `none`). Both end with a work record.
- **Proposals outside the lane:** a guard, settings or docs edit is proposed under
  "Disputes and gaps" (build) or "Fix proposed" (on call). The Lead makes it.

### D6 The skill (`.claude/skills/build-and-environment/SKILL.md`, new, core)

Generic: project facts come from the profile (ADR-17). Sections:

1. **Dependencies and the lock:** declare dependencies in the package manager's file and
   add or remove them with its commands, never by hand. The lock file changes only
   through the package manager and is committed with the change. A runtime dependency
   follows the project's rule (profile: Build and environment). Keep dev dependencies to
   what a gate or test needs.
2. **A reproducible environment:** sync from the lock. A change to the gates'
   configuration (coverage floor, lint rules, type-check strictness) is a change to the
   contract: name it in the report, never loosen it to pass.
3. **Installing the product command:** reinstall it after a packaging change, from the
   command the profile names. Never run the product against the user's data (profile:
   Running safely).
4. **Reliable scripts:** every subprocess has a timeout and its failure is reported, not
   hidden. Exit statuses are stated in the docstring and kept. A step prints one summary
   line, and its full output goes to a log. No `shell=True`. A tool that checks other
   work fails safe.
5. **A hung or slow run:** list the processes (the product command, a gate's tool, a
   `sleep`), their parents and how long each has run; read the step's log. A slow gate is
   measured as the median of three runs, before and after. Report the cause and the
   evidence, and never kill: the Lead stops processes.

### D7 The team records and instructions (Lead)

- **Roster:**
  - Roles: `Devops engineer | Build, dependencies, install and environment, the gate and workflow scripts, in its lane only; on call for environment trouble | devops-engineer agent (maker)`.
  - Skills: `devops-engineer | tdd-red-green, review-checklist, findings-format, build-and-environment, work-record`.
  - RASI: a `DevOps` column. A row `Scripts, build and environment to green`: I, A, then R
    for DevOps and S for TestEng. `Code to green` gives DevOps `–`. `Triage of findings`
    and `Retro and tier changes` give it S.
  - Tiers: `devops-engineer | maker | sonnet | medium | high for a complex task group or after a red loop; never above sonnet (the user's decision at the PROPOSE of add-devops-engineer, 2026-12-02)`.
  - Guardrails: "The makers stay on sonnet" covers all three makers.
- **Profile:**
  - Paths:
    - `build files (the devops engineer's lane besides the scripts): pyproject.toml, uv.lock`.
    - The guard scripts line becomes `guard scripts (outside every maker's lane): <PROTECTED_SCRIPTS in order>`.
    - A new `check scripts (in the devops engineer's lane, watched at G2): <the eight of D1>` line.
    - The guard roles line names `scripts/guard_ops.py` for the ops-bash mode.
    - The watched paths gain the eight check scripts and `pyproject.toml`.
  - Scripts:
    - the lane fingerprint takes `test`, `code` or `ops`;
    - the workflow tasks' `red` and `green` take `--lane code|ops`.
  - A new `## Build and environment` section: the package manager `uv`; dependencies in
    `pyproject.toml`, locked in `uv.lock`; runtime dependencies: none (standard library
    only, ADR-01); dev dependencies in the `dev` group (`uv add --dev NAME`,
    `uv remove --dev NAME`); sync: `uv sync`, the first gate; install the product command
    from a checkout: `uv tool install --reinstall .`; the platform: WSL; the processes to
    look for when a run hangs: `tq`, `pytest`, `ruff`, `mypy`, `openspec`, `sleep`.
- **Lifecycle skill:**
  - BUILD's opening: three makers and their lanes; the Lead keeps the guard scripts,
    settings, docs, agent and skill files.
  - PROPOSE step 3: groups by who makes them green (software engineer, devops engineer or
    Lead). A group's `Code:` lies in one maker's lane.
  - BUILD steps 1 and 3: the group's maker by its `Code:` lane; `red` and `green` with
    `--lane ops` for the devops engineer.
  - Step 5: "the software engineer" becomes "the group's maker".
  - The light lane: the fix is made in its lane (the devops engineer for scripts and
    build files, the Lead for the guard scripts).
  - The findings policy: a pure code fix goes to the maker of its lane.
  - Starting agents, time boxes: when an overrun's or a failing gate's cause is not plain
    after the Lead's own look, call the devops engineer in (`on call`).
- **Software engineer:** the description, the lane text and the denied-commands table say
  the source only (`src/tq/`). The ruff example moves to a source path, and `Code:` means
  source files.
- **Other files:**
  - `deliver` command, `tdd-red-green`, `effort-estimation`: the lane wording.
  - `STRUCTURE.md`: the new agent, skill and scripts, and the lanes.
  - ADR-19: a note that rules 1, 2, 4, 7 and 8 are amended by ADR-31. ADR-23: a note
    that rule 3 is amended by ADR-31 (the architect's F-01).
  - The profile's lanes sentence under Paths (the architect's F-07): "The maker agents'
    write lanes (tests for the test engineer; the source for the software engineer; the
    scripts except the guard scripts, and the build files, for the devops engineer) are
    set by the guard script, not by this file (ADR-19, ADR-31)."
  - The `build-and-environment` skill says that a lock or packaging change is checked
    against the risk register's review triggers (the register names them; RK-04, RK-05,
    RK-07 and RK-17 today).
  - The devops engineer's file and the lifecycle state ADR-31 rule 7. The devops
    engineer runs `uv tool install --reinstall .` only when the brief allows it, in
    either mode. The Lead allows it only on a tree that passed the gates, or for an
    install diagnosis, and names it in the acceptance report.
  - The lifecycle's BUILD step 3: for an ops group, run `sha256sum -c --quiet
    <dir>/checks.sums` and read the environment line before `green --lane ops`.

### D9 Fitness tests (ADR-31 rules 3 and 4)

- **No runtime dependency** (`tests/unit/test_architecture_rules.py`, the architect's
  F-03). A checker in the test, `dependency_problems(text: str) -> list[str]`, reads a
  `pyproject.toml` text with `tomllib`. It reports `[project].dependencies` when that is
  not empty, and `[project].optional-dependencies` when any group in it is not empty. A
  sample with `dependencies = ["rich"]` gives a problem, and the real file gives none.
- **The guards stay out of reach** (`tests/unit/test_maker_lanes.py`, the architect's
  F-05):
  - every module that a file of `PROTECTED_SCRIPTS` imports (by `ast`, top level) is in
    `sys.stdlib_module_names` or is the stem of another protected script; a sample guard
    that imports `team_lib` is reported;
  - every maker agent's hook commands start with
    `python3 "${CLAUDE_PROJECT_DIR}/scripts/claude_guard.py"`.

### D8 The code reviewer reads less (B-90)

**Measurement** (a read-only search over the 10 latest code-review transcripts,
2026-12-02):

- The 10 runs read about 1,246k characters, with 5 to 90 messages each. A run's cost
  follows its message count, since every call re-reads the context.
- The diff: 607k (49%). Its context is git's 3 lines, not whole files; new files appear
  whole, as they must. Reruns also found and read earlier fix diffs in the scratchpad
  that their brief did not name: 17-34k each, in 3 of the 6 reruns.
- The change's design: 140k. It was read whole in 5 runs, 10-27k each, although the
  brief does not name it. One run read all 10 delta specs whole (51k).
- Searches: 132k. Repo-wide or folder-wide greps without `-l` returned 7-14k each.
- Source and tests beyond the diff: 105k, mostly line ranges, with five whole files.
- The profile was read whole in 6 runs (8-9k each). Preloaded skills: about 10.6k a run.
- `Widened to:` lines left out reads in 4 runs (design ranges, a whole diff).

**Changes:**

1. **Its agent file, "What you read first":**
   - the profile's Product and Paths sections only, not all of it;
   - the change's proposal and tasks;
   - its delta specs only where a hunk adds or changes a test or a behavior that a
     scenario names (the scenario, not the whole spec file);
   - the design only by the section a task or a hunk cites (a `D<n>` heading), never
     whole;
   - only the diff files its prompt names: never an earlier diff it finds.
2. **`diff-first-reading`** (shared with the UX reviewer, the spec reviewer, the
   solution architect and the prompt auditor):
   - a search names a folder or file and a narrow pattern; when the number of hits is
     unknown, list the files first (`-l`, or a count);
   - make the reads you already know you need in one turn, not one per turn;
   - `Widened to:` lists every read beyond the diff and the inputs, the change's design
     sections and earlier diffs included.
3. **The lifecycle's code-review brief** names the design as "sections by citation only",
   and a rerun's brief says the earlier diffs are not to be read.

**Measure:** this change's own reviews run the old text, because an agent edited in a
session keeps its old text there (L-37). The measure is therefore the next change's code
reviews: on average at most $0.80 a run, against $0.87 since 2026-11-30 and $1.21 at
build-notifier, and no read of an unnamed diff or a whole design. Retro R-08 checks it.
B-90 closes with this change. Its old trigger stays as the condition that brings it back
(above $1.20 a run on average).

### D10 The review round's fixes (VERIFY)

- **A package or extension that shadows a script** (code review F-01, major). A target
  under `scripts/` whose first part, cut at its first dot, is the stem of an existing
  `scripts/<stem>.py` is refused, unless the target is that file itself:
  `scripts/guard_makers/__init__.py`, `scripts/flow_steps/__init__.py` and
  `scripts/lane_ops.cpython-313-x86_64-linux-gnu.so` are refused; `scripts/qa_lib/x.py`
  and `scripts/guard_ops.py` are not.
  - New: `guard_moves.shadows_a_script(target: Path, project: Path) -> bool`.
  - New: `guard_moves.shadows_a_module(target: Path, project: Path) -> bool`, which is
    `shadows_standard_library` or `shadows_a_script`. It replaces the standard-library
    check in `guard_makers._inside` and `guard_moves.path_in_lane`, so `ops-write`, the
    moves and ruff's writes refuse both.
- **A check input that cannot be read at `save ops`** (code review F-02).
  - `lane_ops.save_extras` raises `OSError(f"check input {path} cannot be read")`.
    `main` turns it into `cannot save: check input uv.lock cannot be read` on standard
    error, with exit 2.
  - The Lead runs `sha256sum -c --strict --quiet`.
- **The environment lines are read inside the error handling** (code review F-05).
  - `check ops` and `restore ops` print them from `_run`, after the command's own result
    line. An unreadable `environment.sums` or `.venv` then gives `cannot read the
    environment record: <error>` on standard error, with exit 2, so the result line
    stands and only the record failed (code review rerun F-01).
  - A line of `environment.sums` without the two-space separator is skipped.
- **The check tasks load only check inputs** (code review F-06). `flow.py` imports
  `team_lib.transcripts.project_dir` inside the `report` task only. A fitness test checks
  that `flow.py`'s module-level imports are standard-library modules or stems of
  `lane_ops.CHECK_INPUTS`.
- **Tests:**
  - `OPS_COMMANDS` equals D2's text word for word (code review F-03);
  - the guard-import fitness test walks the whole tree (`ast.walk`), with a nested
    `import team_lib` sample (code review F-04);
  - `test_maker_commands.py` covers the devops engineer's table, with `ops-bash` held to
    the maker forms (prompt audit F-03).
- **Instructions:** the prompt audit's F-01 to F-11 are fixed in the lifecycle (light lane
  and on call with fingerprints and `checks.sums`; the reinstall's limit in step 3 and on
  call; a reinstall line in G2's Findings), the devops engineer's file (table rows,
  `Done` with reasons and risk triggers, the sync allowance, `ps -eo`), `review-checklist`,
  the software engineer's and the code reviewer's files, and the skill.

## Package tree

```
scripts/
  guard_makers.py      # changed: three lanes, six modes (guard, Lead)
  guard_ops.py         # new: the devops engineer's own commands (guard, Lead)
  claude_guard.py      # docstring (guard, Lead)
  lane_fingerprint.py  # changed: the ops lane (check, devops lane)
  flow.py              # changed: --lane (check, devops lane)
  flow_qa.py           # new: QA and fix steps moved out of flow.py (check, devops lane)
  lane_ops.py          # new: the ops lane's check inputs and environment line (check, devops lane)
.claude/agents/devops-engineer.md          # new
.claude/skills/build-and-environment/SKILL.md  # new
```

The scripts are tooling, outside the product's layers; `src/tq/` imports none of them.
`guard_ops` is a new module for one use (the ops mode). Without it, `guard_makers` would
pass 200 lines. `flow_qa` likewise keeps `flow` under the limit, and groups the steps that
run the QA pack.

## Signatures

- `guard_makers.maker_allows(mode: str, tool_input: dict[str, object], project: Path) -> bool` (unchanged; new modes)
- `guard_ops.ops_command_allowed(words: list[str]) -> bool`
- `guard_ops.OPS_COMMANDS: str`
- `guard_makers.OPS_ROOTS`, `OPS_FILES`, `CODE_ROOTS`, `PROTECTED_SCRIPTS`, `MAKER_MODES`, `REASONS`
- `lane_fingerprint.LANES: dict[str, tuple[tuple[str, ...], tuple[str, ...], bool]]`
- `flow.red_steps(test_fp: str, maker_fp: str, ids: Sequence[str], passing: Sequence[str], lane: str = "code") -> tuple[Step, ...]`
- `flow.green_steps(maker_fp: str, save_test: str | None, lane: str = "code") -> tuple[Step, ...]`
- `flow_qa.qa_pack(since: str) -> Step`; `flow_qa.fixes_steps`, `qa_start_steps`, `qa_end_steps` (unchanged signatures)
- `guard_ops.PACKAGE: str`
- `lane_ops.CHECK_INPUTS: tuple[str, ...]`; `lane_ops.start_up_paths(project: Path) -> list[str]`; `lane_ops.save_extras(project: Path, folder: Path) -> list[str]`; `lane_ops.environment_lines(project: Path, folder: Path) -> list[str]`

## Test strategy

- Unit only; `tq` does not change, so no behavior or end-to-end test.
- `tests/unit/test_guard_ops.py` (new): every row of D2's table, allowed and denied: an
  option outside the list, `uv add` without `--dev`, `uv add --dev` with no package,
  `uv sync` with a package word, `uv tool install` in any other form, `tq` itself, and an
  unrelated command; package words `pytest`, `pytest>=8` and `ruff==0.6.1` allowed, and
  `./pkg`, `/tmp/x`, `git+https://x/y` and `-e` denied.
- `tests/unit/test_guard_makers.py`:
  - `ops-write` inside `scripts/`, on `pyproject.toml` and `uv.lock`, on each guard script,
    on `scripts/` itself, on a stdlib-shadowing name, under `src/tq/`, `tests/`, and on
    another root file (`README.md`);
  - `code-write` refused under `scripts/`;
  - `ops-bash` with D2's commands and the shared ones (a move inside `scripts/`, a move of
    a guard script refused, ruff on `src/tq/` refused);
  - `code-bash` moves under `scripts/` refused;
  - each new reason's exact text.
- `tests/unit/test_claude_guard.py`: `decide` for `ops-write` and `ops-bash`, allow and
  deny, through the hook's JSON.
- `tests/unit/test_maker_lanes.py`:
  - the lanes equal the profile (`tests`; `source`; `scripts` and the build files);
  - the guard scripts line equals `PROTECTED_SCRIPTS`;
  - every check script is a watched path, and so is `pyproject.toml`;
  - every maker agent is fenced, the devops engineer included, with its own modes.
- `tests/unit/test_lane_fingerprint.py`: the ops lane leaves out `scripts/` (but not the
  guard scripts), `pyproject.toml` and `uv.lock`, and does not guard `.venv` start-up
  files. The code lane now guards `scripts/`. The command line takes `ops`. `save ops`
  writes `checks.sums` with exactly `CHECK_INPUTS`, in order, and its second line;
  `sha256sum -c` passes on an unchanged tree and fails for an edited check script.
  `check ops` prints the environment line for a changed, added or removed `.pth`, with
  exit 0 when nothing else changed; it prints no such line when nothing changed. The test
  and code lanes still guard the `.pth`.
- `tests/unit/test_lane_ops.py` (new, if the cases do not fit the file above):
  `CHECK_INPUTS` equals the profile's check scripts line followed by `pyproject.toml` and
  `uv.lock`; `environment_lines` with no `environment.sums` gives `[]`.
- D9's fitness tests in `tests/unit/test_architecture_rules.py` and
  `tests/unit/test_maker_lanes.py`, each with a sample that breaks it.
- `tests/unit/test_flow.py`: `red` and `green` with `--lane ops` (step names and the
  fingerprint arguments), the default `code`, an unknown lane exits 2. The moved names are
  still importable from `flow`.
- `tests/unit/test_team_docs.py`: the roster's tier table equals the agent files and the
  guardrails hold (the devops engineer, a maker on sonnet). Existing tests cover it once
  the files agree; a new test checks that the roster has the devops engineer's role,
  skills and RASI column.
- `tests/unit/test_team_profile.py`: the profile's new paths exist (existing test).
- Lint and types: ruff (`--no-cache`) and mypy strict over `scripts/`. Coverage stays at
  100% of branches of `src/` and `scripts/`. Every module is within 200 lines.

## Estimate

Drivers: 3 build groups. Two test-engineer runs: guard and fingerprint, then flow and
records. The Lead makes every group green, because the guard and check scripts are
outside the current makers' lanes. About 24 files: 3 changed and 2 new scripts, 8 test
files, 2 agent files and 1 new, 1 new skill and 3 edited, the deliver command, roster,
profile, STRUCTURE, ADR-31 with the index and ADR-19's note, risks, backlog and plan.
About 8 new public names. Reviewers: code, prompt audit (several instruction files, the
largest share), architecture review (new modules, likely triggered), no UX (no
user-visible product text), QA (the pack only, the product is unchanged). One decision
draft. B-90's measurement and edits come on top.

Comparable: add-builder-agents (5 groups, 20 files, $14.96: the first two lanes),
add-workflow-script (large, 6 groups, 30 files, $30.30), fix-red-ids-and-qa-commands
(medium, 4 groups, 23 files, $14.40), lessons-into-skills (large, $13.87, mostly
instruction files). The plan's row said medium, $13-38, 45-130 min, before the interview
chose a write lane.

The architect's findings added a check script (`lane_ops`), the sums and environment
lines, and two fitness tests: about +$3, +10 min.

Size: large. Estimate: $28-48, 80-150 min from G1 to G2.

## Risks

The architect's drafts (decide run of 2026-12-02); they go to the register at G2 if the
user accepts them:

- **RK-26 A devops run edits the scripts that check it** (low/medium). If a devops run
  changes a check script or the gate settings in `pyproject.toml`, the Lead's
  `green --lane ops` check of that run is made by the changed code. Mitigation: the
  check-inputs sums checked with `sha256sum -c` before the green report is trusted
  (ADR-31 rule 5); the check scripts' tests in the test lane at full branch coverage;
  watched at G2 and read by the code review. Review: at the first ops run whose sums
  fail for a file its group did not name, and at every retro until three changes have
  used the devops engineer.
- **RK-27 An environment start-up file changes unseen in a devops run** (low/medium).
  Mitigation: the environment line (ADR-31 rule 6); the other lanes still guard them.
  Review: the first unexplained environment line, or a uv upgrade that changes how it
  writes start-up files.
- **RK-28 A reinstall puts an unaccepted build in the user's hands** (low/high). The
  user's next `tq` may upgrade the real database's schema to one the accepted `tq`
  refuses (ADR-06). Mitigation: only on the brief's allowance, only on a tree that passed
  the gates or for an install diagnosis, named in the acceptance report (ADR-31 rule 7).
  Review: the first reinstall a brief allows before G2, or a change that raises the
  schema version.
- **This change:** the software engineer loses `scripts/`, so a task group that changes
  both source and a script needs two makers (medium/low). PROPOSE splits such a group by
  lane, and the estimate counts the extra run. It is a cost, not a register entry.
