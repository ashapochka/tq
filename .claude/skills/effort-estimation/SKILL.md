---
name: effort-estimation
description: How the Lead estimates a change at PROPOSE - size from counted drivers, a cost and time range from comparable past changes in the estimates record - and compares the estimate with the actuals at acceptance. Use when proposing a change and when writing its acceptance report.
---

# Effort estimation

An estimate is a range from counted drivers and past actuals, never a single guess. The
estimates record (profile: Paths) holds the past actuals; every change adds its row, so
the record calibrates the next estimate.

## Count the drivers

From the tasks and the design, counting task groups and files as the estimates record's
introduction defines them:

- task groups, and maker runs (one per test-engineer run, one per software-engineer
  group);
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
3. The time range is built the same way from their actual minutes.
4. With fewer than three comparable changes, say so and widen the range by half.

## Record

- In the design, `## Estimate`: the counts, the size, the range, and the comparable
  changes by name.
- In the G1 brief, the Size line with the range.

## Clock

Note the clock time when the user approves at G1 and when the acceptance report is shown
(`date +%H:%M`, or the session's timestamps).

## Compare at acceptance

- Actual cost: the change's agent cost plus the Lead's session total.
- Actual time: the minutes from approval to the acceptance report.
- Say whether each actual fell inside its range, and name the driver that best explains
  a miss.
- A change with no estimate (a fast-lane fix skips PROPOSE) records its actuals and a
  dash for the estimate; its time runs from the first test-engineer run.
- At CLOSE, append the change's row to the estimates record.

## Limits

An estimate from a few changes is a range, not a promise. A Lead session that also did
other work overstates the change's cost; say so at G2.
