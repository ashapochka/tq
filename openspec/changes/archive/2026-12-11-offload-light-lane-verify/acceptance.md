# Acceptance: offload-light-lane-verify

## Outcome
The light lane's review work now runs outside the Lead's own context (B-178). The light-lane rule in `change-lifecycle` says:
- **Mutations:** the code reviewer's proposed mutations run in one mutation run, as VERIFY's Mutations bullet says (a sonnet agent in a worktree).
- **Fixes:** they go to the maker of each lane, one run per lane, with all of that lane's findings in one brief. The rule names the BUILD steps each maker's run takes.
- **Proof:** after the fixes, one more mutation run proves each test fix. That run stands in for the mutation that BUILD step 2 has the Lead run.
- **Lead fixes:** the Lead fixes only what no maker may write, through one `drafter` run when there are more than two such fixes.
- **Review:** the reviewer does not run again.

## Demo
This is not a product change. The light-lane paragraph as it now reads, from "one `code-reviewer` run reviews the diff":
> That work runs outside the Lead's own context. The reviewer's proposed mutations run in one mutation run as `verify.md`'s Mutations bullet says (read that bullet before the run). The fixes go to the maker of each lane in one run per lane, with all the findings for that lane in one brief: BUILD steps 1 and 4 for every run, step 2 for the test engineer's (a fixed weak test is named with `--passing`) and step 3 for the software or devops engineer's. After the fixes, one more such mutation run proves each test fix by the mutation its finding proposes; it is the red check of step 2, in place of the mutation step 2 has the Lead run, and the reviewer does not run again.

## Gates
Final run, the `fixes` task (full gate):
- `ok gates 89.3s 7 of 7 gates passed`: pytest, coverage 100%, ruff check, ruff format, mypy, traceability and `openspec validate --all --strict`.
- `ok qa scripted pass 238 scenarios: 238 passed, 0 known, 0 failed, 0 fixed?`
- `ok qa defect check 0 open, 0 blocking`

The earlier `qa-end` pass (R-75) also gave 238 of 238. R-75's log entry describes the text before the review's fixes; it is a dated record.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| prompt-auditor (2 runs) | opus / high | 4 (1 major, 3 minor) | 4 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 7 (2 major, 5 minor) | 7 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 (2 observations) | 0 | 0 | 0 | 0 |

## Findings
First round, all auto-fixed in the paragraph:
- code-reviewer F-01 and prompt-auditor F-01, contract-drift and unfollowable-step, major: "BUILD steps 1, 3 and 4" for every fix run does not fit the test engineer, whose run is step 2. The rule now names steps 1 and 4 for every run, step 2 for the test engineer's and step 3 for a code maker's.
- code-reviewer F-02 and prompt-auditor F-03, minor: the first round's mutations and the proof of the test fixes cannot share one run. There are now two runs, the proof after the fixes.
- code-reviewer F-03 and prompt-auditor F-02, minor: "rounds" in a lane with one reviewer run. The light lane keeps one reviewer run and says the reviewer does not run again.
- code-reviewer F-04, readability, minor: the 110-word sentence is split, and "off the Lead's context" and "before it" are reworded and rewrapped.
- code-reviewer F-05, simplification, minor: more than two Lead-only fixes go through one `drafter` run, as `verify.md`'s triage paragraph says.

Second round. The minor findings were fixed. The major finding was handled as "Decisions made for you" below says.
- code-reviewer F-01, major, and prompt-auditor F-01, minor: BUILD step 2 has the Lead run the proving mutation, which clashes with the new proof run.
- code-reviewer F-02, docs-sync, minor: task 1.1 described the first plan. It is now reworded, marked "corrected during apply". The proposal and D1 and D2 were corrected in the first round.

QA observations:
1. The paragraph matches D1 to D3. This was read before the fixes.
2. "The Lead fixes only what no maker may write" and the findings policy's auto-fix row say the same thing in two wordings. Dismissed: the paragraph points to the policy and does not restate its list.

Process:
- The watchdog (started under explain-numeric-date-refusal) ran for the whole change. No notice failed.
- Reinstalls: none.

## Maker edits to watched paths
None.

## Decisions for you
None.

## Decisions made for you
- **The second-round major finding (code review F-01).** BUILD step 2 has the Lead run the mutation that proves a fixed weak test in its own context, which works against this change. VERIFY's rule sends a second-round major to the user unfixed. Under the run's rule for a reversible escalation, I took my recommendation and fixed it: the light lane's proof run is step 2's red check, in place of the mutation step 2 has the Lead run. This is one sentence in a skill and is reverted by one edit.

## Team cost
Agent cost (USD, API list-price equivalent):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 363,888 | 0.65 | 0.32 |
| drafter | claude-sonnet-5-5 | medium | 1 | 169,589 | 0.12 | 0.12 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 507,470 | 0.78 | 0.39 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 449,252 | 0.02 | 0.02 |

Total 1.57 over 6 runs. Lead: $1.90, this change's part of session 916d917a ($21.42 in all).

Change KPIs:
- Turnaround: 13 min from G1, estimate 10-20: met
- Cost per change: $3.47 (agents $1.57, Lead $1.90), estimate $4-8: met
- Escaped defects: counted at retros, once found
- QA pack time: 154 s, the median of 1 qa-end pass: not met (≤ 150 s). Cause: the full pack ran 4 s over its limit, with the same 238 scenarios as the passes of the last hour, which took 139 to 158 s. That is load on the machine, not this change.
- QA engineer time: 0.7 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost in team changes: 55%: met (≤ 70%)
- Time-box overruns: 0%, 0 of 6 runs: met (≤ 10%)

Work records: every run has one, all for B-178.
- prompt-auditor: 2 runs, 4 findings.
- code-reviewer: 2 runs, 7 findings.
- drafter: 1 run.
- qa-engineer: 1 run.

Estimate against actuals:
- Size: small, as estimated.
- Cost: $3.47, below the $4-8 range.
- Time: 13 min, inside 10-20.

## Tier changes
None.

Accepted by the Lead under L-73.
