# Tasks

Backlog items: groups 1 to 3 serve B-106; group 3's tasks 3.4 to 3.6 serve B-90. Two
test-engineer runs: run A for group 1 (5 files), run B for groups 2 and 3 (4 files). The Lead makes every group
green: the guard and check scripts are outside both current makers' lanes during this
change, and the devops engineer cannot run before a new session (L-37).

## 1. The maker guard: three lanes and the ops modes (test engineer run A, then Lead)

- [x] 1.1 Tests, as design.md D1 and D2 say.
  - Tests: `tests/unit/test_guard_ops.py` (new: every row of D2's table allowed; an
    option outside each list, `uv add` and `uv remove` without `--dev`, `uv add --dev`
    with no package, `uv sync` with a package word, `uv tool install` in any other form
    (`uv tool install .`, `--reinstall --force .`, another path), `tq` and `tq list`, and
    `curl` denied); `tests/unit/test_guard_makers.py` (`ops-write` allowed inside
    `scripts/`, in a new subfolder of it, on `pyproject.toml` and `uv.lock`; denied on
    each guard script, on `scripts/` itself, on `scripts/json.py`, under `src/tq/` and
    `tests/`, on `README.md` and `.claude/settings.json`; `code-write` denied under
    `scripts/`; `ops-bash` allows each D2 command, the gate command, a move inside
    `scripts/` and ruff's `--fix` on a script, and denies a move of a guard script, ruff
    writing `src/tq/`, `uv add` without `--dev`, and a D2 command with a pipe;
    `code-bash` denies a move under `scripts/` and ruff writing a script; the four
    reasons of D2 word for word); `tests/unit/test_claude_guard.py` (`decide` through the
    hook's JSON for `ops-write` and `ops-bash`, one allow and one deny each, the deny with
    its reason); `tests/unit/test_maker_lanes.py` (the lanes equal the profile: `tests`;
    `source`; `scripts` and the build files line as `OPS_ROOTS` and `OPS_FILES`; the
    profile's guard scripts line equals `PROTECTED_SCRIPTS` in order; every check script
    of D1 and `pyproject.toml` are watched paths; every maker agent is fenced with its own
    write and bash modes, the devops engineer's `ops-write` and `ops-bash` included;
    D9: the guard scripts import only the standard library and each other, and every
    maker hook command starts with `python3 "${CLAUDE_PROJECT_DIR}/scripts/claude_guard.py"`,
    each with a sample that breaks it; the package words of D2: `pytest`, `pytest>=8` and
    `ruff==0.6.1` allowed, `./pkg`, `/tmp/x`, `git+https://x/y` and `-e` denied, in
    `test_guard_ops.py`); `tests/unit/test_architecture_rules.py` (D9: no runtime or
    optional dependency in `pyproject.toml`, with the `dependencies = ["rich"]` sample).
  - Reuse: the helpers and fixtures already in `tests/unit/test_guard_makers.py`,
    `tests/unit/test_claude_guard.py` and `tests/unit/test_maker_lanes.py`
    (`profile_paths`, the agent frontmatter reader).
  - Design: D1, D2, D7 (Profile), D9, Signatures, Test strategy.
  - Signatures: `guard_ops.PACKAGE: str`; `guard_ops.ops_command_allowed(words: list[str]) -> bool`;
    `guard_ops.OPS_COMMANDS: str`; `guard_makers.maker_allows(mode: str, tool_input:
    dict[str, object], project: Path) -> bool`; `guard_makers.MAKER_MODES`, `TEST_ROOTS`,
    `CODE_ROOTS`, `OPS_ROOTS`, `OPS_FILES`, `PROTECTED_SCRIPTS`, `REASONS`;
    `claude_guard.decide(mode: str, payload: object, project: Path) -> Decision`.
  - Red: `test_guard_ops.py` fails on the missing module; the ops-mode tests deny where
    they expect allow (unknown mode); the lane and reason tests fail on today's values.
  - Run: `uv run pytest tests/unit/test_guard_ops.py tests/unit/test_guard_makers.py
    tests/unit/test_claude_guard.py tests/unit/test_maker_lanes.py
    tests/unit/test_architecture_rules.py -q --tb=line -rf`. The D9 tests pass on today's
    code by design (boundary guards, `--passing`): each is shown red by its sample.
- [x] 1.2 Code (Lead, `tdd-red-green`): makes 1.1 pass, except the fenced-maker test that
  needs 3.1's agent file.
  - Code: `scripts/guard_ops.py` (new), `scripts/guard_makers.py`, `scripts/claude_guard.py`
    (docstring); `docs/team/profile.md` (Paths: build files, guard scripts, check scripts,
    guard roles, watched paths).
  - Design: D1, D2, D7 (Profile).
  - Run: `uv run python scripts/run_gates.py`.

## 2. The lane fingerprint and the workflow tasks (test engineer run B, then Lead)

- [x] 2.1 Tests, as design.md D3 and D4 say.
  - Tests: `tests/unit/test_lane_fingerprint.py` (`guarded_paths("ops", ...)` leaves out
    a file under `scripts/`, `pyproject.toml` and `uv.lock`, keeps each guard script, a
    file under `src/tq/` and `tests/`, and leaves out a `.venv` `.pth`;
    `guarded_paths("code", ...)` now keeps a file under `scripts/` and still keeps the
    `.venv` `.pth`; `save`, `check` and `restore` with `ops` on the command line;
    an unknown lane exits 2; `save ops` writes `checks.sums` with exactly `CHECK_INPUTS`
    and prints `saved 10 check inputs in <dir>/checks.sums`; `sha256sum -c` passes on an
    unchanged tree and fails for an edited check script; `check ops` prints the
    environment line for a changed, added or removed `.pth` with exit 0 when nothing else
    changed, and no such line when nothing changed); `tests/unit/test_lane_ops.py` (new:
    `CHECK_INPUTS` equals the profile's check scripts line, then `pyproject.toml` and
    `uv.lock`; `environment_lines` without `environment.sums` gives `[]`);
    `tests/unit/test_flow.py` (`red` with `--lane ops` saves
    `ops` and names the step `fingerprint save ops`; `green` with `--lane ops` checks
    `ops`; both default to `code`; `--lane other` exits 2; `flow.fixes_steps`,
    `flow.qa_start_steps`, `flow.qa_end_steps` and `flow.DEFECT_CHECK` stay importable
    from `flow`, and `flow_qa.qa_pack` exists).
  - Reuse: the git-repository fixtures and the fake runner already in
    `tests/unit/test_lane_fingerprint.py` and `tests/unit/test_flow.py`.
  - Design: D3, D4, Signatures, Test strategy.
  - Signatures: `lane_ops.CHECK_INPUTS: tuple[str, ...]`; `lane_ops.start_up_paths(project:
    Path) -> list[str]`; `lane_ops.save_extras(project: Path, folder: Path) -> list[str]`;
    `lane_ops.environment_lines(project: Path, folder: Path) -> list[str]`;
    `lane_fingerprint.guarded_paths(lane: str, project: Path) -> list[str]`;
    `lane_fingerprint.main(argv: Sequence[str] | None = None) -> int`;
    `flow.red_steps(test_fp: str, maker_fp: str, ids: Sequence[str], passing:
    Sequence[str], lane: str = "code") -> tuple[Step, ...]`; `flow.green_steps(maker_fp:
    str, save_test: str | None, lane: str = "code") -> tuple[Step, ...]`;
    `flow.main(argv: Sequence[str] | None = None, runner: Runner = subprocess.run) -> int`;
    `flow_qa.qa_pack(since: str) -> Step`.
  - Red: the `ops` lane is an unknown choice (exit 2) or a missing key; `--lane` is an
    unknown option; `flow_qa` is missing.
  - Run: `uv run pytest tests/unit/test_lane_fingerprint.py tests/unit/test_lane_ops.py
    tests/unit/test_flow.py -q --tb=line -rf`.
- [x] 2.2 Code (Lead, `tdd-red-green`): makes 2.1 pass.
  - Code: `scripts/lane_fingerprint.py`, `scripts/lane_ops.py` (new), `scripts/flow.py`,
    `scripts/flow_qa.py` (new),
    the docstrings of `scripts/flow_steps.py` and `scripts/flow_red.py`;
    `docs/team/profile.md` (Scripts: the lane fingerprint's `ops`, the tasks' `--lane`).
  - Design: D3, D4, D7 (Profile).
  - Run: `uv run python scripts/run_gates.py`.

## 3. The devops engineer, the team records and the code reviewer's reading (test engineer run B, then Lead)

- [x] 3.1 Tests, as design.md D5 and D7 say.
  - Tests: `tests/unit/test_team_docs.py` (the roster's Roles table has a
    `Devops engineer` row naming `devops-engineer`; its Skills table's row equals the
    agent file's `skills:` line; the RASI table has a `DevOps` column and a
    `Scripts, build and environment to green` row with `R` under `DevOps`; the existing
    roster-and-guardrails test covers the tier row once the files agree).
  - Reuse: the roster and frontmatter readers already in `tests/unit/test_team_docs.py`.
  - Design: D5, D7 (Roster), Test strategy.
  - Signatures: none new (the tests read files).
  - Red: the roster has no such rows or column.
  - Run: `uv run pytest tests/unit/test_team_docs.py tests/unit/test_maker_lanes.py -q
    --tb=line -rf`.
- [x] 3.2 The devops engineer (Lead): `.claude/agents/devops-engineer.md` (new, D5),
  `.claude/skills/build-and-environment/SKILL.md` (new, D6); `docs/team/roster.md`
  (Roles, Skills, RASI, Tiers, Guardrails); `docs/team/profile.md` (Build and
  environment). Makes 3.1 and 1.1's fenced-maker test pass.
- [x] 3.3 The lane wording (Lead, D7): `.claude/agents/software-engineer.md`,
  `.claude/skills/change-lifecycle/SKILL.md` (BUILD, PROPOSE step 3, light lane,
  findings policy, Starting agents), `.claude/skills/tdd-red-green/SKILL.md`,
  `.claude/skills/effort-estimation/SKILL.md`, `.claude/commands/deliver.md`,
  `STRUCTURE.md`; the profile's lanes sentence; the lifecycle's ops check
  (`sha256sum -c`, the environment line) and ADR-31 rule 7 (the reinstall) in BUILD and
  in the devops engineer's file.
- [x] 3.4 The code reviewer's reading (Lead, D8, B-90): `.claude/agents/code-reviewer.md`
  ("What you read first").
- [x] 3.5 `diff-first-reading` (Lead, D8, B-90): searches with a path and a narrow pattern,
  files first when the hits are unknown; known reads in one turn; `Widened to:` lists
  every read beyond the diff and the inputs.
- [x] 3.6 The lifecycle's code-review brief (Lead, D8, B-90): design sections by citation
  only; a rerun reads only the diff it is given.
- [x] 3.7 Decisions and records (Lead): ADR-31 (written `proposed` at PROPOSE, with its
  index row); ADR-19's and ADR-23's amendment notes; RK-26 to RK-28 in the acceptance
  report as drafts until G2. Run: `uv run python scripts/run_gates.py`.

## 4. Integration checks

- [x] 4.1 The `verify` task; `code-reviewer` on the diff; `/architect review
  add-devops-engineer` if it prints a `TRIGGER`; the `prompt-auditor` on the agent,
  skill, command and team-record edits; `/spec-review calibrate` after the prompt audit's
  fixes (the spec reviewer reads `diff-first-reading`, L-35); no UX review (no
  user-visible product text); triage by the findings policy.
- [x] 4.2 `/qa add-devops-engineer`: the product is unchanged, so the QA pack only, with
  its exact results.
- [x] 4.3 The acceptance report (`acceptance.md`) with the gates, reviews, costs and the
  estimate against the actuals.
