# KPIs

A small snapshot for the notebook test: the two tables of the real record.

## KPIs

| Key | KPI | Measure | Unit | Target | Grounded on |
|---|---|---|---|---|---|
| turnaround | Turnaround | changes whose minutes from G1 to G2 are at or under their estimate's upper bound | % | >= 80 | QS-09 |
| cost | Cost per change | changes whose cost is at or under their estimate's upper bound | % | >= 90 | QS-10 |
| escapes | Escaped defects | crash or wrong defects whose `escaped` names a change of the window | defects | <= 0 | the tier rules (`team-retro`): blocker and major escapes |
| qa-pack | QA pack time | the median seconds of the Lead's `qa-end` passes | s | <= 150 | QS-11 |
| qa-engineer | QA engineer time | the longest QA engineer run | min | <= 20 | QS-11 |
| lead-share-team | Lead's share of cost, team changes | the Lead's part of the cost of the window's team changes | % | - | none yet |
| lead-share-other | Lead's share of cost, other changes | the Lead's part of the cost of the window's other changes | % | - | none yet |
| overruns | Time-box overruns | agent runs longer than their role's time box | % | <= 10 | L-40 |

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
