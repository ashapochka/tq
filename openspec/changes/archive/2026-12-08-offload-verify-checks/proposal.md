# Proposal

## Why

The Lead's share of the cost was 68% in retro R-10's window (target: at most 50%), and VERIFY
held about 36% of the Lead's cost, its largest phase. Each Lead call re-reads a context of
about 200,000 tokens on opus. Two VERIFY chores run on that context: the Lead applies the
code reviewer's mutations itself, one at a time (check-skill-standard took four rounds), and
it writes the fixes for review and prompt-audit findings on skill text, since no maker's lane
includes skills. A sonnet run in an isolated worktree can run a mutation and report whether a
test caught it; the drafter can return a finding's fix as text for the Lead to apply
(B-161).

## What Changes

- **The mutation run** (design D1): VERIFY starts one background run of a general-purpose
  agent on sonnet in an isolated worktree for all of a round's mutations, and the Lead
  triages its report instead of applying the mutations.
- **Fix drafts of skill text** (D2): when a round has more than two findings on files only the
  Lead may edit, one `drafter` run returns the old and new text of each, and the Lead checks
  and applies them.
- **Skill edits** (the Lead's lane, D3): `verify.md` (Mutations bullet, triage paragraph,
  second-round sentence) and `mutation-spot-check` ("Running one"), and `agents.md` only if it
  must name the run's model.
- No script, no test and no phase-guard change (D4).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` and its specs do not change (`skip_specs: true`).

## Impact

- Backlog: B-161
- Lead: `.claude/skills/change-lifecycle/verify.md`,
  `.claude/skills/mutation-spot-check/SKILL.md`, and `.claude/skills/change-lifecycle/agents.md`
  only if needed.
- Follow-up: B-163 assesses the mutation runs at retro R-11 (a dedicated agent or a cheaper
  model).
- Not changed: the product, its specs, `src/`, `scripts/`, `tests/`, the gate command; no ADR,
  no new agent file.

## Assumptions

The interview of 2026-12-08 (before the unattended run, L-70) is in the design. Everything
else is an assumption.

- A1 One run serves all of a round's mutations together, not one run per mutation: the setup
  (worktree copy, `uv sync`, baseline) is paid once.
- A2 The threshold of "more than two" findings for a drafter run is the Lead's choice: a
  drafter brief costs about as much as one or two fixes.
- A3 The Lead passes G1 and G2 under L-70 (unattended run).
