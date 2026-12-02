# Team retro log

One entry per retro, newest last. Heading format:
`## R-nn YYYY-MM-DD | changes: <names> | rows: <ledger rows read>`.
Each entry has a table per agent (runs, cost, accepted, dismissed, escaped),
the tier changes made with the rule that allowed them, and anything escalated.

## R-01 2026-11-27 | changes: add-team-lifecycle, fix-database-errors, add-team-profile, gate-script-coverage | rows: 24

The first retro: the four changes archived under the lifecycle. The ledger has 24 rows from
2026-11-26 on. Of those, 4 ad-hoc runs and 1 run for the next change (add-builder-agents)
are outside the window. Costs are list-price equivalents.

| Agent | Runs | Cost | Per run | Accepted | Dismissed | Escaped | Accepted rated major or blocker |
|---|---|---|---|---|---|---|---|
| code-reviewer | 5 (1 on fable) | 7.41 | 1.48 (fable 3.62, opus 0.95) | 44 | 4 | 0 | yes (gate-script-coverage F-01, F-02, F-09) |
| solution-architect | 5 (1 on fable) | 6.13 | 1.23 (fable 4.16, opus 0.49) | 27 | 0 | 0 | yes (gate-script-coverage F-01) |
| qa-engineer | 3 | 1.89 | 0.63 | 7 (1 defect, D-10) | 5 | 0 | yes (D-10 is `wrong`, mapped to major) |
| spec-reviewer | 1 | 0.29 | 0.29 | 7 | 0 | 0 | – (1 change only) |
| general-purpose (stand-ins: review, prompt audit, test writer) | 3 | 3.99 | 1.33 | – | – | – | – |
| stack-evaluator | 0 | – | – | – | – | – | – |
| Lead (one session, sonnet then opus) | 1 | 99.50 | – | – | – | – | – |

The total is about 119.21. **The Lead is 83%.**

**Tier changes: none.**
- **Down one step:** no agent qualifies. Each agent that ran in two or more changes had an
  accepted finding rated major.
- **Up one step:** no escapes.
- **The QA trial on sonnet / high** (since 2026-11-26) ran three changes with no escape. It
  is **confirmed** and is no longer a trial.
- **The code reviewer is not eligible for a medium trial.** It found three accepted majors
  in gate-script-coverage, two of them confirmed by surviving mutations.

**Observations.**
- **Fable runs cost 4 to 8 times opus per run for these agents.** The decisions already
  made (no fable for `decide` or code review) hold.
- **The Lead dominates.** Its context is one session spanning four changes, with about
  150 M opus tokens, mostly cache reads. Two levers follow:
  - Stage 3 (add-builder-agents) moves building to sonnet makers.
  - A fresh session per change keeps the Lead's context small. That is recommended to the
    user, since it is their habit to set, not a tier.
- **The sonnet test writer** (a general-purpose stand-in) made 21 sound tests for 0.60.
  That is the first evidence for sonnet makers.

**Escalated: none.**

## R-02 2026-11-27 | changes: add-builder-agents, add-repository-map, add-work-records, split-cli-service-store | rows: 47

The four changes since R-01. The ledger rows are 43 agent runs (8, 7, 16 and 12) and 4 Lead
rows. The Lead's share of the long session d59c384f is its total less the 99.50 counted at
R-01, so it is approximate and includes R-01 itself. Costs are list-price equivalents.

| Agent | Runs | Cost | Per run | Accepted | Dismissed | Escaped | Accepted rated major or blocker |
|---|---|---|---|---|---|---|---|
| code-reviewer | 8 (2 per change) | 6.84 | 0.86 | 41 (11 major) | 2 | 0 | yes (all three changes before split-cli-service-store) |
| prompt audit (general-purpose, opus / high) | 2 | 4.27 | 2.13 | 25 (5 high, 4 major) | 0 | 0 | yes |
| test-engineer | 14 | 3.09 | 0.22 | 10 spec-doubts | 0 | – | – |
| software-engineer | 9 | 2.31 | 0.26 | 4 | 0 | – | – |
| solution-architect | 3 | 1.79 | 0.60 | 6 (decide, unrated) + 6 minor | 1 note | 0 | unrated in add-builder-agents |
| qa-engineer | 4 | 1.02 | 0.26 | 2 observations (0 defects) | 3 | 0 | no |
| ux-reviewer | 2 | 0.63 | 0.31 | 5 minor | 0 | 0 | no |
| general-purpose (sonnet test-writer stand-in) | 1 | 0.31 | 0.31 | – | – | – | – |
| spec-reviewer | 0 | – | – | – | – | – | – |
| Lead (tail of d59c384f, then one fresh session per change) | 3 sessions | about 35.75 (15.75, 10.58, 9.42) | about 10 per change in a fresh session | – | – | – | – |

The total is about 56.0. **The Lead is about 64%** (83% at R-01). Agents are 20.26: the
code reviewer 34% of that, the prompt audit 21%, the makers 27%, the architect 9%.

**Tier changes.**
- **qa-engineer: down one step on trial, sonnet / high to sonnet / medium, for 2 changes.**
  It ran in all four changes; its accepted findings (two observations) were minor and
  nothing escaped it. Within the guardrails: a checker on sonnet equals the makers.
- **ux-reviewer qualifies for a trial but is escalated, not moved.** It ran in 2 changes
  with 5 accepted minor findings and no escape. One step from opus / medium is sonnet /
  high, which goes against the user's rule that reviewers stay on the stronger models, and
  it would save about 0.15 per change.
- **No move for the others.** The code reviewer and the prompt audit had accepted majors.
  The architect's `decide` findings were unrated. The spec reviewer did not run.
- **Makers: no move.** A code-review finding during BUILD is the designed check on a
  maker, not an escape; an escape for a maker is a defect found after G2 by QA or the
  user. None was. This reading is put to the user to confirm.

**Observations.**
- **A fresh session per change worked.** The Lead fell from 83% to 64% and to about 10 per
  change. In a fresh session about 57% of the Lead's cost is cache reads, 24% cache writes
  and 19% output, over about 116 calls.
- **The Lead's fixed context is about 106,000 tokens before any work.** That is the first
  call of both fresh sessions, against about 11,000 for a subagent. Most of it is
  user-level plugin, MCP and skill listings unrelated to `tq`, read again on every call.
  The median call reads about 230,000 tokens, because the PROPOSE reading stays in context
  for the rest of the change.
- **Wall-clock time is about half the Lead's own serial work.** In split-cli-service-store,
  G1 to G2 took 27 minutes. Agents were active about 13 minutes, each run 0.3 to 2.5
  minutes, and the reviews ran in parallel. The Lead worked alone for about 10 minutes
  between BUILD and VERIFY (gates, fingerprint, mutations, the structural check).
- **The code reviewer's fixes pass costs as much as its first pass** (0.92 and 0.92 in
  split-cli-service-store, 0.95 each in add-work-records), although it reviews a much
  smaller diff. The pass still has value: it found 2 new majors in add-builder-agents.
- **The prompt audit is the costliest single run** (2.62 and 1.65). It runs on opus / high
  as a general-purpose stand-in with no tier in the roster.
- **Makers bounced on design gaps**: 9 spec-doubts in add-work-records. Three of the four
  test-engineer groups went back once.
- **One finding was reported twice:** the stale storage rule, by the code reviewer and the
  architect.

**Backlog triggers at this retro:** B-39 and B-41 fire. B-37 and B-38 are put to the user
with a recommendation. B-14's trigger has also passed: 27 open items.

**Escalated:** the ux-reviewer trial, and the reading of "escape" for makers.

**The user's answers (2026-11-27):** all recommendations accepted. The ux-reviewer stays on
opus / medium. A maker's escape is a defect in its lane found after G2 (by QA or the user); a
finding during BUILD or VERIFY is the designed check. B-37: visible in G2, not protected.
B-38: fingerprint the `.venv` start-up files. Order: B-29 with B-41, then a lifecycle
change for B-39 with B-37, B-38 and B-43, then the whole-spec review, then B-21, B-19 and
B-31. B-44 (trim the Lead's fixed context) was added and is taken on now.

## R-03 2026-11-27 | changes: speed-up-change-turnaround, add-architecture-method-skills, settle-add-and-due-behavior, route-external-reads-through-storage | rows: 66

The four changes since R-02. The ledger rows are 62 agent runs (11, 10, 22 and 19) and 4 Lead
sessions (086fcbe2, 61b42ad0, c52aab71, 72385c8b), each one change. A Lead session's cost is its
whole total, CLOSE included. The settle-add-and-due-behavior session also ran the whole-spec
review and a grooming, and the route-external-reads-through-storage session the rituals edit.
Ad-hoc agent runs are outside the table. Costs are list-price equivalents.

| Agent | Runs | Cost | Per run | Accepted | Dismissed | Escaped | Accepted rated major or blocker |
|---|---|---|---|---|---|---|---|
| test-engineer | 16 | 15.16 | 0.95 | 9 spec-doubts | 1 | 0 | – |
| code-reviewer | 8 (2 per change) | 10.20 | 1.28 | 53, then 3 in a second round | 0 | 0 | yes, every change (1 blocker in add-architecture-method-skills) |
| prompt audit (general-purpose, opus / high) | 8 | 6.63 | 0.83 | 65 | 0 | 0 | yes, every change |
| solution-architect | 8 (decide 3, audit 1, review 4) | 6.53 | 0.82 | 27 | 0 | 0 | yes (decide, audit, review) |
| software-engineer | 11 | 3.75 | 0.34 | 1 finding, 5 upheld test-disputes | 0 | 0 | – |
| ux-reviewer | 4 (2 changes) | 2.07 | 0.52 | 13, then 2 in a second round | 0 | 0 | yes (settle-add-and-due-behavior F-01) |
| qa-engineer (sonnet / medium, on trial) | 4 | 1.26 | 0.31 | 6 observations, 0 defects | 0 | 0 | no |
| spec-reviewer | 2 | 1.13 | 0.57 | 18 | 1 | 0 | yes (settle-add-and-due-behavior F-01) |
| Explore | 1 | 0.30 | 0.30 | – | – | – | – |
| Lead (a fresh session per change) | 4 sessions | 64.01 (13.74, 9.38, 23.11, 17.78) | 16.00 per change | – | – | – | – |

The total is about 111.00. **The Lead is about 58%** (64% at R-02, 83% at R-01). Agents are
46.99: the test engineer 32%, the code reviewer 22%, the prompt audit and the architect 14%
each, the software engineer 8%.

**Escapes: none.** No defect was found after a change's G2. QA's attached-priority observation
in route-external-reads-through-storage (`-p3` and the like, a usage error) is documented
behavior, not a defect; the gap behind it, review fixes after the last QA run, became L-34.

**Tier changes.**
- **qa-engineer: the medium trial is confirmed.** It ran in all four changes on sonnet /
  medium, and nothing escaped it.
- **qa-engineer qualifies for a further step but is escalated, not moved.** It ran in 4
  changes, its accepted findings (observations) were minor, and nothing escaped. One step
  below sonnet / medium is haiku / high, which would put a checker below the sonnet makers
  (guardrail 1). I recommend no move: it would save about 0.2 per change.
- **No move for the others.** The code reviewer, prompt audit, architect, UX reviewer and spec
  reviewer each had accepted majors. No defect escaped a maker after G2.

**Lessons (ten trials were due).**
- Applied: L-14, L-15, L-16, L-17, L-21, L-23, L-24, L-29. Their evidence is in the lessons
  record.
- Extended once to R-04: L-18 (the median Lead call did not fall, but the changes grew) and
  L-28 (3 of 6 actuals inside their ranges).
- Every `applied in` place of the ten still states its lesson. No new lesson.
- L-33's measure: one grooming ran since R-02 (on request, before the rituals were written).
  This retro ran when due, as the first work after the CLOSE that made it due. The
  whole-spec review ran in settle-add-and-due-behavior's session.

**Observations.**
- **The test engineer is now the largest agent cost.** Its cost per run rose from 0.22 at R-02
  to 0.95. Its longest runs took 62 to 84 messages and read 6 to 12.7 M cached tokens (3.55
  USD for one run in route-external-reads-through-storage). L-31, a trial until R-04, briefs
  each maker with the relevant and irrelevant folders and measures the result.
- **The Lead per change rose with change size**, not per file: 16.00 per change over 30 to 116
  files, against about 10 over 7 to 33 at R-02. Its fixed context held at about 43,000
  tokens. Its median call read 197,000 to 311,000 tokens, over 128 to 237 calls.
- **Second-round findings can be majors.** In route-external-reads-through-storage the code
  reviewer's rerun found 2 majors that the fix pass had introduced. The user chose to fix them
  before acceptance.

**Escalated:** the qa-engineer step to haiku / high (recommended: no move).

**The user's answers (2026-11-27, at the grooming):** move the QA engineer to haiku / high
("let's experiment"), outside the guardrail, as a trial for 2 changes, reverted to sonnet /
medium on an escape. The roster names the exception, and `tests/unit/test_team_docs.py` exempts
the `qa-engineer` alone from the checker-below-a-maker check. B-66 goes to wave 2 as
choose-workflow-engine. B-60 stays in improve-review-tooling.

## R-04 2026-11-28 | changes: use-sqlite-error-codes, fix-lead-commands, improve-review-tooling, close-qa-runner-gaps | rows: 50

The four changes since R-03. The ledger rows are 46 agent runs (11, 7, 15 and 13) and 4 Lead
sessions (ba05614c, 66149f75, 324283fd, b2ac858d), each one change, CLOSE included. Three short
Lead sessions that carried no change (8.45 in all: the whole-spec review, the grooming of
2026-11-28 and a restart) and the ad-hoc runs are outside the table. Costs are list-price
equivalents. Every one of the 46 runs ended with a work record.

| Agent | Runs | Cost | Per run | Accepted | Dismissed | Escaped | Accepted rated major or blocker |
|---|---|---|---|---|---|---|---|
| code-reviewer | 7 (fix-lead-commands: 3 runs in one record, the third stopped by the user) | 8.16 | 1.17 | 43, 12 of them in second rounds | 0 | 0 | yes, 3 of 4 changes (8 majors) |
| test-engineer | 11 | 5.53 | 0.50 | 2 spec-doubts | 0 | 0 | – |
| prompt audit (general-purpose stand-in, then `prompt-auditor`; opus / high) | 8 | 4.78 | 0.60 | 36 | 0 | 0 | yes, 3 of 4 changes (7 majors) |
| software-engineer | 8 | 1.62 | 0.20 | 0 | 0 | 0 | – |
| spec-reviewer (1 review, 2 calibration runs, 3 calibration stand-ins) | 6 | 1.23 | 0.21 | 3 | 1 | 0 | yes (close-qa-runner-gaps F-01) |
| qa-engineer (haiku / high, on trial) | 4 | 0.67 | 0.17 | 1 defect (D-11, minor), 9 observations | 10 observations | 0 | no |
| ux-reviewer | 2 | 0.49 | 0.25 | 3 | 0 | 0 | yes (use-sqlite-error-codes F-01, the code reviewer's F-01 too) |
| solution-architect | 0 (no TRIGGER in any change) | – | – | – | – | – | – |
| Lead (a fresh session per change) | 4 sessions | 47.36 (5.26, 12.18, 12.60, 17.32) | 11.84 per change | – | – | – | – |

The total is about 69.84. **The Lead is about 68%** (58% at R-03). Agents are 22.48: the code
reviewer 36%, the test engineer 25%, the prompt audit 21%, the software engineer 7%. The
calibration runs' findings are about the fixture and are judged against the key, not triaged.

**Escapes: none.** No defect was found after a change's G2 in a lane of this window. D-11 (a
newer database is refused without naming the file), found by QA in close-qa-runner-gaps, is
older product behavior, rated minor, and moves no tier.

**Time boxes (L-40).** Measured from each run's first and last transcript timestamps: the test
engineer 0.4 to 11.3 min (its larger groups 7 to 11), the software engineer 0.9 to 4.2, the
checkers 0.3 to 6.1 (code reviewer 1.0 to 6.1, prompt audit 0.3 to 4.6, spec and UX reviewers
under 1), QA 2.3 to 11.9. One overrun: close-qa-runner-gaps' resumed test-engineer run, 82 min
for 4 tool uses, before the rule; its cause stayed unknown (likeliest a pending permission
question). The fix-lead-commands code-reviewer record spans about 10 hours only because its
fixes rerun resumed it later. Set: the test engineer 15 min (from 10); the software engineer
and every checker stay at 10, QA and any other run at 20.

**Tier changes.**
- **qa-engineer: the haiku / high trial is confirmed.** It ran in all four changes, nothing
  escaped it, and its one defect and nine accepted observations were minor.
- **qa-engineer qualifies for a further step (haiku / medium) but is escalated, not moved:** it
  is outside the guardrails. I recommend no move: it would save under 0.10 per change, and half
  of its 20 items were dismissed (0 of 6 on sonnet / medium at R-03), so its signal is already
  thinner.
- **test-engineer qualifies by the counts for a step down (haiku / high) but is escalated, not
  moved:** the guardrails keep the makers on sonnet. I recommend no move: it would save about
  0.30 per change, and its tests are the contract's check.
- **No move for the others.** The code reviewer, prompt audit, spec reviewer and UX reviewer each
  had accepted majors; the software engineer had no accepted finding; the architect did not run.

**Lessons (four trials were due).**
- Applied: L-18, L-28, L-31, L-34, each with its R-04 evidence in the lessons record. L-28's
  time ranges still ran high (0 of 4 inside, 3 under); `effort-estimation` now leaves a time an
  overrun inflated out of a range. L-40 gained the measured figures and the 15-min test-engineer
  box (`change-lifecycle`, Starting agents).
- Every `applied in` place of the four still states its lesson. No new lesson number.
- L-33's measure: since R-03 the grooming after R-03 and the grooming of 2026-11-28 ran, and the
  whole-spec review ran when due (0fa1bc2). This retro ran as the first work after the CLOSE that
  made it due, in a fresh session.

**Observations.**
- **The Lead's share rose because the agents got cheaper.** Agents per change fell from 11.75
  at R-03 to 5.62; the Lead per change fell from 16.00 to 11.84. Its first call held at about
  43,500 tokens; its median call read 150,000 to 240,000 tokens over 92 to 177 calls. The cost
  follows the number of calls times the context they carry; there is no long session or re-read
  file to cut. The next lever is fewer Lead calls per change.
- **The test engineer's cost per run halved** (0.95 to 0.50) with the L-31 briefs: median 38
  tool calls per run, against 104 to 122 before.
- **The estimates' cost ranges work; the time ranges ran high.** See L-28.

**Escalated:** the qa-engineer step to haiku / medium and the test-engineer step to haiku / high
(recommended: no move for either).

**The user's answers (2026-11-28, at the grooming):** no move to haiku for the test engineer,
but "try to decrease its effort level on sonnet": the test engineer goes to sonnet / low, below
the retro rules' medium floor, as a trial for 2 changes, reverted to sonnet / medium on an
escape or on a red loop caused by a test that departs from its scenario. Its raise is medium,
then high. The QA engineer stays on haiku / high. Otherwise the grooming's plan and its
recommendation (choose-workflow-engine before review-test-suite) were approved.

## R-05 2026-11-29 | changes: choose-workflow-engine, add-workflow-script, review-test-suite, tune-test-engineer-briefs | rows: 34

The four changes since R-04. The ledger rows are 31 agent runs (3, 13, 9 and 6) and 3 Lead
sessions (fb9f945a carried choose-workflow-engine and add-workflow-script, after R-04 and its
grooming; 810dbb5f; 138b54ef). The Lead's share per change is the change's total in the
estimates record less its agents. Costs are list-price equivalents. The work report lists no
run without a work record.

| Agent | Runs | Cost | Per run | Accepted | Dismissed | Escaped | Accepted rated major or blocker |
|---|---|---|---|---|---|---|---|
| code-reviewer (4 changes; 3 of review-test-suite's 5 runs reviewed whole test areas) | 11 | 15.23 | 1.38 | all but one, fixed or turned into backlog proposals | 1 (add-workflow-script's third run, F-03) | 0 | yes, 3 of 4 changes (1 blocker, at least 8 majors) |
| prompt-auditor (2 changes) | 4 | 2.79 | 0.70 | 15 | 0 | 0 | yes, both changes (5 majors) |
| test-engineer (sonnet / low, on trial) | 8 | 1.86 | 0.23 | 0 disputes | 0 | 0 | – |
| stack-evaluator | 1 | 1.72 | 1.72 | the proposed ADR-23 (accepted) | 0 | 0 | – |
| solution-architect (an audit scoped to the tests) | 1 | 1.02 | 1.02 | 7 | 0 | 0 | yes (2 majors) |
| transcript reviewer (general-purpose, opus / medium) | 1 | 1.00 | 1.00 | 6 | 0 | 0 | yes (2 majors) |
| software-engineer | 1 | 0.67 | 0.67 | 0 | 0 | 0 | – |
| qa-engineer (haiku / high) | 4 | 0.09 | 0.02 | 0 defects, 5 observations | 2 observations | 0 | no |
| spec-reviewer, ux-reviewer | 0 (no delta specs, no user-visible text path) | – | – | – | – | – | – |
| Lead (3 sessions) | 3 | 44.42 (5.34, 23.25, 9.80, 6.03) | 11.11 per change | – | – | – | – |

The total is about 68.78. **The Lead is about 65%** (68% at R-04). Agents are 24.36: the code
reviewer 63% (review-test-suite's three area reviews alone 7.20), the prompt auditor 11%, the
test engineer 8%. The two whole-spec reviews of 2026-11-28 ran outside the changes and are not
in the table.

**Escapes: none.** No defect was found after a change's G2 in a lane of this window; D-11 is
still the only open defect and predates it.

**Time boxes (L-40).** From the reports: the test engineer 0.6 to 2.9 min, the software engineer
6.4, the checkers 1.0 to 6.5 on a change's diff (the stack evaluator 6.5), QA 1.4 to 2. One
overrun: review-test-suite's area-B code reviewer, 13.5 min against 10, a review of a whole
1,637-line test area with no hung command or question. Set: a checker reviewing a whole area or
auditing gets 20 min, like any other run; the test engineer stays at 15 (its larger groups ran
7 to 11 min at R-04, and slim-test-layers is next), every other maker and a checker of a diff at
10, QA at 20.

**Tier changes.**
- **test-engineer: the sonnet / low trial is confirmed.** It ran in add-workflow-script (6 runs)
  and tune-test-engineer-briefs (1 run, resumed twice), plus one tiny run in review-test-suite;
  nothing escaped, and no red loop came from a test that departed from its scenario. Its cost
  per run fell from 0.50 to 0.23. No further step: it had no accepted finding, and below low the
  model would move to haiku, which the guardrails rule out.
- **qa-engineer qualifies again for haiku / medium** (4 changes, accepted observations all
  minor, nothing escaped), which is outside the guardrails, so it is escalated, not moved. I
  recommend no move: it costs 0.02 a run, and the user kept it on haiku / high at R-04.
- **No move for the others.** The code reviewer, prompt auditor and solution architect had
  accepted majors; the software engineer, stack evaluator and solution architect ran in one
  change each; the spec and UX reviewers did not run in a change.

**Lessons (five trials were due).**
- Applied: L-36 (the second whole-spec review repeated none of the first's 14 findings) and
  L-37 (the prompt auditor's cost and findings per change sit inside the stand-in's range).
- Extended once to R-06: L-35 (no calibration was due), L-42 (no change ran a maker pair with
  the tasks in place, so the per-group floor is unmeasured) and L-44 (the edited makers load
  only from the next session).
- L-40 gained the R-05 figures and the 20-min box for a whole-area review or audit
  (`change-lifecycle`, Starting agents). Every `applied in` place of L-36 and L-37 still states
  its lesson. No new lesson number.
- L-33's measure: since R-04 its grooming and the second whole-spec review ran when due; this
  retro ran at the CLOSE that made it due.

**Observations.**
- **The Lead per change fell a little** (11.84 to 11.11) and its first call held at about 44,000
  tokens. add-workflow-script is the outlier (23.25), from the three groups the user added after
  G1. Without it, the Lead was 5.34 to 9.80 a change.
- **The scripted calls did not fall yet.** The Lead's scripted Bash calls were 12 of 28, 115 of
  154, 44 of 94 and 38 of 80, against 25 to 56 of 59 to 122 at R-04. Only add-workflow-script and
  tune-test-engineer-briefs had BUILD groups, and both were mostly the Lead's own; the tasks'
  saving per maker group shows only once a change runs both makers (L-42, B-73).
- **Whole-area reviews are the code reviewer's cost.** Its diff reviews cost 0.49 to 1.07 a run;
  the three area reviews cost 2.40 each.

**Escalated:** the qa-engineer step to haiku / medium (recommended: no move).

## R-06 2026-11-30 | changes: fix-red-ids-and-qa-commands, reopen-and-purge, add-task-notifications, settle-database-failures, speed-up-test-suite, slim-test-layers, tidy-test-support, improve-qa-runner | rows: 132

The eight changes since R-05, the first window of 8 (the user's choice of 2026-11-29). The
ledger rows are 127 agent runs (10, 25, 23, 17, 13, 12, 12 and 15) and 5 Lead sessions
(cf47f03c, 4a6f6dfb, c600f1af, 40264225, and 41abb679, which carried all of wave 4 under
L-51). The Lead's share per change is the change's total in the estimates record less its
agents; the four wave-4 figures are differences of one session's running total. Costs are
list-price equivalents. delete-real-data-guard ran in the light lane and is not archived, so
it is not in the window. The work report lists 4 runs without a record: reopen-and-purge's
group 2 test engineer (P-2 at its G2), the code-review and QA runs of improve-qa-runner that
an API error stopped, and one `[adhoc]` claude-code-guide lookup.

| Agent | Runs | Cost | Per run | Accepted | Dismissed | Escaped | Accepted rated major or blocker |
|---|---|---|---|---|---|---|---|
| code-reviewer (opus / high; sonnet / high in add-task-notifications, L-50) | 17 | 14.64 | 0.86 | 82 of 88 (fixed, escalated or to the backlog) | 6 (5 moot with the unhooked guard, 1 on inspection) | 0 | yes, every change (1 to 3 majors each) |
| test-engineer (sonnet / low; one run at medium) | 49 | 12.41 | 0.25 | 0 disputes | 0 | 0 | – |
| qa-engineer (haiku / high) | 10 | 6.30 | 0.63 | 2 defects (D-12, D-13 major); observations to the backlog or fixed | 14 observations (as specified, known or no action) | 0 | yes (D-13) |
| solution-architect (decide and review) | 7 | 5.46 | 0.78 | 21 | 0 | 0 | yes (5 majors) |
| prompt-auditor | 14 | 5.10 | 0.36 | 29 | 0 | 0 | yes (improve-qa-runner, 5 majors) |
| software-engineer (sonnet / medium; one run at high) | 19 | 3.51 | 0.18 | 9 test disputes and reports, all acted on | 0 | 0 | yes (4 majors, 1 blocker) |
| ux-reviewer | 6 | 2.26 | 0.38 | 13 | 1 | 0 | yes (settle-database-failures F-01) |
| spec-reviewer (deltas) | 5 | 2.07 | 0.41 | 36 | 0 | 0 | yes (11 majors) |
| Lead (5 sessions) | 5 | 97.07 (11.00, 19.58, 16.67, 10.11, 7.43, 7.85, 9.76, 14.66) | 12.13 per change | – | – | – | – |

The total is 148.82. **The Lead is about 65%**, as at R-05; agents are 51.75: the code
reviewer 28%, the test engineer 24%, the QA engineer 12% (3.30 of it in improve-qa-runner's
109-minute run). Product changes (reopen-and-purge, add-task-notifications,
settle-database-failures) took 72.45, 49% of the total.

**Escapes: none.** No defect was found after a change's G2 in a lane of this window. D-12 and
D-13 were found by QA in their own changes' VERIFY. QA-153's date dependence (code review F-09
of slim-test-layers) was written and found in the same change.

**Time boxes (L-40).** Measured from the transcripts' first and last timestamps: test engineer
median 1.0 min (longest 6.1), software engineer 1.7 (3.2), checkers on a diff medians 0.9 to
2.8 (longest 6.2), QA median 14.1. Two overruns, both QA: 23.8 min in add-task-notifications
(three loop scenarios wait on real due times) and about 109 min in improve-qa-runner (open
exploration on haiku; the user's correction, L-52). Set: the test engineer's box falls from 15
to 10 min, like every other maker and a checker of a diff; QA, a whole-area review, an audit
and any other run keep 20.

**Tier changes: none.**
- Every checker had an accepted major or blocker, so none moves down; nothing escaped, so none
  moves up. The makers have no escape and stay.
- **L-50's sonnet / high code review** (add-task-notifications): 8 findings with 3 majors, all
  real, two found by no other reviewer, nothing escaped, at 0.41 a run against opus / high's
  0.79 to 1.02 in the window. One change is not enough for a move outside the guardrails
  (reviewers on opus), so it goes to the user with the recommendation to keep opus / high.
- **QA for exploration:** improve-qa-runner left the user a choice of a regular sonnet tier for
  exploratory QA. Recommended: none; haiku / high runs the scripted pass and the gaps the Lead
  names (L-52), and opus stays the raise for a pre-release audit.

**Lessons (seven trials were due).**
- Applied: L-35 (no edit of the spec reviewer since its calibration; the check costs nothing
  until one), L-42 (every change used the tasks; the per-group floor is not reached, so B-73's
  trigger fired), L-44 (maker context before the first edit at a median of about 25k tokens,
  against 127k-133k), L-46 (3 of 8 changes and 49% of the cost on the product, against about 3
  of 14), L-50 (below both rows' estimates, nothing escaped) and L-51 (wave 4 at 61.97 against
  67-122, nothing escaped).
- L-48 and L-51 also asked for the user's view: the grooming brief of R-06 asks it, and an
  answer that the files read slowly or that a decision had to be undone reopens the lesson.
- L-40 gained the R-06 figures and the 10-min box for the test engineer. L-46's and L-50's
  `applied in` places were stale (a tooling budget never set; wave 1 is now in Done) and were
  rewritten. No new lesson number.
- L-33's measure: the retro ran at the CLOSE that made it due; the whole-spec review (due at 9
  archives) ran with it.

**Observations.**
- **The Lead per change rose a little** (11.11 to 12.13) and its first call held at about
  44,000 to 44,500 tokens. reopen-and-purge (19.58) and add-task-notifications (16.67) are the
  large product changes; the wave-4 session carried four changes in one context (L-01), and its
  last change cost the most (14.66).
- **The scripted calls.** The Lead's scripted Bash calls were 46 of 90, 73 of 160, 64 of 178,
  46 of 121, 51 of 101, 30 of 61, 28 of 51 and 27 of 46, with 4 to 17 task calls a change. In
  the three changes with a maker pair that is 7.7 to 21 scripted calls per task group, VERIFY
  included, against level 1's floor of four. B-73 goes to the grooming.
- **Maker denials.** The hook denied 49 test-engineer calls (1.0 a run) and 12 software-engineer
  calls; above one a run in add-task-notifications, slim-test-layers and tidy-test-support,
  which fires B-84's trigger. The denied forms were chained reads, heredoc appends and `ruff`
  without the in-lane options, not B-84's two commands.
- **Estimates run high on cost and low on time.** Six of the eight came in below their cost
  range and none above; three ran over their time range (settle-database-failures,
  slim-test-layers, improve-qa-runner), each from QA runs. The planned changes are estimated
  from these actuals at their PROPOSE.

**Escalated:** the code reviewer's sonnet / high tier (recommended: keep opus / high), and a
regular sonnet tier for exploratory QA (recommended: none).

## R-07 2026-12-02 | changes: polish-cli-wording, reschedule-and-duplicate, close-spec-gaps, check-hook-startup, polish-task-id-form, split-due-expressions | rows: 103

Six changes since R-06, run early, after the fourth change of the unattended run (L-53; the
user's authorization put R-07 there although fewer than 8 archives waited). The ledger rows
are 103 (agent runs since 2026-12-01 and 3 Lead sessions; the last session carried the
four changes of L-53 and this retro). Costs are list-price equivalents.

| Agent | Runs | Cost | Per run | Accepted | Dismissed | Escaped | Accepted rated major or blocker |
|---|---|---|---|---|---|---|---|
| code-reviewer (opus / high) | 10 | 9.25 | 0.92 | 31 | 0 | 0 | yes (4 majors) |
| test-engineer (sonnet / low) | 39 | 8.71 | 0.22 | 0 disputes from it | 0 | 0 | – |
| solution-architect (review) | 8 | 5.22 | 0.65 | 12 | 0 | 0 | yes (close-spec-gaps F-01) |
| prompt-auditor | 9 | 3.71 | 0.41 | 20 | 0 | 0 | yes (8 majors) |
| software-engineer (sonnet / medium) | 17 | 3.23 | 0.19 | 4 test disputes and gaps, all acted on | 0 | 0 | yes (2 majors) |
| ux-reviewer | 7 | 3.06 | 0.44 | 4 | 0 | 0 | yes (close-spec-gaps F-01) |
| qa-engineer (haiku / high) | 5 | 2.61 | 0.52 | no defect; observations fixed or noted | 0 | 0 | – |
| spec-reviewer (deltas) | 4 | 2.39 | 0.60 | 26 | 0 | 0 | yes (8 majors) |
| Lead (3 sessions) | 3 | 78.30 (to this retro) | about 12 per change | – | – | – | – |

The six changes cost 110.59 by the estimates record (28.23, 24.45, 18.80, 3.79, 20.61,
14.71). **The Lead is about 67%**, as at R-05 and R-06: its share rose in the waits of the
unattended run until L-54. Product work (all six changes touched the product or its specs)
took the whole window, against 49% at R-06 (L-46).

**Escapes: none.** No defect was found after a change's G2 in the window.

**Time (the user's request, L-53's evidence):** charts in `docs/team/retro/R-07/` (eight SVG
files) and on a private artifact page. Of 403 minutes from G1 to G2 over the six changes,
the QA engineer's runs took 135 (5 runs, median 16, longest 64) and the scripted QA passes
113 (17 passes, median 9 min); makers took 60, reviewers 71 and gate pytest runs 49
(activities overlap). Seven QA scenarios that wait on real time (the watch loop, overdue,
lock waits) take 610 of a full pass's 747 seconds; the median scenario takes 0.2 s. The
whole suite runs in 64 s serially (unit 30, end-to-end 20, behavior 5); three end-to-end tests
that wait on real lock timeouts take 12 s.

**Time boxes (L-40).** Makers: test engineer median 0.9 min (longest 2.7), software engineer
1.1 (2.3). Checkers on a diff: medians 0.9 to 2.9 (longest 4.7). QA: median 16.3, two
overruns: 24.3 min in reschedule-and-duplicate, and 64 min in split-due-expressions, where
the QA engineer ran the whole pack twice and explored beyond the brief (L-52). The boxes
stay (10 for makers and diff checkers, 20 for QA); the QA overruns go to the grooming as
B-110 (no full-pack run of the QA engineer's own; the real-time scenarios on a fake clock or
in a slow set).

**Tier changes: none.** Every checker had an accepted major; nothing escaped; the makers have
no escape.

**Lessons.** L-53 was due: applied (the four changes cost 57.91 against 51-98 and took 217
minutes against 90-210, over by the QA runs; nothing escaped; the Lead took 11 decisions
alone, each under `Decisions made for you`; the user came back during the run and added
B-109, R-07's time analysis and L-54; the grooming brief asks whether any decision has to
be undone). L-54 (work in parallel, explore ahead) is a trial until R-08; its rule was
corrected after its prompt audit (what each running job guards; drafts for a later session
go into the plan's rows).

**To the grooming:** B-106, B-107, B-109 (the user's), B-110 and B-111 (this retro's), and the
backlog research of 2026-12-02 (scopes and order for B-106, B-107, B-109).
