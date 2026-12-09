# Proposal

## Why

The user asked, on 2026-12-08 (B-164), for better interviews. First, a question about a
backlog item, risk, decision record or finding should brief them in on its subject, so an
answer does not rest on their memory. Second, an option should come with a quick example of
the input, the output or how it would work. Third, when an answer opens a branch, the Lead
should ask a follow-up round, as in a decision tree. Fourth, the question tool shows each
option's description dim, and the user has an eye condition that makes dim text hard to
read: the team cannot set that colour, so what decides must sit in the text that shows in
full colour (the question and the option labels). Today `change-lifecycle` asks for short
rounds and a recommendation, and no more.

## What Changes

- **A rule for asking the user** (design D1): `change-lifecycle` SKILL.md, "Starting a
  change", gets a last bullet, "Asking the user" (L-71): a one-line subject first, what
  decides in the question and the labels, an example with each option in the question text,
  plain chat questions when an option needs more, and a follow-up round when an answer opens
  a branch.
- **The PROPOSE interview** (D2): `propose.md` step 2 points at the rule and asks the
  follow-up round on a branch.
- **The briefs** (D3, D4, D5): the G1 brief's Open questions, the G2 report's Decisions for
  you and the grooming plan brief's Questions each open with the question's subject in one
  line, and point at the rule.
- **Adoption** (D6): `team-adoption`'s one short round of questions is written as the rule
  says.
- **The lesson** (D7): `docs/team/lessons.md` gets L-71, user-correction.
- No script, no test, no code and no spec change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` and its specs do not change (`skip_specs: true`).

## Impact

- Backlog: B-164
- Lead: `.claude/skills/change-lifecycle/SKILL.md`, `.claude/skills/change-lifecycle/propose.md`,
  `.claude/skills/change-lifecycle/accept.md`, `.claude/skills/change-lifecycle/groom.md`,
  `.claude/skills/team-adoption/SKILL.md`, `docs/team/lessons.md`.
- Not changed: the product, its specs, `src/`, `scripts/`, `tests/`, the gate command; no ADR,
  no new agent file.

## Assumptions

The interview (one round on 2026-12-09, in design "Interview") settled the readability and the
place of examples. Everything else is an assumption.

- A1 The edits are small edits under `skill-authoring` (one or a few rules in existing
  sections), so they need no evals (Which files this covers).
- A2 The question tool's colours cannot be set by the team. A Claude Code theme is the
  user's own choice, and the team does not suggest one (the user did not pick that option).
- A3 The rule binds the Lead's questions only; agents do not ask the user.
