# Change lifecycle: G2

Part of the `change-lifecycle` skill; read it before you write `acceptance.md`.
Its `SKILL.md` holds the flow, Rituals, Starting a change and the findings policy,
which hold here too.

## 4. G2: the acceptance report

Write `acceptance.md` in the change's folder (map: changes in progress); it is archived with
the change and feeds the retro. Show it, and stop. Save to the session scratchpad the gate command's
log, the `report` task's output, the reviewers' reports and your triage list. The
`drafter` drafts from them the sections Gates, Reviews, Findings, Maker edits to watched paths and Team cost (its brief gives the design's estimate
ranges and your cause for each KPI not met); you write Outcome, Demo, Decisions for you and Tier changes, and
check the rest against the saved outputs. When the change's plan row is sized small, you
may write every section yourself, without a drafter run, checking each count (the gate
lines, the QA results, the `report` task's tables) against the saved output it comes
from:

```
# Acceptance: <change-name>

## Outcome
<what the user can now do, plain words>

## Demo
<a short transcript, run against a throwaway data directory, never the real one; for a
product change, VERIFY's Demo transcript, recorded again after any fix that changed it>

## Gates
<the gate command's lines, with exact counts>

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
<for the solution architect, put the mode and the number of runs in the Agent cell, such as
`solution-architect review (2 runs)`>

## Findings
<the findings format, one line each; dismissed ones with a reason; then one line on the
watchdog and the failed notices (Starting a change, Notices); then each reinstall of the
product command a devops run made, with its reason (ADR-31 rule 7), or "Reinstalls: none";
every process finding names where it went (beside its `findings-format` class): a new
backlog item (its ID), a line under Decisions for you, or the ID of the existing item it
repeats>

## Maker edits to watched paths
<the `report` task's two watched-paths steps (map: watched at G2): changed files
(`git diff --stat <base>`) and new ones (listed as new), or "None".
The lanes make every edit there a maker's: list each, so a loosened gate test or a changed
lifecycle tool is seen>

## Decisions for you
<each: its subject in one line (Starting a change, Asking the user), then "I recommend ...
because ...", or "None". Every `proposed` ADR of this change is
listed here: "accept" accepts it. Every register entry a review or audit of this change
proposed is listed here as its RK draft, and every proposed change to an existing entry
(status, rating, mitigation) as a one-line diff: "accept" applies them>

## Team cost
<the `report` task (profile: Scripts, workflow tasks) with the change name, `<base>` and
`--g1 <the G1 time>` (left out in the fast lane, which has no G1, or when the time was lost
with an earlier session: the KPIs then take the change's first test-engineer run as G1) runs, in one call, the agent costs script's `harvest`, `report --change
<change-name>`, `report --run` for this session (the Lead's whole session; the newest session
transcript unless `--session` names one), `kpis` for the change (its `Lead:` line gives the
change's own part of the session, which its cost and Lead-share lines use) and
`work --change <change-name>`: show its tables, then its `change KPIs` lines as printed (the
targets are in the KPI record (map: KPI record)); a KPI not met gets one line with its cause>
<from `work --change`: each agent's runs, tasks, findings and files per backlog item;
if its footer counts runs without a record, name each run (agent, missing or malformed) under
Findings as a minor process finding; a run you started without the work-record instruction is
your finding, not the agent's>
<then the estimate against the actuals, as `effort-estimation` says: size, cost and time, each
inside or outside its range; a fast-lane fix has no estimate and says so>

## Tier changes
<any made since the last report, with the rule that allowed it, or "None">

Reply "accept", or say what to change.
```

In a run the user picked (L-73; roster, Standing authorizations), do not stop: end the file
with the line `Accepted by the Lead under L-73.`, with nothing after it, since the phase
guard opens CLOSE only on that last line (`SKILL.md`, Phase files); then go on to CLOSE.

