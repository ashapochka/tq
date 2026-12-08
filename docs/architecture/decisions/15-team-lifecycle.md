# ADR-15 A Lead runs each change between two user gates, and agent tiers move by rule within guardrails
- status: accepted
- date: 2026-11-26
- origin: add-team-lifecycle

## Context

Five advisory agents exist (spec reviewer, solution architect, stack evaluator, QA
engineer and, from this change, a code reviewer), but nothing tied them into one
flow. The user was asked at every step (propose, apply, commit, archive, commit) and
for each finding. The main session carried every other role, and that load exhausted
its context in the previous change. Every agent ran on one model with no record of
cost, so there was no basis for choosing another (add-team-lifecycle proposal).

Facts that shape the decision:

- A subagent cannot start another subagent, so the role that coordinates the agents
  has to be the main session (the change's design, from the Claude Code documentation).
- Claude Code keeps each run's token usage in transcript files outside the
  repository. The format is internal, not a documented interface, and old transcripts
  are deleted.
- The first harvest (18 ledger rows, runs dated 2026-11-24 to 2026-11-26) came to
  66.53 USD at API list prices: 58.23 (87.5%) for the main session, 2.35 (3.5%) for
  the four project agents then in use, and 5.95 for agents that are not the
  project's (general-purpose, claude-code-guide).

This record extends ADR-12 and ADR-13. What they protect stands: an agent reports and
never edits what it judges, QA is black-box, and decisions are the user's. Two
sentences of practice change, and are changed here on purpose: who may act on a
finding without asking (ADR-12: "their findings are proposals only") and when a
decision record may be written (ADR-13: "the main session writes files after the user
decides").

## Decision

**Lifecycle.** The Lead, which is the main session, runs every change through the
phases of the `change-lifecycle` skill. The user is asked at two gates:

- G1, approve the proposal: one decision brief with what changes in plain words, the
  scenarios, each open question with a recommendation, and any decision record the
  change drafts.
- G2, accept the result: one acceptance report, saved as `acceptance.md` in the
  change folder and archived with it.

Between the gates the Lead does not ask. It stops at once only for an escalation that
blocks the work: the contract looks wrong, a forbidden import is needed, or an
accepted decision would be contradicted. Those stop-and-raise rules (`CLAUDE.md`,
`.claude/rules/architecture.md`) are unchanged. Before G2 every change's diff is read
by a read-only code reviewer, beside QA and, when the structural trigger fires, the
architect. A defect fix that adds or changes no scenario skips G1; it is still an
OpenSpec change that starts with a failing test (ADR-05) and ends at G2. The
lifecycle is a procedure, not enforced by hooks; the acceptance report is its
evidence.

**Findings.** Agents still only propose. The Lead sorts every finding into one class:

- auto-fix: mechanical, reversible and inside the change's scope. The Lead fixes it
  inside the change, test first when it is behavior, reruns the gates and lists it
  at G2.
- backlog: real but outside the scope. It becomes a `BACKLOG.md` item with a trigger.
- escalate: it needs a scenario or spec changed, contradicts a decision or the
  user's stated intent, is irreversible or outward-facing, or the agents disagree.
  The Lead does not act and puts it to the user with a recommendation.

Two cases always escalate: deferring a crash defect (that lifts the archive block of
ADR-12), and dismissing a finding its agent rated blocker or major. Every other
dismissal is listed at G2 with its reason.

**Decision records.** A record drafted inside a change is written as `proposed`, is
named in the gate document the user answers, and becomes `accepted` only by that
answer.

**Tiers.** Each agent has a default model and effort in its frontmatter.
`docs/team/roster.md` holds the same table, and a test keeps the two equal. This
record does not hold the table, because the table changes by the rules below without
a new record. Tier order is the order of list price (haiku, sonnet, opus, fable),
used as a stand-in for capability. Guardrails:

- A checker (an agent that judges work) never defaults to a tier below a maker (one
  that produces it). Until maker agents exist the maker is the Lead, whose model the
  user sets for each session, so the test has nothing to check; a move that would put
  a checker below the tier the roster names for the Lead is escalated.
- No agent defaults to fable, the most expensive tier (twice opus at list price). It
  is a per-spawn raise for the cases the roster names.
- A move made by rule changes effort before the model, up or down.
- Anything outside these guardrails is the user's decision.

**Cost.** `scripts/agent_costs.py` reads the run transcripts, prices every response
from `docs/team/prices.json` (list prices with their source and date) and merges one
row per run and model into `docs/team/agent-runs.csv`. The ledger is harvested at
every G2 and at close, because the transcripts expire. The figures are API list-price
equivalents: they compare roles and are not a bill.

**Retro.** After every fourth change archived under this lifecycle, the Lead reads
the ledger and the acceptance reports and moves tiers by rule:

- down one step, on trial for two changes, when the agent ran in at least two changes
  of the window, had at least one accepted finding, every accepted finding was rated
  minor, and nothing escaped it;
- up one step when a blocker or major defect in its lane escaped it, found later by
  QA, the user or another reviewer;
- a trial is reverted when an escape is attributed to it.

A window with no evidence moves nothing. The rules read the acceptance reports, not
the ledger: cost shows where a move is worth making, never that it is safe. Moves
inside the guardrails are made and reported at the next G2.

**Standing authorizations**, approved by the user on 2026-11-26 as
`docs/team/roster.md` records: after the user answers "accept" to an acceptance
report that was shown, commit, archive and commit; fix auto-fix findings without
asking; change the `model` and `effort` of agents inside the guardrails by the retro
rules. Push stays on request. They are instructions to the Lead and change no
setting, hook or permission. The guardrails and the authorizations change only by a
record that supersedes this one.

## Options considered

| Option | Why not |
|---|---|
| Keep the current flow: the user asked at each step and for each finding, every agent on one model, no cost record | The user is pulled into every step, and there is no basis for choosing a cheaper model (proposal) |
| One command per phase | More entry points for the user to remember (design) |
| Hooks that force the sequence | Brittle, and a settings change (design) |
| The built-in `/code-review` skill as the code reviewer | Generic, its output is not in the shared findings format, and its model is not pinned (design) |
| A code reviewer with Bash | Widens a read-only checker to writes through the shell; a diff file is enough (design) |
| Cost from the run completion notices | Background runs only, with no model or cache split (design) |
| Cost from the `/cost` command | The session only, with no split by agent (design) |
| An external usage tool such as `ccusage` | A dependency; the tooling stays standard-library only (design) |
| Put the Lead in the tested checker-above-maker guardrail | The Lead's model is the user's setting for each session: one Lead session in the ledger ran 662 responses on sonnet at medium effort and 28 on opus at high, so a file cannot state it; handled by escalation instead |
| Supersede ADR-12 and ADR-13 with rewritten records | What they protect stands; the two sentences that change are named in the Context |

## Consequences

- The commands that still said "Apply nothing" (`/qa`, `/spec-review`, `/architect`)
  and the rule "Only the main session writes these files, after the user decides"
  (`.claude/rules/adr.md`) are reworded to this record in the same change; otherwise
  the Lead holds two instructions that contradict each other.
- Until maker agents exist, the Lead builds, sorts the findings about its own work
  and runs the retro that counts them. The user's reading of G2 (every auto-fix,
  every dismissal with its reason, every tier change) is the only independent check,
  and mistakes surface there, later than when each step was asked.
- This decision does not lighten the Lead: it adds triage, the report, the harvest
  and the retro. With the main session at 87.5% of the measured cost and the project
  agents at 3.5%, tier moves tune the small part, so the retro looks at the Lead's
  context use first.
- The first tier move, the QA engineer from opus to sonnet / high on 2026-11-26, was
  approved with the proposal and is not a product of the rules: QA had one ledger row
  (0.16 USD), the model moved before effort, and it puts a checker below the Lead's
  opus. It runs as a trial under the revert rule. Nothing checks after QA, so an
  escape from it is found by the user.
- The cost figures rest on an internal file format. If it changes, the harvest
  reports skipped lines or no runs and the ledger keeps what it has; the tier rules
  keep working because they read the acceptance reports.
- G2 leaves a file in the repository; G1 happens in chat and leaves none. A test
  checks that every change archived under the lifecycle has an `acceptance.md` with
  its sections.
- A tier move edits only the `model` and `effort` lines of an agent file and needs no
  prompt audit; any other edit to an agent definition still does (ADR-13).
- The maker rules (the tested checker-above-maker guardrail, and a builder rerun one
  step up after two red gate loops) take effect when maker agents arrive (Stage 3).
- **2026-12-08 (split-change-lifecycle, ADR-42):** "the lifecycle is a procedure, not
  enforced by hooks" no longer holds whole: in the Lead's session the phase guard holds a
  phase's guarded steps until its phase file is read, and BUILD's makers, G2 and CLOSE
  until their gates pass. The acceptance report is still the lifecycle's evidence.
