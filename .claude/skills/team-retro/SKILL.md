---
name: team-retro
description: The agent team's retro - harvest the cost ledger, review each agent's runs, findings and escapes, review the agents' performance, apply the tier rules within the roster's guardrails, keep the lessons record, and end with a grooming. Use when the retro is due or the user asks for one.
---

# Team retro

The Lead runs the retro over the cost ledger (map: cost ledger) and the changes'
`acceptance.md` files. Moving an agent's tier is the Lead's within the roster's guardrails
(`docs/team/roster.md`); anything outside them is escalated to the user.

## When

When 10 or more archived changes are not listed in the retros-covered record (map: retros covered) (`change-lifecycle`,
Rituals), or when the user asks.

## Steps

1. Run the commands that write records yourself first: harvest with the agent costs
   script (profile: Scripts), the suite times script's `tests` and then `qa`, and the
   notebook runner (ADR-33). Then gather through the `drafter` (`change-lifecycle`,
   Starting agents, L-61). Its brief: run the
   commands below in order, and return, with the source of each figure, the per-agent tables
   of `report` and of `work` (step 2), each role's run minutes and its time-box overruns
   with their causes (step 2), per agent the findings accepted and dismissed and each
   possible escape, quoted, from the `acceptance.md` of each change since the last retro
   (step 2), counting each test-weakness finding against the maker whose tests it names
   (a maker's row is not "no findings" while an acceptance report holds one), the KPI and
   outlier tables, the kernel tests' sum (below), the skill line counts (step 5), and each
   due trial's measure from the session transcripts (step 4) and both tables of `measures` (the sessions, and the Lead's calls and cost per phase), the `bias` output, and per area the first and the last code metrics row of the window (map: code metrics record; the rows since the last retro's date) with the change between them in `code`, `functions`, `cc_mean`, `cc_max`, `mi_mean`, `statements` and `branches` (ADR-44; a column blank in either row has no change and is returned as `n/a`). You read the notebook's charts, its code metrics section among them,
   and judge the figures. The commands: `report --since <date of last retro>` and `work --since <same date>` of the
   agent costs script (profile: Scripts). Then `measures --since <date of last retro>`
   for the trials' transcript measures: the Lead's waits, silent stretches and stale
   timers, and its calls and read share; its second table, the Lead's calls and cost per
   phase of each change, shows where the Lead's share goes. Then `bias`, the estimate
   misses and the correction per window of the estimates record, returned as it prints them.
   Ledger dates are UTC days; a run is dated by its last response. The agent reads the records your refresh wrote (ADR-33). You read the notebook's charts for the steps below; step 8
   commits what this step wrote. The suite times script's `tests` prints the seconds by layer and the kernel tests' sum (map: kernel tests) after it writes its record; give the agent those lines; it returns them with the kernel tests' sum of the last
   retro-log entry (map: retro log) and the growth between the two. A growth of more than
   5 s goes to the user
   (ADR-33, RK-29); without an earlier sum, the baseline is RK-29's (27.0 s at
   notebook-analytics).
2. From step 1's figures, per agent: runs, cost, cost per run, findings accepted,
   dismissed, and **escaped** (a defect in its lane found later by QA, the user or another
   reviewer; you judge each possible escape step 1 quoted). From the `work` table, add per
   agent: findings raised per backlog item, and runs without a record. From step 1's
   overruns per role, with their causes, set
   each role's time box in the KPI record's time-box table (map: KPI record) to about twice
   its typical run, and record the figures in the retro-log entry (L-40). Then review the
   outliers (B-124): name the largest from the outlier tables and the charts, find each
   one's cause in the records and the acceptance reports, and place one or two fixes as
   backlog items with a trigger and an estimate (`effort-estimation`). Read a KPI that
   the KPI table's newest column shows not met against the acceptance reports before placing a fix for it: the
   records are approximate (the KPI record says how; RK-31). Update the `Correction` line
   of the estimates record (map: estimates record), naming this retro: `bias` measures
   against ranges the current factors already corrected, so multiply each current factor
   by the one `bias` printed (a current `none` counts as 1), and keep the current factor
   where it printed none (`effort-estimation`, Range step 5). Keep the line unchanged
   while the newest window holds a change archived up to the one that last set it (the
   line names it): those were estimated without the current factors, and multiplying
   would correct them twice.
3. Apply the tier rules below. Change the agent frontmatter and the roster table together;
   the team docs test (map: team docs test) checks they agree and that the guardrails hold. Anything
   outside the guardrails is escalated.
4. Keep the lessons record (ADR-20): each trial due at this retro becomes `applied` with
   its evidence, is extended once to a named later retro, or is retired with a reason;
   check that each `applied in` place still states its lesson; add the retro's new
   lessons. Write each new lesson's rule into its skill, or give it its `outside skills`
   reason (ADR-30; `change-lifecycle`, Starting a change), and run the `prompt-auditor` on
   each edited skill's diff before the commit; a tier move needs no audit (ADR-30 rule 4).
   List the L-numbers added or changed in the retro-log entry.
5. Note the Lead's share of cost per kind of change (the newest column of the KPI table's two Lead's share rows, team and other changes); where one is not met, look at
   the Lead's context use (long sessions, re-reads) before tuning agents. List each skill's line count beside the
   last retro's (none at the first) and record the counts in the retro-log entry. In the
   grooming's plan brief (`change-lifecycle`, section 7, step 5; the user is asked there
   already, so no other stop), ask as one of its Questions that the user run `/skill-doctor`
   and paste its report with the answer. In the same brief, propose for deletion or merging
   each skill that the two newest reports already recorded in the retro log both show as
   not invoked and that has none of the loaders `skill-authoring` accepts (A loader, in
   the same change; a domain skill included). The report that comes with the answer is
   added to this retro's log entry (each skill's context cost and the skills shown as not
   invoked, with the period it covers) and counts from the next grooming; when the answer
   comes without it, write `skill-doctor: not run` in the entry. A skill
   whose growth raised its loaders' cost per run is split by kind of work, moving its text
   unchanged, and the split's diff is prompt-audited like step 4's (RK-25); a split that
   also changes the text is a rewrite (`skill-authoring`, Which files this covers, and when
   evals are required).
6. Review the agents' performance (`performance-review`). The subjects are each role
   with an agent file (a stand-in type such as `general-purpose` is not one) that ran in 4
   or more changes of the window, and the Lead: the agent costs script's `sample --since
   <date of last retro>` (profile: Scripts; the date step 1 used), which you run, lists
   them with their picked runs. Build one evidence pack per subject in a scratchpad folder
   yourself (the commands write files, `change-lifecycle`, Starting agents): run
   `trajectory <run-id> --out <pack>/<run-id>.txt` for each pick (for the Lead,
   `trajectory --session ID --from TIME --to TIME --out ...` for each stretch `sample`
   lists), and save there the `roles` output of the window and of the one before (`roles`
   and `roles --window 1`), the KPI table, the `measures` tables (for the Lead), the
   subject's runs, cost, findings and escapes from step 1's figures, and its row of the
   previous retro-log entry (map: retro log), for the window before. Then, in parallel,
   start the `performance-reviewer` in mode `evaluate` on each pack, and each subject agent
   in mode `self-evaluation`, each run named `[retro-nn] <role>` (nn this retro's number;
   the review record's `drafter` run too), told to read
   `.claude/skills/performance-review/self-evaluation.md` and its pack; a maker writes
   nothing in this mode. Write the Lead's self-evaluation yourself from its pack, in the
   sections of `self-evaluation.md`, judging the process skill (`change-lifecycle`) where
   it says your agent file. Save each `evaluate` report as `evaluate/<subject>.md` in the
   scratchpad when it arrives, and each subject's self-evaluation as `self/<subject>.md` in
   the scratchpad, outside its pack folder (the blind run reads the pack whole), then
   continue each reviewer run in mode `compare`, giving that path (where a run cannot be
   continued, start a new `performance-reviewer` run in mode `compare` with the pack, the
   path of its saved `evaluate` report, and the self-evaluation's path): the reviewer
   judged blind first, so the self-evaluation cannot anchor it. Triage the proposals by the findings policy (`change-lifecycle`, Findings
   policy): each accepted one becomes a backlog item with a trigger and an estimate, left
   under the plan's "Not yet placed" for step 9's grooming; a major proposal you would
   dismiss goes to the user as one of the grooming brief's questions (step 9), with your
   recommendation, and nothing else stops. Write the review record,
   `R-nn/performance-review.md` in the retro material folder (map: retro material), from a
   `drafter` draft (outside its lane, so it comes as text in its report): the first line
   `# Performance review R-nn (YYYY-MM-DD)`, then per subject a section `## <subject>` (the
   role's name, or `lead`) holding, in this order and none empty, `### Evidence` (a summary
   of the pack), `### Evaluation`, `### Self-evaluation`, `### Judgement` and `###
   Proposals`, each proposal one list line `- <the change> (<file>; <estimate>) B-nn`, or
   for a subject with no accepted proposal the single line `- none (<why>)`, with no other
   heading inside a section (the records test of the retro material checks this form).
   Check it before step 8 commits it: it may quote from a trajectory only what the skill
   allows. After the last of the review's runs, harvest again with a Bash call described
   `[adhoc] harvest`, which returns your own calls to the rituals (`change-lifecycle`,
   Starting a change), and take their cost from `report --change retro-nn` (profile:
   Scripts) for the retro-log entry.
7. Run the full security review (`security-review`). Start the `security-architect` in mode
   `full`, named `[retro-nn] security review` (nn this retro's number), with the backlog
   line `none`. When the report proposes probes, have a general-purpose agent on sonnet run
   them as written, each on a throwaway data folder inside the session scratchpad and never
   on the real data (profile: Running safely), with no network and no push; then continue
   the `security-architect` run with their results (or start it again in the same mode with
   the report's path and the results). Save that final report as the security review record
   of scope `all` (`security-review`, The record), and write its Decisions lines after
   triage. Triage its findings by the findings policy (`change-lifecycle`, Findings
   policy). Each blocker becomes a backlog item whose text names it `security blocker
   <record file> F-nn`, with a trigger and an estimate, left under the plan's "Not yet
   placed"; step 9's grooming places it first in the plan.
8. Have the `drafter` append `## R-nn YYYY-MM-DD | changes: <names> | rows: <n>` to
   the retro log (map: retro log)
   with the table, the KPI table as the notebook shows it (the output's Markdown), the `bias` output (step 1): its table and its two correction lines, the outliers reviewed with the
   backlog items placed (step 2), the kernel tests' sum (step 1), the performance review's subjects,
   its runs' cost and the backlog items its proposals became (step 6) and the changes made. Add the covered
   archives to the retros-covered record (map: retros covered) yourself (outside its lane), and report the tier changes in
   the next G2. Commit the
   retro-log entry, `.retro`, the lessons record, the roster, the KPI record when step 2
   changed a time box, the review record (step 6), the security review record (step 7), the estimates record (step 2's `Correction` line), the cost ledger and the work records (map: cost ledger, work records), the other records and the notebook step 1 wrote (map: time records, defects record, suite times, notebooks) and every agent and skill file the retro changed together,
   after the audit fixes of steps 4 and 5.
9. Groom the backlog (`change-lifecycle`, section 7): a retro always ends with one.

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
