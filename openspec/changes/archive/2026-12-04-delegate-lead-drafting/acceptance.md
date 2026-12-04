# Acceptance: delegate-lead-drafting

## Outcome

The team has a fourth maker, the `drafter` (sonnet / medium). The Lead hands it the reading,
the gathering of figures and the first drafts: a change's proposal, delta specs, design and
tasks, the acceptance report's sections, and the backlog, plan, estimates and retro-log
entries. A hook fences it to the change folders (never the archive), `BACKLOG.md`, `PLAN.md`,
the estimates record and the retro log (`scripts/guard_draft.py`, ADR-34). Its shell runs
only read-only git, one read-only search, the agent costs script's reports and `openspec
list/show/validate`. The Lead snapshots the tree before each drafter run and reads one diff
after it (`review_diff.py --with-changes`). A drafter run never overlaps a maker run, a gate
run or a QA pass. `agent_costs.py measures` gives each Lead session's calls, read share, waits,
silent stretches and stale timers, for the retro (L-61's measure at R-09). This report's
sections were drafted by the drafter's first run; it loaded mid-session.

## Demo

The drafter's guard, answering hook calls (`scripts/claude_guard.py`), and `measures` on this
session's transcript (read-only; no product command ran):

```
draft-write BACKLOG.md                                  -> allow | inside the draft lane
draft-write openspec/changes/archive/x.md               -> deny  | The drafter may only write files under openspec/changes/ (never openspec/changes/archive/), ...
draft-write src/tq/cli/main.py                          -> deny  | (same reason)
draft-bash  uv run python scripts/agent_costs.py measures --since 2026-12-03 -> allow
draft-bash  uv run python scripts/agent_costs.py harvest                      -> deny | The drafter may only run read-only git, ...

$ uv run python scripts/agent_costs.py measures --session 968a4a93-5253-4d01-8011-e97ce5599621
| Session | Start | Calls | Read % | Waits | Wait min | Longest wait min | Silent >5 min | Longest silent min | Stale timers |
|---|---|---|---|---|---|---|---|---|---|
| 968a4a93 | 2026-12-03 18:25 | 218 | 20 | 1 | 2.4 | 2.4 | 0 | 0.0 | 0 |

Total: 1 sessions, 218 calls, 20% read or search, 1 waits (2.4 min), 0 silent stretches, 0 stale timers
```

On the real transcripts since 2026-12-03, `measures` found the retro session's 49-minute wait
(a foreground poll that hung while the user asked "what is going on").

## Gates

```
ok    uv sync                 0.0s  Checked 66 packages in 0.49ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.2s  805 files already formatted
ok    mypy                    0.5s  Success: no issues found in 145 source files
ok    pytest --cov           47.6s  5090 passed in 46.24s | TOTAL 6491 0 1620 0 100%
ok    traceability            0.2s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.7s  Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed. Logs: /tmp/gates-a4bt4tq8
```

QA: the scripted pass ran 3 smoke scenarios (3 passed); the QA pack after the fixes ran 205 scenarios, 205 passed, 0 failed, in 134 s; 0 open defects, 0 blocking (the archive gate passes).

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| solution-architect decide (1 run) | opus / medium | 6 | 6 | 0 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | 8 | 7 | 0 | 1 | 0 |
| code-reviewer (2 runs) | opus / high | 10 | 9 | 0 | 1 | 0 |
| test-engineer | sonnet / low | 1 (a spec-doubt) | 1 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 | 0 | 0 | 0 | 0 |

## Findings

Round 1:
- solution-architect F-01 decision-violation | major: drafter runs may not overlap maker runs (makers run gates). Fixed in the design before G1: ADR-34 rule 5; the fingerprint change dropped.
- solution-architect F-02 cohesion-coupling | major: `guard_makers.py` was at 200 lines. Fixed in the design: a new `scripts/guard_draft.py`.
- solution-architect F-03 fitness-gap | major: `git diff` misses new files and change folders. Fixed in the design: a snapshot diff, `review_diff --with-changes`.
- solution-architect F-04 fitness-gap | minor: the retro log path in the profile. Fixed.
- solution-architect F-05 stale-decision | minor: ADR-19 and ADR-31 amendment notes, the roster's RASI and guardrail. Fixed.
- solution-architect F-06 fitness-gap | minor: QS-14 (the Lead's share). Fixed.
- solution-architect risk drafts RK-32, RK-33, RK-34: see Decisions for you.
- test-engineer F-01 spec-doubt | minor: the conditions of a silent stretch were not stated. Fixed: design D6 made explicit, 2 tests added.
- prompt-auditor F-01 contradiction | major: wait-time exploration pointed at the drafter. Fixed: a general-purpose scratchpad agent explores during waits.
- prompt-auditor F-02 ambiguous | minor: retro step 6, the `.retro` edit stays with the Lead. Fixed.
- prompt-auditor F-03 ambiguous | minor: PROPOSE step 3, the Lead creates the change folder and `.openspec.yaml`; the brief points to the step's rules. Fixed.
- prompt-auditor F-04 ambiguous | minor: CLOSE step 5 and the G2 briefs give placements, estimates and KPI causes. Fixed.
- prompt-auditor F-05 contradiction | minor: the drafter may run `openspec validate` on its change. Fixed.
- prompt-auditor F-06 contradiction | minor: the L-61 sub-item as core (`lead_measures.py`). Fixed.
- prompt-auditor, seen in passing: design drift, fixed with an "Applied differently" section; "never above sonnet" has no user decision: see Decisions for you.
- code-reviewer F-01 correctness | major: foreground and failed starts were counted as work to the session end. Fixed: D6 corrected, test and fix.
- code-reviewer F-02 contract-drift | minor: Start from the first line. Fixed.
- code-reviewer F-03 test-weakness | minor: a foreground Bash test and its mutation. Fixed.
- code-reviewer F-04 error-path | minor: malformed blocks are skipped. Fixed.
- code-reviewer F-05 correctness | minor: the ADR-19 note was misplaced. Fixed (Lead).
- code-reviewer F-06 contract-drift | minor: the roster guardrail wording; D4 and D6 corrected. Fixed (Lead).
- code-reviewer F-07 simplification | minor: plain dict entries in `guard_draft.py`. Fixed (Lead).
- code-reviewer F-08 readability | minor: `lead_work.follow` reads tool_result blocks, clearer names. Fixed (devops).
- code-reviewer, seen in passing: "no gate" against `openspec validate`, fixed in ADR-34 rule 2 and `drafter.md`; batch the CLOSE drafter edits into one run, fixed.
- code-reviewer, seen in passing, dismissed: the overlong skill lines. The skills have no wrap rule, and more than 30 lines were over 100 before this change.

Round 2:
- prompt-auditor round 2 F-01 ambiguous-instruction | major: CLOSE step 2's one drafter run reads as starting before step 3's harvest and step 5's decisions; the CLOSE harvest is not named in Starting agents. Not fixed: escalated, see Decisions for you.
- prompt-auditor round 2 F-02 ambiguous | minor: the explorer's throwaway data dir was outside the scratchpad. Fixed: the profile's Running safely way, a folder inside the scratchpad.
- code-reviewer F-09 test-weakness | major: after the F-01 fix, `test_a_foreground_bash_call_is_not_work_for_a_wait` no longer catches its mutation (the result comes 1 s after the call). Not fixed: escalated, see Decisions for you.
- code-reviewer F-10 error-path | minor: a tool_result with a non-string tool_use_id raises TypeError. Fixed: test and code, mutation proven.
- code-reviewer round 2, seen in passing: two wording nits (the Work in parallel parenthesis; the roster's "not above" twice). Fixed.

Process:
- 1 run without a record: the general-purpose revision run (a malformed work record). Minor process finding.
- The devops review-fix run's work record said "tasks: 2" (a group number, not a task id). Minor process finding.
- The notebook was re-saved by the user's open Jupyter Lab tab at 18:26Z (before this change's first fingerprint); its sources equal HEAD, only outputs and metadata differ. Restored to HEAD; the browser copy is saved at `scratchpad/nb-browser-save.ipynb`. Minor process finding.
- `guard_makers.py`: a docstring was reflowed by one line instead of moving a helper (design D2 said "move a helper"). Minor process finding.

Watchdog: it ran for every unattended stretch (started at the go-ahead, after the interview and at apply; stopped by each notice); no notice failed.

Overruns: none (0 of 17 runs over their time box).

Reinstalls: none.

At G2's answer ("accept with sonnet ceiling for the drafter", 2026-12-04): ADR-34 accepted,
RK-32 to RK-34 written and RK-31's mitigation extended, QS-14 accepted; the drafter's ceiling
recorded (roster Tiers and Guardrails, ADR-34 rule 7). Prompt audit round 2 F-01 fixed as
proposed; code review F-09 fixed (the result at 200 s; the Lead's mutation run: dropping the
`run_in_background` check fails the test, `assert 1 == 0`). The `prompt-auditor`'s check
of these edits (ADR-30 rule 4) found 1 minor (a stale "`team-retro` step 6 commits them"),
fixed; seen in passing, the design's quoted Tiers row, noted in its "Applied differently".

## Maker edits to watched paths

- Changed (7 files changed, 255 insertions(+), 12 deletions(-)):
  - `scripts/agent_costs.py` (12 lines)
  - `scripts/review_diff.py` (34 lines)
  - `tests/unit/test_claude_guard.py` (37 lines)
  - `tests/unit/test_guard_makers.py` (16 lines)
  - `tests/unit/test_maker_lanes.py` (32 lines)
  - `tests/unit/test_review_diff.py` (93 lines)
  - `tests/unit/test_team_docs.py` (43 lines)
- New:
  - `scripts/team_lib/lead_measures.py`
  - `scripts/team_lib/lead_work.py`
  - `tests/unit/test_guard_draft.py`

## Decisions for you

1. **ADR-34 (proposed): the drafter's lane.** "accept" accepts it. I recommend accepting it
   because it is what you chose at PROPOSE, with the architect's no-overlap rule.
2. **Risk register entries (proposed)**, written to `docs/architecture/risks.md` on "accept":
   - RK-32 A drafted delta spec changes the contract the Lead decided (medium / medium; the
     Lead checks the delta's requirement and scenario names against its brief).
   - RK-33 The Lead's share does not fall because briefing and review replace drafting
     (medium / low; R-09 measures it).
   - RK-34 A drafter run overlaps a run that reads or guards its files (low / medium; the
     no-overlap rule, the makers' fingerprints still guard the lane).
   - RK-31, one line added to its mitigation: "`measures` skips the transcript lines it cannot
     read, with fixture tests (delegate-lead-drafting)."
3. **QS-14 (proposed driver): the Lead's share at or under 50%.** "accept" keeps it. I
   recommend keeping it: the decision has no other scenario to be judged against.
4. **The drafter's ceiling.** The roster says the drafter stays on sonnet until you decide
   otherwise (ADR-34 rule 7). I recommend "never above sonnet", as for the other makers,
   because drafting is a maker's work the Lead reviews. Say "sonnet ceiling" to record it as
   your decision.
5. **Prompt audit round 2, F-01 (major, not fixed by the round-2 rule):** CLOSE step 2's "one
   drafter run does steps 2, 3 and 5" reads as starting it before step 3's harvest and step
   5's decisions. I recommend fixing it now (start it only after the archive, the harvest and
   step 5's decisions; name "a harvest" among the commands the Lead runs before a drafter
   run) because a wrong order writes wrong actuals into the estimates record. "accept" lets
   me apply it before the commit.
6. **Code review round 2, F-09 (major, not fixed by the round-2 rule):** after the F-01 fix,
   `test_a_foreground_bash_call_is_not_work_for_a_wait` no longer catches its mutation (its
   result comes 1 s after the call). I recommend fixing it now (the result at 200 s and the
   next line at 201 s, then I rerun the mutation) because a test that cannot fail guards
   nothing. "accept" lets me run that fix (a test-engineer run and the gates) before the
   commit.

## Team cost

```
Agent cost, change delegate-lead-drafting (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 2,871,760 | 2.30 | 1.15 |
| devops-engineer | claude-sonnet-5-5 | medium | 3 | 2,366,309 | 0.91 | 0.30 |
| general-purpose | claude-sonnet-5-5 | medium | 3 | 5,255,827 | 2.37 | 0.79 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 2,029,948 | 1.81 | 0.91 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 373,293 | 0.01 | 0.01 |
| solution-architect | claude-opus-5-5 | medium | 1 | 865,393 | 1.03 | 1.03 |
| test-engineer | claude-sonnet-5-5 | low | 5 | 2,692,800 | 1.30 | 0.26 |

Total 9.74 over 17 runs
```

Lead session:

```
Agent cost, run 968a4a93-5253-4d01-8011-e97ce5599621 (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 37,822,046 | 12.49 | 12.49 |

Total 12.49 over 1 runs
First call: 46,276 tokens of context.
```

The change's KPIs (the `report` task's `change KPIs` step):

```
KPIs of delegate-lead-drafting (targets: docs/team/kpis.md)
- Turnaround: 34 min from G1, estimate 45-100: met
- Cost per change: $22.23 (agents $9.74, Lead session $12.49), estimate $20-38: met
- Escaped defects: counted at retros, once found
- QA pack time: 140 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.6 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 56%: not met (≤ 50%)
- Time-box overruns: 0%, 0 of 17 runs: met (≤ 10%)
```

Lead's share of cost, 56% against at most 50%: the Lead built task group 1 itself (the guard scripts, the agent, skill and record files are its lane) and triaged two review rounds; the drafter loaded only mid-BUILD, so its first run is this report (70% at R-08).

The work table:

```
Agent work, change delegate-lead-drafting (USD, API list-price equivalent)

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-128 | code-reviewer | 2 | 2.30 | - | 10 (2 major, 8 minor) | 0 |
| B-128 | devops-engineer | 3 | 0.91 | 2, 2.5, 2.6, 2.7 | - | 7 |
| B-128 | general-purpose | 2 | 1.45 | - | - | 0 |
| B-128 | prompt-auditor | 2 | 1.81 | - | 8 (2 major, 6 minor) | 0 |
| B-128 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-128 | solution-architect | 1 | 1.03 | - | 6 (3 major, 3 minor) | 0 |
| B-128 | test-engineer | 5 | 1.30 | 1.1, 1.2, 2.1, 2.2, 2.3, 2.4 | - | 11 |
| no item | general-purpose | 1 | 0.92 | - | - | 0 |

Total 9.74 over 17 runs; 1 run without a record
```

Estimate against the actuals:
- **Size:** large, as estimated.
- **Cost:** $22.23, inside $20-38.
- **Time:** 34 minutes from G1 to G2, under the 45-100 range (faster; PROPOSE not counted).

## Tier changes

None.

Reply "accept", or say what to change.
