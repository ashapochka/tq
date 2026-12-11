# Proposal

## Why

Retro R-12's performance review (2026-12-11) found gaps in how the team's own instructions
guide its agents, and the user accepted the fixes at the grooming. The test engineer wrote
tests that could not fail (3 major and 4 minor test-weakness findings in 4 of 10 changes;
B-200). The devops engineer lost calls to denied command forms, and its step 1 says to
confirm red where `tdd-red-green` gives that to the Lead; the 200-line module limit is
written where no maker reads it (B-201). The QA engineer edited a failing scenario blind and
pinned a refusal message that was untrue for its input (B-202). The code reviewer skipped the
profile read and found a weak assertion only by a dedicated audit (B-203). The spec reviewer,
the UX reviewer, the prompt auditor and the drafter each have one gap with one case behind it
(B-204). The Lead's own lines leave out the reason for the file-tool rule, a class for each
process finding, the timer's size, and the small acceptance report (B-205). A G1 notice sent
in a picked run held BUILD until the user's "apply" (B-212).

## What Changes

- **Test engineer** (design D1): step 2 asks for `rules out <wrong result>` per test (the
  two kinds that pass by design stay as they are); the Tests report line, the Doubts bullet and
  a `Not run` line follow.
- **Devops engineer and profile** (D2): denied forms in the table, a rule to rerun truncated
  output narrowed and never search outside the repository, step 1 made to agree with
  `tdd-red-green`, and the 200-line module limit in the profile.
- **QA engineer** (D3): read a failing new scenario back before editing it; read a pinned
  message against its input.
- **Code reviewer and `review-checklist`** (D4): the profile read states its purpose and when
  to skip it; a Tests question on assertions that tell neighbours apart.
- **Spec reviewer, `cli-ux-heuristics`, `prompt-audit`, drafter** (D5 to D8): the delta
  reading as a sequence; a message is true for every input that reaches it; the audit reads
  the guard that enforces a step the change moves; the drafter's search tools and record
  reads.
- **The Lead's lines** (D9 to D12): the reason for the file-tool rule and queued edits as
  old/new pairs; a class for every process finding and the small acceptance report; the timer
  as the role's box, stopped with TaskStop; test-weakness findings counted against the maker
  at the retro's gathering.
- **Picked run** (D13): `propose.md` step 7, no G1 notice in a picked run.
- Parts of R-12's proposals that the accepted `rtk` prefix made untrue are left out (design,
  Context).
- No script, no test, no code and no spec change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` and its specs do not change (`skip_specs: true`).

## Impact

- Backlog: B-200, B-201, B-202, B-203, B-204, B-205, B-212
- Kind: team.
- Lead: `.claude/agents/` (test-engineer, devops-engineer, qa-engineer, code-reviewer,
  spec-reviewer, drafter), `.claude/skills/` (review-checklist, cli-ux-heuristics,
  prompt-audit, change-lifecycle (`SKILL.md`, `accept.md`, `agents.md`, `propose.md`),
  team-retro) and `docs/team/profile.md`.
- Not changed: the product, its specs, `src/`, `scripts/`, `tests/`, the gate command, the
  guards; no ADR, no new agent file.

## Assumptions

The run the user chose on 2026-12-11 asked no question for this change. Everything else is
an assumption.

- A1 The Lead passes G1 and G2 under L-73 (a picked run).
- A2 These edits to agent and skill text are a few rules or steps each and need no evals
  (`skill-authoring`, Which files this covers).
