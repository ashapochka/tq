---
name: effort-estimation
description: How the Lead estimates a change at PROPOSE, a backlog item and a planned change - size from counted drivers, a cost and time range from comparable past changes in the estimates record - and compares the estimate with the actuals at acceptance. Use when proposing a change, adding a backlog item, grooming the plan and writing an acceptance report.
---

# Effort estimation

An estimate is a range from counted drivers and past actuals, never a single guess. The
estimates record (map: estimates record) holds the past actuals; every change adds its row, so
the record calibrates the next estimate.

## Count the drivers

From the tasks and the design, counting task groups and files as the estimates record's
introduction defines them:

- task groups, and maker runs (one per test-engineer run, one per software-engineer
  or devops-engineer group; a group that spans the source and the scripts is two);
- files to change or add;
- scenarios added or changed;
- new public functions;
- reviewers expected: code, architecture, UX, prompt audit, QA;
- a decision draft;
- risks rated high.

## Size

- **small**: at most 1 task group, at most 5 files, no new requirement in a delta spec
  and no decision draft;
- **large**: 4 or more task groups, or more than 20 files, or a decision draft together
  with a guard or gate script change;
- **medium**: everything else.

## Range

1. Take the three changes in the estimates record closest in size and drivers.
2. The cost range runs from their lowest to their highest actual cost, widened by the
   agents this change adds or drops (the cost ledger's per-run figures, profile: Scripts).
3. The time range is built the same way from their actual minutes. Leave out a time that
   an overrun listed in that change's acceptance report inflated (L-40), and say so.
4. With fewer than three comparable changes, say so and widen the range by half.
5. Correct for the bias: multiply both bounds of the cost range by the cost factor of the
   estimates record's `Correction` line, and both bounds of the time range by its time
   factor (each retro sets the line from the agent costs script's `bias` action,
   `team-retro` step 2). Round cost to whole dollars and time to 5 minutes. A factor of
   `none` leaves its range as it is.

A `copy boundary` row in the estimates record is not a change: the rows above it come from
the project the team core was copied from, and they stay comparables (ADR-41).

## Record

- In the design, `## Estimate`: the counts, the size, the range, the comparable
  changes by name, and the correction factors applied (Range step 5).
- In the G1 brief, the Size line with the range.

## Estimate a backlog item or a planned change

Every open backlog item and every planned change in the work plan carries an estimate
(L-39), made before any design exists:

- Count what the item's text names: scenarios to add or change, files or modules it
  touches, a decision draft, a guard or gate script, the reviewers it will need. Size it
  by the rules above, reading "task groups" as the groups the work would most likely need.
- Take the range from the three closest changes in the estimates record and correct it,
  as Range steps 1 to 5 do; the item's `estimate` line holds the corrected range, and its
  factors need not be named. With
  little in the text to count, widen the range by half and say so in the item.
- Write it as `<size>, $<low>-<high>, <low>-<high> min`: in the item's `estimate` line,
  and in the plan row's Size, Cost USD and Time min cells. The time is from G1 to G2,
  like the estimates record. Set the row's Kind cell beside it: `team` when most of the
  work lies in the Lead's own lane, else `other`, a tie `other`. Judge by the files'
  lane, not by whom the change serves: a change to the team's tools under `scripts/team/`
  is `other`, one to the guard scripts `team`
  (the KPI record's Lead's share of cost lists the lanes, map: KPI record).
- A planned change that holds several items gets its own estimate, not the sum of its
  items': the shared PROPOSE, reviews and QA are paid once.
- At PROPOSE, the design's estimate replaces the plan row's; the items keep theirs, so a
  retro can compare both with the actuals.

## Clock

Note the clock time when the user approves at G1 and when the acceptance report is shown
(`date +%H:%M`, or the session's timestamps).

## Compare at acceptance

- Actual cost: the change's agent cost plus the Lead's part of the session, the cost line
  of `kpis` (its `Lead:` line says whether it is the change's part or, with the
  session's transcript gone, the whole session, and how many of the change's phase rows
  held an unpriced response and were counted as $0).
- Actual time: the minutes from approval to the acceptance report.
- Say whether each actual fell inside its range, and name the driver that best explains
  a miss.
- A change with no estimate (a fast-lane fix skips PROPOSE) records its actuals and a
  dash for the estimate, and the Lead sets its Kind at CLOSE by the rule above; its time
  runs from the first test-engineer run.
- At CLOSE, append the change's row to the estimates record with its Kind, as
  `change-lifecycle` CLOSE step 3 says.

## Limits

An estimate from a few changes is a range, not a promise. In a Lead session that ran
several changes, a call counts to the change its `[change]` prefix or notice title last
named, so the Lead's work between two changes counts to the earlier one and its calls
before the change is first named count to no change; when `kpis`
charged the whole session, or counted phase rows as $0 for want of a price (its `Lead:`
line), say so at G2.
