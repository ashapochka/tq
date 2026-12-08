# Research: a skill for finding a defect's root cause (B-153)

Run: `[research-debugging-skill] stack-evaluator`, opus / high, 2026-12-08. Every source
was fetched on 2026-12-08. The rows are listed in the order the researcher judged their fit;
that order is the researcher's view, not a sourced fact. Conformance is checked against
Anthropic's skill authoring best practices: a name of at most 64 characters, in lowercase
with hyphens; a description that says what the skill does and when to use it; a body under
500 lines; references one level deep; steps that can be checked.

## Area C candidates

| Candidate | Publisher | Source URL | Source date | License | What it does | Standard conformance | Relevance (which debugging step) | Endorsement |
|---|---|---|---|---|---|---|---|---|
| `diagnosing-bugs` (formerly `diagnose`) | Matt Pocock (mattpocock/skills) | https://github.com/mattpocock/skills/blob/main/skills/engineering/diagnosing-bugs/SKILL.md | 2026-10-07 (last commit to the folder) | MIT | Six phases: (1) build a feedback loop, a pass/fail signal that is tight, can show red, gives the same result every run, is fast and can be run by the agent; it lists 10 ways to get one, and says to stop when none works; (2) reproduce, then shrink the case until every part of it is needed; (3) write 3 to 5 ranked hypotheses that can be proved false; (4) add probes: each probe tests one prediction, one thing changes at a time, and each log line carries a tag such as `[DEBUG-a4f2]`; (5) write the regression test at the right seam, see it fail, fix, see it pass, then run the loop again; (6) remove the probes and record the confirmed hypothesis in the commit | Good: the name is a gerund; the description says what and when; 138 lines; references one level deep; phases can be checked | All seven steps. For bisecting history it gives a script for `git bisect run`; it has no method for bisecting code paths. Fits a small command-line program | Individual practitioner, widely used (the repo page shows about 343k stars, a figure not checked) |
| `systematic-debugging` (with `root-cause-tracing.md`, `defense-in-depth.md`, `condition-based-waiting.md`, `find-polluter.sh`) | Jesse Vincent (obra/superpowers) | https://github.com/obra/superpowers/blob/main/skills/systematic-debugging/SKILL.md | 2026-11-03 (v7.0.2) | MIT | Its rule: "NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST". Four phases: (1) investigate: read the errors in full, reproduce, check recent changes, gather evidence at the boundaries between components, and trace the data backward; (2) compare working code with broken code; (3) state one hypothesis and test it with the smallest change, one thing at a time; (4) write a failing test first, make one fix, and verify it. After 3 fixes that fail, stop and question the design with the human | Good, with one gap: the description says when to use it but not what it does; about 283 lines; 3 references one level deep, plus a script | Covers reproducing, hypotheses (strictly one at a time), probes (logging the stack trace before the risky call) and bisecting tests (`find-polluter.sh` finds the test that pollutes the others). Then a failing test first, and a check of the fix. It does not name minimizing | Strongest endorsement from a vendor: the claude.com plugin marketplace marks superpowers "Anthropic verified" and shows 1,009,371 installs |
| `debug` (engineering plugin) | Anthropic (anthropics/knowledge-work-plugins) | https://github.com/anthropics/knowledge-work-plugins/blob/main/engineering/skills/debug/SKILL.md | 2026-03-13 | Apache-2.0 | Four steps: Reproduce, Isolate, Diagnose, Fix; it tests hypotheses and looks for the root cause, not the symptom. Its output template has Reproduction and Prevention sections. Optional connectors fetch logs, metrics and recent commits | Good form: the description says what and when; 95 lines; no references. The steps are broad and hard to check | Covers reproducing and hypotheses, and suggests a regression test without requiring that it fail first. It has no minimizing, no bisecting and no probes. It is built around services ("works in staging but not prod"), so it fits a small command-line program less well | Anthropic's own; its README says pull requests are not actively maintained |
| `debugging-strategies` | Seth Hobson (wshobson/agents) | https://github.com/wshobson/agents/blob/main/plugins/developer-essentials/skills/debugging-strategies/SKILL.md | 2026-10-15 | MIT | The scientific method and rubber-ducking, then four phases: Reproduce, Gather Information, Form Hypothesis, Test & Verify. Patterns for intermittent, performance and production bugs; finding a bug by commenting out half the code; a checklist | Fair: 265 lines and one reference; a third-party review calls it padded with generic advice | Covers reproducing, a minimal reproduction, hypotheses, binary search in code and logging. It only mentions `git bisect`, and has no regression test that must fail first | Popular community collection (43.3k stars) |
| Best practices; Common workflows, "Fix bugs efficiently" | Anthropic (Claude Code docs) | https://code.claude.com/docs/en/best-practices ; https://code.claude.com/docs/en/common-workflows | no date on the pages | not stated (a reference, not adoptable text) | Guidance, not a skill: "write a failing test that reproduces it, then fix it"; give Claude a check to run; give it the command that reproduces the bug, the stack trace, and whether the failure is intermittent | Not a skill | Reproducing, a failing test first, verifying | Anthropic, first party |
| Debug a runtime failure with an agent and the debugger | Microsoft (VS Code docs) | https://code.visualstudio.com/docs/agents/guides/debug-runtime-failure | 2026-12-02 | not stated (a reference) | Six steps: capture real evidence; diagnose without changing anything, with ranked hypotheses that cite file and line ("a confident explanation from static code is a hypothesis, not proof"); test them with breakpoints and logpoints; write a failing regression test and check that it fails for the expected reason; make the smallest fix and run the original scenario again; remove the temporary logging | Not a skill | Reproducing, hypotheses, probes, a failing test first, confirming, cleaning up | Vendor (Microsoft) |
| The Debugging Book | Andreas Zeller (CISPA) | https://www.debuggingbook.org/ | 2024-07-01 | text CC BY-NC-SA 4.0, code MIT (paraphrase the ideas; do not copy the text) | The scientific method (hypothesis, prediction, experiment, diagnosis); a debugging log; fix only after the diagnosis; delta debugging to shrink an input | Not a skill | Hypotheses, minimizing, tracing where a failure comes from, confirming and guarding | Academic standard work, by the author of delta debugging |
| `git bisect` manual (`git bisect run`) | Git project | https://git-scm.com/docs/git-bisect | Git 2.56.0 | not stated (a reference) | Bisects history with a script whose exit code gives the verdict: 0 good; 1-127 bad, except 125, which means skip; any other code stops the run | Not a skill | Bisecting history | Primary source |
| Debug Mode (Cursor 2.2) | Cursor (Anysphere) | https://cursor.com/blog/debug-mode | 2025-12-10 | proprietary; not adoptable | Several suspected causes, logging added to test them; the user reproduces the bug while runtime data is collected; the agent makes a small fix, and removes the logging once the bug is gone | Not a skill | Hypotheses, probes, reproducing, confirming, cleaning up | Vendor |
| Debugging: The 9 Indispensable Rules | David J. Agans (book, 2002) | https://dwheeler.com/essays/debugging-agans.html | 2002 | copyrighted; cite the rule names only | Understand the System; Make It Fail; Quit Thinking and Look; Divide and Conquer; Change One Thing at a Time; Keep an Audit Trail; Check the Plug; Get a Fresh View; If You Didn't Fix It, It Ain't Fixed | Not a skill | Reproducing, bisecting, one change at a time, an audit trail, confirming | Practitioner classic |

Ideas that recur across the strongest candidates (Pocock, superpowers, Anthropic, VS Code,
Zeller, Agans):

1. Build a pass/fail check the agent can run, one that gives the same result every time,
   and reproduce the bug before anything else. If no such check can be built, stop and say
   so.
2. No fix before the root cause. An explanation found by reading the code is only a
   hypothesis until evidence from running it confirms it.
3. Write hypotheses that can be proved false, tie each probe to a prediction, and change one
   thing at a time.
4. Shrink the reproduction until every part of it is needed (delta debugging).
5. Put probes at the boundaries a hypothesis names, tag them, and remove them once the fix
   is confirmed.
6. Bisect history with `git bisect run` and a script whose exit code gives the verdict (125
   means skip). Bisect polluting tests or code paths the same way.
7. Write the regression test at the right seam, see it fail for the expected reason, fix,
   then run the original reproduction again.
8. Keep a log of the hypotheses and their outcomes, and record the confirmed cause in the
   commit. After about 3 fixes that fail, stop and question the design, or escalate.

Not checked by the researcher: the star and install counts (as the pages showed them); the
license of the three reference pages; GitHub's awesome-copilot `debug.agent.md` (only
copies of it were found); no skill was tried on a real defect.

## Comparison

Compared on 2026-12-08 with the project's files. A search of `.claude/` for "root cause",
"bisect" and "hypothes" found no "root cause" and no "bisect"; "hypothes" appears only in
`skills/findings-format/SKILL.md:25`, `skills/exploratory-testing/SKILL.md:57`,
`skills/architecture-decisions/SKILL.md:19`, `skills/architecture-evaluation/SKILL.md:70`,
`agents/qa-engineer.md:102` and `:114` and `agents/solution-architect.md:112`: each says to
label a cause you cannot confirm as a hypothesis, except `architecture-decisions:19`, which
separates a decision record's facts from its hypotheses. No project file gives a method for finding a
cause. Files are under `.claude/`.

### Candidates against the project's files

| Candidate | Overlaps (project files, or "gap") | What it does that they do not |
|---|---|---|
| `diagnosing-bugs` (Pocock) | `skills/tdd-red-green` (a defect fix starts with a reproducing test, seen failing for the right reason); `skills/exploratory-testing` (Reproduce minimally); `skills/change-lifecycle` (fast lane: reproducing test, then the fix); `rules/testing.md` (see the test fail for the right reason) | Builds a pass/fail feedback loop first, with 10 ways to get one and a stop when none works; ranked hypotheses that can be proved false; tagged probes, removed after the fix; a `git bisect run` script; the confirmed hypothesis recorded in the commit; running the loop again after the fix |
| `systematic-debugging` (superpowers) | `skills/tdd-red-green`; `skills/change-lifecycle` (fast lane); `skills/findings-format` and `agents/qa-engineer.md` (label a cause as a hypothesis); `skills/build-and-environment` section 5 (evidence for a hung run) | A rule of no fix before the root cause; comparing working code with broken code; one hypothesis tested by the smallest change; tracing data backward; evidence at component boundaries; a script that finds the polluting test; stop and question the design after 3 failed fixes |
| `debug` (Anthropic) | `skills/exploratory-testing` (Reproduce minimally, Writing a defect: repro, expected, actual); `skills/tdd-red-green`; `skills/change-lifecycle` (fast lane) | Four named steps (Reproduce, Isolate, Diagnose, Fix) with an output template that has Reproduction and Prevention sections; looks for the root cause, not the symptom; optional fetching of logs and commits |
| `debugging-strategies` (Hobson) | `skills/exploratory-testing` (Reproduce minimally); `skills/build-and-environment` section 5 (slow: median of three runs); `rules/testing.md` (a test that fails at random is fixed, never rerun) | The scientific method and rubber-ducking; patterns for intermittent, performance and production bugs; finding a bug by commenting out half the code; a checklist |
| Claude Code docs (best practices; common workflows) | `skills/tdd-red-green` (a defect fix starts with a reproducing test); `skills/change-lifecycle` (fast lane) | What to give the agent for a bug: the command that reproduces it, the stack trace, and whether it is intermittent; a check the agent can run |
| VS Code, debug a runtime failure | `skills/tdd-red-green` and `agents/test-engineer.md` (see the test fail for the expected reason); `skills/findings-format` (label a hypothesis) | Diagnosing without changing anything; ranked hypotheses that cite file and line; breakpoints and logpoints as the test of a hypothesis; the smallest fix, then the original scenario again; removing temporary logging |
| The Debugging Book (Zeller) | `skills/findings-format` and `skills/architecture-evaluation` (an unconfirmed cause is a hypothesis); `skills/exploratory-testing` (Reproduce minimally, by hand) | Hypothesis, prediction, experiment, diagnosis as one cycle; a debugging log; delta debugging to shrink an input by a rule; tracing where a failure comes from |
| `git bisect` manual | gap | Bisecting history with a script whose exit code gives the verdict (0 good; 1 to 127 bad; 125 skip) |
| Debug Mode (Cursor) | `skills/findings-format` (label a hypothesis) | Several suspected causes tested by added logging while the user reproduces the bug; runtime data collected; logging removed after the fix |
| The 9 Indispensable Rules (Agans) | `skills/exploratory-testing` (Reproduce minimally: Make It Fail, run it twice); `skills/build-and-environment` section 5 (look at the evidence) | Rule names for: Understand the System, Quit Thinking and Look, Divide and Conquer, Change One Thing at a Time, Keep an Audit Trail, Check the Plug, Get a Fresh View, If You Didn't Fix It, It Ain't Fixed |

The project's `skills/mutation-spot-check` (apply a small change, run the narrowest test,
restore the file) is a loop of the same shape as a probe-and-restore loop, but it checks a
test, not a cause. `agents/software-engineer.md` and `agents/test-engineer.md` say to
report a doubtful test as a `test-dispute`; neither says how to find a defect's cause.

### Recurring ideas against the project's files

| Idea | Where the project already says it (file and section, quoted in at most 12 words), or "nowhere" |
|---|---|
| 1. A pass/fail check the agent can run, same result every time; reproduce first; if none can be built, stop and say so | Partly. `skills/tdd-red-green` step 2: "A defect fix starts with a test that reproduces the defect." The stop-and-say-so part: nowhere |
| 2. No fix before the root cause; a reading of the code is only a hypothesis until a run confirms it | The hypothesis half, partly. `skills/architecture-evaluation:70`: "A cause you cannot confirm is a hypothesis." The no-fix-before-cause rule: nowhere |
| 3. Hypotheses that can be proved false, a probe tied to a prediction, one change at a time | Nowhere. Only the label: `skills/exploratory-testing`, Writing a defect: "A hypothesis about the cause is welcome, labelled as one." |
| 4. Shrink the reproduction until every part is needed | Partly. `skills/exploratory-testing`, Reproduce minimally: "shrink the repro to the fewest steps and the smallest input". It is for a QA defect report; there is no rule for shrinking by halves |
| 5. Probes at the boundaries a hypothesis names, tagged, removed after the fix | Nowhere |
| 6. `git bisect run` with an exit-code script (125 skips); bisect polluting tests or code paths | Nowhere (no "bisect" in `.claude/`) |
| 7. Regression test at the right seam, seen failing for the expected reason; then run the original reproduction again | The test half. `skills/tdd-red-green` step 3: "It must fail for the reason the behavior is missing"; `rules/testing.md`: "A check lives at the lowest layer that can make it". Running the original reproduction again: nowhere |
| 8. A log of hypotheses and outcomes; the confirmed cause in the commit; after about 3 failed fixes stop and question the design or escalate | Nowhere. Nearest: `skills/change-lifecycle`, Findings policy, escalate row: "Needs a scenario or spec changed" (a different trigger) |

## Proposal

Written by the Lead from the two sections above. Within the harness budget (L-46): extend
the skills the fix already loads rather than add a new one. Estimates by `effort-estimation`,
with the Correction line (cost x0.66, time x0.50) applied.

| Rank | Action | Project file | Why (source) | Estimate |
|---|---|---|---|---|
| 1 | modify | `tdd-red-green`: a short section "When the cause is not plain", for a defect fix whose cause is unknown | No project file gives a method for finding a cause (Comparison: ideas 3, 5, 6 and 8 nowhere, and idea 2's no-fix-before-cause half). Adds, a clause each: if no reliable red can be built, stop and report; no fix before a run confirms the cause; 3 to 5 hypotheses that can be proved false, each probe tied to a prediction, one change at a time; tagged probes removed after the fix; `git bisect run` for a regression (125 skips), and halving the test set to find a polluting test (the gate runs tests in parallel workers); after the fix, run the original reproduction again and record the confirmed cause in the commit; after 3 failed fixes, stop and report (to the Lead, or the user in the fast lane) instead of trying a fourth. Sources: Pocock's `diagnosing-bugs` (MIT) and superpowers' `systematic-debugging` (MIT, Anthropic-verified) | small, $5-10, 5-10 min |
| 2 | modify | `exploratory-testing`, Reproduce minimally: shrink by halves (drop half the input or steps, keep the half that still fails); a repro that fails in only some runs is reported with how often it failed in how many runs | Idea 4 is covered only by hand; idea 1 is partly there ("Run it twice"), but nothing says how to report a repro that fails in only some runs. Sources: Zeller's delta debugging (ideas only; text CC BY-NC-SA), Pocock's feedback loop (MIT) | small, $5-10, 5-10 min; one change with rank 1 costs the same range |
| 3 | keep | no new `diagnosing-defects` skill | The Lead's judgment, not counted: a whole skill (Pocock's is 138 lines) adds a loader and evals for a task the team meets rarely (the defect log holds 13 defects since the start; how many attempts each fix took was not counted). Ranks 1 and 2 carry the ideas at a fraction of the size. Reconsider when a retro finds a defect fix that took more than 3 attempts; B-167's why carries this trigger | - |

Estimates (rank 1 and rank 2): `effort-estimation`, Range, from the three closest small changes
to skill text in the estimates record: check-skill-standard ($6.84, 14 min),
offload-verify-checks ($11.33, 8 min) and tune-team-skills ($15.18, 8 min; both later ones
carried other work in their Lead sessions, which their actuals include). Cost $6.84-15.18
x0.66 = $5-10; time 8-14 min x0.50 = 4-7, rounded to 5-10 min.

Not proposed: Anthropic's `debug` (built around services, steps hard to check), Hobson's
`debugging-strategies` (padded, no failing test first), Cursor's Debug Mode (proprietary),
Agans' rules (copyrighted; their ideas are in ranks 1 and 2).
