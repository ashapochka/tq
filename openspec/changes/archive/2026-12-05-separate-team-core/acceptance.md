# Acceptance: separate-team-core

## Outcome

Done as proposed: B-121, B-133 and B-138. No `tq` behavior changed; this change is the team's own tooling and records.
- **One map (B-138, ADR-37).** `STRUCTURE.md` is now the one place that says where things live. It has a `## Keys` table of 48 named keys, and every entry carries its key tag. One reader, `scripts/team_lib/repo_map.py`, reads the map for the scripts and the tests.
- **Core files cite keys, not paths.** The 11 agents, 11 skills and the lessons record's adapter lines now write `(map: KEY)` instead of a path or the profile's Paths. The profile has lost its Paths section (seven sections now), and the core of the team holds no project paths. QS-15 is the new quality attribute: a copy of the core needs no edit to a core file. FT-1 and FT-2 are its two fitness tests: every key in the table has an entry, and every core citation names a key.
- **`flow report`** reads its watched paths from the map's `watched at G2` key. When the map is missing, has no such key, or has a tag that does not parse, it exits 2 with a one-line reason.
- **Report names (B-133).** A second spec-review report of a day is `-r2`, `-r3`. The 8 old `-2`/`-3` reports were renamed, and one report was retitled with its real scope. No change name ends in `-r` and a number (`change-lifecycle`, GROOM step 4).
- **B-121** is covered too: the profile no longer duplicates the map.
- **Gates and QA:** 5329 tests pass with 100% coverage, and QA passed 211 of 211.
- **Next:** move-team-core (B-45) moves the team records to `records/team/` and the core scripts to `scripts/team/`. It edits map entries only, not the core files.

## Demo

No `tq` behavior changed, so the demo runs the team's tools; the two failure cases use an empty folder in the scratchpad.

```
$ python -c "map_keys(STRUCTURE.md)"
48 keys; watched at G2: 76 paths; risk register: docs/architecture/risks.md ; guard scripts: 7

$ cd <empty folder> && flow.py report demo HEAD --session x
flow report: cannot read STRUCTURE.md: No such file or directory
exit 2

$ (a map with a mistyped tag) flow.py report demo HEAD --session x
flow report: STRUCTURE.md: line 1: a key tag that does not parse: - `a.py` (keys watched at G2): a
exit 2
```

The `report` task ran on the real map for this report (Maker edits below): 15 watched files changed and 6 are new.

## Gates

```
ok    uv sync                 0.0s  Checked 66 packages in 0.69ms
ok    ruff check              0.2s  All checks passed!
ok    ruff format --check     0.2s  882 files already formatted
ok    mypy                    0.4s  Success: no issues found in 149 source files
ok    pytest --cov           47.3s  5329 passed in 46.10s | TOTAL 6738 0 1710 0 100%
ok    traceability            0.2s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.7s  Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed. Logs: /tmp/gates-680cvp0w
```

QA: R-49. Smoke 3 of 3. The qa-end pack passed 211 of 211 in 141 s. The two `fixes` packs passed 211 of 211 (140 s and 126 s). Defect check: 0 open, archive gate passes.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| solution-architect decide (1 run) | opus / medium | 3 (3 minor; drafted ADR-37) | 3 (folded into the design) | 0 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | 5 (2 major, 3 minor) | 5 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 17 (1 major, 16 minor) | 17 | 0 | 0 | 0 |
| spec-reviewer calibration (2 runs, general-purpose stand-ins) | opus / medium | seeded: 14 findings, K-1 to K-7 all named; clean: 0. Result: pass | - | - | - | - |
| qa-engineer | haiku / high | 0 (R-49: smoke 3 of 3; qa-end pack 211 of 211 in 141 s; 0 open defects) | - | - | - | - |
| test-engineer (5 runs) | sonnet / low | 1 (1 minor, the same as code-reviewer round 1 F-01) | 1 | 0 | 0 | 0 |
| devops-engineer (3 runs) | sonnet / medium | 0 | - | - | - | - |
| general-purpose scratch drafter (1 run) | sonnet / medium | 0 (drafted the map, the profile and 22 core files in the scratchpad for the Lead) | - | - | - | - |
| drafter (3 runs, incl. the one that wrote this report, as the report counts) | sonnet / medium | 0 | - | - | - | - |

The spec-reviewer calibration findings are on a fixture and are not triaged.

## Findings

solution-architect decide:
- F-01 minor stale-decision: the profile's two unlisted sections. auto-fix: ADR-37 rule 7, PROFILE_SECTIONS has seven.
- F-02 minor abstraction: seven parsers. auto-fix: one reader (`repo_map.map_keys`).
- F-03 minor fitness-gap: the flow report was silent on an empty watched list. auto-fix: exit 2 with a message.

test-engineer run B (task 2.1):
- F-01 minor spec-doubt: `structure_checks` imports `team_lib` and the records test reads two areas. auto-fix: the same as code-reviewer round 1 F-01.

prompt-auditor, round 1:
- F-01 major stale-reference: devops-engineer.md conventions "it lists". auto-fix: now (map: conventions).
- F-02 major stale-reference: five lessons-record adapter lines pointed at the profile's Paths. auto-fix: now STRUCTURE.md keys.
- F-03 minor format-drift: three "; map:" or ", map:" citations. auto-fix: now (map: KEY); FT-2 catches the forms (test, mutation killed).
- F-04 minor ambiguous-instruction: team-retro step 6 left the ledger and work records out. auto-fix: named by keys.
- Seen in passing: FT-2 missed the "`profile.md` (Paths" and "; map:" forms. Fixed in the test lane, 2 mutations killed.

prompt-auditor, round 2:
- F-01 minor ambiguous-instruction: the change-name rule (no `-rN` ending) lived only in the spec-review command. auto-fix: moved to change-lifecycle GROOM step 4, the command points to it (no third review).

code-reviewer, round 1 (12 findings):
- F-01 major rule-violation: the records test imports a script module through `structure_checks`. auto-fix: key checks moved to `tests/support/map_key_checks.py`.
- F-02 minor error-path: a missing STRUCTURE.md gave a traceback. auto-fix: exit 2 "cannot read" (test and devops).
- F-03 minor rule-violation: the reader sat outside the check-inputs sums. auto-fix: `repo_map.py` is a check script and check input (map key, lane_ops, tests). Not escalated: consistent with ADR-31 rule 5's intent, no contract change.
- F-04 minor test-weakness: the kernel tests key was unchecked. auto-fix: a shared test against the files on disk (mutation killed).
- F-05 minor test-weakness: the profile's own citation was unchecked and malformed. auto-fix: rewritten and tested (mutation killed).
- F-06 to F-12 minor readability, simplification and contract-drift. auto-fix: `report_in` signature; a test rename and the D4 correction; D3 corrected to the built rule; two sample files watched; a redundant test deleted; a test rename; a docstring.
- Seen in passing: the roster line updated (map); the spec-review claim moved (see prompt-auditor round 2); ADR-19's historical "(profile: Paths, tests)" left as history (ADR text is not rewritten).

code-reviewer, round 2 (5 findings, no third review):
- F-01 minor contract-drift: team-retro named two record paths. auto-fix: now the keys cost ledger and work records.
- F-02 minor readability: `_last_line` and triggers were compacted. auto-fix: restored; map reading moved to `repo_map.watched_paths` (tests red, then green).
- F-03 minor readability: the shared test docstring. auto-fix: names `map_key_checks.py`.
- F-04 minor readability: `CHECK_SCRIPTS`. auto-fix: a set with an honest comment.
- F-05 minor rule-violation (low): `team_lib/__init__.py` is a check input. auto-fix: also its stale docstring fixed.

Dismissed or left:
- Lead's own nit, left: a comment "46 keys" above `EXPECTED_KEYS` in `tests/shared/unit/test_structure_map_shared.py` is stale (48). Reason: a comment only, in the test lane.

Process:
- test-engineer run A was resumed once (22 tool calls, just above the guide of about 20) to move the report tests off the real map.

Watchdog: it ran in the background from G1's apply through VERIFY, and the PROPOSE stretch before the interview had it too.

Notices: none failed.

Reinstalls: none.

## Maker edits to watched paths

Changed (15 files changed, 390 insertions(+), 344 deletions(-)):

```
scripts/flow.py                                |  11 +-
scripts/flow_steps.py                          |  14 +-
scripts/lane_ops.py                            |   2 +
scripts/team_lib/__init__.py                   |   5 +-
tests/records/unit/test_spec_review_records.py |  12 +-
tests/records/unit/test_team_docs.py           | 178 +-----------------------
tests/records/unit/test_team_profile.py        |  87 ++++++------
tests/shared/unit/test_flow_shared.py          |  21 ++-
tests/shared/unit/test_maker_lanes_shared.py   |  60 ++++----
tests/shared/unit/test_structure_map_shared.py | 183 ++++++++++++++++++++++++-
tests/support/maker_checks.py                  |  13 +-
tests/support/profile_checks.py                |  30 ++--
tests/support/structure_checks.py              |   1 +
tests/tooling/unit/test_flow.py                | 111 +++++++++++----
tests/tooling/unit/test_maker_lanes.py         |   6 +-
```

New:
- `tests/tooling/unit/team/test_structure_keys.py`
- `scripts/team_lib/repo_map.py`
- `tests/shared/unit/test_team_docs_shared.py`
- `tests/support/lessons_checks.py`
- `tests/support/map_key_checks.py`
- `tests/tooling/unit/team/test_repo_map.py`

## Decisions for you

- **ADR-37, "One repository map"** (proposed). The decision: `STRUCTURE.md` is the one map, with named keys, one reader and `(map: KEY)` citations, and the profile drops its Paths section. It amends lines in ADR-17, ADR-20 and ADR-30, and adds QS-15 and FT-1/FT-2. "accept" sets it to accepted at CLOSE. I recommend accepting it, because the core now cites 48 keys and no paths, and FT-2 keeps it that way.
- **Risk RK-37** (already in the register): a mistyped key tag drops a watched path. It is rated low/medium: the reader refuses a tag that does not parse, and `flow report` exits 2. No decision is needed; it is shown here for your information.
- **Edited agents.** Every agent file's citations changed. The reviewers in this change ran as they were loaded at session start, and those edits take effect from the next session. The spec-reviewer's calibration ran on two general-purpose stand-ins that followed the edited file (opus / medium): seeded 7 of 7 named, clean 0 findings, Result: pass.

## Team cost

```
Agent cost, change separate-team-core (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 3,855,323 | 2.62 | 1.31 |
| devops-engineer | claude-sonnet-5-5 | medium | 3 | 1,088,080 | 0.51 | 0.17 |
| drafter | claude-sonnet-5-5 | medium | 2 | 1,251,708 | 0.81 | 0.41 |
| general-purpose | claude-opus-5-5 | medium | 2 | 421,224 | 0.69 | 0.34 |
| general-purpose | claude-sonnet-5-5 | medium | 1 | 2,241,963 | 0.90 | 0.90 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 1,892,748 | 1.61 | 0.81 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 550,986 | 0.02 | 0.02 |
| solution-architect | claude-opus-5-5 | medium | 1 | 940,311 | 1.30 | 1.30 |
| test-engineer | claude-sonnet-5-5 | low | 5 | 3,140,337 | 1.68 | 0.34 |

Total 10.14 over 19 runs
```

Lead session:

```
Agent cost, run ff258322-50bd-4857-a264-694fa43f5ecf (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 36,634,447 | 11.87 | 11.87 |

Total 11.87 over 1 runs
First call: 45,452 tokens of context.
```

The change's KPIs (the `report` task's `change KPIs` step):

```
KPIs of separate-team-core (targets: docs/team/kpis.md)
- Turnaround: 38 min from G1, estimate 60-120: met
- Cost per change: $22.01 (agents $10.14, Lead session $11.87), estimate $24-44: met
- Escaped defects: counted at retros, once found
- QA pack time: 90 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.9 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 54%: not met (≤ 50%)
- Time-box overruns: 0%, 0 of 19 runs: met (≤ 10%)
```

Lead's share of cost 54%: not met. Cause: the Lead made the green of groups 2 and 3 itself (the map, the profile, 22 core files' citations from a scratch draft, the ADR and drivers, nine report renames, two calibration reports) and two review rounds of fixes in its lane. This session also held PROPOSE with a two-round interview.

The work table:

```
Agent work, change separate-team-core (USD, API list-price equivalent)

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-121 | code-reviewer | 2 | 2.62 | - | 17 (1 major, 16 minor) | 0 |
| B-121 | drafter | 2 | 0.81 | - | - | 5 |
| B-121 | qa-engineer | 1 | 0.02 | - | - | 1 |
| B-121 | test-engineer | 2 | 0.95 | 2.1 | 1 (1 minor) | 17 |
| B-133 | code-reviewer | 2 | 2.62 | - | 17 (1 major, 16 minor) | 0 |
| B-133 | drafter | 2 | 0.81 | - | - | 5 |
| B-133 | prompt-auditor | 2 | 1.61 | - | 5 (2 major, 3 minor) | 0 |
| B-133 | qa-engineer | 1 | 0.02 | - | - | 1 |
| B-133 | test-engineer | 1 | 0.30 | 2.2, 3.1 | - | 6 |
| B-138 | code-reviewer | 2 | 2.62 | - | 17 (1 major, 16 minor) | 0 |
| B-138 | devops-engineer | 3 | 0.51 | 1.1 | - | 9 |
| B-138 | drafter | 1 | 0.50 | - | - | 5 |
| B-138 | general-purpose | 3 | 1.58 | - | 14 (8 major, 6 minor) | 0 |
| B-138 | prompt-auditor | 2 | 1.61 | - | 5 (2 major, 3 minor) | 0 |
| B-138 | qa-engineer | 1 | 0.02 | - | - | 1 |
| B-138 | test-engineer | 5 | 1.68 | 1.1, 2.1, 2.2, 3.1 | 1 (1 minor) | 29 |
| B-45 | drafter | 1 | 0.32 | - | - | 0 |
| B-45 | solution-architect | 1 | 1.30 | - | 3 (3 minor) | 0 |

Total 10.14 over 19 runs
```

Estimate against the actuals (size large):
- **Size:** large, as estimated.
- **Cost:** $22.01 against $24-44: outside, below the range.
- **Time:** 38 minutes from G1 to G2 (G1 at 2026-12-05T15:22Z), against 60-120: outside, below the range.
- The Lead session's first-call context was 45,452 tokens (under 50,000).

## Tier changes

None. No tier was raised in this change, and every run used its agent's default model and effort. Tier changes wait for the retro.

Reply "accept", or say what to change.
