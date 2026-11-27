# Acceptance: add-architecture-method-skills

## Outcome

The solution architect now has a written method:
- `architecture-evaluation` (ATAM) and `risk-assessment`, read in `review`, `audit` and
  `decide` as each mode needs (review: evaluation and risk; audit: evaluation, views and
  risk; decide: design and evaluation);
- `architecture-views` (C4 and Views and Beyond) and `architecture-design` (ADD).

They are read by path, so no run preloads them. The Lead estimates each change at
PROPOSE (`effort-estimation`) and rates its risks (`risk-assessment`). The G1 brief now
shows a cost and time range and a Risks line, and G2 compares the estimate with the
actuals.

Three new records:
- the quality scenarios QS-01 to QS-07 in `drivers.md`;
- the risk register `docs/architecture/risks.md`, still empty until you accept RK-01 and
  RK-02 below;
- the estimates record `docs/team/estimates.md`, seeded with the 9 changes archived under
  the lifecycle.

A trial audit ran with the new skills.

## Demo

The product does not change, so there is no `tq` transcript. The new checks run on the
real records:

```
$ uv run pytest tests/unit/test_team_profile.py -q --no-cov -k "method_skills or estimate_and_risk or read_by_path"
4 passed, 21 deselected
$ uv run pytest tests/unit/test_arch_docs.py -q --no-cov -k "quality_scenarios or risk_register or known_links"
4 passed, 54 deselected
```

The trial audit's evaluation from the new skills, in short:
- utility tree: QS-01 to QS-07, all evaluated;
- 4 sensitivity points and 2 trade-off points:
  - T-1: the busy timeout trades QS-02 (concurrent writes) against QS-06 (prompt-hook
    start-up);
  - T-2: the 200-line limit trades QS-03's measure against its response;
- 4 risks, 5 non-risks and 2 risk themes;
- module, component-and-connector and data views as short tables;
- 2 proposed register entries.

## Gates

```
ok    uv sync                 0.0s  Checked 22 packages in 0.15ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.0s  337 files already formatted
ok    mypy                    0.1s  Success: no issues found in 70 source files
ok    pytest --cov           40.5s  2148 passed in 40.11s | TOTAL 2814 0 734 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.8s  Totals: 8 passed, 0 failed (8 items)
7 of 7 gates passed.
```

QA: run R-11, scripted pass 3 passed; full pack 61 scenarios, 57 passed, 4 known, 0 failed;
`--check-defects`: 4 open, 0 blocking. No product file changed.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| solution-architect decide (1 run) | opus / medium | 2 | 2 | 0 | 0 | 0 |
| test-engineer (2 runs) | sonnet / medium | 1 | 1 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 8 | 7 | 1 | 0 | 0 |
| prompt audit (general-purpose, 2 runs) | opus / high | 21 | 20 | 0 | 1 | 0 |
| solution-architect audit, trial (1 run) | opus / medium | 7 | 2 | 3 | 2 | 0 |
| qa-engineer (1 run) | sonnet / medium | 0 | 0 | 0 | 0 | 0 |
| solution-architect review | – | not run: no structural trigger | | | | |

## Findings

Decide (ADR-21 draft):
- ARCH-D F-01 decision-violation | major: ADR-17's prompt-audit rule covered only `skills:` skills | auto-fix: ADR-21 rule 5.
- ARCH-D F-02 fitness-gap | minor: no `allowed-tools` check for skills read by path | auto-fix: test added.

Test engineer:
- TE F-01 spec-doubt | minor: the design said "ten fields" for the register; there are nine | auto-fix: design, tasks and ADR corrected.

Code review, first pass:
- CR F-01 correctness | blocker: the estimates checker treated sorted names as archive order, so the next CLOSE would fail | auto-fix: date-based order rules; rows reordered to the real archive order.
- CR F-02 contract-drift | major: ADR-21 rule 3 named audits only, after L-27 | auto-fix.
- CR F-03 test-weakness | major: `risk-assessment` was not in the all-agents frontmatter check; the mutation survived | auto-fix; the mutation is now caught.
- CR F-04 test-weakness | minor: `_known_links` was never run on real ids; the mutation survived | auto-fix; the mutation is now caught.
- CR F-05 test-weakness | minor: set arithmetic was repeated inline; the mutation survived | auto-fix with the `unknown_skills` helper; the mutation is now caught.
- CR F-06 readability | minor | auto-fix.

Code review, fixes pass (second round, listed as found):
- CR2 F-01 test-weakness | minor: the estimates date guards have no exact-list test | backlog B-51.
- CR2 F-02 docs-sync | minor: the estimates record's introduction did not cover the fast lane | auto-fix in the record's text (Lead lane, no rerun).

Prompt audit, first pass:
- PA F-01 contradiction | major: the PROPOSE register write vs "after a gate"; the CLOSE commit list | auto-fix.
- PA F-02 gap | major: G2 did not list proposed register entries | auto-fix: "Decisions for you" and CLOSE step 1.
- PA F-03 drift | major: ADR-21 rule 3 left out reviews | auto-fix (same as CR F-02).
- PA F-04 contradiction | major: the `decide` reading rule blocked the method skills | auto-fix in the agent and the command.
- PA F-05 contradiction | major: "two gates only" vs the PROPOSE interview | auto-fix in the lifecycle; the `CLAUDE.md` half is escalated (Decisions, 5).
- PA F-06 to F-14 | minor: first-line rule, exposure levels, counting rules, fast lane, L-29's mode source, a generic container sentence, live entries, when a scenario is touched, L-27's adapter place | all auto-fixed.

Prompt audit, fixes pass (second round, all minor). I fixed these short wording follow-ups in my own lane without a third review:
- the `decide` reading in the command, and the conventions read only for review and audit;
- proposed changes to existing register entries are now listed at G2 and applied at CLOSE;
- the fast lane skips PROPOSE, and its clock is defined;
- an ad-hoc audit's entries are written after your decision on its report;
- "At any other time, do not ask";
- the architect's mode goes in the Reviews Agent cell;
- the Groups wording.

Trial audit:
- AUD F-01 stale-decision | major: QS-07 claimed a one-command undo for `done` | auto-fix with option (a): narrowed to removing a task; completing has no undo until B-16 (Decisions, 3).
- AUD F-02 stale-decision | minor: B-21's planned fitness test would fail on code ADR-16 allows | auto-fix: B-21 text corrected.
- AUD F-03 fitness-gap | minor: layer tests list forbidden imports, not allowed edges | backlog B-48.
- AUD F-04 cohesion-coupling | minor: the bin rule is enforced in storage | backlog B-49.
- AUD F-05 stale-decision | minor: ADR-10 wording for a relative `XDG_DATA_HOME` | backlog B-50.
- AUD F-06 and F-07 structural-risk | minor: proposed register entries RK-01 and RK-02 | escalated (Decisions, 2).

Process:
- LEAD | minor: the Explore run that gathered the seed figures ran without the work-record instruction (1 run without a record in `work`). This is my finding, not the agent's.
- LEAD | minor: I built the prompt-audit diff by hand for the second time, so B-46's trigger fires (Decisions, 6).

## Maker edits to watched paths

```
 tests/unit/test_arch_docs.py    | 274 +++++++++++++++++++++++++++++++++++++++-
 tests/unit/test_team_docs.py    | 191 ++++++++++++++++++++++++++++
 tests/unit/test_team_profile.py | 123 +++++++++++++++++-
 3 files changed, 584 insertions(+), 4 deletions(-)
```

All three are the test engineer's, from tasks 1.1 and 2.1 and the review fixes. The existing
tests that changed:
- `DRIVER_SECTIONS` gains Quality scenarios;
- the drivers empty-section sample now blanks the new section;
- "every skill is used" also counts skills named by path, through the `unknown_skills`
  helper.

No new files in watched paths.

## Decisions for you

1. **ADR-21** (proposed): the architect keeps quality scenarios and a risk register, and
   reads its method skills by mode. I recommend accepting it, because it records the R-02
   and G1 choices and closes ADR-17's two gaps for skills read by path.
2. **Register entries** from the trial audit. I recommend adding both. Each has a review
   trigger already in the backlog, and RK-02 is "accepted", so it costs no work.
   - **RK-01: Start-up time is unmeasured while a prompt hook is planned**
     - medium/medium, open; links QS-06, ADR-01, ADR-14, B-07
     - reduce: run ADR-14's spike step 1 before deciding ADR-14
   - **RK-02: Storage failures are recognized from SQLite's message text**
     - low/medium, accepted; links QS-02, ADR-16, ADR-02
     - revisit when `requires-python` reaches 3.11
3. **QS-07** was narrowed to "a removed task can be brought back", option (a): `done` has
   no undo until B-16. I recommend keeping (a), because a scenario should state what the
   product does. The other option was to keep the wider wording with "not met" and a
   register entry.
4. **H-02** health-log entry from the trial audit, then `architecture_candidates.py --mark`.
   I recommend writing it at CLOSE, because the audit's health table shows the
   split-cli-service-store gains (module size act → healthy) and gives the next audit a
   baseline.
5. **`CLAUDE.md`** still says "ask the user only at G1 (approve a proposal) and G2
   (accept)". I recommend changing it to "ask the user only in the PROPOSE interview, at
   G1 (approve a proposal) and G2 (accept)", because it contradicts L-26 and the lifecycle
   now says so. It is your file, so I have not edited it.
6. **B-46** (a path filter for the review diff) has its trigger fired by this change. I
   recommend taking it, with B-47, as the next tooling change after the whole-spec review.
   It is small, and the hand-built diff costs Lead calls at every prompt audit.

Also for your information: subagent definitions load when the session starts. The trial
audit therefore ran with the committed architect definition and read the skills because
its prompt asked. The new "Method skills by mode" section applies from the next session.

## Team cost

Agents, change add-architecture-method-skills (after `harvest`):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| Explore | claude-opus-5-5 | high | 1 | 171,345 | 0.30 | 0.30 |
| code-reviewer | claude-opus-5-5 | high | 2 | 1,031,062 | 1.43 | 0.71 |
| general-purpose | claude-opus-5-5 | high | 2 | 1,582,023 | 1.74 | 0.87 |
| qa-engineer | claude-sonnet-5-5 | medium | 1 | 188,240 | 0.11 | 0.11 |
| solution-architect | claude-opus-5-5 | medium | 2 | 2,427,764 | 1.91 | 0.95 |
| test-engineer | claude-sonnet-5-5 | medium | 2 | 1,801,247 | 0.95 | 0.47 |

Total 6.43 over 10 runs. The Lead's session (61b42ad0) cost 7.61 USD (opus / high). Its
first call was 42,710 tokens of context, under the 50,000 watch line.

Work (`work --change`): B-29 for every run except the Explore run, which has no item:
- code-reviewer: 8 findings;
- prompt audit: 21 findings;
- architect: 9 findings;
- test-engineer: tasks 1.1 and 2.1, 1 finding, 6 files;
- QA: 1 file.

Footer: 1 run without a record (the Explore run; listed under Findings as my process
finding).

Estimate against actuals:

| | Estimate | Actual | Result |
|---|---|---|---|
| Size | medium | medium (3 groups, about 24 files, 1 decision draft) | as estimated |
| Cost | $12-20 | $14.04 (agents 6.43, Lead 7.61) | inside |
| Time, G1 (14:41) to this report (15:02) | 45-90 min | 21 min | under |

The time was beaten mostly by running the four VERIFY reviews in parallel; this was a
range from few comparables.

## Tier changes

None. The trial audit ran on the architect's default tier, opus / medium, as decided at G1.

Reply "accept", or say what to change.
