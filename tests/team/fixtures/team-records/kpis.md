# KPIs

A small snapshot for the notebook test: the tables of the real record.

## KPIs

| Key | KPI | Measure | Unit | Target | Grounded on | Owner |
|---|---|---|---|---|---|---|
| turnaround | Turnaround | changes whose minutes from G1 to G2 are at or under their estimate's upper bound | % | >= 80 | QS-09 | Lead |
| cost | Cost per change | changes whose cost is at or under their estimate's upper bound | % | >= 90 | QS-10 | Lead |
| escapes | Escaped defects | crash or wrong defects whose `escaped` names a change of the window | defects | <= 0 | the tier rules (`team-retro`): blocker and major escapes | code-reviewer, qa-engineer |
| qa-pack | QA pack time | the median seconds of the Lead's `qa-end` passes | s | <= 150 | QS-11 | qa-engineer |
| qa-engineer | QA engineer time | the longest QA engineer run | min | <= 20 | QS-11 | qa-engineer |
| lead-share-team | Lead's share of cost, team changes | the Lead's part of the cost of the window's team changes | % | - | none yet | Lead |
| lead-share-other | Lead's share of cost, other changes | the Lead's part of the cost of the window's other changes | % | - | none yet | Lead |
| overruns | Time-box overruns | agent runs longer than their role's time box | % | <= 10 | L-40 | every agent |

## Time boxes

| Role | Minutes |
|---|---|
| test-engineer | 10 |
| software-engineer | 10 |
| devops-engineer | 10 |
| code-reviewer | 10 |
| ux-reviewer | 10 |
| prompt-auditor | 10 |
| other | 20 |

## Agent KPIs

| Key | KPI | Measure | Unit | Target | Roles |
|---|---|---|---|---|---|
| findings-kept | Findings kept | the share of a checker's findings not dismissed | % | - | code-reviewer, qa-engineer |
| runs-per-group | Runs per task group | the runs of a maker over the task groups it served | runs | - | test-engineer, software-engineer |
| role-overruns | Role overruns | the runs of a role longer than its time box | % | - | every role |
| cost-per-run | Cost per run | the median cost of a role's runs | $ | - | every role |
