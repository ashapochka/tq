# Acceptance: tidy-guard-tests

## Outcome
Nothing changes in `tq`. The guard tests now compare each refusal's whole decision,
reason included, through `assert_denied` and `assert_write_denied`
(`tests/support/guard_asserts.py`): a guard that gives another lane's reason now fails 88
tests, where it passed all 3,830 before (the review's major finding, CR-A-F01). Rows that
never reached the rule they named were replaced or dropped, repeated rows and the
`Write`/`Edit` loops went, flag-column tables were split into refused and allowed tests,
and each row's id says the rule it stands for. `.claude/rules/testing.md` gains a
"Data-driven tests" rule, and pytest's `strict_parametrization_ids` makes a duplicate id
fail collection. B-179 is done.

## Demo
No product demo: the change touches only tests, a test helper, a testing rule and a pytest
option. Its proof is the mutation table under Gates: 17 of 17 guard mutations caught, run
three times.

## Gates
Last full gate (the final gate): ok uv sync; ok ruff check (All checks passed!); ok ruff format --check (1056 files already formatted); ok mypy (Success: no issues found in 163 source files); ok pytest --cov (6199 passed in 34.31s; TOTAL 7940 statements, 0 missed, 2122 branches, 0 partial, 100%); ok traceability; ok openspec validate (Totals: 16 passed, 0 failed). 7 of 7 gates passed. Verify task: 7 of 7 gates; review diff 8 files +254 -268; architecture candidates: no TRIGGER. Fixes task (after round 1): 7 of 7 gates; fixes diff 7 files +127 -65. QA (R-67): scripted pass smoke 3 of 3 in 0 s; `qa-end` pack 228 of 228 in 115 s; fixes task pack 228 of 228 in 116 s; run log ok; defect check 0 open, 0 blocking; no new defect.

Mutations (BUILD red check, run by the Lead three times: after the first test run, after fix round 1, after fix round 2): 17 of 17 CAUGHT each time, guard scripts restored (checksums). Notably `claude_guard.py:85` (the wrong lane's reason), which survived all 3,830 tests before, now fails 88.

Suite: 6227 -> 6199 cases (28 fewer); guard files 697 -> 668 cases (`test_guard_makers` 460 -> 432, `test_guard_ops` 132 -> 131, `test_claude_guard` 105 -> 105); lines 1470 -> 1459 (895 -> 895, 248 -> 237, 327 -> 327). The design said about 95 lines and 35 cases fewer: the review fixes (rule-labelled ids, flag tables split into refused and allowed tests, headers) added lines back.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 10 (10 minor) | 10 | 0 | 0 | 0 (1 observation) |
| prompt-auditor (2 runs) | opus / high | 5 (1 major, 4 minor) | 5 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 | - | - | - | - |
| test-engineer (3 runs, maker) | sonnet / low | - (maker, not a reviewer) | - | - | - | - |
| devops-engineer (2 runs, maker) | sonnet / medium | - (maker, not a reviewer) | - | - | - | - |
| drafter | sonnet / medium | - (drafts records; 2 `TODO(lead)` settled by the Lead) | - | - | - | - |

Code review round 2 reran on the fixes diff. Prompt audit round 2 reran after its fixes. No ux-reviewer (no user-visible text).

## Findings
Code review, round 1 (7 minor, F-01 to F-07): all auto-fixed.

Code review, round 2 (rerun on the fixes diff): all 7 round-1 findings confirmed fixed; 3 new:
- F-01 readability minor: row labels naming the wrong rule; auto-fixed.
- F-02 readability minor: header and helper docstring; auto-fixed.
- F-03 readability minor: a rule example contradicting itself; auto-fixed.
- Seen in passing: the QA log read "3 of 230" against "228 of 228"; dismissed, different runs and both right (the scripted smoke pass, and the pack, which is 230 less the 2-scenario slow set).

Prompt audit, round 1:
- F-01 contract-drift major: the ids sentence in the testing rule was narrower than the accepted reading (an empty string needed no id); auto-fixed, a wording fix inside the accepted reading, not a contract change.
- F-02 readability minor: the Outline name; auto-fixed.
- F-03 completeness minor: left-out clauses (subtests, the Examples column); auto-fixed.
- F-04 readability minor: where a table lives; auto-fixed.

Prompt audit, round 2: all 4 round-1 findings confirmed fixed; 1 new:
- F-05 readability minor: `<name>` reads as a Gherkin parameter; auto-fixed. Its fix's example again used angle brackets (code review round 2 F-03), so the Lead fixed it by stating the example in words.

QA (qa-engineer, R-67): 0 findings; no new defect.

Decisions the Lead made inside the change (not for the user):
- The new rule's table-length limit applies to new tables; older ones of 23 and 35 rows stay.
- `test_pytest_makes_a_bad_parametrization_id_an_error` renamed to `..._duplicate_...`, since pytest's option errors only on duplicates.
- Group 1 had no maker: it is test-only, and its red check was the mutations.

Process (minor):
- The devops engineer's `--changed` gate run exited 1 on a ruff format error in the design's Python block (the Lead's file); the Lead fixed it.
- `flow.py red` refuses a call whose ids are all `--passing` (the fix round's red check): the Lead ran its two fingerprint steps by hand. Related backlog: B-171 (red-accepts-passing-only), already planned.
- The harness moved the `qa-end` call to the background, so the KPI "QA pack time" reads "no qa-end pass" though the pack ran 115 s (fixes task 116 s).
- Every run of the change has a work record.

Dismissed: the one observation above.

Watchdog: ran for every unattended stretch (started at the run's start; restarted after the interview); no failed notice. Reinstalls: none.

## Maker edits to watched paths
Changed files (`git diff --stat`): 4 files changed, 277 insertions(+), 264 deletions(-):
- `pyproject.toml` (2 +)
- `tests/shared/unit/test_coverage_gate.py` (9 +)
- `tests/tooling/unit/test_claude_guard.py` (6 +-)
- `tests/tooling/unit/test_guard_makers.py` (524 lines changed)

New files in watched paths: none (the report's "watched paths new" step lists none).

## Decisions for you
None. The run's standing authorization (L-73) accepts the change.

## Team cost
Agents: code-reviewer 2 runs $1.61; devops-engineer 2 runs $0.18; drafter 1 run $0.28; prompt-auditor 2 runs $0.64; qa-engineer 1 run $0.01; test-engineer 3 runs $1.08. Total $3.80 over 11 runs. Lead session $11.37 (34,329,283 tokens; first call 46,626 tokens of context); this change's part $5.57.

Agent cost, change tidy-guard-tests (USD, API list-price equivalent):
| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,710,255 | 1.61 | 0.80 |
| devops-engineer | claude-sonnet-5-5 | medium | 2 | 343,001 | 0.18 | 0.09 |
| drafter | claude-sonnet-5-5 | medium | 1 | 376,714 | 0.28 | 0.28 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 394,411 | 0.64 | 0.32 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 243,324 | 0.01 | 0.01 |
| test-engineer | claude-sonnet-5-5 | low | 3 | 2,127,794 | 1.08 | 0.36 |

Total 3.80 over 11 runs.

Lead session (run 76785bbf-0621-4cd5-bf30-58f9e3196c03):
| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 34,329,283 | 11.37 | 11.37 |

Agent work per backlog item (`work --change`):
| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-179 | code-reviewer | 2 | 1.61 | - | 10 (10 minor) | 0 |
| B-179 | devops-engineer | 2 | 0.18 | 2.2 | - | 2 |
| B-179 | drafter | 1 | 0.28 | - | - | 3 |
| B-179 | prompt-auditor | 2 | 0.64 | - | 5 (1 major, 4 minor) | 0 |
| B-179 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-179 | test-engineer | 3 | 1.08 | 1.1, 1.2, 2.1 | - | 10 |

KPIs of tidy-guard-tests (targets: docs/team/kpis.md)
Lead: $5.57, this change's part of session 76785bbf ($11.37 in all)
- Turnaround: 22 min from G1, estimate 15-35: met
- Cost per change: $9.37 (agents $3.80, Lead $5.57), estimate $5-11: met
- Escaped defects: counted at retros, once found
- QA pack time: no qa-end pass
- QA engineer time: 0.5 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost in other changes: 59%: not met (≤ 40%)
- Time-box overruns: 0%, 0 of 11 runs: met (≤ 10%)

KPI not met, with its cause:
- Lead's share: the Lead ran the red-check mutations itself three times (BUILD step 2 keeps them with the Lead), and made the testing-rule and design fixes of two prompt-audit rounds and one code-review round in its own lane; the test-only change had no maker for its main group.

Estimate against actuals (design `## Estimate`: small, $5-11, 15-35 min): size small, as estimated, inside; cost $9.37 against $5-11, inside; time 22 min against 15-35, inside.

## Tier changes
None.

Reply "accept", or say what to change.

Accepted by the Lead under L-73.
