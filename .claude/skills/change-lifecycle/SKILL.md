---
name: change-lifecycle
description: The agent team's procedure for moving a change from intent to acceptance with two user gates (G1 approve the proposal, G2 accept the result), the findings policy, the acceptance report, cost harvesting and the retro. Use when proposing, applying (/deliver), accepting or closing an OpenSpec change, and when the user answers "accept" to an acceptance report.
---

# Change lifecycle

The Lead (the main session) runs every change through these phases. The user is asked at
two gates only, G1 and G2, plus escalations. Between the gates, do not ask: decide by this
procedure and report. Roles, tiers and the standing authorizations are in
`docs/team/roster.md`; the reasons are in the decision log (profile: Paths).

The project profile, `docs/team/profile.md`, names the product, its gates, scripts and
paths; read it at the start of every change.

```
INTAKE/PROPOSE --> [G1 approve] --> BUILD --> VERIFY --> [G2 accept] --> CLOSE --> (LEARN every 4th)
```

**Fast lane:** a defect fix under an existing spec (no scenario changes) skips G1: the
test engineer writes a test that reproduces the defect, the software engineer fixes it
(the BUILD loop below), then VERIFY and G2.

## Starting agents

- Name every run `[<change-name>] <role>` in the Agent tool's description; `[adhoc] <role>`
  outside a change. The cost ledger attributes runs by this prefix.
- Use the agent's default model and effort (its frontmatter, equal to the roster). Raise per
  spawn only as the roster's "Raised by the Lead" column says, effort before model.
- Give an agent the inputs its command or this skill names, never your opinion of the work: a reviewer
  handed a conclusion tends to confirm it.
- Tell every agent which backlog items its run serves (`Backlog items this run serves: B-nn`,
  IDs only, separated by commas, with no trailing full stop).
  Take them from the proposal's Impact "Backlog" line: the items the change completes, not
  those it only relates to. For a maker, use the task group's items when the task list
  assigns items per group. In the fast lane, use the item the defect is deferred to, if
  any; outside a change, `none`. The agent copies them into the work record that ends its
  report (`work-record`); harvest collects the records. An agent outside the roster (for
  example a general-purpose run for a prompt audit) does not load the skill: tell it to end
  with a work record as `.claude/skills/work-record/SKILL.md` describes.

## 1. INTAKE and PROPOSE

1. Restate the intent in one sentence. Check the backlog (profile: Paths) for items whose trigger matches,
   and the accepted ADRs it could contradict.
2. Ask only questions that block the proposal, all in one message, each with your
   recommendation. Everything else is an assumption recorded in the proposal.
3. Write the proposal, delta specs, design and tasks (the `openspec-propose` workflow),
   writing scenarios as `spec-writing` describes.
4. Run `/spec-review <change-name>` if there are delta specs; fix what is in scope.
5. If the change makes a decision that outlives it, run `/architect decide <question>`.
6. End with the **G1 brief**, and stop:

```
## G1: <change-name>
What changes for you: <2-4 plain sentences about behavior, no code>
Scenarios: <one line each>
Open questions: <each with "I recommend ... because ...">
Decision records: <each ADR this change drafts, with its title, or "None">
Size: small | medium | large      Escalated findings so far: <none | list>
Reply "apply" to approve, or say what to change.
```

## 2. BUILD (`/deliver <change-name>` or "apply")

Two maker agents build, each in its own write lane, enforced by hooks: the
`test-engineer` writes only tests, the `software-engineer` only source and scripts. You
write neither lane; a mutation you apply and restore (`mutation-spot-check`) is a check,
not a write. You keep what neither may write (docs, configuration, agent and skill
files, the guard and gate scripts) and build those yourself with `tdd-red-green`; the
test engineer still writes their tests. Do not stop to ask; stop only for an escalation.

Per task group, in order:

1. **Guard everything the next maker must not touch**: every file outside its own lane,
   including configuration, docs and the guard and gate scripts (profile: Paths). For the
   test engineer that is everything except the tests; for the software engineer,
   everything except the source and scripts, plus the guard and gate scripts. List them
   once into `<scratchpad>/<group>-<maker>.list` with
   `git ls-files -coz --exclude-standard -- . ':!<lane>'...` (appending
   `git ls-files -coz -- <guard and gate scripts>` for the software engineer), then
   fingerprint with `xargs -0 sha256sum < <list> | sha256sum` and snapshot with
   `tar --null -T <list> -cf <scratchpad>/<group>-<maker>.tar`. To check the fingerprint
   after the run, list the same set again into a fresh file and hash that the same way:
   rehashing the saved list would miss a file the run created.
2. **Red.** Start the `test-engineer` with the change name, the task group and the paths
   of the proposal, delta specs, tasks and design. It returns test ids with the failure
   each expects. Check the fingerprint. Then run those ids yourself and compare each
   failure with the stated reason: a test that passes, or fails for another reason, goes
   back with the output. Two kinds pass on the current code by design: a boundary guard,
   and a test that closes a coverage gap or fixes a weak test. For the second kind, red
   means it fails under a mutation of the line it covers, which you run
   (`mutation-spot-check`). Do not go on until every test is red for the right reason or
   accepted as one of these.
3. **Green.** Guard again (step 1), then start the `software-engineer` with the change
   name, the task group, the red test ids with their failures, and the paths of the
   proposal, delta specs, design and tasks. Check the fingerprint when it returns, then
   run every gate yourself (profile: Gates).
4. **A changed fingerprint voids the run.** Restore those paths from the snapshot taken
   before that run (delete the files in the fresh list that are not in the saved one,
   then extract the snapshot),
   check that the fingerprint matches again, and rerun the maker. Do not restore with
   `git checkout` or `git clean`: earlier task groups' work is uncommitted until CLOSE
   and would be lost.
5. **What a maker reports back.** You edit neither the test nor the code.
   - A `test-dispute`, or a red test the software engineer found not failing as stated,
     goes back to the test engineer when the test departs from its scenario (then step 2
     again), to the user when the scenario itself looks wrong, and back to the software
     engineer with your reason when the test matches its scenario.
   - A `spec-doubt` is triaged by the findings policy. While it is escalated, that
     scenario has no test and its task stays unticked.
   - Lines the software engineer reports as needing a test go to the test engineer (step
     2), then back to the software engineer.
6. **Loops.** A gate loop is one maker run ending in your check (step 2 or 3). After two
   red loops on one task group, rerun that maker one step up, as far as the roster's
   "Raised by the Lead" column allows. Still red: escalate. Start a maker one step up
   from the first run when the task group is evidently complex and the roster allows it.

After the last group: review the whole diff once with `review-checklist`, and do the
docs and configuration the change needs (`docs-sync`). Tick each task as its group
passes.

## 3. VERIFY

Run these, in parallel where they do not depend on each other:

- **Code review.** Write the diff to the session scratchpad (the redirect may ask for
  permission once):
  `git diff <base> -- . ':!openspec/changes'` for tracked files, then for each file listed by
  `git ls-files --others --exclude-standard -- . ':!openspec/changes'` append
  `git diff --no-index -- /dev/null <file>` (it exits 1 when the file is new; that is normal).
  `<base>` is the commit before the change's first commit, or `HEAD` if it has none. Start
  the `code-reviewer` agent with the change name, base, diff path, and the paths of the
  change's proposal, delta specs and tasks.
- **Architecture.** Run the architecture candidates script (profile: Scripts); if it
  prints a TRIGGER, run `/architect review <change-name>`.
- **QA.** `/qa <change-name>`.
- **UX.** When the diff touches the user-visible text paths (profile: Paths), start the
  `ux-reviewer` with the change name, the diff file written for the code review, and the
  paths of the change's proposal, delta specs and tasks.
- **Mutations.** Run each mutation the code reviewer proposed, as `mutation-spot-check`
  describes. A surviving mutation is a `test-weakness` finding confirmed.

Then triage every finding from every agent by the **findings policy**, fix the auto-fix
ones, rerun the gates, and rerun only the reviewer whose finding changed code, once. A
second round of new findings goes to G2 as it is.

### Findings format

Every reviewer reports in `findings-format`. The Lead records each finding in
`acceptance.md` with its source agent and the class below.

### Findings policy (the class is the Lead's call)

| Class | When | Action |
|---|---|---|
| auto-fix | Mechanical, reversible, inside the change's scope: a weak test, an unhandled error the spec already covers, a rule violation, readability | Fix it by lane: a test or behavior fix goes to the test engineer, then the software engineer; a pure code fix to the software engineer; docs and configuration you fix yourself. Rerun the gates, list it in G2 |
| backlog | Real but outside the scope: another module, a later stage, a nice-to-have | Add a backlog item with a trigger, list its ID in G2 |
| escalate | Needs a scenario or spec changed, contradicts an ADR or the user's stated intent, is irreversible or outward-facing, or the agents disagree on something that matters. Always: deferring a crash defect, and dismissing a finding rated blocker or major | Do not act; put it under "Decisions for you" with a recommendation |

Dismissed findings (wrong on inspection, rated minor) are listed in G2 with a one-line reason.

## 4. G2: the acceptance report

Write `openspec/changes/<change-name>/acceptance.md` (it is archived with the change and
feeds the retro), show it, and stop:

```
# Acceptance: <change-name>

## Outcome
<what the user can now do, plain words>

## Demo
<a short transcript, run against a throwaway data directory, never the real one>

## Gates
<each gate with exact counts>

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |

## Findings
<the findings format, one line each; dismissed ones with a reason>

## Decisions for you
<each with "I recommend ... because ...", or "None". Every `proposed` ADR of this change is
listed here: "accept" accepts it>

## Team cost
<output of the agent costs script (profile: Scripts) `report --change <change-name>`, after a
`harvest`, plus `report --run <this session's id>` for the Lead (a session total, not a
per-change figure; the id is the name of the newest `<session>.jsonl` in the transcript folder)>
<then `work --change <change-name>`: each agent's runs, tasks, findings and files per backlog item;
if its footer counts runs without a record, name each run (agent, missing or malformed) under
Findings as a minor process finding; a run you started without the work-record instruction is
your finding, not the agent's>

## Tier changes
<any made since the last report, with the rule that allowed it, or "None">

Reply "accept", or say what to change.
```

## 5. CLOSE (on "accept")

"Accept" counts only as the answer to an acceptance report that was shown. Then, without
a further request:

1. Set every `proposed` ADR of this change to `accepted` (file and index), and commit the
   change.
2. Archive it (the archive guidance in `openspec/config.yaml` applies).
3. Harvest with the agent costs script (profile: Scripts).
4. Commit the archive, the ledger and the work records together.

Push only when asked. Then check whether the retro is due.

## 6. LEARN: the retro

Due when 4 or more archived changes are not listed in `docs/team/.retro`.

1. Harvest with the agent costs script (profile: Scripts), then `report --since <date of last
   retro>` and `work --since <same date>`. Ledger dates are UTC days; a run is dated by
   its last response.
2. Read the `acceptance.md` of each change since the last retro. Per agent, collect: runs,
   cost, cost per run, findings accepted, dismissed, and **escaped** (a defect in its lane
   found later by QA, the user or another reviewer). From the `work` output, add per
   agent: findings raised per backlog item, and runs without a record.
3. Apply the retro rules in `docs/team/roster.md` (trial down, step up, revert). Change the
   agent frontmatter and the roster table together; `tests/unit/test_team_docs.py` checks
   they agree and that the guardrails hold. Anything outside the guardrails is escalated.
4. Note the Lead's share of the total cost; if it dominates, look at the Lead's context use
   (long sessions, re-reads) before tuning agents.
5. Append `## R-nn YYYY-MM-DD | changes: <names> | rows: <n>` to `docs/team/retro-log.md`
   with the table and the changes made, add the covered archives to `docs/team/.retro`,
   and report the tier changes in the next G2.
