# Acceptance: move-team-scripts

## Outcome
The team's own scripts (costs and KPIs, the notifier, the notebook runner, the notebook review) and their tests now live in two folders of their own, `scripts/team/` and `tests/team/`, that hold no fact about this project: they find the repository by the map's file name, read every location from the map's keys and the script names from the profile's Scripts labels, and their own tests cover them fully. Copying the team to another project is now a copy of these folders plus the adapter files, and fitness tests fail if a project fact creeps back in. Every command you use changed path once: `scripts/team/notify.py`, `scripts/team/agent_costs.py`, `scripts/team/run_notebooks.py`; the Notification hook already points to the new path. The product (`tq`) is untouched.

## Demo
The product is untouched, so no `tq` run: the demo shows the moved scripts and the new rules.

```
$ ls scripts/team
agent_args.py agent_costs.py agent_kpis.py notify.py notify_lib review_notebook.py run_notebooks.py team_charts.py team_lib
$ uv run python scripts/team/agent_costs.py report --change move-team-scripts | tail -1
Total 14.30 over 23 runs
$ cd scripts && uv run python -c "import gate_sets as g; ..."   # what a change selects
tests/team/unit/test_kinds.py -> team --cov=scripts/team
tests/team/fixtures/team-records/kpis.md -> team, tooling --cov=scripts
scripts/team/team_lib/kinds.py -> team, tooling --cov=scripts
$ python3 -c "import team_lib.records as r; r.repository()"     # a copy of team_lib with no map above it
ValueError: no STRUCTURE.md in /tmp/.../demo.iiWo/team_lib or any folder above it
```

The harvest in the `report` task read the real profile's Scripts labels and printed no warning.

## Gates
Last full gate (`gates-final/`, 7 of 7 steps passed):
- `uv sync`: Resolved 72 packages, Checked 66 packages.
- `uv run ruff check --no-cache`: All checks passed.
- `uv run ruff format --check --no-cache`: 908 files already formatted.
- `uv run mypy`: Success, no issues found in 151 source files.
- `uv run pytest --cov --numprocesses=auto --dist=loadfile`: 5522 passed in 50.07 s; coverage TOTAL 6885 statements, 0 missed, 1760 branches, 0 partial, 100%; "Required test coverage of 100.0% reached".
- `uv run python scripts/check_traceability.py`: Traceability OK, every checked spec scenario has a Gherkin scenario.
- `openspec validate --all --strict`: 16 passed, 0 failed (16 items); the change declares no spec-level behavior changes (`skip_specs`).

The earlier `fixes` task gate (round 1): 7 of 7, 5519 passed, coverage 100%. The QA scripted pass in the same task: 211 of 211, 0 failed, 138 s. Defect check: 0 open. Fix diff: 44 files.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | claude-opus-5-5 / high | 15 (1 major, 14 minor) | 15 | 0 | 0 | 0 |
| ux-reviewer | claude-opus-5-5 / medium | 6 (6 minor) | 6 | 0 | 0 | 0 |
| prompt-auditor (2 runs) | claude-opus-5-5 / high | 3 (1 major, 2 minor) | 3 | 0 | 0 | 0 |
| solution-architect (1 run, PROPOSE) | claude-opus-5-5 / medium | 3 (3 major) | 3 | 0 | 0 | 0 |
| devops-engineer (5 runs, build-time) | claude-sonnet-5-5 / medium | 7 (7 major: 3 findings, 4 test disputes) | 7 | 0 | 0 | 0 |
| test-engineer (10 runs, build-time) | claude-sonnet-5-5 / low | 2 (2 minor) | 2 | 0 | 0 | 0 |

Two review rounds. Round 2 (code review rerun: four new minor findings) was fixed with no third review, each proved by a mutation or a docs check. The prompt audit rerun found all three fixed and no new findings.

## Findings
Build-time (devops engineer, group 1 and group 3):
- devops group 1 F-01 (devops-engineer, major, correctness): `flow.py` loads `core_path` at module level, so it is a check input. Auto-fix, done (CHECK_INPUTS, map key, tests).
- devops group 1 F-02 (devops-engineer, major, test gap): coverage gate. Auto-fix, done; proved by a mutation of `gate_sets`.
- devops group 1 F-03 (devops-engineer, major, test gap): `run_gates`. Auto-fix, done; proved by a mutation of `gate_sets`.
- devops group 3 D-1 to D-4 (devops-engineer, major, test disputes): upheld, the tests followed D6/D7; fixed by the test engineer.
- devops group 3 (devops-engineer, accepted): `qa_run.py` needs the bootstrap (fifth entry script). ADR-39, design D2 and the proposal corrected.

Code review round 1 (code-reviewer):
- F-01 major, correctness: team helpers and fixtures select only the team area. Auto-fix (inside the change's own proposed ADR-39; the Lead updated rule 8, D4 and the testing rule; `gate_sets` by devops, the test by the test engineer).
- F-02 minor, test-weakness: FT-D blind to single-segment folder keys in a `/` chain. Auto-fix (test lane).
- F-03 minor: the warning overstates lost kinds. Auto-fix, same as UX F-03; D6 text changed.
- F-04 minor: no coverage note for team selections. Auto-fix.
- F-05 minor: ruff `src` lacks `tests/team`. Auto-fix.
- F-06 minor: `SCRIPT_LABELS` is a hand-kept copy. Auto-fix (derive it).
- F-07 minor: dead `imports_app`. Auto-fix.
- F-08 minor: line-number docstring. Auto-fix.
- F-09 minor: usage line on a broken map lacks options. Auto-fix.
- F-10 minor: stale docstring paths. Auto-fix.
- F-11 minor: "four" against five bootstrap scripts. Auto-fix, done (ADR, proposal, design).
- Seen in passing: `core_path` inserts at `sys.path[0]`. No action, by design (ADR-39 rule 2 guards shadowing; FT and guard).
- Seen in passing: "never copied" against "the one copy". Fixed, one sentence.

Code review round 2 (code-reviewer, minor only, fixed, no third review):
- CR2 F-01 minor, docs-sync: D2 and ADR-39 rule 1 (ruff `src`); task 1.3 "four". Fixed by the Lead.
- CR2 F-02 minor, test-weakness: `_runs` collected only the trailing constant run. Fixed (test engineer); proved by mutation M1 (2 failed).
- CR2 F-03 minor, simplification: dead `texts += lone`. Fixed (test engineer).
- CR2 F-04 minor, readability: `SCRIPT_LABELS` sort trick. Fixed, plain first-seen order (test engineer, then devops); design D6 updated.

UX review (ux-reviewer):
- F-01 minor: README paths. Fixed by the Lead.
- F-02 minor: README alignment. Fixed by the Lead.
- F-03 minor: D6 text (same as CR F-03). Auto-fix.
- F-04 minor: `repository()` passes the folder. Auto-fix (M5: 1 failed).
- F-05 minor: `drivers.md` path. Fixed by the Lead.
- F-06 minor: `review_diff.py` docstring. Auto-fix (devops).
- Seen in passing: harvest errors go to stdout, pre-existing. No action in this change (the stream choice predates it).
- Seen in passing: BACKLOG triggers name old paths. Auto-fix (drafter, after the maker runs): B-137 trigger, the B-129-related trigger and why, and the move-tests-into-areas trigger now name the new paths.

Prompt audit (prompt-auditor):
- F-01 major, contradiction (split helpers to `tests/support`). Auto-fix, done (rule).
- F-02 minor, ambiguous: "tooling" area. Done.
- F-03 minor: ADR rule 7 against the rule. Done.
- Seen in passing: D5 Test sets line, and ADR Consequences "four". Done.

Solution architect (1 run):
The ADR-39 draft review at PROPOSE; each a fitness gap the move would open, folded into ADR-39 rules 2 and 9 and built in this change:
- F-01 major, fitness-gap: the term check counted every profile script, core ones included, as a project term. Auto-fix: `project_terms(text, keys)` leaves out scripts under a `team core` entry (FT-E).
- F-02 major, fitness-gap: `core_files` read only `*.md` and `*.json` under a folder entry, so tagging `scripts/team/` checked no code. Auto-fix: it takes `*.py` too (FT-D, FT-E).
- F-03 major, fitness-gap: the move guard and the shadow check knew one import root. Auto-fix: both roots, modules and package folders (`guard_moves.py`, FT-B); proved by the line-76 mutation.

Test engineer (2 minor findings in the work records):
- F-01 minor, spec-doubt (group 2): D3 read literally refused a new file inside an existing core package. Auto-fix: D3 now says only the first part under a root is compared; the guard and its tests follow.
- F-01 minor, spec-doubt (round 1 fixes): "a lone constant operand of a `/`" read literally double-reported `"qa"` in `base / "qa" / "DEFECTS.md"`. Auto-fix: the Lead accepted the reading "the constant that ends a chain alone"; round 2 widened it to every run (CR2 F-02).

H3 (Lead's own check):
- `tests/team` alone left `review_notebook.py` at 0% and `notebook_rules` line 60 uncovered. Auto-fix (move the `strip_notebook` tests, add a from-import case). After the fix `tests/team` alone gives 100% of `scripts/team` except the lines only the then-red tests reached; confirmed by the final gate at 100%.
- H1 (mypy with `mypy_path`) and H2 (ruff ordering) confirmed by the devops engineer in group 1.

Mutations run by the Lead (all caught):
- `guard_moves` line 76 package branch: 4 of 6 cases fail.
- `gate_sets` (devops F-02, F-03 of group 1): both caught.
- M1 `_runs` trailing only: 2 failed (`test_structure_keys`).
- M2 `run_notebooks` literal "notebooks" folder (round 1 CR F-02's proposed mutation, predicted to survive then): 1 failed (FT-D).
- M3 team helpers select team alone (CR F-01): 2 failed (`test_gate_sets`).
- M4 drop the team coverage note (CR F-04): 1 failed (`test_run_gates`).
- M5 `repository()` starts at the file (UX F-04): 1 failed (`test_records`).

QA: no QA engineer run, because the product (`src/tq`) is untouched. The scripted pack ran in the `fixes` task: 211 of 211, 0 failed, 138 s. Defect check: 0 open.

Process findings (minor, Lead's):
- The Lead edited `design.md` (D3) inside the group 1 ops fingerprint window; the check flagged it; kept.
- The fix round's `green` failed its ops fingerprint check on test files changed by the later import-regroup test run (the ops fingerprint was saved before that run). The devops run's own window had checked clean, the test engineer's `--changed` gate passed 7 of 7, and the `fixes` task ran the full gate.
- Hook denials reported by makers: the test engineer was refused `ruff check --fix --select I --config ...`, `--cov=scripts/team`, `--cov-report=term-missing:skip-covered` and `-p no:randomly`; the devops engineer `ruff --statistics`. The Lead did not run the refused commands in their place (the regroup went through the lanes: pyproject by devops, then plain `ruff --fix` by the test engineer); the Lead measured coverage itself with its own command.
- Flaky (B-137, the kernel tests under load): `tests/team/unit/test_run_notebooks_stderr.py::test_a_stderr_output_is_named_with_its_first_line` failed once under the parallel `--changed` gate and passed alone and on rerun; the devops group 3 run saw the same for `test_run_notebooks_passing.py`. Evidence added to B-137.

Watchdog: started at the "Start next" request from the old path `scripts/notify.py` (before the move); it ran for the whole unattended stretch; the G2 notice, sent with the moved `scripts/team/notify.py`, stops it. Failed notices: none. The Notification hook's new path is checked by FT-G (every script a hook names exists); it was not fired live in this session.

Overruns: none (0 of 23 runs).

Reinstalls: none.

Records: RK-39 and RK-40 added to the risk register (status mitigating). ADR-39 stays proposed until G2.

Runs without a work record: none in the final harvest (the first harvest's two were the reruns still running).

## Maker edits to watched paths
`report` task: 59 files changed, 4405 insertions(+), 228 deletions(-) (`git diff --stat <base>`). Every edit there is a maker's:
- Build files and gate scripts (devops): `pyproject.toml` (5), `scripts/arch_lib/decisions.py` (2), `scripts/architecture_candidates.py` (1), `scripts/flow.py` (3), `scripts/gate_sets.py` (26), `scripts/lane_ops.py` (5), `scripts/qa_lib/defects.py` (44), `scripts/qa_run.py` (1), `scripts/review_diff.py` (3), `scripts/run_gates.py` (14).
- Moved into `scripts/team/` (shown as new files): `agent_args.py`, `agent_costs.py`, `agent_kpis.py`, `review_notebook.py`, `run_notebooks.py`, and 31 modules of `team_lib/` (`__init__`, `analysis`, `csvfile`, `estimates`, `harvest`, `kinds`, `kpi_lines`, `kpi_measure`, `kpi_outliers`, `kpi_records`, `kpis`, `lead_measures`, `lead_work`, `ledger`, `markdown`, `notebook_rules`, `pricing`, `records`, `repo_map`, `time_analysis`, `times`, `transcripts`, `unread`, `work`, `work_parse`, `work_report`).
- Gate tests changed (test lane): `tests/shared/unit/test_arch_docs_shared.py` (2), `test_coverage_gate.py` (19), `test_maker_lanes_shared.py` (6), `test_structure_map_shared.py` (148), `test_team_docs_shared.py` (2), `test_test_areas.py` (198), `test_test_layout.py` (22); `tests/support/map_key_checks.py` (80), `tests/support/profile_checks.py` (17); `tests/team/unit/test_repo_map.py` (151, new); `tests/tooling/unit/team/test_structure_keys.py` (109), `tests/tooling/unit/test_flow.py` (12), `test_gate_sets.py` (84), `test_guard_draft.py` (6), `test_guard_makers.py` (74), `test_notebooks.py` (6), `test_review_diff.py` (107, mostly removed), `test_run_gates.py` (16).
- New files: `scripts/team/team_lib/defect_log.py` and `scripts/core_path.py`.

Loosened tests: none. The 8 tests removed from `test_review_diff.py` all reappear in `tests/team/unit/test_review_notebook.py` (checked by name); the other deletions are file moves. Changed checks follow D6/D7 (old names, new message), each listed in Findings.

## Decisions for you
- ADR-39 (team core scripts folder), proposed: "accept" accepts it. I recommend accepting it because the build confirmed its hypotheses (H1, H2; H3 after moving the notebook-review tests) and the review rounds only sharpened it (rule 8 gains the helper and fixture row; five bootstrap scripts, not four).
- RK-39 (two import roots collide) and RK-40 (a renamed Scripts label drops a kind) are in the register as `mitigating`; nothing to decide, listed for your review.
- A maker asked me to run a command its hook refused (an import regroup with a ruff `--config` override). I did not; the same result came through the lanes (devops edited `pyproject.toml`, then the test engineer ran plain `ruff check --fix`). Nothing to decide; listed because a refusal handed to the Lead is yours to know about.
No escalated findings.

## Team cost
`report` task output (7 of 7 steps; harvest read 23 runs; one workflow agent run was skipped as not read):

Agent cost, change move-team-scripts (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 4,244,402 | 3.01 | 1.50 |
| devops-engineer | claude-sonnet-5-5 | medium | 5 | 8,326,915 | 2.19 | 0.44 |
| drafter | claude-sonnet-5-5 | medium | 2 | 3,855,109 | 1.59 | 0.80 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 1,033,358 | 1.07 | 0.53 |
| solution-architect | claude-opus-5-5 | medium | 1 | 1,430,436 | 1.67 | 1.67 |
| test-engineer | claude-sonnet-5-5 | low | 10 | 11,202,950 | 4.15 | 0.42 |
| ux-reviewer | claude-opus-5-5 | medium | 1 | 500,367 | 0.61 | 0.61 |

Total 14.30 over 23 runs.

Lead session (run 96e00bb7-e5ba-4bab-8c4a-b3ae619f56d7; a session total, not a per-change figure; first call 45,438 tokens of context):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 47,228,625 | 16.54 | 16.54 |

KPIs of move-team-scripts (targets: docs/team/kpis.md):
- Turnaround: 67 min from G1, estimate 90-180: met
- Cost per change: $30.84 (agents $14.30, Lead session $16.54), estimate $34-60: met
- Escaped defects: counted at retros, once found
- QA pack time: no qa-end pass
- QA engineer time: no QA engineer run
- Lead's share of cost: 54%: not met (≤ 50%)
- Time-box overruns: 0%, 0 of 23 runs: met (≤ 10%)

Causes for the KPIs not met:
- Lead's share of cost 54% (target ≤ 50%): two review rounds with 24 findings, each routed through two maker lanes, and the Lead's own lane edits (ADR-39, the map, the testing rule, the profile, the risk register, the notebook).
- QA engineer time: no QA engineer run, because the product (`src/tq`) is untouched; the QA scripted pack ran in the `fixes` task, 211 of 211.
- QA pack time: the `fixes` task's pass took 138 s (the KPI has no qa-end pass).

Agent work per backlog item (`work --change move-team-scripts`):

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-139 | code-reviewer | 2 | 3.01 | - | 15 (1 major, 14 minor) | 0 |
| B-139 | devops-engineer | 5 | 2.19 | 1.3, 3.2, 4.1 | 7 (7 major) | 40 |
| B-139 | drafter | 2 | 1.59 | - | - | 4 |
| B-139 | prompt-auditor | 2 | 1.07 | - | 3 (1 major, 2 minor) | 0 |
| B-139 | solution-architect | 1 | 1.67 | - | 3 (3 major) | 0 |
| B-139 | test-engineer | 10 | 4.15 | 1.1, 1.2, 2, 2.1, 3, 3.1, 4, 4.1 | 2 (2 minor) | 90 |
| B-139 | ux-reviewer | 1 | 0.61 | - | 6 (6 minor) | 0 |

Total 14.30 over 23 runs.

Estimate against actuals (design: large, $34-60, 90-180 min from G1 to G2):
- Size: estimated large; actual large (about 260 files touched, most of them moves; 59 watched files changed, 4405 insertions, 228 deletions).
- Cost: $30.84 against $34-60: outside the range, below it.
- Time: 67 min from G1 against 90-180 min: outside the range, below it.

## Tier changes
None.

Reply "accept", or say what to change.
