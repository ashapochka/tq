# Proposal

## Why

The Lead runs every step of the workflow itself: each gate run, lane fingerprint, review diff,
cost harvest and QA runner call is one or more Lead calls, and each call re-reads the Lead's
whole context. At retro R-04 the Lead was 68% of the team's cost ($47.36 of $69.84 over four
changes), with 92 to 177 calls per change and a median call of 150,000 to 240,000 tokens; the
retro found no long session or re-read file left to cut, so the next lever is fewer Lead
calls per change. The user asked for a lightweight workflow engine that takes this burden off
the Lead (B-66): "minimalistic, preferably installed as a project dependency, easily
configured, started and controlled by you (ai)".

## What Changes

- **A technology evaluation (`/stack`)** of a local workflow engine for this repository,
  against the drivers in design D1, at two levels of automation (the user's choice at the
  PROPOSE interview):
  - **Level 1, scripted steps:** the engine runs the lifecycle's scripted steps (the gate
    command, fingerprint save and check, review diff, harvest and reports, the QA runner and
    its defect check) as named multi-step tasks with machine-readable results; the Lead
    still starts every agent and judges every result.
  - **Level 2, agents too:** the engine can also start agents headlessly and chain a phase
    (for example BUILD's red and green loop), with the Lead judging at the phase's end.
- **A proposed ADR** (ADR-23) with the options table, the recommendation, and for each level
  what it means for ADR-15 (the Lead runs each change), ADR-17 (reusable core) and ADR-19
  (maker lanes, the Lead confirms red).
- **Backlog items** for adopting the chosen level and for deciding a deferred level, each
  with a trigger and an estimate; adoption is not part of this change.

Local only: remote CI on push is out of scope (the user's choice at the PROPOSE interview).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This change records a decision only. `tq`'s behavior, its specs, code and tests are
unchanged.

## Impact

- Backlog: B-66 (completed by this change)
- Decisions: a new proposed `docs/architecture/decisions/23-workflow-engine.md` and its row in
  `docs/architecture/README.md` (`tests/unit/test_arch_docs.py` checks both). The user accepts
  it, keeps it proposed, or declines it at G2.
- Records: `BACKLOG.md` (B-66 closed, the adoption item added), `PLAN.md`.
- Accepted decisions it could contradict: ADR-01 (no runtime dependencies: an engine must be a
  development dependency or a script), ADR-15, ADR-17 and ADR-19 (level 2 moves judgment from
  the Lead). The ADR states each consequence; none is changed by this change.
- No code, test, spec, agent, skill or configuration file changes.
