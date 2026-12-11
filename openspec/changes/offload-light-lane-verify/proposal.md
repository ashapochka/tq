# Proposal

## Why

The light lane's VERIFY work stays with the Lead (B-178, from retro R-11). The Lead's share in
other changes has never met its 40% target, and at R-11 the light-lane fixes spent most of the
Lead's cost in VERIFY: write-qa-log-heading 104 calls, $4.61 of its $5.85 session;
settle-guard-prompt-words 78 calls, $3.79; split-lead-share-kpi 55 calls, $3.03. The ledger
shows no mutation-runner run for them: the light lane skips VERIFY's phase file, so the Lead ran
the code reviewer's mutations and the fix rounds in its own context.

## What Changes

- **One edit to the light-lane paragraph** of `.claude/skills/change-lifecycle/SKILL.md`
  (Rituals, "Light lane"), stated once (design D1 to D3):
  - the code reviewer's proposed mutations run in one mutation run as VERIFY's Mutations
    bullet in `verify.md` says (a general-purpose sonnet agent in a worktree), not in the Lead's
    context, and the test fixes are then proved in one more such run; the Lead reads that bullet
    before the run;
  - the fixes go to the maker of their lane in one run per lane, with all the findings for that
    lane in one brief (BUILD steps 1 and 4, plus step 2 for the test engineer and step 3 for a
    code maker); the Lead edits only what no maker may write (the guard scripts, docs, skills),
    as the findings policy says, through one `drafter` run for more than two such fixes.
- No evals: a small edit by `skill-authoring`; the prompt audit reads it at VERIFY.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` and its specs do not change (`skip_specs: true`).

## Impact

- Backlog: B-178
- Lead: `.claude/skills/change-lifecycle/SKILL.md` (the light-lane paragraph)
- Not changed: the product, its specs, `src/`, `scripts/`, `tests/`, `verify.md`, the gate
  command; no ADR, no new skill or agent file.

## Assumptions

The run's interview of 2026-12-11 is in the design; this change asked no question of its own.
Everything else is an assumption.

- A1 The mutation run and its steps stay as `verify.md` states them; the light-lane rule points
  to them and does not copy them.
- A2 The makers' lanes and the findings policy are unchanged; D2 applies them to the light lane.
- A3 The Lead passes G1 and G2 under the standing authorization of the run (L-73).
