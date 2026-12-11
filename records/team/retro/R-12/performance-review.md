# Performance review R-12 (2026-12-11)

## code-reviewer

### Evidence
42 runs, $31.81, $0.76 per run in the ledger since 2026-12-09 (R-11: 15 runs, $0.69). KPI window 67-76: 23 runs (11 before), findings kept 98% (93%), role overruns 0% (0%), cost per run $0.70 ($0.59), run minutes median 2.20 (1.95), longest 8.18 (3.40) against a 10-minute box. Escaped defects: no data. Sampled runs: a98e860b6d298d4de, aba3755647a605208, a254ca1d780e97459.

### Evaluation
Performs well. Findings kept rose from 93% to 98% (2 of about 190 dismissed), with about 23 major, and it found defects older than the change (CR-A-F01, the untrue `25/11` refusal). Weak sides: cost per run rising (hypothesis: bigger inputs, not behaviour); search detours of about 9 calls in 72 sampled calls; the profile read skipped in 3 of 3 sampled runs. Only 3 of 42 runs are condensed, so confidence is medium.

### Self-evaluation
Says what it finds holds up (98% kept) and nothing escaped in the window, but it costs more per run and breaks `diff-first-reading` in places. It reads its 88% minor findings as a possible cause of the missed turnaround and Lead-share KPIs, and names two older message and assertion escapes as its own. It makes seven proposals; its first says a review "can reach 40 blocks".

### Judgement
Compare verdict: performs well. The "40 blocks" premise is wrong: the 40 findings of review-test-parametrization came from five runs (`openspec/changes/archive/2026-12-09-review-test-parametrization/acceptance.md`). The link from minor findings to the team KPIs has no evidence. The `25/11` text was part of the contract (another lane's check), so that proposal is rejected; the "gates" assertion is squarely this lane. Five of seven proposals rejected, two kept as minor. Lead's decision: performs well; F-01 and F-02 accepted.

### Proposals
- Reword the profile read to state its purpose and when it may be skipped (.claude/agents/code-reviewer.md:22; small, $2-4, 5-10 min) B-203
- Add the Tests question whether an assertion on a message tells a case apart from its neighbours (.claude/skills/review-checklist/SKILL.md; small, $2-4, 5-10 min) B-203

## devops-engineer

### Evidence
33 runs, $10.27, $0.31 per run in the ledger (R-11: 10 runs, $0.24). KPI window 67-76: 15 runs (5 before), runs per group 1.4 (1.5), role overruns 0% (0%), cost per run $0.30 ($0.19), run minutes median 1.49 (1.72), longest 6.94 (4.84) against a 10-minute box. Escaped defects: no data. Sampled runs: aec60253706d7d4b4, adf005c20bf8938cd, ac8c7791f9148c90e.

### Evaluation
Does its job well: 0 overruns in 33 runs, a shorter median, one test-dispute in add-code-metrics upheld, and a tight 23-call run (ac8c7791f9148c90e). Weak side: the shell. In the two long add-code-metrics runs about 9 calls went to denied command forms and 3 to searches outside the repository. Step 1 of the agent file (confirm red) contradicts `tdd-red-green`, and no sampled run tested before its first edit. Cost per run rose 58% (hypothesis: the long runs). Only 3 of 33 runs are condensed.

### Self-evaluation
Reports a high error rate in the big runs (20 errors in 71 calls in aec60253706d7d4b4), a 12-call debugging loop, wrong command forms and late structure-map and size-limit failures. It concludes it should "always pass an absolute path" and makes seven proposals, among them a lane hook that accepts the `rtk`-prefixed form.

### Judgement
Compare verdict: performs well. The absolute-path lesson is wrong: the denial at adf005c20bf8938cd call 18 was a pipe to `head`, and relative paths work elsewhere in the same runs. The "probe file" claim does not match the pack (the Write outside the repository errored, nothing was run). Four of seven proposals rejected; the `rtk` conflict is added as its own finding, and the size limit is placed in the profile. Lead's decision: performs well; F-01, F-02 and F-04 accepted; F-03 accepted as the guard item.

### Proposals
- Add the denied forms the subject reached for to the table, and tell it to rerun truncated output narrowed and never search outside the repository (.claude/agents/devops-engineer.md:130; small, $2-4, 5-10 min) B-201
- Make step 1 agree with `tdd-red-green` on who confirms red (.claude/agents/devops-engineer.md:57; small, $2-4, 5-10 min) B-201
- State the 200-line module limit and its test in the profile (docs/team/profile.md; small, $2-4, 5-10 min) B-201
- Let the lane guard treat a leading `rtk` before an allowed command as that command (scripts/claude_guard.py; small, $3-8, 5-15 min) B-199

## drafter

### Evidence
46 runs, $14.71, $0.32 per run in the ledger (R-11: 33 runs, $0.25). KPI window 67-76: 27 runs (27 before), role overruns 0% (0%), cost per run $0.20 ($0.15), run minutes median 0.75 (0.55), longest 55.78 (5.05) against a 20-minute box. Escaped defects and findings kept: not applicable. Sampled runs: a4c60dd3c5ca00d46, a4544c40658f47327.

### Evaluation
Does its job well: no finding against its drafts in ten changes and twelve light-lane fixes, a fast in-lane draft (24 calls, 1.0 min, validated), and a clean recovery from refused searches. One pattern: every search goes through Bash (zero Grep or Glob tool calls in either run), where the `rtk` rewrite and the lane hook deny or condense it, which led to denied calls, two whole-file reads and one incomplete gathering. The 55.78-minute run is a resumed run's clock, not slow work. Only 2 of 46 runs are condensed.

### Self-evaluation
Names the hook friction it handled slowly, repeated validation failures, a gather that grew past its brief, a whole-file read of `records/team/agent-times.csv` after grepping its rows, and repeated handbacks. It makes six proposals, among them a scenario-name length rule in `spec-writing` and a guard change.

### Judgement
Compare verdict: performs well; its one pattern is search friction. The repeated-handback claim does not hold (one report per brief; the second delivery re-sent a report that did not arrive). The cause of the denials at calls 2-5 stays unconfirmed. Four of six proposals declined; the final proposal is the Grep and Glob tools, no retry of a denied form, and record rows instead of whole files. Lead's decision: the compare's final proposal accepted; its 55.78-minute overrun is the resumed run's clock (the outlier review's B-206).

### Proposals
- Point the drafter to the Grep and Glob tools, Read with offset, no retry of a denied form, and the window's rows of a record file (.claude/agents/drafter.md:51; small, $2-4, 5-10 min) B-204

## lead

### Evidence
18 sessions, 3,962 calls, $206.32, $11.46 per session in the ledger (R-11: 12 sessions, $8.62). KPIs, newest window 67-76: turnaround 70% (80% before, not met), cost per change 80% (40%, not met), escaped defects no data, QA pack time 120 s, QA engineer time 3.4 min, Lead's share in team changes 53% (77%, met), Lead's share in other changes 55% (61%, not met in any window), time-box overruns 0%. Session measures: 25% reads or searches, 4 waits (8.6 min), 42 stale timers (36 in 62deaec2). Sampled sessions: 62deaec2, 56b4a94e, a7760bf8.

### Evaluation
Runs the lifecycle well, with recurring weak spots: it starts agents in parallel, checks claims before trusting them and keeps its lane after maker runs. Against that: shell edits against L-20 (0 Edit calls in 156 for 62deaec2, about 20 scripted edits, some failing partway); box timers longer than the box and stopped by pattern kill; acceptance report sections written without the drafter, with wrong counts once; process findings recorded with no class, so the `rtk` conflict recurred with no backlog item. Only 3 of 18 sessions are condensed.

### Self-evaluation
Names the Lead's share in other changes, the self-written acceptance report, shell edits against L-20 and 36 stale timers in one session. Proposes that the maker guard accept the `rtk`-prefixed form, and that a picked run of more than 3 changes hand over to a fresh session, because session 916d917a ran 510 calls and needed a compaction.

### Judgement
Compare verdict: the two evaluations agree on the main weak sides. The timers were stopped promptly but by the wrong means (hypothesis). The session hand-off is not supported: per-call Lead cost in the long session is not higher than elsewhere, and three of its changes cost within or below their estimates. Four proposals kept, the guard fix added. Lead's decision: F-01 to F-04 accepted; F-05 accepted as the guard item; the self-evaluation's proposal to hand a picked run of more than 3 changes to a fresh session is dismissed, because the pack shows no higher per-call cost in the long session and the run is the user's rule (L-73).

### Proposals
- Give the observed failure as the reason for the file-tool rule, keep queued edits as old/new pairs, tick tasks with Edit (.claude/skills/change-lifecycle/SKILL.md:119; small, $2-4, 5-10 min) B-205
- Give every process finding a class: a backlog item, or "Decisions for you", or cite the existing item (.claude/skills/change-lifecycle/accept.md:63; small, $2-4, 5-10 min) B-205
- Tie the timer to the role's box, one per distinct box, stopped with TaskStop (.claude/skills/change-lifecycle/agents.md:84; small, $2-4, 5-10 min) B-205
- Allow the Lead to write a small acceptance report's sections, checking each count against the saved outputs (.claude/skills/change-lifecycle/accept.md:12; small, $2-4, 5-10 min) B-205
- Let the maker guard strip one leading `rtk` word before matching (scripts/guard_makers.py:97; small, $2-6, 5-15 min) B-199

## prompt-auditor

### Evidence
27 runs, $15.83, $0.59 per run in the ledger (R-11: 20 runs, $0.56). KPI window 67-76: 12 runs (15 before), findings kept 100% (100%), role overruns 0% (7%), cost per run $0.43 ($0.57), run minutes median 2.04 (1.76), longest 10.72 (the same run, R-11's day) against a 10-minute box. Escaped defects: no data. Sampled runs: a1eae80e38a206bec, ad3a14d633f2ac473, a1ae37a110a38ee9c.

### Evaluation
Performs well: 100% of about 66 findings kept, at least 10 of them major, none dismissed, batched reads, no errors or repeats in three traced runs, and formats checked against the scripts that read them. Weak sides: 2 to 3 calls per run spent re-reading or re-searching; and one likely rubric gap, since the audit of choose-what-to-start opened no guard script and B-188 followed (hypothesis, one case). Only 3 of 27 runs are condensed.

### Self-evaluation
Says the B-188 gap was probably its to catch (a contradiction between a changed line and the guard that enforces it), that its 9-minute silent stretch caused the earlier overrun, and that some reading went past its lane. It makes five proposals, among them a fallback when no diff file is given and a "keep what you read" line.

### Judgement
Compare verdict: performs well; one real gap. The B-188 case fits either category, and the fix does not change. The other proposals rest on one run with no wrong result, or on a line that every reviewer would load, so they are not carried forward. Lead's decision: F-01 accepted.

### Proposals
- Widen the prompt audit to the guard that enforces a step the change moves, and add a guard-denied step to the `unfollowable-step` category (.claude/skills/prompt-audit/SKILL.md; small, $2-4, 5-10 min) B-204

## qa-engineer

### Evidence
13 runs, $0.63, $0.05 per run in the ledger (R-11: 10 runs, $0.46). KPI window 67-76: 10 runs (10 before), role overruns 0% (0%), cost per run $0.02 ($0.01), run minutes median 0.77 (0.79), longest 3.40 (4.54) against a 20-minute box. Team KPIs it feeds: QA engineer time 3.4 min (met), QA pack time 120 s (met). Findings kept and escaped defects: no data (0 defects). Sampled runs: abf719b350739b00d, aef1916bd7a11c7a6, abb154b9adad15c55.

### Evaluation
Performs well: every KPI it owns met, 0 overruns, $0.63 for 13 runs, and a model run (aef1916bd7a11c7a6, 44 calls, 0 errors, named gaps only). Weak sides, one run each: it recovered slowly from a scenario it had just written (about 17 calls and 1.3 of 3.4 minutes in abf719b350739b00d), and it pinned the `25/11` refusal, untrue for that input, without a word. Only 3 of 13 runs are condensed.

### Self-evaluation
Reports a trial-and-error loop (17 errors in 61 calls in abf719b350739b00d), an observation logged before its premise was checked, wildcard wording, one input shape per wording gap, zero defects in 13 runs and four dismissed observations. It makes six proposals; its escape-5 reading says the clause may show for another input shape.

### Judgement
Compare verdict: performs well. The escape-5 reading is wrong: QA-240's origin line cites B-196, so it pinned the untrue clause for exactly `25/11`; the miss is not reading a pinned message against its input. The wildcard claim does not hold (the spec scenarios start the message and list the forms), and the four dismissals have recorded reasons. The `rtk` rewrite is the likelier cause of the read-only command errors. Lead's decision: performs well; F-01 and F-02 accepted; F-03 accepted as the guard item.

### Proposals
- Read a failing new scenario back before editing it (.claude/agents/qa-engineer.md:81; small, $2-6, 5-10 min) B-202
- Read a pinned error message against the input given, and file an untrue one as an observation (.claude/agents/qa-engineer.md:80; small, $2-6, 5-10 min) B-202
- Strip one leading `rtk` or `rtk bypass` word in the QA command check, with a test per lane (scripts/claude_guard.py:96; small, $3-8, 10-20 min) B-199

## spec-reviewer

### Evidence
5 runs, $2.90, $0.58 per run in the ledger (R-11: 2 runs, $0.85). KPI window 67-76: 4 runs (1 before), findings kept 100% (100%), role overruns 0% (0%), cost per run $0.39 ($0.58), run minutes median 1.16, longest 3.72 against a 20-minute box. Findings: 24, all minor, all accepted. Escaped defects: no data. Sampled runs: a4bffc8f4c3723be5, aec5a48c43a780f18.

### Evaluation
Performs well: 24 of 24 findings kept, batched reads, all 15 main specs read in the whole-spec review, and B-194 and B-195 are its own catches of older spec text. One weak side: in the one condensed delta run it read four touched main specs in full (about 74k characters) and never looked at the headings of the other 11, against the agent file's rule. Severity calibration cannot be judged from an all-minor record. Only 2 of 5 runs are condensed; confidence low.

### Self-evaluation
Says all 24 findings minor may be under-rated, that B-194 and B-195 are late detections it owns, and that the delta run broke its own reading rule because the file gives no cheap way to get headings. It makes four proposals, among them a severity mapping and a coverage-gap pass over every requirement of a touched spec.

### Judgement
Compare verdict: performs well. The severity mapping is declined (no finding is shown misrated; a higher rating would only send more spec findings to the user), and so is the coverage-gap pass over every requirement (it turns each delta review into a partial whole-spec review). The reading cause is confirmed, so F-01 rises to medium confidence. Lead's decision: F-01 accepted; the tier stays unchanged and the step-down question is escalated to the user at the grooming (opus/medium down one step is sonnet/high, below the checker guardrail), with the recommendation that it stays.

### Proposals
- Make the delta reading a sequence: list the change folder, read the delta, one Grep for the main specs' headings, main-spec requirements in full only where touched; note that the rules load on their own (.claude/agents/spec-reviewer.md:23-27; small, $2-4, 5-10 min) B-204

## test-engineer

### Evidence
79 runs, $18.58, $0.24 per run in the ledger (R-11: 32 runs, $0.20). KPI window 67-76: 40 runs (22 before), runs per group 1.3 (2.5), role overruns 0% (0%), cost per run $0.15 ($0.13), run minutes median 0.65 (0.51), longest 7.00 (4.05) against a 10-minute box. Findings kept: not applicable. Escaped defects: no data. Sampled runs: a9edbae9d59ebfad9, abb6b7bbc3ca26d17.

### Evaluation
Good on speed, cost and discipline: 0 overruns, runs per group nearly halved, each new file written in one call. One weak side that matters: tests that could not fail. The acceptance reports hold 3 major and 4 minor test-weakness findings against its tests in 4 of 10 changes, and upheld test-disputes in 2 changes, all caught before G2. A second cost: in 5 runs the rewritten `rtk` command was denied and the Lead ran the checks. The gathering's "Makers: no findings" does not hold for this subject. Only 2 of 79 runs are condensed.

### Self-evaluation
Says no findings were raised against its tests in the window apart from the older guard-test finding (CR-A-F01). It names the hook friction (it tried `uv run rtk ...` twice itself), import repairs, whole-file reads and a missing "Not run" report line. It makes five proposals, among them a rule that ruff classifies a missing module as third-party.

### Judgement
Compare verdict: the acceptance reports contradict the self-evaluation's "no findings against my tests", so the major weak side stands; its blind spot is why the rule must be explicit. The import rule would be wrong here (`pyproject.toml` lists the first-party folders). Two proposals already exist as rules. The "Not run" line and the plain-command rule are taken. Lead's decision: F-01 (major) and F-02 accepted; F-03 accepted as the guard item.

### Proposals
- Extend step 2: a third kind that passes by design, `rules out <wrong result>` per test, unpairable assertions under Doubts, rewritten tests list each old case (.claude/agents/test-engineer.md:56; small, $2-4, 5-10 min) B-200
- Add the `uv run rtk pytest` table row, the never-add-`rtk` sentence and a `Not run` report line (.claude/agents/test-engineer.md:92; small, $2-4, 5-10 min) B-200
- Let the test guard accept a gate command that differs from an allowed one only by a leading `rtk` (scripts/claude_guard.py; small, $3-8, 5-15 min) B-199

## ux-reviewer

### Evidence
9 runs, $3.07, $0.34 per run in the ledger (R-11: 1 run, $0.30). KPI window 67-76: 8 runs (no earlier window), findings kept 100% (27 findings, 0 dismissed, 2 major), role overruns 0%, cost per run $0.33, run minutes median 0.79, longest 1.38 against a 10-minute box. Escaped defects: no data. Sampled runs: a7b1bba477f31d654, a4897f8760796896d.

### Evaluation
Performed well: the cheapest opus reviewer per run, majors in its own lane (an unlabelled notebook `-`, 82 overlapping x labels), a review of the rendered chart image, and round-2 findings that stay on the fix text. No repeated weakness supported and no proposals; small detours of two or three calls per run. Only 2 of 9 runs are condensed, both from add-code-metrics, with none of the subject's own text.

### Self-evaluation
Names the untrue `25/11` message as a gap in its lane (its heuristics never test a message's reason against an edge input), heavy finding clusters in add-code-metrics and reading cost. It makes six proposals, among them chart and table rules and a large-diff rule in `diff-first-reading`.

### Judgement
Compare verdict: performs well. The blind "no skill gap" is revised: `cli-ux-heuristics` has no rule that a message's stated reason is true for every input, so one proposal is accepted at minor (its evidence predates the window). The finding clusters are the reviewer doing its job; the other five proposals are declined (no miss supports them, or a rule already covers them). Lead's decision: F-01 accepted.

### Proposals
- Add under message-clarity: a message is true for every input that reaches it (.claude/skills/cli-ux-heuristics/SKILL.md:12; small, $2-4, 5-10 min) B-204
