---
name: team-retro
description: The agent team's retro - harvest the cost ledger, review each agent's runs, findings and escapes, apply the tier rules within the roster's guardrails, keep the lessons record, and end with a grooming. Use when the retro is due or the user asks for one.
---

# Team retro

The Lead runs the retro over the cost ledger `agent-runs.csv` and the changes'
`acceptance.md` files. Moving an agent's tier is the Lead's within the roster's guardrails
(`docs/team/roster.md`); anything outside them is escalated to the user.

## When

When 8 or more archived changes are not listed in `docs/team/.retro` (`change-lifecycle`,
Rituals), or when the user asks.

## Steps

1. Harvest with the agent costs script (profile: Scripts), then `report --since <date of last
   retro>` and `work --since <same date>`. Ledger dates are UTC days; a run is dated by
   its last response. Then refresh the analytics (ADR-33): the suite times script's `tests`
   and then `qa`, then the notebook runner (profile: Scripts). Read the notebook's KPI
   table, its outlier tables and its charts for the steps below; step 6 commits what this
   step wrote. Sum the kernel tests' rows in the test times record (profile: Paths): a
   growth of more than 5 s over the sum in the last retro-log entry goes to the user
   (ADR-33, RK-29); without an earlier sum, the baseline is RK-29's (27.0 s at
   notebook-analytics).
2. Read the `acceptance.md` of each change since the last retro. Per agent, collect: runs,
   cost, cost per run, findings accepted, dismissed, and **escaped** (a defect in its lane
   found later by QA, the user or another reviewer). From the `work` output, add per
   agent: findings raised per backlog item, and runs without a record. From each report's
   Findings, count the runs that passed their time box, per role, with their causes; set
   each role's time box in the KPI record's time-box table (profile: Paths) to about twice
   its typical run, and record the figures in the retro-log entry (L-40). Then review the
   outliers (B-124): name the largest from the outlier tables and the charts, find each
   one's cause in the records and the acceptance reports, and place one or two fixes as
   backlog items with a trigger and an estimate (`effort-estimation`). Read a KPI that
   the KPI table's newest column shows not met against the acceptance reports before placing a fix for it: the
   records are approximate (the KPI record says how; RK-31).
3. Apply the tier rules below. Change the agent frontmatter and the roster table together;
   `tests/unit/test_team_docs.py` checks they agree and that the guardrails hold. Anything
   outside the guardrails is escalated.
4. Keep the lessons record (ADR-20): each trial due at this retro becomes `applied` with
   its evidence, is extended once to a named later retro, or is retired with a reason;
   check that each `applied in` place still states its lesson; add the retro's new
   lessons. Write each new lesson's rule into its skill, or give it its `outside skills`
   reason (ADR-30; `change-lifecycle`, Starting a change), and run the `prompt-auditor` on
   each edited skill's diff before the commit; a tier move needs no audit (ADR-30 rule 4).
   List the L-numbers added or changed in the retro-log entry.
5. Note the Lead's share of the total cost (the newest column of the KPI table's Lead's share row); if it dominates, look at
   the Lead's context use (long sessions, re-reads) before tuning agents. List each skill's line count beside the
   last retro's (none at the first) and record the counts in the retro-log entry; a skill
   whose growth raised its loaders' cost per run is split by kind of work, and the split's
   diff is prompt-audited like step 4's (RK-25).
6. Append `## R-nn YYYY-MM-DD | changes: <names> | rows: <n>` to `docs/team/retro-log.md`
   with the table, the KPI table as the notebook shows it (the output's Markdown), the outliers reviewed with the
   backlog items placed (step 2), the kernel tests' sum (step 1) and the changes made, add the covered
   archives to `docs/team/.retro`, and report the tier changes in the next G2. Commit the
   retro-log entry, `.retro`, the lessons record, the roster, the KPI record when step 2
   changed a time box, the records and the notebook step 1 wrote (profile: Paths) and every agent and skill file the retro changed together,
   after the audit fixes of steps 4 and 5.
7. Groom the backlog (`change-lifecycle`, section 7): a retro always ends with one.

## Tier rules

- **Down one step on trial** for 2 changes when the agent ran in at least 2 changes of
  the window, had at least 1 accepted finding, every accepted finding was rated minor,
  and nothing escaped it. A window with no evidence moves nothing.
- **Up one step** when a blocker or major defect escaped an agent: found later by
  QA, the user or another reviewer in its lane.
- **Revert a trial** when an escape is attributed to it during the trial.
- **An escape for a maker** is a defect in its lane found after G2, by QA or the user. A
  finding during BUILD or VERIFY is the designed check on a maker, not an escape (the user's
  decision at retro R-02, 2026-11-27; L-07).
- **One step** is one effort level (low, medium, high, xhigh, max); when effort would go
  below medium or above xhigh, the model moves one tier instead and effort returns to high.
- Changes inside the guardrails are made and reported in the next G2; anything
  outside them is escalated to the user.
