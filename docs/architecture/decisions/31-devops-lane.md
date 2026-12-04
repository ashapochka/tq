# ADR-31 A third maker, the devops engineer, writes the tooling lane; the Lead keeps the guard scripts
- status: accepted
- date: 2026-12-02
- origin: add-devops-engineer

## Context

- **The question.** Who writes the build, the dependencies, the install, and the gate and
  workflow scripts? And how does the Lead's other-lane check (ADR-19 rule 4) cover a maker
  that owns the scripts which perform that check?
- **What forces it now.** The Lead does this work today on its own model, and the software
  engineer writes the scripts beside the product (B-106). The Lead's session is most of a
  change's cost (ADR-15, ADR-19 Options).
- **Today's lanes** (ADR-19 rule 1, `scripts/guard_makers.py`):
  - The test engineer writes `tests/`.
  - The software engineer writes `src/tq/` and `scripts/`, except the eleven
    `PROTECTED_SCRIPTS`. Those are the guard scripts plus the check scripts `run_gates`,
    `check_traceability`, `lane_fingerprint` and the three `flow` scripts.
  - The flow script is protected so that "the software engineer cannot edit the sequence
    that checks its own lane" (ADR-23 rule 3).
- **The check runs the scripts it trusts.** `flow.py green` runs
  `scripts/lane_fingerprint.py check` and `scripts/run_gates.py` from the working tree.
  The fingerprint imports its roots from the guard.
- **The guards do not run in the project's environment.** Every maker hook runs
  `python3 "${CLAUDE_PROJECT_DIR}/scripts/claude_guard.py" <mode>`. The guard scripts
  import only the standard library and each other.
- **The gates' settings live in `pyproject.toml`**: pytest, coverage (`fail_under = 100`,
  pinned by `tests/shared/unit/test_coverage_gate.py`), mypy and ruff. No test checks that
  `[project].dependencies` stays empty (ADR-01): `architecture_candidates.py` only flags
  a change to it.
- **Where `tq` gets installed.** The e2e tests and the QA runner install it into
  throwaway tool folders (`tests/product/e2e/conftest.py`, ADR-28). A plain
  `uv tool install --reinstall .` therefore replaces the user's own command (README).
- **Scripts are held to 200 lines.** `guard_makers.py` and `flow.py` are at 199.
- **The givens, settled by the user in the PROPOSE interview of 2026-12-02** (the change's
  design, Interview):
  - a maker with its own write lane, not an advisory checker;
  - sonnet / medium, never above sonnet;
  - lanes split by product against tooling;
  - the Lead keeps the guard scripts and `.claude/settings.json`;
  - the check scripts go in the devops lane and are watched at G2;
  - its shell adds `uv sync`, `uv lock`, `uv add --dev`, `uv remove --dev`,
    `uv tool install --reinstall .` and `ps`.
- **Drivers served:**
  - QS-09 and QS-10, the team's turnaround: tooling work moves off the Lead's model.
  - QS-13: a hung or slow run gets an on-call diagnosis.
  - QS-05: an environment synced from the lock.
  - Two constraints the lanes protect (ADR-19): the runtime uses the standard library
    only (ADR-01), and the specs define behavior while code and tests follow them.
  - Rule 7 touches the real-database safety rule (`CLAUDE.md`).

## Decision

1. **Three makers, one lane each** (amends ADR-19 rule 1):

   | Lane | Maker | Writes |
   |---|---|---|
   | `test` | test engineer | under `tests/` (unchanged) |
   | `code` | software engineer | under `src/tq/` only |
   | `ops` | devops engineer | under `scripts/` except the guard scripts; `pyproject.toml`; `uv.lock` |

   - Moves, deletes and ruff's writes stay inside the lane. For the ops lane, that means
     under `scripts/` only.
   - The *guard scripts* are `PROTECTED_SCRIPTS`: `claude_guard`, `guard_makers`,
     `guard_moves`, `guard_search`, `guard_shell` and `guard_ops`. No maker writes them.
   - The Lead keeps the guard scripts, `.claude/settings.json`, docs, agent and skill
     files, and every spec edit. The devops engineer may propose a guard or settings edit
     in its report. The Lead changes settings only at the user's request.
   - The *check scripts* (`run_gates`, `check_traceability`, `lane_fingerprint`, `flow`,
     `flow_steps`, `flow_red`, `flow_qa`, `lane_ops`) are in the ops lane. They are listed in the
     profile's watched paths, and so is `pyproject.toml`.
2. **Enforcement** (amends ADR-19 rule 2):
   - The hook modes `ops-write` and `ops-bash` join the four maker modes.
   - `ops-bash` allows what `code-bash` allows, on the ops lane.
   - It also allows the given commands, each with an allow-list of options: `uv sync`,
     `uv lock`, `uv add --dev`, `uv remove --dev` (the `--dev` is required),
     `uv tool install --reinstall .` and `ps`.
   - A package word is a name with an optional version, never a path or a URL.
   - No maker mode runs `tq`.
   - The roots stay in the guard, not the profile (ADR-17).
3. **No runtime dependency, by test** (ADR-01): `ops-write` may edit `pyproject.toml`
   directly, so a fitness test asserts that it declares no runtime or optional
   dependency.
4. **The guards stay out of the ops lane's reach:**
   - The guard scripts import only the standard library and other guard scripts.
   - The maker hooks run them with `python3`, not through the project's environment.
   - A fitness test checks both.
5. **The Lead's other-lane check for the ops lane** (amends ADR-19 rule 4):
   - The workflow tasks `red` and `green` take `--lane code|ops`, with `code` as the
     default. The Lead saves and checks the devops engineer's lane as it does the
     software engineer's.
   - The ops lane's fingerprint guards everything outside `scripts/`, `pyproject.toml`
     and `uv.lock`, plus the guard scripts.
   - **The check-inputs sums.** `save ops` also writes `checks.sums`: the sha256 of every
     check script, `pyproject.toml` and `uv.lock`. After the devops run, and before it
     trusts `green --lane ops`, the Lead runs `sha256sum -c` on that file. It reads the
     diff of any changed file before it trusts the green report, whether or not the task
     group named the file.
6. **The ops lane does not guard `.venv/` start-up files**, which `uv sync` and
   `uv add --dev` may write.
   - `check ops` lists their changes on a line of their own, without failing.
   - The Lead matches each change with a sync or dependency change the run reported, and
     restores or escalates one it cannot explain.
   - The other two lanes still guard these files.
7. **The user's installed command.**
   - The devops engineer runs `uv tool install --reinstall .` only when the Lead's brief
     allows it, in BUILD or on call, and it reports each run.
   - The Lead allows it only on a tree that passed the gates, or for an install
     diagnosis, and names it in the acceptance report.
   - The reason: the user's next `tq` may upgrade the real database's schema, and
     migrations only add (ADR-06).
8. **ADR-23 rule 3** (amended): the workflow scripts are check scripts in the ops lane,
   watched at G2. The software engineer still cannot edit them, because the code lane's
   fingerprint covers all of `scripts/`.
9. **The rest of ADR-19 holds for three makers:**
   - A task group's `Code:` lies in one maker's lane, and the group's maker is the one of
     that lane (rules 5 and 6).
   - A pure code fix after VERIFY goes to the maker of its lane (rule 7).
   - Every maker is `kind: maker` on sonnet, never above (rule 8).
   - The test engineer and the QA engineer are unchanged.

Out of reach:

- The hooks and the fingerprint catch accidents, not intent (ADR-12, ADR-19). A devops
  engineer may edit the scripts that check its own run. Rule 5, the tests of those
  scripts in the test lane, the code review and G2 answer that, not a lock.
- This record does not decide which technology a script uses, and changes no product
  behavior.

## Options considered

| Option | Why not |
|---|---|
| Keep the current choice: two makers; the Lead does build, dependency and environment work; the software engineer writes the scripts that are not check scripts | The tooling work stays on the Lead's model, the larger share of a change's cost (ADR-15, B-106) |
| A devops checker that advises, with no lane | The user rejected it (Interview, 1): a checker does not make, and the work to move is making |
| A devops lane in which the check scripts stay protected (ADR-19 and ADR-23 as written) | No maker would check its own run, but every check-script change would still go to the Lead, and that is much of the work this record moves. The user chose the check scripts in the lane, watched at G2 (Interview, 7) |
| The devops engineer may also write the guard scripts and settings | A maker would write the rules that fence it. The user rejected it (Interview, 6) |
| Self-check covered by G2 and the code review only | It depends on the task group naming the script. An unnamed edit to a check script or to the gate settings would run as the check of its own run. Rule 5's sums cost one `sha256sum -c` per ops run and need no maker's cooperation |
| Run the ops lane's check from a copy of the check scripts saved before the run | It catches the same edits as rule 5, but adds a second copy of the scripts to keep in step and a new way to run them. Rule 5 detects the change, and the Lead decides |
| Guard `.venv/` start-up files in the ops lane too | Every legitimate `uv sync` or `uv add --dev` would void the run that was meant to make it |
| Leave `.venv/` start-up changes unreported in the ops lane | A planted start-up file would become the baseline of every later save, for every lane, unseen (the ADR-19 blind spot, B-38) |
| Supersede ADR-19 with a three-lane record | ADR-19's handoff loop, red rules, reruns and read limits are unchanged. Amendment notes keep one home for them, as ADR-30 did for ADR-20 |

## Consequences

- **Easier:**
  - Build, dependency, install and script work leaves the Lead's model.
  - A hung or failing gate gets an on-call diagnosis with evidence (QS-13).
  - The software engineer's lane shrinks to the product, so a code-lane fingerprint now
    guards all of `scripts/`.
- **Harder:**
  - A task group that changes source and a script needs two makers. PROPOSE splits it by
    lane, and its estimate counts one more maker run (QS-09, QS-10).
  - No devops engineer runs until the first session after this change (L-37). The Lead
    builds this change's guard and check scripts.
  - The Lead runs one more command per ops run (rule 5).
- **Trade-offs accepted:**
  - Turnaround (QS-09, QS-10) over the stronger form of ADR-19 rule 4. The check scripts
    are now edited by the maker they check, so an edit that weakens a check is detected
    (rule 5, the tests, G2), not prevented (RK-26).
  - A working `uv sync` over guarding start-up files in the ops lane (rule 6, RK-27).
- **Changed with this record:**
  - scripts: `scripts/guard_makers.py`, new `scripts/guard_ops.py`,
    `scripts/claude_guard.py` (docstring), `scripts/lane_fingerprint.py` (the ops lane),
    new `scripts/lane_ops.py` (the check-inputs sums and the environment line),
    `scripts/flow.py` and new `scripts/flow_qa.py`;
  - the agents `devops-engineer` (new) and `software-engineer`;
  - the skill `build-and-environment` (new). It says that a lock or packaging change is
    checked against the risk register's review triggers (RK-04, RK-05, RK-07, RK-17);
  - the lifecycle, `tdd-red-green`, `effort-estimation` and `deliver`;
  - the roster;
  - the profile: paths, scripts, the lanes sentence, a Build and environment section;
  - `STRUCTURE.md`.
- **Fitness tests:**
  - `test_architecture_rules.py`: no runtime dependency (rule 3).
  - `test_maker_lanes.py`: the lanes equal the profile; the guard list equals
    `PROTECTED_SCRIPTS`; every check script and `pyproject.toml` is watched; the guard
    scripts' imports and the hooks' interpreter (rule 4).
  - `test_lane_fingerprint.py`: the ops lane, `checks.sums` and the environment line
    (rules 5 and 6).
  - `test_guard_ops.py` and `test_guard_makers.py`: the modes and commands (rule 2).
- **Notes in older records:** ADR-19's Consequences say that rules 1, 2, 4, 7 and 8 are
  amended by this record. ADR-23's Consequences say that rule 3 is amended by it.
- **2026-12-03 (delegate-lead-drafting, ADR-34):** rules 1 and 2 are amended by ADR-34: a
  fourth maker, the drafter, and its two guard modes. The makers' fingerprints (rules 5
  and 6) are unchanged and keep guarding the draft lane.
- **Deferred:** none. If rule 5 finds an unnamed check-script edit in a run, the next retro
  weighs returning the check scripts to the Lead (the third option above).
