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

**Fast lane:** a defect fix under an existing spec (no scenario changes) skips G1: write a
failing test, fix, verify, G2.

## Starting agents

- Name every run `[<change-name>] <role>` in the Agent tool's description; `[adhoc] <role>`
  outside a change. The cost ledger attributes runs by this prefix.
- Use the agent's default model and effort (its frontmatter, equal to the roster). Raise per
  spawn only as the roster's "Raised by the Lead" column says, effort before model.
- Give an agent the inputs its command names, never your opinion of the work: a reviewer
  handed a conclusion tends to confirm it.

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

Work through the tasks test-first (`tdd-red-green`), as the project instructions and the
OpenSpec configuration require. Run every gate (profile: Gates). Loop until green, then
review your own diff once with `review-checklist` and check what the change must update
besides code (`docs-sync`). Do not stop to ask; stop
only for an escalation (below).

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
| auto-fix | Mechanical, reversible, inside the change's scope: a weak test, an unhandled error the spec already covers, a rule violation, readability | Fix it (test first when it is behavior), rerun the gates, list it in G2 |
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
<output of `uv run python scripts/agent_costs.py report --change <change-name>`, after a
harvest, plus `report --run <this session's id>` for the Lead (a session total, not a
per-change figure; the id is the name of the newest `<session>.jsonl` in the transcript folder)>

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
3. `uv run python scripts/agent_costs.py harvest`.
4. Commit the archive and the ledger together.

Push only when asked. Then check whether the retro is due.

## 6. LEARN: the retro

Due when 4 or more archived changes are not listed in `docs/team/.retro`.

1. `uv run python scripts/agent_costs.py harvest`, then `report --since <date of last
   retro>`. Ledger dates are UTC days; a run is dated by its last response.
2. Read the `acceptance.md` of each change since the last retro. Per agent, collect: runs,
   cost, cost per run, findings accepted, dismissed, and **escaped** (a defect in its lane
   found later by QA, the user or another reviewer).
3. Apply the retro rules in `docs/team/roster.md` (trial down, step up, revert). Change the
   agent frontmatter and the roster table together; `tests/unit/test_team_docs.py` checks
   they agree and that the guardrails hold. Anything outside the guardrails is escalated.
4. Note the Lead's share of the total cost; if it dominates, look at the Lead's context use
   (long sessions, re-reads) before tuning agents.
5. Append `## R-nn YYYY-MM-DD | changes: <names> | rows: <n>` to `docs/team/retro-log.md`
   with the table and the changes made, add the covered archives to `docs/team/.retro`,
   and report the tier changes in the next G2.
