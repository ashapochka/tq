# Acceptance: research-debugging-skill

## Outcome
`research.md` in this change answers B-153. It holds 10 sourced, dated and licensed
candidates for teaching an agent to find a defect's root cause, a comparison with the
team's files, and a ranked proposal. The comparison shows a real gap: no team file gives a
method for finding a cause. The proposal fills it by extending two skills the fix already
loads, not by adding a new one (L-46):
- rank 1 (B-167): `tdd-red-green` gets a short section "When the cause is not plain";
- rank 2 (B-168): `exploratory-testing` shrinks a repro by halves and reports a repro that
  fails in only some runs.

Rank 3 keeps the team without a whole debugging skill, with a trigger to reconsider it. Both
new items wait under "Not yet placed" for the grooming, as you chose on 2026-12-08.

## Demo
No product change. The strongest sources: Matt Pocock's `diagnosing-bugs` (MIT, 138 lines,
six phases with a feedback loop first) and superpowers' `systematic-debugging` (MIT,
"Anthropic verified" in the plugin marketplace: no fix before the root cause, and stop after
3 failed fixes).

## Gates
Last full gate (after the review's fixes): 7 of 7 gates passed (uv sync, ruff check, ruff
format --check, mypy, pytest --cov with 100% branch coverage, traceability, openspec
validate). The `verify` task: 7 of 7, no TRIGGER. QA pack (`qa-end`): 218 scenarios: 218
passed, 0 known, 0 failed, 0 fixed?; 0 open defects, 0 blocking.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer | opus / high | 7 (1 major, 6 minor) | 7 | 0 | 0 | 0 |
| qa-engineer (R-61) | haiku / high | 0 (2 observations) | - | - | - | - |

## Findings
- F-01 rule-violation major: B-167's and B-168's estimates did not follow `effort-estimation`'s
  Range from the comparables they named; auto-fixed (three comparables: $5-10, 5-10 min each,
  the steps written out in research.md).
- F-02 correctness minor: the plan's To do total kept row 56's old estimate; auto-fixed ($45-89,
  186-372 min).
- F-03 correctness minor: "3 items wait unplaced" against 5 listed; auto-fixed.
- F-04 correctness minor: four ideas the comparison marks "nowhere" were dropped without a
  reason; auto-fixed (folded into rank 1 a clause each).
- F-05 correctness minor: rank 1 and rank 2 misquoted the comparison's ratings of ideas 1 and
  2; auto-fixed.
- F-06 correctness minor: the comparison's search list missed `qa-engineer.md:114` and
  misread `architecture-decisions:19`; auto-fixed.
- F-07 correctness minor: rank 3's reason was an uncounted claim, and its trigger was tracked
  nowhere; auto-fixed (labelled the Lead's judgment; the trigger is in B-167's why).
- QA observations: task 2.3 asks for the pack, which `qa-end` ran (218 passed); the
  whole-spec review's report is outside this change (committed with its decisions later).

Decisions made for you:
- No private claude.ai page of the report this time (research-team-skills had one); say if
  you want one.
- No code-reviewer rerun: the fixes changed records, not code.

Process: no time-box overrun (0 of 5 runs). The watchdog ran for the whole unattended
stretch; no notice failed. Reinstalls: none.

## Maker edits to watched paths
None: no maker ran.

## Decisions for you
None. (B-167 and B-168 are placed at the grooming that follows.)

## Team cost
Agents: stack-evaluator 1 run $0.84; code-reviewer 1 run $0.59; drafter 2 runs $0.31;
qa-engineer 1 run $0.02. Total $1.77 over 5 runs. Lead session $16.32: the session total,
which also holds the closes of offload-verify-checks and tune-team-skills and the
whole-spec review.

KPIs of research-debugging-skill:
- Turnaround: 12 min from G1, estimate 6-12: met
- Cost per change: $18.09 (agents $1.77, Lead session $16.32), estimate $4-7: not met. Cause:
  the session figure holds three changes' work; the change's own agents cost $1.77.
- Escaped defects: counted at retros, once found
- QA pack time: no qa-end pass recorded (the `qa-end` call ran in the background: 108 s)
- QA engineer time: 0.8 min: met (≤ 20 min)
- Lead's share of cost: 90%: not met (≤ 50%). Cause: the session's other work, and the Lead
  writing the research table and the proposal.
- Time-box overruns: 0 of 5 runs: met

Estimate against actuals: size small (as estimated); cost $18.09 against $4-7, above (the
cause above); time 12 min against 6-12, inside.

## Tier changes
None.

Accepted by the Lead under L-70.
