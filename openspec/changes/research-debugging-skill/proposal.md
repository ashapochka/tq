# Proposal

## Why

B-153. The fast lane fixes defects and `build-and-environment` covers environment trouble,
but no team skill covers finding a code defect's root cause (reproduce, minimize, form and
test hypotheses, bisect, instrument, confirm the fix, guard with a test).
research-team-skills did not survey this task. This change surveys published skills and
practice for it, compares them with the project's files, and proposes which to add, modify
or keep. Any adoption is a later change. No skill, agent, command, code, test or spec file
changes in this change.

## What Changes

- **One research run** of the `stack-evaluator` (opus / high) on one area: skills and
  published practice for finding a code defect's root cause. It returns a sourced table of
  candidates, not an ADR.
- **A comparison** of the candidates with the project's skills, commands and agents,
  drafted by the `drafter`.
- **A report** `research.md` in the change folder: the candidate table, the comparison and
  the Lead's ranked proposal.
- **Records:** B-153 closed at CLOSE. Each add or modify entry of the proposal becomes a
  new backlog item (kind tooling, origin research-debugging-skill, trigger "a grooming
  places it") under "Not yet placed" in `PLAN.md`, placed at the grooming that follows. No
  private artifact page this time; the user can ask for one.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This change records a research result only. `tq`'s behavior, its specs, code and
tests are unchanged.

## Impact

- Backlog: B-153 (completed by this change)
- Records: `BACKLOG.md`, `PLAN.md`; the new `research.md` in the change folder.
- Accepted decisions it could contradict: ADR-30 (a skill edit gets the prompt audit; no
  edit happens here), ADR-17 and ADR-39 (the team core is generic; proposals must respect
  this), ADR-34 (the drafter lane), and L-46 (product over harness: prefer modifying over
  adding).
- No code, test, spec, agent, skill, command or configuration file changes.
