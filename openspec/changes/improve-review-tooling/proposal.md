# Proposal

## Why

Two reviews in the lifecycle work, but their tooling is weak:

- **Spec review (B-11, with B-08, B-09 and B-13 merged into it).** The candidate script's
  `no-failure-scenario` heuristic flags 37 of the 68 requirements, and the reviewer dismisses
  nearly all of them. A finding the user declined is reported again at every review, because
  nothing records it. The pass bar for the calibration fixtures was never written down, and
  the calibration has run only once, when the agent was built. Reports are returned in chat
  only, so no review can be read again later.
- **Prompt audit (B-60).** It runs in almost every change (11 changes, $0.5-2.6 each, 3-21
  findings each, nearly all auto-fixed, majors in most), but as a general-purpose agent.
  Its brief is retyped from the lifecycle every time, nothing enforces that it stays
  read-only, it has no roster row or retro rules, and its checks live in no skill.
- **L-31.** The lifecycle should tell the Lead to name the relevant and irrelevant areas in
  every agent brief. That wording was left for this change.

## What Changes

- **Drop the `no-failure-scenario` heuristic (B-11).** The candidate script no longer
  prints it. Coverage gaps stay a judgment the spec reviewer makes while reading.
- **A known-and-accepted list (B-08 in B-11).** A new file,
  `openspec/spec-review-accepted.md`, holds the findings the user declined. Each entry is
  keyed by spec, requirement heading and category, and carries the quote it was about. The
  spec reviewer is given the list and does not report a matching finding. A records test
  checks that every entry still points at a real requirement whose text still holds the
  quote. A deferred finding still goes to the backlog.
- **Saved reports (B-13 in B-11).** Every spec-review report is saved as
  `docs/reviews/spec-review/<date>-<scope>.md`, with the decisions taken on it.
- **The calibration bar, and a calibration run (B-09 in B-11).** `/spec-review calibrate`
  runs the reviewer on the seeded and the clean fixture and compares the reports with a
  written key. It passes when every planted defect is named at medium or high confidence
  and the clean spec gets no finding at medium or high confidence. The lifecycle runs it
  when a change edits the spec reviewer or a skill it names. This change runs it.
- **A `prompt-auditor` agent and a `prompt-audit` skill (B-60).** A read-only agent (Read,
  Grep, Glob) on opus / high replaces the general-purpose run. It has a roster row and
  falls under the retro rules. Its checks are in the skill. The lifecycle's VERIFY brief
  shrinks to the inputs.
- **Agent briefs name the relevant and the irrelevant areas (L-31).** This goes in the
  lifecycle's "Starting agents", together with how to start an agent that was defined
  during the session.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This change edits only the team's tooling and records. `tq`'s behavior and specs
are unchanged.

## Impact

- Backlog: B-11, B-60 (completed by this change)
- Scripts (software engineer): `scripts/spec_review_candidates.py`.
- Tests (test engineer): `tests/unit/test_spec_review_candidates.py`,
  `tests/unit/test_team_docs.py`, `tests/unit/test_team_profile.py`, and a new
  `tests/unit/test_spec_review_records.py`.
- Agents, skills and commands (Lead): a new `.claude/agents/prompt-auditor.md`, a new
  `.claude/skills/prompt-audit/SKILL.md`, `.claude/agents/spec-reviewer.md`,
  `.claude/commands/spec-review.md`, `.claude/skills/change-lifecycle/SKILL.md`.
- Records and docs (Lead): a new `openspec/spec-review-accepted.md`, a new
  `docs/reviews/spec-review/` folder (the calibration key and the calibration reports),
  `docs/team/roster.md`, `docs/team/profile.md`, `docs/team/lessons.md` (L-31's applied-in,
  L-35), `STRUCTURE.md`, `BACKLOG.md`, `PLAN.md`.
- ADRs: none needed. A new core agent and skill fit ADR-17's core-and-adapter split.
  ADR-13's rule that an agent edit needs a prompt audit is kept, and the new agent is now
  what runs it. No accepted ADR is contradicted.
- No change to `src/tq/`, the specs or the user docs.
