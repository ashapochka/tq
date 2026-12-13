# Change lifecycle: G2

Part of the `change-lifecycle` skill; read it before you write `acceptance.md`.
Its `SKILL.md` holds the flow, Rituals, Starting a change and the findings policy,
which hold here too.

Contents:

- The acceptance report: who drafts which section, and its template
- Security blockers, and the last line of a run the user picked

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

## Security
<only when the change had a security review: one line per blocker of its record, in the
forms Security blockers (below) gives; with no review, leave the section out>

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

**Security blockers.** Every blocker of the change's security review gets a line in
`## Security`: while it is not fixed, `Open security blocker: <record file> F-nn: <title>`.
`<title>` is the finding's category and a few words of its why, such as `CWE-532 token in
a log`; `<record file>` is the record's file name alone, the name it was saved under (such as
`<YYYY-MM-DD>-<scope>.md` or `<YYYY-MM-DD>-<scope>-r2.md`), with no folder and no backticks, since the records check compares it word for word. G2 lists it under "Decisions for you" with your recommendation: fix it
(recommended), or the user waives it. Name the blocker there by its record file and F-nn,
without the line's opening words. When it is fixed, rewrite the line as `Security blocker
fixed: <record file> F-nn: <title> (<commit or working-tree>)`; when the user waives it, as
`Security blocker waived by the user: <record file> F-nn: <title>`, and make that finding's
line under the record's `## Decisions` read `F-nn: waived by the user` (when it still reads
`Decisions pending.`, replace that with one line per finding as `security-review`, The
record, gives); the records check wants the two to agree. In a run the user
picked, an open blocker stops the run: write no L-73 line, send the `G2: <change-name>`
notice and wait for the user. The phase guard refuses the archive while a line starting
`Open security blocker:` remains (after an optional list mark such as `- ` or `1. `, and
bold), even after an "accept". A waived blocker opens CLOSE only on the user's own "accept", never on the L-73
line, so after a waiver ask the user to accept.

In a run the user picked (L-73; roster, Standing authorizations) and with no open or waived
security blocker, do not stop: end the file
with the line `Accepted by the Lead under L-73.`, with nothing after it, since the phase
guard opens CLOSE only on that last line (`SKILL.md`, Phase files); then go on to CLOSE.

