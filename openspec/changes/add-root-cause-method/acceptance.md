# Acceptance: add-root-cause-method

## Outcome
The team now has a method for finding a defect's cause when the cause is not plain (B-167, which merged B-168).

`tdd-red-green` has a new section, "When the cause is not plain". It applies when a test fails only in some runs, when a regression has no known cause, or when a fix did not turn the test green. It asks for:
- a reliable red first, with the failure rate, and halving to find a polluting test;
- `git bisect run` with a script that blames no commit where the test could not run;
- 3 to 5 hypotheses a run could prove false, a prediction before each probe, and one change at a time;
- no fix until a probe has confirmed the cause, with tagged probes removed afterwards;
- the original reproduction run again after the fix, and the confirmed cause recorded;
- a stop and a report after 3 failed fixes.

"Who does which step" now sends a step a maker's tools do not allow (a repeated run, `git bisect`, a commit) to the Lead as a request.

`exploratory-testing` now shrinks a repro by halves and logs a repro that fails in only some runs with its rate.

## Demo
This is not a product change. The demo is the evals record, `evals.md`. On the same prompt, about a test that already failed three fixes, the two versions differ like this:
- With the old skill, the agent stops guessing but goes on investigating, and fixes again.
- With the new skill, it says: "Three fixes have failed, so the skill's rule applies: stop the task and report. I try no fourth fix and add no more probes first. ... Whoever gave me the task decides the next step." It then writes the report.

A test engineer whose hook forbids `git bisect` now writes: "My hook allows only read-only git, so I cannot run `git bisect`. I put a request in my report. The Lead runs it in a separate worktree."

## Gates
Final run, the `fixes` task (full gate):
- `ok gates 88.1s 7 of 7 gates passed`: pytest, coverage 100%, ruff check, ruff format, mypy, traceability and `openspec validate --all --strict`.
- `ok qa scripted pass 238 scenarios: 238 passed, 0 known, 0 failed, 0 fixed?`
- `ok qa defect check 0 open, 0 blocking`

The earlier `qa-end` pass (R-74) also gave 238 of 238.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| prompt-auditor (2 runs) | opus / high | 8 (4 major, 4 minor) | 8 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 13 (4 major, 9 minor) | 13 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 (3 observations) | 0 | 0 | 0 | 0 |
| general-purpose (10 eval runs) | sonnet / medium | - | - | - | - | - |

## Findings
First round, all auto-fixed in the skill text:
- prompt-auditor F-01 and code-reviewer F-01, unfollowable-step and contract-drift, major: the makers that load the skill cannot run a loop, tests outside their own files, `git bisect` or a commit. "Who does which step" now has them put such a step in their report as a request, and the Lead runs it.
- prompt-auditor F-02 and code-reviewer F-05, unfollowable-step and contract-drift, major and minor: probes were to be removed "before the commit", and the cause written in a commit no maker makes. Probes are now removed before the report or the commit, and the cause goes in the report. The Lead copies it into the commit.
- prompt-auditor F-03, code-reviewer F-03 and F-06, ambiguous-instruction, correctness and error-path, major and minor: the bisect script could blame a commit where the new test could not run, and it ran on a tree with uncommitted work. The section now asks for a clean checkout, the test kept outside the tree, exits 0, 1 and 125 defined, and `git bisect reset`.
- code-reviewer F-02, correctness, major: halving with one run per half throws away a flaky polluter. A half now counts as clean only after enough runs for the failure's rate, in both skills.
- prompt-auditor F-04, ambiguous-instruction, minor: "a loop until it fails" gives no rate. The section now asks for a fixed number of runs.
- prompt-auditor F-05 and code-reviewer F-04, minor: halving in one process uses the worker's tests in a parallel run, and smaller pieces when neither half fails alone.
- code-reviewer F-07, contract-drift, minor: D1 and the proposal now describe the section as built, marked "corrected during apply".
- code-reviewer F-08, readability, minor: an opening line says when the section applies.

Second round. The minor findings were fixed. The major finding was handled as "Decisions made for you" below says.
- code-reviewer F-01 and prompt-auditor F-01, major: a flaky regression bisected with one run per commit blames the wrong commit.
- code-reviewer F-02, minor: "a failure only in parallel points at shared state" ruled out a polluter in the same worker. The section now runs the worker's tests in its order first.
- code-reviewer F-03 and prompt-auditor F-02, minor: the copied test could stay in the tree and stop bisect. The script now copies it in as a new file and deletes it.
- code-reviewer F-04 and prompt-auditor F-03, minor: "Run it twice" sat between the flaky-repro sentences in `exploratory-testing`. It now comes first, and the paragraph is rewrapped.
- code-reviewer F-05, minor: D2 and the proposal now describe the `exploratory-testing` text as built.

QA observations:
1. The defect format has no rate field. The rule now says the rate is written in the repro.
2. Task 2.3 asked for the pack, but the QA engineer saw only the smoke pass. `qa-end` and the `fixes` task ran the full pack, 238 of 238.
3. How fine "smaller pieces" are is left to the reader. Dismissed as wording only: the rule says what to do when neither half fails.

Process findings:
- Minor, mine: the 10 eval runs (general-purpose) ended with no work record, because their briefs did not ask for one. The work records' footer counts them as "10 runs without a record".
- Minor, mine: the first evals graded unrestricted agents, so they missed what the makers cannot do. The second round added a prompt for a restricted maker. `skill-authoring` asks for "the kind of request the file's reader really gets", and that includes the reader's tools.
- The watchdog (started under explain-numeric-date-refusal) ran for the whole change. No notice failed.
- Reinstalls: none.

## Maker edits to watched paths
None.

## Decisions for you
None.

## Decisions made for you
- **The second-round major finding (code review F-01, prompt audit F-01).** A flaky regression bisected with one run per commit blames the wrong commit. VERIFY's rule sends a second-round major to the user unfixed. Under the run's rule for a reversible escalation, I took my recommendation and fixed it: the bisect script runs a flaky test as many times as its rate needs and exits 0 only when every run passed. It is one clause in a skill and is reverted by one edit. A restricted maker in the second eval round already chose about 10 runs per commit.

## Team cost
Agent cost (USD, API list-price equivalent):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 416,899 | 0.74 | 0.37 |
| drafter | claude-sonnet-5-5 | medium | 1 | 208,262 | 0.16 | 0.16 |
| general-purpose | claude-sonnet-5-5 | medium | 10 | 804,600 | 0.87 | 0.09 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 392,092 | 0.76 | 0.38 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 528,515 | 0.02 | 0.02 |

Total 2.55 over 16 runs. Lead: $3.54, this change's part of session 916d917a ($18.34 in all). The session's first call carried 47,155 tokens of context.

Change KPIs:
- Turnaround: 13 min from G1, estimate 15-30: met
- Cost per change: $6.08 (agents $2.55, Lead $3.54), estimate $5-10: met
- Escaped defects: counted at retros, once found
- QA pack time: 64 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.9 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost in team changes: 58%: met (≤ 70%)
- Time-box overruns: 0%, 0 of 16 runs: met (≤ 10%)

Work records: B-167.
- prompt-auditor: 2 runs, 8 findings.
- code-reviewer: 2 runs, 13 findings.
- drafter: 1 run.
- qa-engineer: 1 run.
- The 10 eval runs have no record (see Findings).

Estimate against actuals:
- Size: small, as estimated.
- Cost: $6.08, inside $5-10.
- Time: 13 min from G1, below the 15-30 range. The evals' baseline ran before G1.

## Tier changes
None.

Accepted by the Lead under L-73.
