# Acceptance: add-team-adoption-skill

## Outcome

Another project can now adopt the agent team. From this repository,
`uv run python scripts/team/copy_core.py TARGET` copies the team core into the target
project's git folder:
- the agents, skills, commands, team scripts and their tests;
- the run records, emptied;
- the domain-skills README;
- a profile skeleton and a map skeleton to fill in;
- the estimates record, ending in a `copy boundary` row.

It refuses, and writes nothing, when paths already exist, unless `--force` is given. It
warns when core files have uncommitted edits. The new `team-adoption` skill takes the Lead
from the copy to the first gates, the first change and the first retro. The KPIs and the
notebook now count only the estimates rows after the last `copy boundary` row, so a copied
history never mixes into a new project's figures. This project has no marker, so its own
figures are unchanged.

## Demo

Into a throwaway git repository in the session scratchpad. The warning comes from this
change's own uncommitted edits.

```
$ uv run python scripts/team/copy_core.py <scratch>/demo/target
copy_core: warning: 9 core files have uncommitted changes, first .claude/skills/change-lifecycle/SKILL.md; copied as they are in the working tree
copied 146 core files, wrote 12 other files into <scratch>/demo/target
next: follow the team-adoption skill (.claude/skills/team-adoption/SKILL.md)
$ uv run python scripts/team/copy_core.py <scratch>/demo/target   # again
copy_core: 158 paths already exist, first .claude/agents/code-reviewer.md; nothing was written (use --force to replace them)
exit 2
$ tail -2 <scratch>/demo/target/docs/team/estimates.md
| 2026-12-07-add-subject-matter-expert | 2026-12-07 | large | 3 | 26 | 25-50 | 19.04 | 100-200 | 24 |
| copy boundary | 2026-12-07 | – | – | – | – | – | – | – |
```

The copy carries the files git tracks. The copy command's own modules are untracked until
this change is committed, so this demo's target lacks them; after the commit they travel.

## Gates
Full gate command, 7 of 7 gates passed (logs: /tmp/claude-1000/s/227282676969/scratchpad/gates-final/):
- uv sync: Resolved 72 packages; Checked 66 packages.
- ruff check --no-cache: All checks passed!
- ruff format --check --no-cache: 969 files already formatted.
- mypy: Success: no issues found in 156 source files.
- pytest --cov: 5729 passed in 61.20s; `TOTAL 7304 0 1892 0 100%`; required coverage of 100.0% reached.
- check_traceability: Traceability OK: every checked spec scenario has a Gherkin scenario.
- openspec validate --all --strict: 16 passed, 0 failed (the change declares `skip_specs`, zero deltas).

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| solution-architect review (1 run) | claude-opus-5-5 / medium | 3 (1 major, 2 minor) | 3 | 0 | 0 | 0 |
| code-reviewer (2 runs) | claude-opus-5-5 / high | 15 (3 major, 12 minor) | 15 | 0 | 0 | 0 |
| prompt-auditor (2 runs) | claude-opus-5-5 / high | 16 (6 major, 10 minor) | 13 | 0 | 3 (major) | 0 |
| qa-engineer (1 run) | claude-haiku-5-5 / high | 1 (process, minor) | 1 | 0 | 0 | 0 |

Round 1 had the three reviews; round 2 reran the code review and the prompt audit on the fixes, and no third review ran. The code reviewer proposed 2 mutations (remove `--untracked-files=no` from the status call; remove the `--` path limit); both were run, each made a test fail (killed), and the file was restored. The test-engineer's and devops-engineer's own findings (5 minor) and the dry run (8 findings) are under Findings; they are not review rows.

## Findings
Solution architect (review of the ADR-41 draft):
- F-01 undocumented-decision, major, auto-fix (solution-architect): no record said where the copy lives, which files it takes, what it refuses or the marker's form; ADR-41 recorded as proposed with its amendment lines and RK-38, RK-45, RK-46.
- F-02 abstraction, minor, auto-fix (solution-architect): `key_table` lives in adapter test support, which the core may not import; moved into the core's `repo_map.py` (design D3).
- F-03 fitness-gap, minor, auto-fix (solution-architect): the checks that keep QS-15 true live in `tests/shared/` and `tests/support/`, so a copy starts with none; recorded in ADR-41 (RK-46).

Test engineer (work record):
- F-01 spec-doubt, minor, auto-fix (test-engineer): "lies under" cannot match a `team core` folder entry against a list of written files in `map_skeleton`; the matching rule was settled in design D1a (roots in `written`).
- F-02 spec-doubt, minor, auto-fix (test-engineer): `git status --porcelain` also lists untracked files, so an untracked scratch file triggers the "uncommitted changes" warning; the call now passes `--untracked-files=no` (a code-review mutation covers it).

Devops engineer (work record):
- F-01 minor, auto-fix (devops-engineer): FT-H term test failed because a `team core` map entry (`.claude/agents/`) names `tq` in its description; the Lead reworded it.
- F-02 minor, auto-fix (devops-engineer): ruff I001 import order in `tests/team/unit/test_copy_core.py:8`, a test-engineer file; fixed by `ruff check --fix`.
- F-03 minor, auto-fix (devops-engineer): the FT-2 citation check read the parameter list of `map_skeleton(source_map: str, ...)` as a `map:` citation; the parameter was renamed (`source_text`), the rename kept.

Code reviewer, round 1 (statements from design.md D1a):
- F-01 error-path, major, auto-fix (code-reviewer): a tracked core file missing from the working tree aborted the copy; it is now left out and counted by the dirty warning, exit 0.
- F-02 error-path, major, auto-fix (code-reviewer): an `OSError` while writing escaped `main` as a traceback after some files were written, and paths in the way were not checked; now refused before writing, or reported as `copy_core: cannot write <path>: <reason>; <n> files were written before it` (exit 2).
- F-03 correctness, major, auto-fix (code-reviewer): the map skeleton's folder roots omitted the `team folder` key, so a copy's map listed `docs/team/` entries under `To fill in`; the key is now a root.
- F-04 rule-violation, minor, auto-fix (code-reviewer): the target checks came after the map was read, so a core test of the real repository needed its map keys; the target checks now come first.
- F-05 correctness, minor, auto-fix (code-reviewer): `append_boundary` and `read_estimates` found the estimates header differently; `append_boundary` now matches by cells and keeps line endings.
- F-06 error-path, minor, auto-fix (code-reviewer): a non-zero exit or a time-out of `git ls-files` was not a refusal line; now `copy_core: <source> is not a git work tree (git: ...)` and `git did not answer within 60 s`.
- F-07 test-weakness, minor, auto-fix (code-reviewer): a test asserted `result.replaced == []` with an untracked source file, which passed for the wrong reason; strengthened.
- F-08 readability, minor, auto-fix (code-reviewer): the `To fill in` descriptions came from any table, not the `## Keys` table; fixed in `skeletons.py`.
- F-09 rule-violation (docs), minor, auto-fix (code-reviewer): `read_estimates`' docstring did not say it returns the rows after the last marker; fixed.
- F-10 simplification, minor, auto-fix (code-reviewer): `test_empty_record_other_kinds_are_the_empty_string` repeated a parametrized test; deleted.
- F-11 rule-violation (docs), minor, auto-fix (code-reviewer): the tasks were not ticked; ticked by the Lead.
- F-12 error-path, minor, auto-fix (code-reviewer): hypothesis, git inherited `GIT_DIR`, `GIT_INDEX_FILE` and `GIT_WORK_TREE`; they are now removed from its environment.

Code reviewer, round 2:
- F-01 contract-drift, minor, auto-fix (code-reviewer): ADR-41 rule 1 still said two modules after the split into three library modules; fixed by the Lead.
- F-02 correctness, minor, auto-fix (code-reviewer): `map_skeleton` orphaned a carried entry under an uncarried parent; test-engineer red test, devops-engineer fix in `skeletons.py`; proved by its red run.
- F-03 simplification, minor, auto-fix (code-reviewer): a dead `write_text` patch in a test; removed by the test engineer.

Prompt auditor, round 1 (skill and team-file edits; all fixed by the Lead in `.claude/skills/team-adoption/SKILL.md` and `change-lifecycle`):
- F-01 ambiguous-instruction, major, auto-fix (prompt-auditor): the skill never said which session the Lead works in, though the target has no copy of the skill before step 1; now step 1 runs in the source's session and the rest in a new session in the target.
- F-02 unfollowable-step, major, auto-fix (prompt-auditor): step 2 filled only the Scripts labels the cost harvest reads, while core files cite others (lane fingerprint, notifier, notebook runner); now every label of the source profile's Scripts section gets a line, and the check says so.
- F-03 contradiction, major, auto-fix (prompt-auditor): step 3's check required an empty `To fill in` list while step 3 leaves lines for steps 4 and 5; step 3's check now allows those, and step 5's check requires none left.
- F-04 format-drift, minor, auto-fix (prompt-auditor): the skill said to read a list on refusal, but the refusal is one line with no list.
- F-05 contradiction, minor, auto-fix (prompt-auditor): step 4 wrote the notifier hooks unconditionally, step 7 said to leave them out when notices were declined; the hooks now come only with notices, and a profile with `channel: none` skips the watchdog and notices (change-lifecycle, Notices).
- F-06 unfollowable-step, minor, auto-fix (prompt-auditor): "finish or stash and copy again" refuses on the second copy without `--force`.
- F-07 ambiguous-instruction, minor, auto-fix (prompt-auditor): "make the folder it will use, with a `.gitkeep`" does not fit keys that are files.
- F-08 contradiction, minor, auto-fix (prompt-auditor): step 1 said it refuses to overwrite the project instructions, settings and test harness, which the copy does not write.
- F-09 ambiguous-instruction, minor, auto-fix (prompt-auditor): ADR-41 rule 8 lists the notebook among the adapter files, but step 4 never wrote it while step 9 cited its charts; step 4.8 added (its round-2 follow-up is F-01 below).
- F-10 stale-reference, minor, auto-fix (prompt-auditor): RK-45 and RK-46 cited in the skill were not in the risk register at the time.
- F-11 authoring-standard, minor, auto-fix (prompt-auditor): the evals said the with-skill runs were not repeated after the edits; skill-E1 and skill-E2 were rerun on the revised skill and both pass A1 to A7 (evals.md).

Prompt auditor, round 2 (rerun on the fixes):
- F-01 contradiction, major, escalate (prompt-auditor): not fixed; the notebook step and the core's notebook dependencies (SKILL.md:142-144). In Decisions for you.
- F-02 format-drift, major, escalate (prompt-auditor): not fixed; the ported profile check and the `none yet` Scripts lines (SKILL.md:73-77, 116-117). In Decisions for you.
- F-03 contradiction, major, escalate (prompt-auditor): not fixed; step 2's check runs before step 4 copies the scripts (SKILL.md:80-81). In Decisions for you.
- F-04 ambiguous-instruction, minor, auto-fix (prompt-auditor): the session hand-off and when to create the branch (SKILL.md:15-19); fixed by the Lead.
- F-05 ambiguous-instruction, minor, auto-fix (prompt-auditor): the Notices content in step 2 (SKILL.md:78, 137-139, 182-183); fixed by the Lead.

Prompt auditor, the check at G2's answer (ADR-30 rule 4), after the user accepted the three round-2 majors:
- F-01 unfollowable-step, major, auto-fix (prompt-auditor): the target's session was never told where the source is; the hand-off now gives the source's absolute path. Fixed before the commit, as ADR-30 rule 4 requires.

Dry run (general-purpose stand-in, not a review agent): 2 code findings (map skeleton team-folder sub-entries; `To fill in` description from the wrong table) and 6 skill findings, all auto-fixed (evals.md, Dry run table).

QA (qa-engineer, R-55):
- Scripted pass: 3 smoke scenarios, 3 passed. The qa-end pack: 218 scenarios, 218 passed, 0 known, 0 failed, 0 fixed; 0 open defects, 0 blocking. The pack before the fixes task: 218 passed.
- Process finding, minor, auto-fix (qa-engineer): its R-55 log heading put a parenthetical after `commit: working-tree` and named delta specs the change does not have; the QA files test failed in the devops run's gate; the Lead fixed the heading.

Process:
- Process finding, minor (Lead), recorded: 1 run has no work record, a general-purpose run (`a35e36e75f95d92cc`, 13 messages, $0.25, work record `malformed`, no item), started without the work-record instruction; it is the Lead's finding. The other 9 general-purpose runs have records (B-145, tasks 3.1 and 3.3).
- Watchdog: ran for every unattended stretch in this session. Failed notices: none.
- Time-box overruns: 0 of 28 runs.
- Reinstalls: none.

## Maker edits to watched paths
Changed files (12 files changed, 97 insertions(+), 42 deletions(-)):
- scripts/team/team_lib/estimates.py (31 lines)
- scripts/team/team_lib/repo_map.py (14 lines)
- tests/records/unit/test_team_docs.py (6 lines)
- tests/shared/unit/test_structure_map_shared.py (10 lines)
- tests/shared/unit/test_test_areas.py (4 lines)
- tests/support/map_key_checks.py (16 lines; `key_table` moved out)
- tests/team/unit/test_repo_map.py (31 lines)
- tests/tooling/unit/team/test_structure_keys.py (17 lines, deleted)
- tests/tooling/unit/test_gate_sets.py (4 lines)
- tests/tooling/unit/test_lane_fingerprint.py (2 lines)
- tests/tooling/unit/test_review_diff.py (2 lines)
- tests/tooling/unit/test_run_gates.py (2 lines)

New files:
- scripts/team/copy_core.py
- scripts/team/team_lib/core_copy.py
- scripts/team/team_lib/core_target.py
- scripts/team/team_lib/skeletons.py

## Decisions for you

1. **ADR-41, the core copy command (proposed).** I recommend accepting it, because the
   evals, the dry run (967 core tests passing in a sample project) and two review rounds
   back its rules.
2. **Risk register.** I recommend accepting all three, because the marker now does what
   RK-38 waited for, and RK-45 and RK-46 are what the copy leaves open:
   - RK-38: `status: open` becomes `status: closed`, with the line "closed: 2026-12-07,
     add-team-adoption-skill: the copy appends the `copy boundary` row and the reader counts
     only the rows after it (ADR-41 rules 6-7)".
   - Add **RK-45 A forced copy replaces an adopted project's own records**:
     - status: open; likelihood: low; impact: medium; since: 2026-12-07,
       add-team-adoption-skill.
     - statement: If the Lead re-copies the core into a project that already has the team,
       with `--force`, then that project's own profile, map, lessons and estimates are
       replaced by the source's, against QS-15.
     - mitigation: reduce: the refusal names the conflicts; `--force` lists each replaced
       path; the skill says to commit the target first and restore from git what it must
       keep (ADR-41).
     - owner: solution architect.
     - review: at the first re-copy into an adopted project.
     - links: QS-15, ADR-41, B-158.
   - Add **RK-46 A copied core runs without the map, profile and term checks**:
     - status: open; likelihood: medium; impact: low; since: 2026-12-07,
       add-team-adoption-skill.
     - statement: If an adopting project does not port the checks that keep the core
       reusable (the map, profile and term checks are adapter tests), then a stale map key
       or a project fact in a core file goes unnoticed there, against QS-15.
     - mitigation: reduce: the skill's step 5 says to port them; B-157 decides which travel.
     - owner: solution architect.
     - review: at the adopting project's first gate run, or a second adoption.
     - links: QS-15, ADR-39, ADR-41, B-157.
3. **The prompt audit's second round: 3 major findings in `team-adoption`.** The lifecycle
   leaves a second round's majors to you. I recommend applying all three as the auditor
   proposed, because each one stops a step an adopter cannot otherwise follow. On "accept",
   I apply them and have the prompt auditor check the diff before the commit:
   - F-01: the notebook step. Keep the notebook dependencies in every case, since the
     core's notebook runner and chart module import them. Only the notebook itself and its
     own test may be left out.
   - F-02: the profile check that step 5 ports must accept a Scripts line starting with
     `none yet`. Step 2 says so too.
   - F-03: step 2's check exempts the guard, gate and workflow scripts that step 4 copies.
     Step 4's check then requires every script the profile names to exist.

## Team cost
Agent cost, change add-team-adoption-skill (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,429,107 | 1.81 | 0.90 |
| devops-engineer | claude-sonnet-5-5 | medium | 4 | 3,484,674 | 1.34 | 0.34 |
| drafter | claude-sonnet-5-5 | medium | 2 | 891,962 | 0.66 | 0.33 |
| general-purpose | claude-sonnet-5-5 | medium | 10 | 3,365,546 | 2.28 | 0.23 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 2,255,832 | 2.01 | 1.01 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 145,109 | 0.01 | 0.01 |
| solution-architect | claude-opus-5-5 | medium | 1 | 1,162,689 | 1.40 | 1.40 |
| test-engineer | claude-sonnet-5-5 | low | 6 | 3,137,661 | 1.68 | 0.28 |

Total 11.20 over 28 runs

Lead session (run ba78254b-aab9-4b6e-9464-64036e4c558e): lead, claude-opus-5-5, high, 1 run, 41,106,207 tokens, 14.59. First call: 45,816 tokens of context.

Agent work, change add-team-adoption-skill (USD, API list-price equivalent)

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-145 | code-reviewer | 2 | 1.81 | - | 15 (3 major, 12 minor) | 0 |
| B-145 | devops-engineer | 4 | 1.34 | 1.1, 1.2, 1.3, 2, 2.1, 2.2 | 3 (3 minor) | 10 |
| B-145 | drafter | 2 | 0.66 | 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 3.1, 3.2, 3.3, 3.4, 3.5, 4.1, 4.2, 4.3, 4.4 | - | 5 |
| B-145 | general-purpose | 9 | 2.03 | 3.1, 3.3 | - | 0 |
| B-145 | prompt-auditor | 2 | 2.01 | - | 16 (6 major, 10 minor) | 0 |
| B-145 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-145 | solution-architect | 1 | 1.40 | - | 3 (1 major, 2 minor) | 0 |
| B-145 | test-engineer | 6 | 1.68 | 1.1, 1.2, 1.3, 1.4, 2, 2.1, 2.2, 3.4 | 2 (2 minor) | 24 |
| no item | general-purpose | 1 | 0.25 | - | - | 0 |

Total 11.20 over 28 runs; 1 run without a record (named under Findings)

Change KPIs of add-team-adoption-skill (targets: docs/team/kpis.md):
- Time-box overruns: 0%, 0 of 28 runs: met (≤ 10%)
- Turnaround: 45 min from G1, estimate 110-220: met
- Cost per change: $25.79 (agents $11.20, Lead session $14.59), estimate $25-50: met
- Escaped defects: counted at retros, once found
- QA pack time: 64 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.4 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 57%: not met (≤ 50%)
- Time-box overruns: 0%, 0 of 28 runs: met (≤ 10%)

Lead's share of cost, not met: the Lead's lane held the skill, ADR-41, the instruction-file edits and two rounds of prompt-audit fixes, in one long session carried across a compaction.

Estimate against the actuals (design.md, "## Estimate"):
- Size: large, as estimated.
- Cost: $25-50 against $25.79: inside.
- Time: 110-220 min against 45 min from G1: outside, below the range.
- Most of the work before G1 (the evals baseline and the ADR draft) is not in the time.

## Tier changes

None.
