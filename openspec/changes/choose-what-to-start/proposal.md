# Proposal

## Why

The user asked on 2026-12-09 (B-173): "if I prompt like start <name of the next item> start
work on it just like now, but if I prompt simply start or start next or similar, provide me
with a multi-choice page to select, what to start next (one or more items), the items on
the page must be sorted as in plan, with the default set to the next item in the plan, and
the items must hold name, description, estimates to support my selection".

Today a bare "start" takes the plan's `next` row without showing what else waits. A run of
several changes needed its own request and interview each time, and its own entry in the
roster (L-51, L-53, L-70).

## What Changes

- **Choosing what to start** (design D1, D2): `propose.md` gets a section `## Choosing what
  to start`, before step 1. A start with no change or item named shows a numbered list (the
  plan's rows not done, then the parked items) and stops; the user replies with numbers or
  "go". `start <change-name>` and `start B-nn` keep today's behavior.
- **A chosen run** (D3): several choices start an unattended run: one interview first (every
  chosen change's PROPOSE questions, a spending cap, whether each accepted change is
  pushed), then each change in the list's order, and a last notice with each result against
  its estimate.
- **The standing authorization** (D4, D5): `docs/team/roster.md` gets a standing entry for
  every run the user chooses at a bare start; the `CLAUDE.md` adapter says the same where
  the auto-mode check reads it.
- **The skill pointers** (D6): `change-lifecycle` SKILL.md names the new section in its
  Phase files row and in its Notices bullet.
- **The lesson** (D7): `docs/team/lessons.md` gets L-73, user-correction.
- **Evals** (D8): `skill-authoring` asks evals first for a new section of rules; three
  prompts, a baseline on the old text and a run on the new, recorded in `evals.md`.
- No script, no test, no code and no spec change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` and its specs do not change (`skip_specs: true`).

## Impact

- Backlog: B-173
- Lead: `.claude/skills/change-lifecycle/propose.md`, `.claude/skills/change-lifecycle/SKILL.md`,
  `docs/team/roster.md`, `CLAUDE.md`, `docs/team/lessons.md`; `docs/architecture/risks.md`
  (RK-49, the risk of the standing run authorization, design Risks); `PLAN.md` (the
  change's row in progress).
- Not changed: the product, its specs, `src/`, `scripts/`, `tests/`, the gate command; no ADR,
  no new agent file.

## Assumptions

The interview (2026-12-09, in design "Interview") settled the form of the choice, the
parked items and the several-chosen case. The Lead took the rest from the precedents L-51,
L-53 and L-70, without asking.

- A1 A reversible escalation inside a run takes the Lead's recommendation, listed under
  `## Decisions made for you`; any other escalation stops the run.
- A2 A ritual that falls due inside a run waits until the run's last CLOSE (new backlog
  items stay under "Not yet placed"); then the due rituals run, a grooming up to its plan
  brief, where the run stops.
- A3 Items under "Not yet placed" are not offered (they are not changes yet); `start B-nn`
  still takes one.
- A4 The run's changes run in one Lead session, an exception to "Start each change in a
  fresh Lead session".
