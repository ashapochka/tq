# Proposal

## Why

B-143. The user wants the team skills' quality raised from outside evidence. The team has
20 skills, 5 commands and 11 agents. This change surveys best-of-breed skills in two areas
and compares them with the project's skills, commands and agents. It then proposes which
to add, modify or keep. The proposal is the user's to decide at G2; any adoption is a later
change. No skill, agent, command, code, test or spec file changes in this change.

## What Changes

- **Two research runs** of the `stack-evaluator` (opus / high), one per area, started
  together. Each returns a sourced table of candidates, not an ADR.
- **A comparison** of the candidates with the project's skills, commands and agents,
  drafted by the `drafter`.
- **A report** `research.md` in the change folder: the two candidate tables, the
  comparison, and the Lead's ranked proposal.
- **The report also published** as a private claude.ai artifact page (the user's choice),
  its link given at G2.
- **Records:** B-143 closed at CLOSE. At G2 the user picks proposals; each picked one
  becomes a new backlog item with a trigger and an estimate at CLOSE (placed by the next
  grooming). Unpicked ones are listed in the report only.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This change records a research result only. `tq`'s behavior, its specs, code and
tests are unchanged.

## Impact

- Backlog: B-143 (completed by this change)
- Records: `BACKLOG.md`, `PLAN.md`; the new `research.md` in the change folder.
- Accepted decisions it could contradict: ADR-30 (lessons live in skills; a skill edit
  gets the prompt audit; no edit happens here), ADR-17 and ADR-39 (the team core is
  generic, project facts live in the profile; proposals must respect this), ADR-34 (the
  drafter lane), and L-46 (product over harness: harness work stays within a budget;
  prefer deleting harness parts over adding).
- Other accepted decisions a skill adoption could contradict, which the proposal weighs:
  ADR-11 (project guidance split), ADR-12 (review and QA agents are advisory), ADR-15
  (team lifecycle, the two user gates), ADR-19 (maker lanes), ADR-37 (one repository map),
  ADR-38 (team core copy carries its formats and lessons).
- No code, test, spec, agent, skill, command or configuration file changes.
