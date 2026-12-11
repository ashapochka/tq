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

## R-08 2026-12-03 | changes: choose-notification-channel, speed-up-qa, close-spec-review-findings, build-notifier, lessons-into-skills, add-devops-engineer, notebook-analytics, add-team-kpis | rows: 160

Eight changes since R-07, plus the two light-lane fixes of wave 6 (fix-red-and-guard-commands,
shorten-lock-waits). The ledger rows are 160: the window's 148 agent runs and 12 Lead
sessions. Costs are list-price equivalents.

| Agent | Runs | Cost | Per run | Accepted | Dismissed | Escaped | Accepted rated major or blocker |
|---|---|---|---|---|---|---|---|
| code-reviewer (opus / high) | 22 | 19.08 | 0.87 | 107 | 0 (2 notes) | 0 | yes (16 majors) |
| test-engineer (sonnet / low) | 56 | 14.57 | 0.26 | 2 spec-doubts, both settled in the design | 2 | 0 | – |
| prompt-auditor (opus / high) | 16 | 9.42 | 0.59 | 55 | 0 | 0 | yes (8 majors) |
| solution-architect (decide, review) | 7 | 7.32 | 1.05 | 30 | 0 | 0 | yes (10 majors) |
| devops-engineer (sonnet / medium) | 19 | 5.37 | 0.28 | 5 disputes and gaps, all acted on | 0 | 0 | yes (1 major test-dispute) |
| software-engineer (sonnet / medium) | 9 | 3.38 | 0.38 | none recorded | 0 | 0 | – |
| stack-evaluator (opus / high) | 2 | 2.35 | 1.18 | two options tables (ADR-27, ADR-33) | – | 0 | – |
| general-purpose stand-ins (spec-reviewer calibration) | 5 | 1.49 | 0.30 | on the fixtures | – | – | – |
| spec-reviewer (opus / medium) | 1 | 0.80 | 0.80 | 5 | 0 | 0 | yes (1 major) |
| ux-reviewer (opus / medium) | 2 | 0.79 | 0.40 | 13 | 0 | 0 | yes (2 majors) |
| Explore | 1 | 0.63 | 0.63 | – | – | – | – |
| qa-engineer (haiku / high) | 8 | 0.35 | 0.04 | 0 defects; 3 observations fixed | 1 (as designed) | 0 | – |
| Lead (12 sessions) | 12 | 197.42 (2026-12-02 on, R-07's tail and this retro included) | about 14 per change | – | – | – | – |

The eight changes cost 173.47 by the estimates record (4.68, 26.80, 13.62, 23.56, 13.87,
26.06, 36.72, 28.16), every one inside or under its estimate; their agents 61.92, the
light-lane fixes 3.61 more. The Lead averaged about 216,000 cached tokens a call
(58.2 million over 269 calls in add-team-kpis' session), so a call's cost follows the
session's length more than any one file: the change-lifecycle skill, 548 lines, is about 4%
of it.

KPIs, as the notebook shows them:

| KPI | Target | 1-2 | 3-10 | 11-18 | 19-26 | 27-34 | 35-42 (newest) |
|---|---|---:|---:|---:|---:|---:|---:|
| Turnaround | ≥ 80% | - | 100% ✓ | **75% ✗** | **75% ✗** | **75% ✗** | 100% ✓ |
| Cost per change | ≥ 90% | - | 100% ✓ | **75% ✗** | 100% ✓ | 100% ✓ | 100% ✓ |
| Escaped defects | 0 defects | - | - | - | - | - | - |
| QA pack time | ≤ 150 s | - | - | 29 s ✓ | 120 s ✓ | **543 s ✗** | **174 s ✗** |
| QA engineer time | ≤ 20 min | 4.6 min ✓ | 3.0 min ✓ | 11.9 min ✓ | **23.8 min ✗** | **109.2 min ✗** | 3.6 min ✓ |
| Lead's share of cost | trend | 0% | 73% | 72% | 70% | 69% | 70% |
| Time-box overruns | ≤ 10% | 0% ✓ | 0% ✓ | 7% ✓ | 3% ✓ | 2% ✓ | 0% ✓ |

**QA pack time, read against the reports (RK-31):** the window's `qa-end` passes were 190.7,
168.4, 756.5 (choose-notification-channel, the full pack before speed-up-qa), 178.7, 180.5,
124.2 and 64.2 s. The two since shorten-lock-waits (ADR-32) are 124.2 and 64.2 s, inside
QS-11's 150 s; the miss is the window's older passes, and no new fix is placed.

**Escapes: none.** No defect was found after a change's G2 in the window (the defect log
still ends at D-13).

**Outliers (B-124), from the notebook's tables and charts:**
- Code review on the notebook changes: $1.24 and $1.29 a run at notebook-analytics and
  add-team-kpis, against B-90's $0.80 (the light-lane reviews were $0.48 to $0.64). Cause:
  the review diff carries `notebooks/team-analytics.ipynb` with its base64 charts (1.26 MB
  of diff text at add-team-kpis). Placed: **B-127** (the review diff leaves out the
  notebooks' outputs), small, $3-6, 15-30 min, light lane.
- The Lead, 70% of the cost: driven by session length (above). It is already planned as
  decide-engine-level-2 (B-73), which moves maker runs out of the Lead's context; no
  second item.
- Agent runs at 6× the 1.3-minute median: the devops engineer at 8.2 and 7.7 minutes and the
  software engineer at 7.8 and 6.2, all inside their 10-minute boxes; each ran the gate
  command (about 40 s) more than once. split-test-sets (B-98) answers it; no new item.
- Tests: the two end-to-end lock-timeout tests (5.15 and 4.07 s) and the kernel tests;
  the QA scenarios QA-127 and QA-153 (slow set, ADR-28) and QA-135 and QA-134 (lock
  waits, already shortened by ADR-32). Covered by B-98, B-123 and ADR-32; no new item.

**Suite times:** one serial run of the suite takes 71.5 s (unit 47.7, end-to-end 14.5,
behavior 2.6; 64 s at R-07); every QA scenario alone takes 246.8 s over 207 scenarios (747
s at R-07, before the fake clock). **Kernel tests' sum: 14.8 s** (41 tests), against
RK-29's baseline of 27.0 s: no growth to report.

**Time boxes (L-40).** No run passed its time box (0 of 148). Medians and longest runs, in
minutes: test engineer 0.9 (5.5), software engineer 1.8 (7.8), devops engineer 1.3 (8.2),
code reviewer 2.4 (5.5), prompt auditor 1.4 (5.1), UX reviewer 1.5 (2.4), solution
architect 3.8 (4.5), stack evaluator 6.2 (7.4), QA engineer 0.6 (3.6). The boxes stay at 10
minutes and `other` at 20: a box at twice a median of 1 to 2 minutes would cut off the
makers' normal long runs (6 to 8 minutes).

**Tier changes: none.** Every checker with findings had an accepted major; the stack
evaluator gave options tables, no findings; no maker had an escape. The QA engineer meets
the down-one-step rule (8 changes, 3 accepted observations, all minor, nothing escaped),
but haiku / medium would put it further below the makers, which the guardrails escalate:
it goes to the grooming as a question, with the recommendation to keep haiku / high (its
runs cost $0.04 each).

**Skill sizes (step 5; first count, R-07's from its commit ae18ebe):** change-lifecycle
487 to 548, team-retro new at 78, build-and-environment new at 60, architecture-evaluation
63 to 70, findings-format 54 to 61, spec-writing 41 to 48, exploratory-testing 51 to 57,
tdd-red-green 38 to 44, diff-first-reading 33 to 38, review-checklist 52 to 53; the other
ten unchanged (effort-estimation 85, risk-assessment 64, prompt-audit 61, architecture-views
50, architecture-decisions 46, cli-ux-heuristics 45, architecture-design 44,
mutation-spot-check 42, work-record 36, docs-sync 26). change-lifecycle's 61 more lines are
about 1,000 tokens on each Lead call, about $0.05 a session at the cache-read price: no
split.

**Lessons.** L-54, L-55 and L-56 were due: all three applied, with their R-08 evidence
from the session transcripts (waits at most 3 to 4 minutes; no stale time box after L-55;
one silent stretch over 5 minutes after L-56). Each one's `applied in` place,
change-lifecycle's Starting agents, still states its rule. No new lesson. The Lead's own
process finding: the lessons record was edited through a Python heredoc, not the file
tools (L-20); no question to the user resulted.

**To the grooming:** B-127 (this retro's); B-115, B-116 and B-120, parked until this retro;
B-125, unplaced until the Lead's share has two windows (it has six now, flat at 69% to
73%); and the QA engineer's tier question.

## R-09 2026-12-07 | changes: delegate-lead-drafting, decide-engine-level-2, close-spec-review-findings-2, move-tests-into-areas, split-test-sets, separate-team-core, move-team-records, move-team-scripts | rows: 277

Eight changes since R-08, plus the five light-lane fixes of wave 7 (show-red-import-error,
trim-review-diff, warn-unread-transcripts, fix-racy-review-diff-test,
narrow-architecture-trigger). The ledger rows are 277: the window's 264 agent runs and 13
Lead sessions. Costs are list-price equivalents.

| Agent | Runs | Cost | Per run | Accepted | Dismissed | Escaped | Accepted rated major or blocker |
|---|---|---|---|---|---|---|---|
| code-reviewer (opus / high) | 32 | 27.39 | 0.86 | 105 over the eight changes | 1 (a seen-in-passing note) | 0 | yes (14 majors) |
| test-engineer (sonnet / low) | 87 | 22.91 | 0.26 | 6 spec-doubts, all minor | 0 | 0 | – |
| prompt-auditor (opus / high) | 24 | 13.54 | 0.56 | 39, and 3 seen in passing | 0 | 0 | yes (8 majors) |
| devops-engineer (sonnet / medium) | 49 | 12.06 | 0.25 | 10 test disputes and gaps, all acted on | 0 | 0 | yes (9 majors) |
| drafter (sonnet / medium) | 33 | 10.65 | 0.32 | – (drafts and gatherings) | – | 0 | – |
| solution-architect (decide, review) | 10 | 10.61 | 1.06 | 19 | 1 (a seen-in-passing note) | 0 | yes (9 majors) |
| general-purpose (stand-ins, scratchpad explorers) | 9 | 4.90 | 0.54 | – | – | – | – |
| ux-reviewer (opus / medium) | 8 | 2.72 | 0.34 | 14 | 0 | 0 | no (all minor) |
| spec-reviewer (opus / medium) | 2 | 1.97 | 0.99 | 21 (the whole-spec review of 2026-12-04 and close-spec-review-findings-2) | 0 | 0 | yes (3 majors) |
| stack-evaluator (opus / high) | 1 | 1.42 | 1.42 | one spike comparison (decide-engine-level-2) | – | 0 | – |
| qa-engineer (haiku / high) | 9 | 0.31 | 0.03 | 0 defects; 1 observation to B-134 | 2 observations | 0 | – |
| Lead (13 sessions) | 13 | 200.73 | 15.44 | – | – | – | – |

The eight changes cost 173.40 by the estimates record (26.40, 7.87, 12.69, 17.51, 25.76,
22.01, 30.32, 30.84), every one inside or under its estimate in cost and time. All runs of
the window: 309.21, the Lead 200.73 (65%).

KPIs, as the notebook shows them:

| KPI | Target | 1-2 | 3-10 | 11-18 | 19-26 | 27-34 | 35-42 | 43-50 (newest) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Turnaround | ≥ 80% | - | 100% ✓ | **75% ✗** | **75% ✗** | **75% ✗** | 100% ✓ | 100% ✓ |
| Cost per change | ≥ 90% | - | 100% ✓ | **75% ✗** | 100% ✓ | 100% ✓ | 100% ✓ | 100% ✓ |
| Escaped defects | 0 defects | - | - | - | - | - | - | - |
| QA pack time | ≤ 150 s | - | - | 29 s ✓ | 120 s ✓ | **543 s ✗** | **174 s ✗** | 106 s ✓ |
| QA engineer time | ≤ 20 min | 4.6 min ✓ | 3.0 min ✓ | 11.9 min ✓ | **23.8 min ✗** | **109.2 min ✗** | 3.6 min ✓ | 3.5 min ✓ |
| Lead's share of cost | ≤ 50% | 0% ✓ | **73% ✗** | **72% ✗** | **70% ✗** | **69% ✗** | **68% ✗** | **64% ✗** |
| Time-box overruns | ≤ 10% | 0% ✓ | 0% ✓ | 7% ✓ | 3% ✓ | 2% ✓ | 0% ✓ | 0% ✓ |

**Lead's share, read against the reports (RK-31):** 64% in the newest window, down from 68%,
the target of at most 50% not met. The reports put the Lead at 54% in move-team-scripts; the
window's Lead sessions also carry R-08's grooming and the light-lane fixes, which have no
agent share to offset them. The Lead's calls: 3,411 over 13 sessions, 21% reading or
searching (about 21% in add-team-kpis' session at R-08). B-129's comeback (ADR-35 rule 4 a)
is checked at R-10; B-141 adds the Lead's cost per phase so that check has its evidence.

**Escapes: none.** No defect was found after a change's G2 in the window (the defect log
still ends at D-13). The findings later review rounds made on earlier fixes, and the test
disputes the devops engineer raised, were found during VERIFY or BUILD: the designed checks,
not escapes (L-07).

**Outliers (B-124), from the notebook's tables and charts:**
- The Lead, 64% of the cost (above). Placed: **B-141** (below).
- Agent runs at 3× the 1.3-minute median or more: the devops engineer at 7.6 minutes in
  move-team-scripts (6×) and 5.5 in move-team-records, the solution architect at 6.8 (5×),
  the test engineer and the drafter at 5.7; all inside their boxes; the devops runs ran the
  gate more than once. No new item.
- Tests: the kernel tests (below) and the two end-to-end lock tests (5.22 and 4.11 s); the
  QA scenarios QA-127 and QA-153 (slow set, ADR-28) and QA-135 and QA-134 (lock waits,
  ADR-32). No new item: B-137 covers the kernel tests.

**Suite times:** one serial run of the suite: 88.8 s of test time over 5,522 tests (unit
66.5, end-to-end 18.0, behavior 4.3; 64.7 s at R-08 by the same sum), 101 s of wall time;
every QA scenario alone takes 272.2 s over 213 scenarios (246.8 s over 207 at R-08).
**Kernel tests' sum: 24.7 s** (49 tests) in the record, against 14.8 s (41 tests) at R-08;
two serial reruns of those files alone took 20.0 and 19.7 s, so about 5 s of real growth, at
ADR-33's threshold, and the rest is where the cold kernel start falls (the passing tests
rose from 0.52 to 4.02 s while the options test fell from 3.56 to 1.29 s). Goes to the user
at the grooming (ADR-33, RK-29).

**Time boxes (L-40).** No run passed its time box (0 of 264). Medians and longest runs, in
minutes: test engineer 0.9 (5.7), devops engineer 1.6 (8.2), drafter 0.7 (5.7), code
reviewer 2.2 (5.0), prompt auditor 1.5 (3.7), UX reviewer 0.6 (2.4), solution architect 3.2
(6.8), QA engineer 0.7 (3.6). The boxes stay at 10 minutes and `other` at 20, for R-08's
reason: twice a median of 1 to 2 minutes would cut off the makers' normal long runs (6 to 8
minutes).

**Tier changes: none.** Every checker with findings had an accepted major but the UX
reviewer: it ran in four changes of the window (14 accepted findings, all minor, nothing
escaped) and meets the down-one-step rule, but one step below opus / medium is sonnet /
high, below the guardrail that keeps every checker but the QA engineer on opus: it goes to
the grooming as a question, with the recommendation to keep opus / medium. The QA engineer
meets the rule again; it stays on haiku / high, as the user chose at the grooming after
R-08. The makers' disputes are the designed checks (L-07); the drafter has no findings, so
no evidence.

**Skill sizes (step 5):** change-lifecycle 548 to 609, team-retro 78 to 91,
architecture-decisions 46 to 50; the other seventeen unchanged (architecture-evaluation 70,
findings-format 61, build-and-environment 60, spec-writing 48, exploratory-testing 57,
tdd-red-green 44, diff-first-reading 38, review-checklist 53, effort-estimation 85,
risk-assessment 64, prompt-audit 61, architecture-views 50, cli-ux-heuristics 45,
architecture-design 44, mutation-spot-check 42, work-record 36, docs-sync 26).
change-lifecycle's 61 more lines are about 1,000 tokens on each Lead call, as at R-08: no
split.

**Lessons.** L-61 was due: applied, with its R-09 evidence (the drafter ran 33 times in the
window and took the gatherings and drafts; the Lead's share fell from 68% to 64%, its read
share stayed at 21%). Its `applied in` place, change-lifecycle's Starting agents, still
states its rule. No new lesson.

**Process findings:** the gathering drafter could not sum the test times record by layer
(its lane runs no python or awk), so the Lead summed them; B-141 makes the suite times
script print those sums. Both B-137's and B-140's triggers fired during move-team-scripts
(it moved `run_notebooks.py`, its tests and the scripts that write run records) and the
change did not take them; the grooming places them.

**To the grooming:** B-141 (this retro's); B-137 and B-140, whose triggers fired; the
kernel tests' growth; the UX reviewer's tier question.

## R-10 2026-12-08 | changes: publish-on-github, research-team-skills, close-spec-review-findings-3, add-skill-authoring-skill, add-subject-matter-expert, add-team-adoption-skill, split-change-lifecycle, check-skill-standard | rows: 197

Eight changes since R-09. The ledger rows are 197, counted as R-09 counted them: the
window's 185 agent runs and 12 Lead sessions (the report's 197 runs; its time boxes line
says 0 of 185). The window's ledger also holds session 96e00bb7, move-team-scripts, which
R-09 covered. Costs are list-price equivalents.

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | opus | high | 22 | 12,769,312 | 14.33 | 0.65 |
| devops-engineer | sonnet | medium | 10 | 6,990,566 | 2.72 | 0.27 |
| drafter | sonnet | medium | 37 | 10,451,525 | 8.02 | 0.22 |
| general-purpose | sonnet | medium | 43 | 13,611,391 | 8.98 | 0.21 |
| lead | opus | high | 12 | 372,875,241 | 131.92 | 10.99 |
| prompt-auditor | opus | high | 19 | 9,547,332 | 10.92 | 0.57 |
| qa-engineer | haiku | high | 7 | 8,914,657 | 1.42 | 0.20 |
| solution-architect | opus | medium | 3 | 2,371,012 | 3.15 | 1.05 |
| spec-reviewer | opus | medium | 2 | 1,071,998 | 1.75 | 0.87 |
| stack-evaluator | opus | high | 2 | 1,662,865 | 1.61 | 0.80 |
| test-engineer | sonnet | low | 38 | 14,437,288 | 7.88 | 0.21 |
| ux-reviewer | opus | medium | 1 | 94,939 | 0.17 | 0.17 |
| web-fetch | haiku | medium | 1 | 31,399 | 0.00 | 0.00 |

Total 192.87 over 197 runs.

KPIs, as the notebook shows them (newest window 51-58: 4 met, 2 not met, 1 without data):

| KPI | Target | 1-2 | 3-10 | 11-18 | 19-26 | 27-34 | 35-42 | 43-50 | 51-58 (newest) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Turnaround | ≥ 80% | - | 100% ✓ | **75% ✗** | **75% ✗** | **75% ✗** | 100% ✓ | 100% ✓ | 100% ✓ |
| Cost per change | ≥ 90% | - | 100% ✓ | **75% ✗** | 100% ✓ | 100% ✓ | 100% ✓ | 100% ✓ | **88% ✗** |
| Escaped defects | 0 defects | - | - | - | - | - | - | - | - |
| QA pack time | ≤ 150 s | - | - | 29 s ✓ | 120 s ✓ | **543 s ✗** | **174 s ✗** | 106 s ✓ | 101 s ✓ |
| QA engineer time | ≤ 20 min | 4.6 min ✓ | 3.0 min ✓ | 11.9 min ✓ | **23.8 min ✗** | **109.2 min ✗** | 3.6 min ✓ | 3.5 min ✓ | 17.7 min ✓ |
| Lead's share of cost | ≤ 50% | 0% ✓ | **73% ✗** | **72% ✗** | **70% ✗** | **69% ✗** | **68% ✗** | **64% ✗** | **68% ✗** |
| Time-box overruns | ≤ 10% | 0% ✓ | 0% ✓ | 7% ✓ | 3% ✓ | 2% ✓ | 0% ✓ | 0% ✓ | 0% ✓ |

**Lead's share, read against the reports (RK-31):** 68% in the newest window, up from 64% at
R-09 (target at most 50%). By phase, from `measures` (window changes only, the Lead's about
$113): VERIFY about 36%, BUILD 21%, PROPOSE 12%, rituals 12%, G2 9%, CLOSE 9%. Cause: wave
12's changes edited skill text, which no maker lane writes, so the Lead made the review and
prompt-audit fix rounds and ran the mutation checks in its own context (check-skill-standard's
acceptance: four mutation rounds). Fix placed: **B-161**.

**Cost per change, 88% (not met):** check-skill-standard cost $6.84 against $3-6 (four
test-engineer runs for a sendback and two rounds of minor test fixes; the Lead's session at
69%). Time ran below its estimate's lower bound in 7 of the 8 changes (estimates record rows
69-76): calibrate-estimates (B-148) is the next planned change and corrects the bias.

**Escapes: none.** No defect was logged in the window (qa/DEFECTS.md ends at D-13). The QA
engineer's own run-log heading broke the run-log check in three changes in a row (R-52
close-spec-review-findings-3, R-55 add-team-adoption-skill, R-56 split-change-lifecycle);
minor, caught by the gate. Fix placed: **B-160**. The acceptance reports:
close-spec-review-findings-3 (line 98): "QA's run entry R-52 had a free-text commit field in
its heading, which failed the run-log check (`test_the_real_run_log_is_consistent`) in the
`fixes` task"; add-team-adoption-skill (line 123): "its R-55 log heading put a parenthetical
after `commit: working-tree`... the QA files test failed in the devops run's gate";
split-change-lifecycle (line 103): "the R-56 heading broke the run-log format (text after
`commit:`); the gate caught it".

**Outliers (B-124):**
- The QA engineer's 17.7 min run in close-spec-review-findings-3 (a pack of 7 new scenarios
  plus the exploratory pass; inside its 20 min box): no fix.
- The devops engineer's 6.9 min in add-team-adoption-skill (inside its box): no fix.
- The tests' largest, the notebook runner's timeout test at 11.2 s (B-137's 10 s cell limit,
  accepted by the user under L-66): no fix.
- The QA scenarios' largest, QA-127 at 75 s and QA-153 at 65 s, both real-clock scenarios of
  the slow set (ADR-28): no fix.
- Fixes placed: B-160 and B-161.

**Suite times:** one serial run: 100.5 s over 5,952 tests (unit 62.6 s, end-to-end 16.2 s,
behavior 3.1 s), against R-09's 88.8 s over 5,522; the QA scenarios alone 249.4 s over 220,
against 272.2 s over 213. The full gate's pytest, which the plan's Watch asked to recheck at
R-10 after one run of 68.3 s: 31.8 s in check-skill-standard's last gate (its acceptance.md
line 31).

**Kernel tests' sum: 27.1 s** (8 files), against 24.7 s at R-09: +2.4 s, under the 5 s line
(ADR-33, RK-29), not escalated; the growth of about 9 s the user accepted from
fix-kernel-test-timeouts holds.

**Time boxes (L-40).** No run passed its time box (0 of 185). Medians and longest runs, in
minutes: test engineer 0.85 (8.1), drafter 0.65 (4.9), code reviewer 1.75 (4.7), devops
engineer 2.5 (6.9), prompt auditor 1.5 (4.3), QA engineer 0.6 (17.7), solution architect 3.2
(4.9). The boxes stay at 10 minutes and `other` at 20, for R-08's reason.

**Tier changes: none.** The code reviewer, the prompt auditor and the solution architect each
had accepted majors. The spec reviewer (one change; its other run was the whole-spec review)
and the UX reviewer (one change) have too little evidence. The QA engineer had one accepted
minor observation, but its own run-log heading slipped past it in three changes, so "nothing
escaped" does not hold; it stays on haiku / high. The makers' disputes are the designed checks
(L-07); the drafter and the stack evaluator have no findings.

**Skill sizes (step 5):** change-lifecycle's core fell from 609 to 172 lines (its seven phase
files hold 587, read per phase), so each Lead call loads about 7,000 fewer tokens of it; new:
skill-authoring 149, team-adoption 217; grew: prompt-audit 61 to 69, effort-estimation 85 to
88, team-retro 91 to 95. No split.

**Lessons.** Due at R-10, each measured and applied:
- L-61: applied, the target still not met (see the Lead's share above).
- L-64: applied; the window's ten acceptances are all on `origin/main`, nothing stood ahead
  of the remote at the retro.
- L-65: applied; the five requested backlog and plan edits were committed and pushed.
- L-66: applied; the three fixes of wave 9 cost $17.85 against $10-22, about 81 minutes
  against 60-120, and the user reversed nothing; the authorization has lapsed.
- L-67: applied; the six CLOSEs after it left no finished wave in the plan and one day of
  history each.
- L-68: applied; each of the five CLOSEs after it gave the KPI update in its message.
- L-69: applied; split-change-lifecycle had three denials, each as designed, and
  check-skill-standard none; one chained verify run was missed (B-159 holds it).
No new lesson.

**B-129 (ADR-35 rule 4 a):** the lead-share KPI is above 50%. Rule 4's count of BUILD calls
per maker task group came to 6.0 pooled over the seven changes with a BUILD (about 72 over 12
groups), 1.7 to 10.5 per change, median 8. Rule 4's own marker for VERIFY, a change's first
`review diff` row, no longer works since L-61 (the drafter's snapshot at PROPOSE is now that
row), so the count ran from the red check to the first full gate. Counted with all the Lead's
calls, BUILD runs 24 to 63 calls per group, so level 2's two saved calls would be well under
a third. To the grooming as a question.

**Process findings:** `measures` counts 20 stale timers over 12 sessions (L-55: a time box
not stopped when its run reported); 8 agent runs have no work record (the `work` footer).

**To the grooming:** B-159 (its trigger, the next retro, fired); B-160 and B-161 (this
retro's); the B-129 question.

## R-11 2026-12-09 | changes: calibrate-estimates, offload-verify-checks, tune-team-skills, research-debugging-skill, close-spec-review-findings-4, improve-user-interviews, qa-exact-clock, choose-what-to-start | rows: 158

Eight archived changes since R-10, plus the light-lane fixes split-lead-share-kpi,
settle-guard-prompt-words and write-qa-log-heading (commits fcd9210, e2f708a, 396b674).
The ledger rows are 158: the 146 agent runs and 12 Lead sessions of `report --since
2026-12-08`. That window also holds R-10's own part (split-change-lifecycle 23 runs,
check-skill-standard 12, the 12-08 adhoc runs before 15:45Z, and the Lead sessions
f22a0ba8, a8e011d7 and 766e85d7), which R-10 covered. Costs are list-price equivalents.

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| claude-code-guide | haiku | medium | 1 | 96,770 | 0.01 | 0.01 |
| code-reviewer | opus | high | 15 | 9,389,446 | 10.36 | 0.69 |
| devops-engineer | sonnet | medium | 10 | 6,205,038 | 2.36 | 0.24 |
| drafter | sonnet | medium | 33 | 14,585,638 | 8.18 | 0.25 |
| general-purpose | sonnet | medium | 19 | 4,629,852 | 3.55 | 0.19 |
| lead | opus | high | 12 | 276,188,598 | 103.42 | 8.62 |
| prompt-auditor | opus | high | 20 | 9,021,050 | 11.19 | 0.56 |
| qa-engineer | haiku | high | 10 | 7,698,423 | 0.46 | 0.05 |
| solution-architect | opus | medium | 2 | 1,028,924 | 1.70 | 0.85 |
| spec-reviewer | opus | medium | 2 | 858,608 | 1.70 | 0.85 |
| stack-evaluator | opus | high | 1 | 829,186 | 0.84 | 0.84 |
| test-engineer | sonnet | low | 32 | 11,608,881 | 6.26 | 0.20 |
| ux-reviewer | opus | medium | 1 | 183,184 | 0.30 | 0.30 |

Total 150.33 over 158 runs.

KPIs, as the notebook shows them (newest window 59-66: 3 met, 4 not met, 1 without data):

| KPI | Target | 1-2 | 3-10 | 11-18 | 19-26 | 27-34 | 35-42 | 43-50 | 51-58 | 59-66 (newest) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Turnaround | ≥ 80% | - | 100% ✓ | **75% ✗** | **75% ✗** | **75% ✗** | 100% ✓ | 100% ✓ | 100% ✓ | **75% ✗** |
| Cost per change | ≥ 90% | - | 100% ✓ | **75% ✗** | 100% ✓ | 100% ✓ | 100% ✓ | 100% ✓ | **88% ✗** | **38% ✗** |
| Escaped defects | 0 defects | - | - | - | - | - | - | - | - | - |
| QA pack time | ≤ 150 s | - | - | 29 s ✓ | 120 s ✓ | **543 s ✗** | **174 s ✗** | 106 s ✓ | 101 s ✓ | 98 s ✓ |
| QA engineer time | ≤ 20 min | 4.6 min ✓ | 3.0 min ✓ | 11.9 min ✓ | **23.8 min ✗** | **109.2 min ✗** | 3.6 min ✓ | 3.5 min ✓ | 17.7 min ✓ | 4.5 min ✓ |
| Lead's share of cost in team changes | ≤ 70% | 60% ✓ | 63% ✓ | 69% ✓ | 60% ✓ | **91% ✗** | 65% ✓ | 61% ✓ | 62% ✓ | **83% ✗** |
| Lead's share of cost in other changes | ≤ 40% | **76% ✗** | **62% ✗** | **56% ✗** | **63% ✗** | **65% ✗** | **64% ✗** | **54% ✗** | **58% ✗** | **61% ✗** |
| Time-box overruns | ≤ 10% | 0% ✓ | 0% ✓ | 7% ✓ | 3% ✓ | 2% ✓ | 0% ✓ | 0% ✓ | 0% ✓ | 1% ✓ |

**Cost per change, 38%, and the Lead's share in team changes, 83% (not met), read against
the reports (RK-31):** mostly a measurement artifact. Wave 12's four changes ran back to
back in one Lead session (f5ebfe23, $18.09), and each change's actual took the whole
session's Lead cost: offload-verify-checks $11.33, tune-team-skills $15.18,
research-debugging-skill $18.09, with Lead shares of 87%, 92% and 90%. Their agents cost
$8.18 in all; with the one session, about $26 against the four's $19-40. Real overruns:
qa-exact-clock $11.12 against $6-9 and choose-what-to-start $11.68 against $4-8 (its
acceptance says $9.81; the estimates row was set after its closing drafter run). A picked
run (L-73) also runs its changes in one session, so the artifact will grow. Fix placed:
**B-177**.

**The Lead's share in other changes, 61% (not met in any window):** by phase (`measures`),
the light-lane fixes spend most of the Lead's cost in VERIFY: write-qa-log-heading 104 calls
and $4.61 of $5.85, settle-guard-prompt-words 78 calls and $3.79, split-lead-share-kpi 55
calls and $3.03. The light lane does not use VERIFY's offloaded mutation runner (the ledger
shows no general-purpose run for them), so the Lead runs the reviewer's mutations and the
fix rounds in its own context. qa-exact-clock 65%, close-spec-review-findings-4 61%. Fix
placed: **B-178**.

**Turnaround, 75% (not met):** qa-exact-clock 28 min against 10-20 and choose-what-to-start
about 25 min against 10-20; the time ratio of the newest window is 0.91, inside the band: no
fix.

**Bias** (`bias`):

| Changes | Cost below | Cost inside | Cost above | Cost ratio | Time below | Time inside | Time above | Time ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1-2 | 0 | 0 | 0 | - | 0 | 0 | 0 | - |
| 3-10 | 0 | 1 | 0 | 0.97 | 1 | 0 | 0 | 0.31 |
| 11-18 | 2 | 4 | 2 | 0.80 | 5 | 1 | 2 | 0.52 |
| 19-26 | 6 | 2 | 0 | 0.61 | 1 | 5 | 2 | 0.83 |
| 27-34 | 4 | 4 | 0 | 0.69 | 0 | 6 | 2 | 1.08 |
| 35-42 | 4 | 4 | 0 | 0.72 | 5 | 3 | 0 | 0.60 |
| 43-50 | 4 | 4 | 0 | 0.66 | 7 | 1 | 0 | 0.50 |
| 51-58 | 5 | 2 | 1 | 0.62 | 7 | 1 | 0 | 0.31 |
| 59-66 | 1 | 2 | 5 | 1.55 | 2 | 4 | 2 | 0.91 |

Cost correction: none (the two newest windows' ratios, 0.62 and 1.55, are not both below
0.80 or both above 1.25).
Time correction: none (the two newest windows' ratios, 0.31 and 0.91, are not both below
0.80 or both above 1.25).

The `Correction` line stays cost x0.66, time x0.50: `bias` printed none for both, and the
newest window still holds calibrate-estimates, the change that set it. The cost ratio of
1.55 is inflated by the shared-session artifact above.

**Escapes: none.** No defect was logged in the window (qa/DEFECTS.md ends at D-13). Possible
escapes judged: the QA engineer's run-log heading broke the check a fourth time (R-62,
close-spec-review-findings-4), minor, caught by the gate, and B-160 has since made the
heading the runner's job; the design's year in qa-exact-clock's D7 and the privacy wording
in improve-user-interviews were found by the devops engineer and the prompt auditor in the
designed checks, and the backlog no longer names the condition; choose-what-to-start's
majors were in the Lead's own fixes, found by the prompt auditor as designed; the watch
end-to-end flake (B-176) is a test that fails under load, not a defect in the window's work.

**Outliers (B-124):**
- The prompt auditor's 10.7 min in choose-what-to-start (round-2 rerun, 27 tool calls over 9
  files; the window's one overrun): no fix.
- The drafter's 5.0 min (close-spec-review-findings-4), the devops engineer's 4.8 min
  (calibrate-estimates), the QA engineer's 4.5 min (close-spec-review-findings-4) and the
  stack evaluator's 4.1 min (research-debugging-skill), all inside their boxes: no fix.
- The tests' largest, the notebook timeout test at 11.4 s (accepted under L-66), and the two
  lock-wait end-to-end tests at 5.2 s and 4.1 s (real lock timeouts, B-118 shortened them):
  no fix.
- The QA scenarios' largest, QA-127 at 75.5 s and QA-153 at 65.3 s, the real-clock slow set
  (ADR-28), and QA-135 at 15.3 s (lock waits): no fix.
- Fixes placed: B-177 and B-178.

**Suite times:** one serial run: 107.9 s over 6,217 tests (unit 63.3 s, end-to-end 17.1 s,
behavior 4.0 s), against R-10's 100.5 s over 5,952 (62.6, 16.2, 3.1); the QA scenarios alone
267.8 s over 230, against 249.4 s over 220.

**Kernel tests' sum: 21.7 s** (8 files), against 27.1 s at R-10: -5.4 s, not escalated.

**Time boxes (L-40).** One overrun of about 103 runs: the prompt auditor's 10.72 min against
10 in choose-what-to-start (cause above; a minor process finding). Medians and longest runs,
in minutes: test engineer 0.51 (4.05), drafter 0.55 (5.05), code reviewer 1.95 (3.40),
devops engineer 1.72 (4.84), prompt auditor 1.76 (10.72), QA engineer 0.79 (4.54),
general-purpose 0.41 (0.98), solution architect 3.11 (3.11). The boxes stay at 10 minutes and
`other` at 20, for R-08's reason.

**Tier changes: none.** The code reviewer, the prompt auditor and the solution architect had
accepted majors. The spec reviewer and the UX reviewer ran in one change each (too little
evidence). The QA engineer's own run-log heading slipped once more, so "nothing escaped"
does not hold; it stays on haiku / high. The makers' disputes are the designed checks
(L-07); the drafter, the stack evaluator and the mutation runs have no findings.

**Skill sizes (step 5):** change-lifecycle's core grew from 172 to 204 lines (Asking the user
and the start choice), its phase files from 587 to 706; effort-estimation 88 to 101;
team-retro 95 to 112; team-adoption 217 to 219; unchanged: skill-authoring 149, prompt-audit
69. First counted now: mutation-spot-check 46, architecture-decisions 50,
architecture-design 44, architecture-evaluation 70, architecture-views 50,
build-and-environment 60, cli-ux-heuristics 45, diff-first-reading 38, docs-sync 26,
exploratory-testing 63, findings-format 61, review-checklist 53, risk-assessment 64,
spec-writing 48, tdd-red-green 50, work-record 36. The Lead's cost per session fell from
$10.99 to $8.62, so no split. `skill-doctor` (the user's run at the grooming of 2026-12-09, the last 7 days of sessions on this machine): the listing's context cost per skill is about 30 to 180 tokens a turn (change-lifecycle about 180, team-adoption and arch-docs about 130, effort-estimation, mutation-spot-check, architecture-evaluation and build-and-environment about 120); invoked in the period: change-lifecycle (60 uses), qa (27), spec-review (14), architect (10), skill-authoring (2), team-retro (2), stack (1), and the user-level openspec-explore, -apply-change, -archive-change and -propose; shown as not invoked: the project skills architecture-decisions, architecture-design, architecture-evaluation, architecture-views, build-and-environment, cli-ux-heuristics, diff-first-reading, docs-sync, effort-estimation, exploratory-testing, findings-format, mutation-spot-check, prompt-audit, review-checklist, risk-assessment, spec-writing, tdd-red-green, team-adoption, work-record and the commands consult and deliver, and 12 user-level skills. The report counts only the Skill tool's invocations: the agents load their skills through their frontmatter, which it does not see, so "not invoked" here does not mean unused. This is the first report recorded; it counts from the next grooming.

**Lessons.** Due at R-11, each measured:
- L-70: applied; the four changes cost about $26 against $19-40, took 54 min against 90-180,
  had 9 questions decided alone, and the user reversed none.
- L-72: applied; write-qa-log-heading was pushed unasked and not denied.
- L-73: applied; the one bare start got the list; no run picked yet, measured again at R-12.
No new lesson.

**B-163 (mutation runs, parked until R-11):** 4 runs on the sonnet general-purpose runner,
$0.67 in all, 0.35 to 0.98 min, 20 of 20 mutations caught, none survived; to the grooming
with the recommendation to close it with no new agent and no model change.

**B-129 (ADR-35 rule 4 a):** the Lead's share in other changes is above 40%, but BUILD runs
about 7 Lead calls per maker task group in close-spec-review-findings-4 (21 over 3 groups)
and 22 in qa-exact-clock (67 over 3), above rule 4 a's 6: the comeback condition does not
hold; it stays parked.

**Process findings:** 7 stale timers over 12 sessions (R-10: 20); 4 agent runs without a work
record; 1 silent stretch of 8.7 min (70ef5c2f); this retro's first drafter report did not
arrive (its hand-back pointed to a message that was not sent) and was sent again on request.

**To the grooming:** B-163 (its trigger fired), B-176, B-177 and B-178 under "Not yet
placed"; the `/skill-doctor` request.

## R-12 2026-12-11 | changes: add-performance-review, review-test-parametrization, tidy-guard-tests, add-code-metrics, clarify-spec-wording, regroup-spec-requirements, add-root-cause-method, explain-numeric-date-refusal, offload-light-lane-verify, place-show-and-watch-scenarios | rows: 334

Ten archived changes since R-11, plus the light-lane fixes charge-own-session-share,
guard-accepts-picked-run, red-accepts-passing-only, show-qa-fail-diff, fix-watch-e2e-timeout,
kpis-missing-change-hint, tidy-team-times-tests, merge-equal-steps, tidy-records-tests,
tidy-due-tests, fix-notebook-kernel-flake and raise-python-floor (gather.md gives no commits).
The ledger rows are 334: the 316 agent runs and 18 Lead sessions of `report --since
2026-12-09`. That window also holds R-11's own day (choose-what-to-start,
close-spec-review-findings-4, improve-user-interviews, qa-exact-clock and R-11's drafter),
which R-11 covered. Costs are list-price equivalents.

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| claude-code-guide | haiku | medium | 1 | 96,770 | 0.01 | 0.01 |
| code-reviewer | opus | high | 42 | 29,668,799 | 31.81 | 0.76 |
| devops-engineer | sonnet | medium | 33 | 32,252,862 | 10.27 | 0.31 |
| drafter | sonnet | medium | 46 | 29,483,247 | 14.71 | 0.32 |
| general-purpose | sonnet | medium | 48 | 12,301,330 | 7.77 | 0.16 |
| lead | opus | high | 18 | 591,367,413 | 206.32 | 11.46 |
| prompt-auditor | opus | high | 27 | 14,278,903 | 15.83 | 0.59 |
| qa-engineer | haiku | high | 13 | 14,384,662 | 0.63 | 0.05 |
| software-engineer | sonnet | medium | 3 | 567,573 | 0.29 | 0.10 |
| solution-architect | opus | medium | 4 | 4,439,429 | 3.92 | 0.98 |
| spec-reviewer | opus | medium | 5 | 1,299,103 | 2.90 | 0.58 |
| stack-evaluator | opus | high | 2 | 2,681,186 | 2.11 | 1.06 |
| subject-matter-expert | opus | medium | 4 | 1,257,672 | 1.49 | 0.37 |
| test-engineer | sonnet | low | 79 | 40,567,163 | 18.58 | 0.24 |
| ux-reviewer | opus | medium | 9 | 1,943,766 | 3.07 | 0.34 |

Total 319.70 over 334 runs.

KPIs, as the notebook shows them (newest window 67-76: 4 met, 3 not met, 1 without data):

| KPI | Target | 47-56 | 57-66 | 67-76 (newest) |
|---|---|---:|---:|---:|
| Turnaround | ≥ 80% | 100% ✓ | 80% ✓ | **70% ✗** |
| Cost per change | ≥ 90% | 100% ✓ | **40% ✗** | **80% ✗** |
| Escaped defects | 0 defects | - | - | - |
| QA pack time | ≤ 150 s | 96 s ✓ | 94 s ✓ | 120 s ✓ |
| QA engineer time | ≤ 20 min | 17.7 min ✓ | 4.5 min ✓ | 3.4 min ✓ |
| Lead's share of cost in team changes | ≤ 70% | 59% ✓ | **77% ✗** | 53% ✓ |
| Lead's share of cost in other changes | ≤ 40% | **55% ✗** | **61% ✗** | **55% ✗** |
| Time-box overruns | ≤ 10% | 0% ✓ | 1% ✓ | 0% ✓ |

Newest window 67-76: turnaround 70% and cost per change 80% not met, the Lead's share in
other changes 55% not met in any window; the rest met; escaped defects no data.

**Bias** (`bias`):

| Changes | Cost below | Cost inside | Cost above | Cost ratio | Time below | Time inside | Time above | Time ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1-6 | 0 | 0 | 0 | - | 0 | 0 | 0 | - |
| 7-16 | 1 | 5 | 1 | 0.85 | 5 | 1 | 1 | 0.50 |
| 17-26 | 7 | 2 | 1 | 0.63 | 2 | 5 | 3 | 0.83 |
| 27-36 | 5 | 5 | 0 | 0.69 | 1 | 7 | 2 | 1.06 |
| 37-46 | 5 | 5 | 0 | 0.68 | 8 | 2 | 0 | 0.46 |
| 47-56 | 6 | 4 | 0 | 0.66 | 8 | 2 | 0 | 0.43 |
| 57-66 | 2 | 2 | 6 | 1.50 | 4 | 4 | 2 | 0.80 |
| 67-76 | 1 | 7 | 2 | 1.14 | 2 | 5 | 3 | 0.86 |

Cost correction: none (the two newest windows' ratios, 1.50 and 1.14, are not both below
0.80 or both above 1.25).
Time correction: none (the two newest windows' ratios, 0.80 and 0.86, are not both below
0.80 or both above 1.25).

The `Correction` line stays cost x0.66, time x0.50 (no correction printed).

**Time boxes (L-40).** Two overruns, both on R-11's day: the prompt auditor's 10.72 min
against 10 (a 9-minute gap with no tool call between calls 9 and 10; work about 1.5 min;
R-11 already counted it) and the drafter's 55.78 min against `other`'s 20 (R-11's gathering
drafter, a resumed run: about 44 minutes waiting between briefs, about 11 minutes of work).
The boxes stay at 10 minutes and `other` at 20.

**Outliers.**
- The drafter's 55.78 min is the resumed run's clock, which counts the wait between briefs
  as work: fix placed, **B-206**.
- Turnaround 70% (not met) and cost per change 80% (not met), read against the acceptance
  reports and the estimates record: turnaround missed in 3 of 10, add-performance-review
  (70 min against 15-55), add-code-metrics (78 against 25-50) and review-test-parametrization
  (37 against 20-30); cost per change missed in 2 of 10, the window's two large changes,
  add-performance-review ($39.44 against $17-28) and add-code-metrics ($36.02 against
  $9-26), both of 47 counted drivers. `bias` prints no correction
  for the window, so no item beyond the estimate rule already in `effort-estimation`.
- The Lead's share in other changes, 55% (not met in any window): no new item beyond B-205
  and B-199, which act on it (the Lead's shell edits, timers and reports; the makers' checks
  the Lead runs when the rewritten command is denied).

**Suite times:** 6,538 rows, 124.6 s (end-to-end 15.1, behavior 3.4, unit 85.3); the QA
pack 240 rows, 265.0 s.

**Kernel tests' sum: 23.7 s** (8 files), against 21.7 s at R-11: +2.0 s, inside the 5 s bar,
not escalated.

**Code metrics** (first to last row of the window): src code +4, functions +1; tests code
+4641, functions +463, mi_mean +0.37; scripts code +1472, functions +108, cc_mean +0.08;
other columns n/a.

**Tier changes: none.** The spec reviewer qualifies for a step down (all 24 accepted
findings minor, nothing escaped), but opus/medium down one step is sonnet/high, which
breaks the guardrail that every checker stays on opus or above: escalated to the user at
the grooming, with the recommendation that it stays.

**The performance review.** Subjects: code-reviewer, devops-engineer, drafter, lead,
prompt-auditor, qa-engineer, spec-reviewer, test-engineer, ux-reviewer. Its cost $10.78 in
17 agent runs (performance-reviewer 9 runs $8.77; self-evaluations $2.01; `report
--change retro-12`). Its items: B-199 to B-205. The record is
`records/team/retro/R-12/performance-review.md`.

**Lessons.** L-73 and L-74: their evidence is extended with R-12's measures. No new lesson.

**Skill sizes:** change-lifecycle's core grew from 204 to 221 lines, its phase files from
706 to 733; effort-estimation 101 to 108; team-retro 112 to 155; exploratory-testing 63 to
69; tdd-red-green 50 to 98; performance-review 81 (new); the rest unchanged. No split:
the Lead's cost per session rose from $8.62 to $11.46, but the core's 17 more lines are a
small part of a session's context; the rise follows the longer sessions (916d917a, a
picked run of five changes, 510 calls), and team-retro and tdd-red-green load once per
retro or per maker run.

`skill-doctor`: not run (the user ran `/skill-doctor` at the grooming, but its report
was not pasted with the answer).

**Process findings:** 42 stale timers over 18 sessions (R-11: 7 over 12), 36 of them in one
session (62deaec2); 1 silent stretch of 8.7 min (70ef5c2f); 17 agent runs without a work
record (the `work` footer).

**To the grooming:** B-199 to B-206 under "Not yet placed" (with B-197 and B-198: 10 items);
the spec reviewer's tier question. This retro ends with the grooming of 2026-12-11; its
plan brief waits for the user.
