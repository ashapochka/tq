# Proposal

## Why

ADR-23 adopted level 1 of the workflow engine (one script that runs the scripted steps) and
deferred level 2: an engine that also starts the maker agents. Its comeback condition fired
at R-06: BUILD took 7.7 to 21 scripted Lead calls per task group, against level 1's floor of
four (B-73). The Lead was 70% of the team's cost at R-08 and 61% at delegate-lead-drafting;
the user set the target at most 50% of the cost (B-125). ADR-23 estimated that level 2 saves
about 4 to 6 Lead calls per change, about $0.25 to $0.6. ADR-23 also left four points open
for a later record: how harvest attributes the engine's runs, the risk of a maker running
outside the Lead's view, how the Lead's red confirmation (ADR-19) carries over, and how the
run time boxes (L-40) carry over. A spike answers them, then a decision settles them.

## What Changes

- **A spike** on a throwaway git worktree made inside the session scratchpad, with a
  throwaway data directory: up to 3 headless `claude -p` runs, each capped at
  `--max-budget-usd 1` ($3 in all), and one tiny Claude Code workflow (the user's yes at the
  interview is the explicit opt-in for that one run only). Design D1 lists the runs and what
  each measures.
- **A proposed ADR** (ADR-35), drafted by `/architect decide` from the spike's report, with an
  options table. It decides whether the team adopts level 2 and with which mechanism, or
  keeps it deferred with a new comeback condition, or declines it.
- **The spike's report**, kept in the change folder as `spike.md`.
- **Records:** B-73 closed at CLOSE. If ADR-35 adopts level 2, a new backlog item for the
  adoption change, with an estimate, and a risk register entry for a maker running outside
  the Lead's view if the architect proposes it. Building level 2, if adopted, is not part of
  this change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This change records a decision only. `tq`'s behavior, its specs, code and tests are
unchanged.

## Impact

- Backlog: B-73 (completed by this change)
- Decisions: a new proposed `docs/architecture/decisions/35-engine-level-2.md` and its row
  in `docs/architecture/README.md` (`tests/unit/test_arch_docs.py` checks both). The user
  accepts it, keeps it proposed, or declines it at G2.
- Records: `BACKLOG.md`, `PLAN.md`, and `docs/architecture/risks.md` if the architect
  proposes an entry.
- Built (corrected during apply): ADR-35 keeps level 2 deferred, so no risk register entry
  is added (RK-35 is the adoption change's); B-129 added and parked,
  the comeback; B-130 added, unplaced, the architect's F-01; a one-line pointer to ADR-35 added at the end of ADR-23's
  Consequences, in `docs/architecture/decisions/23-workflow-engine.md`.
- Accepted decisions it could contradict: ADR-19 (maker lanes and the Lead's red
  confirmation), ADR-23 (level 1 and its rule 4, "level 2 is not adopted now"), ADR-15 (the
  two user gates), ADR-34 (the drafter lane), ADR-01 (no runtime dependency: the engine is
  team tooling, not part of `tq`). The ADR states each consequence; none is changed by this
  change.
- No code, test, spec, agent, skill or configuration file changes.
