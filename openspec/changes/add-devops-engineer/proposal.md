# Proposal

## Why

The team has no role for the build, packaging, install and environment work: the
dependencies and the lock file, the installed `tq`, the gate and workflow scripts, and the
trouble a hung or slow run causes. The Lead does that work today on its own model, and the
software engineer writes the scripts beside the product (B-106, the user, 2026-12-01). The
user's interview (design, Interview) settled the role: a third maker with its own write
lane, on sonnet / medium, that builds task groups in its lane and is on call for
environment trouble.

The code reviewer also reads far more than the diff it reviews (B-90): at build-notifier
its two runs averaged $1.21, over the $1.20 a run that brings B-90 back, and single runs
reached $1.62 and $1.93. This change edits the agent files under one prompt audit, so it
takes B-90 along (the grooming of 2026-12-02).

## What Changes

- **Three lanes, split by product and tooling** (amends ADR-19):
  - the test engineer: `tests/` (unchanged);
  - the software engineer: `src/tq/` only (it loses `scripts/`);
  - the new devops engineer: `scripts/` except the guard scripts, plus `pyproject.toml`
    and `uv.lock`.
  - The Lead keeps the guard scripts (`claude_guard`, `guard_makers`, `guard_moves`,
    `guard_search`, `guard_shell` and the new `guard_ops`), the project settings, docs,
    agent and skill files.
- **The check scripts move into the devops lane and are watched at G2**: `run_gates`,
  `check_traceability`, `lane_fingerprint` and the `flow` scripts. The acceptance report
  lists every maker edit to them, and to `pyproject.toml`, which holds the gates'
  configuration.
- **The devops engineer's shell** allows what the other makers' shell allows (the gates
  with their reading options, read-only git, one read-only search, moves and ruff's fixes
  in its lane), and also `uv sync`, `uv lock`, `uv add --dev` and `uv remove --dev` (never
  a runtime dependency, ADR-01), `uv tool install --reinstall .`, and `ps`. It never runs
  `tq` itself.
- **New hook modes** `ops-write` and `ops-bash` in the maker guard, and an `ops` lane in
  the lane fingerprint (it does not guard the virtual environment's start-up files, which
  `uv sync` may change).
- **The workflow tasks** `red` and `green` take `--lane code|ops` (default `code`), so the
  Lead saves and checks the devops engineer's lane as it does the software engineer's.
- **A devops run cannot check itself unseen** (the architect's draft):
  - `save ops` records the hashes of the check scripts, `pyproject.toml` and `uv.lock`.
    After the run, the Lead checks them with `sha256sum -c`, which no maker can edit,
    and reads the diff of any changed one before it trusts the green report.
  - `check ops` reports changes to the virtual environment's start-up files on a line of
    their own.
  - Fitness tests check that the product declares no runtime dependency, and that the
    guard scripts import only the standard library and each other.
  - The devops engineer reinstalls your `tq` only when the Lead's brief allows it, on a
    tree that passed the gates or for an install diagnosis.
- **A devops engineer agent** (`.claude/agents/devops-engineer.md`) with two modes: a BUILD
  task group in its lane (red tests to green, test-first, like the software engineer), and
  on call, when the Lead calls it in for environment trouble (a gate that hangs or fails
  for no code reason, a broken sync or install, a slow step to measure). On call, it finds
  the cause and reports it. It fixes a file only from red tests, and it may run a sync or
  a reinstall.
- **A skill** `build-and-environment`: dependency and lock hygiene, a reproducible
  environment, installing the product command, reliable scripts (timeouts, exit statuses,
  one line per step, failing safe), and how to diagnose a hung or slow run.
- **The team records**: the roster (role, skills, RASI, the tier row, the guardrails), the
  profile (lanes, guard and check scripts, watched paths, workflow task options, a Build
  and environment section), the lifecycle skill (who builds a group, the `--lane` option,
  the light lane, auto-fixes by lane, calling the devops engineer in), the software
  engineer's file (its lane is the source only), the `deliver` command, `tdd-red-green`
  and `effort-estimation` where they name the lanes, `STRUCTURE.md`.
- **The code reviewer reads less** (B-90). A measurement of its 10 latest runs found
  what it reads besides the diff: the change's design whole, earlier fix diffs its brief
  did not name, every delta spec whole, and broad searches. Its agent file, the
  `diff-first-reading` skill and the lifecycle's brief now limit each of these (design,
  D8). The next change's reviews measure the effect.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The devops engineer and the reviewer's reading are team tooling. `tq` and its specs
do not change.

## Impact

- Backlog: B-106, B-90
- Decision: ADR-31 (drafted by `/architect decide`, written `proposed`), a third maker
  lane. It amends ADR-19 (two makers, the Lead's guard and gate scripts) and ADR-23 rule
  3 (the flow script was a guard script). It cites ADR-17 (core and adapter), ADR-01
  (standard library only at run time) and ADR-06 (migrations only add, for the
  reinstall's limit).
- Risks: RK-26 (a devops run edits the scripts that check it), RK-27 (an environment
  start-up file changes unseen), RK-28 (a reinstall puts an unaccepted build in the
  user's hands), the architect's drafts, to the register at G2.
- Related, not completed: B-94 and B-84 (fix-red-and-guard-commands, next in the light
  lane, edit `flow_red.py` and the maker guard: after this change, `flow_red.py` is the
  devops engineer's, and the guard stays the Lead's); B-98 (split-test-sets, wave 8, edits
  `flow_steps.py`, now in the devops lane); B-118 (shorten-lock-waits).
- Tests (test engineer): `tests/unit/test_guard_makers.py`, `tests/unit/test_maker_lanes.py`,
  `tests/unit/test_claude_guard.py`, `tests/unit/test_lane_fingerprint.py`,
  `tests/unit/test_flow.py`, `tests/unit/test_team_docs.py`,
  `tests/unit/test_team_profile.py`, `tests/unit/test_architecture_rules.py`, and new
  `tests/unit/test_guard_ops.py` and `tests/unit/test_lane_ops.py`.
- Lead (the guard and gate scripts are outside both current makers' lanes during this
  change, and the devops engineer cannot start before a new session, L-37):
  `scripts/guard_makers.py`, new `scripts/guard_ops.py`, `scripts/claude_guard.py` (its
  docstring), `scripts/lane_fingerprint.py`, new `scripts/lane_ops.py`, `scripts/flow.py`,
  new `scripts/flow_qa.py`;
  `.claude/agents/devops-engineer.md` (new), `.claude/agents/software-engineer.md`,
  `.claude/agents/code-reviewer.md`, `.claude/skills/diff-first-reading/SKILL.md` (the spec
  reviewer reads it too, so VERIFY runs `/spec-review calibrate`, L-35),
  new `.claude/skills/build-and-environment/SKILL.md`,
  `.claude/skills/change-lifecycle/SKILL.md`, `.claude/skills/tdd-red-green/SKILL.md`,
  `.claude/skills/effort-estimation/SKILL.md`, `.claude/commands/deliver.md`;
  `docs/team/roster.md`, `docs/team/profile.md`, `STRUCTURE.md`, ADR-31 and the decision
  index, ADR-19's and ADR-23's amendment notes, `docs/architecture/risks.md`, `BACKLOG.md`, `PLAN.md`.
- Not changed: the product, its specs, `.claude/settings.json`, the test engineer's lane.

## Assumptions

- The devops engineer's first run comes in a later session: an agent defined during a
  session is not loaded, and a maker with hooks has no stand-in (L-37). This change needs
  no run of it. G2 says so.
- The test engineer's and the QA engineer's lanes do not change.
- `uv sync` and `uv add --dev` may rewrite start-up files under `.venv/` (a dependency's
  `.pth`). The ops lane owns the environment, so its fingerprint does not guard them; the
  other two lanes still do.
- The lanes catch accidents, not intent (ADR-19). The devops engineer may edit the scripts
  that check its own runs, as the user chose. The G2 watched-paths list and the code review
  are the check on those edits.
- B-90's fix is limited to the code reviewer's agent file, `diff-first-reading` and the
  lifecycle's code-review brief. The review diff is not changed: it already holds hunks
  with 3 lines of context, and new files appear whole, as they must.
