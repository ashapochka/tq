# Acceptance: review-test-parametrization

## Outcome
You have a review of the whole test suite for data-driven parametrization, in
`docs/reviews/test-suite/2026-12-09.md`, with its evidence in `2026-12-09-cuts.md`, and one
file rewritten as a proof. Its answer to your question:

- The suite is already 47.8% parametrized, so the room is small: about 360 to 400 lines and
  80 to 90 cases (under 1% of the suite) across five proposals, each cut proven by a
  mutation that a kept case catches.
- The bigger yield is weak tests the review found on the way. The worst: the guard tests
  check only that a denial's reason mentions "gates", so a guard giving the wrong lane's
  reason passed all 3,830 tests (CR-A-F01, major).
- The pilot (`tests/records/unit/test_spec_review_records.py`) went from 47 test functions
  to 23 and from 565 lines to 545, with 59 cases as before, and ten assertions now check the
  exact message. It saved functions and clarity more than lines.
- Gherkin stays 1:1 with the specs: the review proposes Scenario Outlines only as a spec
  change for you to decide (P-6).

## Demo
None: not a product change (a review report and one rewritten test file). The pilot's
proof is its mutations: M1 to M5 and K1 to K3 are each caught by the case the report names.

## Gates
Last full gate (the final gate): ok uv sync; ok ruff check (All checks passed!); ok ruff format --check (1051 files already formatted); ok mypy (Success: no issues found in 163 source files); ok pytest --cov (6217 passed in 28.98s; TOTAL 7920 statements, 0 missed, 2118 branches, 0 partial, 100%); ok traceability (Traceability OK: every checked spec scenario has a Gherkin scenario); ok openspec validate (Totals: 16 passed, 0 failed, 16 items). 7 of 7 gates passed. Architecture candidates: no TRIGGER at the verify task. QA pack (`qa-end`): 228 of 228 passed in 115 s; after the fixes, 228 of 228 passed in 116 s; run log ok; defect check 0 open, 0 blocking. QA smoke: 3 of 3 passed.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer, area review A (CR-A) | opus / high | 10 (1 major, 9 minor) | 0 | 10 (proposals) | 0 | 0 |
| code-reviewer, area review B (CR-B) | opus / high | 7 | 4 (in the pilot) | 3 (proposals) | 0 | 0 |
| code-reviewer, area review C (CR-C) | opus / high | 8 | 0 | 8 (proposals) | 0 | 0 |
| code-reviewer, VERIFY round 1 | opus / high | 10 (2 major, 8 minor), plus the Lead's own mutation K3 (1 minor) | 11 | 0 | 0 | 0 |
| code-reviewer, VERIFY round 2 (rerun on the fixes diff) | opus / high | 5 (5 minor) | 5 | 0 | 0 | 0 |
| solution-architect audit (1 run) | opus / medium | 7 (7 minor; AR) | 0 | 6 (proposals) | 1 (AR-F02, to P-6) | 0 |
| stack-evaluator (1 run) | opus / high | 1 (1 minor; S) | 1 | 0 | 0 | 0 |
| general-purpose, measurer | sonnet / medium | - | - | - | - | - |
| general-purpose, mutation runner (3 runs) | sonnet / medium | 0 (run 2: K3b survived, a new row made it caught) | - | - | - | - |
| test-engineer (3 runs, maker) | sonnet / low | - (maker, not a reviewer) | - | - | - | - |
| qa-engineer (1 run, R-66) | haiku / high | 0 new defects (1 observation) | - | - | - | - |
| drafter (3 runs; the ledger's harvest has 2, the acceptance draft ran after it) | sonnet / medium | - (drafts records; not a reviewer) | - | - | - | - |

The three area code reviews and the audit are review findings: "proposal" means a backlog item only if you accept it under Decisions for you. Code-reviewer total 40 findings (3 major, 37 minor), as `work --change` counts them. No ux-reviewer (no user-visible text), no prompt audit (no agent, skill, command or team-record file edited), no calibration.

## Findings
The review's own findings (S, AR, CR-A, CR-B, CR-C) with their classes are in `docs/reviews/test-suite/2026-12-09.md`, Findings section; counts per run are in Reviews above.

VERIFY code review, round 1:
- F-01 test-weakness major: the pilot dropped the only empty-spec case; auto-fixed (test restored, test-engineer run 2); proved by mutation K1, caught by it alone.
- F-02 contract-drift major: the report narrowed design D1 point 5 (explicit ids) silently; auto-fixed (design D1.5 corrected during apply, the report states the narrowing); the narrowing itself goes to you under Decisions for you, with P-7.
- F-03 contract-drift minor: findings not in findings-format, no Functions column; auto-fixed (Functions column added; D7 point 3 corrected during apply).
- F-04 correctness minor: "four rows exact" should be five; auto-fixed.
- F-05 correctness minor: "nine scripts rows" should be eight of nine; auto-fixed.
- F-06 correctness minor: P-1b figure inconsistent; auto-fixed (P-1 95, P-1b about 75 more, P-1c about 45 more).
- F-07 correctness minor: appendix row references (notify.py line 126; row 750 replaced); auto-fixed.
- F-08 readability minor: two ids contradicted their test name; auto-fixed (test-engineer run 2).
- F-09 readability minor: decoy comment false for two rows; auto-fixed (run 2).
- F-10 test-weakness minor: report-name assertion was a substring; auto-fixed (run 2); proved by mutation K2 (all 5 rows).
- K3 (the Lead's own mutation, substring against line Entries check) survived: test-weakness minor, pre-existing in the pilot file; auto-fixed (a row "a level-three Entries heading", test-engineer run 3); a third mutation run caught K3b.

VERIFY code review, round 2 (5 minor, all auto-fixed, docs wording):
- F-01 "five rows exact" undercounted after VERIFY; now "ten rows exact (five + five)".
- F-02 the appendix K-section intro said the row was an input to the run; reworded.
- F-03 K3's result was left to the acceptance report; written into the report and appendix.
- F-04 appendix CR-A-F02 heading still "code-bash rows on scripts/ paths"; now "12 rows ... 11 code-bash and one ops-bash".
- F-05 P-3's Functions cell was not a delta; now "about -27 (step functions)" with a note.

Mutation runs (general-purpose, worktree): run 1 M1 to M5 on the pilot, all caught; run 2 K1 caught, K2 caught, K3 as briefed caught by another test, K3b survived and produced the new row; run 3 K3b caught by [a level-three Entries heading].

QA (qa-engineer, R-66): scripted pass smoke 3 of 3; qa-end pack 228 of 228 in 115 s; fixes pack 228 of 228 in 116 s; log ok; 0 open defects, 0 blocking; no new defect. Observation: the Lead's brief left out the scripted line's wall time; the Lead added "in 0 s" to the log entry after qa-end (minor process finding).

Process (minor):
- The first mutation worktree held the uncommitted pilot copy, so it was not auto-removed and made `test_arch_docs_shared::test_every_mentioned_decision_exists` fail until the Lead removed it; each later worktree was removed right after its run.
- The drafter's write of `report-draft.md` was refused by a hook ("Subagents should return findings as text, not write report files"); the drafter returned the text and the Lead wrote `docs/reviews/test-suite/2026-12-09.md`, which raises the Lead's share.
- The QA brief left out the scripted pass's wall time (fixed in the log).
- Time-box overruns: 0 of 17 runs.
- The Lead found, while writing this report, one figure the VERIFY fixes left stale: the report's P-1 paragraph still gave P-1b as "about 105 lines more"; fixed to "about 75" (F-06's figure).

Dismissed: none.

Watchdog: ran for every unattended stretch (started at the start choice's answer, at the interview answer and at "apply"); every notice sent; no failed notice. Reinstalls: none.

## Maker edits to watched paths
Changed files (`git diff --stat`): `tests/records/unit/test_spec_review_records.py`, 364 lines changed (1 file changed, 172 insertions, 192 deletions). This is the pilot's parametrization, a maker edit (test-engineer). New files: none.

## Decisions for you
Each proposal below comes from the review. What happens on "accept": each one marked "add"
becomes a backlog item with the estimate shown, and the items go to the next grooming to be
placed (seven new unplaced items make a grooming due after CLOSE).

1. **P-1 tidy-guard-tests (add, plan first).** About the guard tests, the hooks that keep
   each agent in its lane: assert the whole decision (allowed or not, and the exact reason)
   instead of the word "gates", which fixes CR-A-F01 (the major: a wrong-lane reason passed
   every test), and drop or repair 12 rows that are denied for the wrong reason. About 95
   lines and 35 cases fewer; small, $4-8, 15-30 min. I recommend adding it and planning it
   first, because it holds the only major finding and makes the guards' tests stricter.
   Options P-1b (one big deny table, about 75 more lines) and P-1c (an allow-and-deny lane
   matrix): I recommend no, since the test names carry the intent the tables would lose.
2. **P-2 tidy-team-times-tests (add).** The team-times tests repeat the command-kind rows
   of `test_kinds.py`: move 25 there, drop 43, add setup helpers. About 165 lines; small,
   $4-8, 15-25 min. I recommend adding it: the largest saving, all in harness tests.
3. **P-3 merge-equal-steps (add).** Gherkin step functions with the same body share one
   function under several step texts; every step text stays. About 50 lines, 47 step
   functions to about 20; small, $3-6, 10-20 min. I recommend adding it.
4. **P-4 tidy-records-tests (add).** The records tests' tables and one shared `broken()`
   helper that fails a row whose text did not change the sample. About 25 lines; small,
   $3-6, 10-20 min. I recommend adding it: the helper turns silent typos into failures.
5. **P-5 tidy-due-tests (add).** The product's due-date tests: merge three near-copies,
   fold two into the table. About 25 lines, 3 to 11 cases fewer; small, $2-5, 10-20 min.
   I recommend adding it, with CR-C-F06 and AR-F07 only if their mutations hold.
6. **P-6 unknown-ID scenarios as Scenario Outlines (park).** About 13 near-equal spec
   scenarios ("unknown ID" per command) would become 2 Scenario Outlines: a spec change,
   since it renames scenarios. Medium, $6-12, 20-40 min. I recommend parking it until a
   change touches ID parsing or adds a command that takes IDs, because today it saves
   feature lines only and costs a spec review.
7. **P-7 the testing rule (add, with the first of P-1 to P-5).** One "Data-driven tests"
   bullet in `.claude/rules/testing.md` and `strict_parametrization_ids = true` in pytest's
   options, about $1-3 more. I recommend adding it, so new tests stay readable.
8. **P-8 an ids fitness test (park).** An automatic check that parametrized rows carry
   ids. I recommend parking it until a failing id in a gate log cannot be traced to its row:
   harness work with no failure to point at yet (L-46).
9. **The ids rule, narrowed (VERIFY F-02).** About design D1 point 5, which asked for an
   explicit id on every parametrized row: the review read it more narrowly, and the design
   now says so ("corrected during apply"). A row of one short string or number, whose
   automatic id already reads as its check (`test_x[no scope]`), needs no explicit id;
   lists, tuples, lambdas, dates, empty strings and several values do. I recommend
   accepting the narrow reading, because an explicit id that repeats the value adds lines
   and nothing a failing run shows; P-7's rule would state it.

## Team cost
Agents: code-reviewer 5 runs $6.42; drafter 2 runs $0.86; general-purpose 4 runs $0.93; qa-engineer 1 run $0.01; solution-architect 1 run $1.12; stack-evaluator 1 run $0.95; test-engineer 3 runs $0.47. Total $10.75 over 17 runs. Lead session $10.20 (27,254,458 tokens; first call 46,614 tokens of context).

Agent cost, change review-test-parametrization (USD, API list-price equivalent):
| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 5 | 4,281,274 | 6.42 | 1.28 |
| drafter | claude-sonnet-5-5 | medium | 2 | 449,150 | 0.86 | 0.43 |
| general-purpose | claude-sonnet-5-5 | medium | 4 | 1,365,840 | 0.93 | 0.23 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 306,446 | 0.01 | 0.01 |
| solution-architect | claude-opus-5-5 | medium | 1 | 1,219,736 | 1.12 | 1.12 |
| stack-evaluator | claude-opus-5-5 | high | 1 | 1,258,104 | 0.95 | 0.95 |
| test-engineer | claude-sonnet-5-5 | low | 3 | 530,979 | 0.47 | 0.16 |

Lead session (run a7760bf8-97e1-4bf2-8081-152f50ee3321):
| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 27,254,458 | 10.20 | 10.20 |

Agent work per backlog item (`work --change`):
| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-165 | code-reviewer | 5 | 6.42 | - | 40 (3 major, 37 minor) | 0 |
| B-165 | drafter | 2 | 0.86 | - | - | 5 |
| B-165 | general-purpose | 4 | 0.93 | - | - | 0 |
| B-165 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-165 | solution-architect | 1 | 1.12 | - | 7 (7 minor) | 0 |
| B-165 | stack-evaluator | 1 | 0.95 | - | 1 (1 minor) | 0 |
| B-165 | test-engineer | 3 | 0.47 | 3, 3.1 | - | 3 |

KPIs of review-test-parametrization (targets: docs/team/kpis.md)
- Turnaround: 37 min from G1, estimate 20-30: not met
- Cost per change: $20.95 (agents $10.75, Lead session $10.20), estimate $9-21: met
- Escaped defects: counted at retros, once found
- QA pack time: 116 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.5 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost in other changes: 49%: not met (≤ 40%)
- Time-box overruns: 0%, 0 of 17 runs: met (≤ 10%)

KPIs not met, with their cause:
- Turnaround: the VERIFY code review found a major weakness in the pilot (a dropped case lost a check), which took two more test-engineer runs, two more mutation runs and a reviewer rerun; and the drafter's report file was refused by a hook, so the Lead wrote the report.
- Lead's share: the Lead wrote the 560-line report and its appendix fixes itself after that refusal, and triaged seven long review reports.

Estimate against actuals (design `## Estimate`: medium, $9-21, 20-30 min): size medium, as estimated, inside; cost $20.95 against $9-21, inside; time 37 min against 20-30, outside (over).

## Tier changes
None.

Reply "accept", or say what to change.
