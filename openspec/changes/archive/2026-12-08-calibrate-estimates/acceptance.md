# Acceptance: calibrate-estimates

## Outcome
At each retro the team now sees how far its estimates miss: `uv run python
scripts/team/agent_costs.py bias` prints, per window of 8 changes, how many changes came in
below, inside and above their cost and time ranges, the median ratio of the actual to the
range's middle, and a correction factor when the two newest windows agree. The retro
multiplies that factor into the estimates record's `Correction` line, and every new
estimate (`effort-estimation`, Range step 5) multiplies its ranges by it. The first line is
set: cost x0.66, time x0.50, since estimates have run high for the last 16 changes.

## Demo
```
$ uv run python scripts/team/agent_costs.py bias        (2026-12-08 16:12Z, exit 0)
Estimate bias of the estimates record (docs/team/estimates.md), windows of 8 changes, oldest first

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

Ratio: the median of the actual over the middle of its estimate's range, among the window's changes with both. Below, inside and above: the actual against the range.

Cost correction: x0.66 (the two newest windows' ratios, 0.66 and 0.62, are both below 0.80).
Time correction: x0.50 (the two newest windows' ratios, 0.50 and 0.31, are both below 0.80).
```
Tooling only: `tq` does not change, so no product demo and no subject matter expert.

## Gates
Last full gate (the `fixes` task after the second round, 2026-12-08):
- ok uv sync; ok ruff check (all checks passed); ok ruff format --check (all files formatted);
  ok mypy (no issues, 160 source files); ok pytest --cov (all passed, 100% branch coverage of
  `src/` and `scripts/`); ok traceability; ok openspec validate (16 passed). 7 of 7 gates passed.
- The `verify` task's full gate before review: 7 of 7 passed; no architecture TRIGGER.
- QA pack (`qa-end` and both `fixes` runs): 218 scenarios: 218 passed, 0 known, 0 failed, 0 fixed?;
  defect check 0 open, 0 blocking.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 14 (2 major, 12 minor) | 14 | 0 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | 5 (1 major, 4 minor) | 5 | 0 | 0 | 0 |
| qa-engineer (1 run, R-58) | haiku / high | 0 | - | - | - | - |

## Findings
Code-reviewer, round 1:
- F-01 correctness major: the retro reset the factor to `none` once it worked, so the correction would switch on and off; auto-fixed by the Lead (team-retro step 2 multiplies the current factor by the printed one and keeps it on none; the estimates record's line says so).
- F-02 rule-violation major: the drafter's guard refused `bias`, which team-retro step 1 has the drafter run; auto-fixed: the test engineer's guard tests, then the Lead's guard edit (`scripts/guard_draft.py`) and `drafter.md`.
- F-03 error-path minor: a `0-0` range divided by zero; auto-fixed (test, then the devops engineer: such a row counts but gives no ratio).
- F-04 docs-sync minor: `STRUCTURE.md` jobs of the touched modules; auto-fixed by the Lead.
- F-05 contract-drift minor: the backlog-item estimate did not take the correction; auto-fixed by the Lead (`effort-estimation`).
- F-06 contract-drift minor: the move of `measures_action` was not in the design; auto-fixed (design D5).
- F-07 simplification minor: duplicated range reading and window numbering; auto-fixed (`analysis.range_and_actual`, `kpis.window_numbers` made public and reused).
- F-08 correctness minor: verdict on the unrounded ratio, printed rounded; auto-fixed (`correction` compares rounded ratios).
- F-09 test-weakness minor: a redundant assertion; auto-fixed.

Prompt-auditor, round 1:
- F-01 unfollowable-step major: team-retro step 6 did not commit the estimates record; auto-fixed by the Lead.
- F-02 ambiguous-instruction minor (same as code review F-05): auto-fixed.
- F-03 duplicate-drift minor: what `## Estimate` holds stated in two places; auto-fixed (the Record section lists the factors).
- F-04 ambiguous-instruction minor: "the bias table" read two ways; auto-fixed (its table and its two correction lines).

Round 2 (minor only, fixed, no third review):
- Prompt-auditor F-01 stale-reference minor: the profile's `bias` line named the printed factors as the applied ones; auto-fixed by the Lead.
- Prompt-auditor seen in passing and code-reviewer F-05 correctness minor: at the first retro after a correction, the newest window still holds changes estimated without it, so multiplying would correct twice; auto-fixed by the Lead (team-retro step 2 keeps the line while the newest window holds a change archived up to the one that set it).
- Code-reviewer F-01 test-weakness minor: the rounding of the newer ratio was untested; auto-fixed, proven by mutation (`round(newer, 2) <` to `newer <`: caught).
- Code-reviewer F-02 simplification minor: design D5 said the guard is written once; auto-fixed (D5 reworded).
- Code-reviewer F-03 test-weakness minor: "as floats" untested; auto-fixed, proven by mutation (`float(...)` dropped: caught).
- Code-reviewer F-04 readability minor: `actual_and_range` named against its tuple's order; auto-fixed (renamed `range_and_actual`).

Mutations the code reviewer proposed, run by the Lead: `actual < low` to `<=`, `max(older, newer)` to `newer`, the range's middle to `high`: each caught.

Process:
- The first test-engineer run left an import order that ruff flagged once the new module existed (ruff saw an unknown module when the test was written); the Lead applied `ruff check --fix` to the test file (import order only), a minor process finding.
- The third devops run's narrowed gate hung on a notebook kernel test (an `ipykernel_launcher` over 4 minutes; the same tests without coverage passed in 19 s); the Lead stopped the run and the hung processes, checked its fingerprint (unchanged) and reran the gates, which passed. Minor process finding; the kernel start-up is B-137's known risk.
- No time-box overrun (0 of 12 runs). The watchdog ran for the whole unattended stretch; no notice failed.
- Reinstalls: none.

## Maker edits to watched paths
Changed: `scripts/team/agent_args.py`, `scripts/team/agent_costs.py`, `scripts/team/agent_kpis.py`,
`scripts/team/team_lib/analysis.py`, `scripts/team/team_lib/kpis.py` (the devops engineer, groups
2.1 and 2.2 and the fixes), `tests/tooling/unit/test_guard_draft.py` (the test engineer, F-02).
New: `scripts/team/team_lib/estimate_bias.py` (the devops engineer). The Lead edited the guard
script `scripts/guard_draft.py` (its lane, F-02).

## Decisions for you
None.

## Decisions made for you
- The bias rule's factor is the one of the two newest windows closer to 1 (the conservative
  factor), with limits 0.80 and 1.25; I took these because they correct only a bias that
  holds across 16 changes and never overshoot the milder window.
- The retro multiplies the factor into the current one rather than replacing it, and waits for a whole
  window estimated under it (the reviewers' F-01 and round 2's F-05); reversible at any retro.

## Team cost
Agents, change calibrate-estimates: code-reviewer 2 runs $1.45; devops-engineer 3 runs $0.62;
drafter 1 run $0.18; prompt-auditor 2 runs $0.99; qa-engineer 1 run $0.01; test-engineer 3 runs
$0.47. Total $3.72 over 12 runs. Lead session: $6.10 (first call 46,368 tokens of context; the
session also ran the interview of the unattended run and added B-163 to B-166 at the user's
requests, so it overstates the change).

KPIs of calibrate-estimates:
- Turnaround: 26 min from G1, estimate 30-60: met
- Cost per change: $9.82 (agents $3.72, Lead session $6.10), estimate $6-12: met
- Escaped defects: counted at retros, once found
- QA pack time: 64 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.7 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 62%: not met (≤ 50%). Cause: the session also held the run's interview
  and four backlog additions, and the Lead triaged two rounds of 19 findings; B-161 (next) and
  B-162 address it.
- Time-box overruns: 0%, 0 of 12 runs: met (≤ 10%)

Work per item: B-148 only; every run has a work record.

Estimate against actuals: medium; cost $9.82 inside $6-12; time 26 min under 30-60 (the
change's own fix rounds were fast; no QA exploration).

## Tier changes
None.

Accepted by the Lead under L-70.
