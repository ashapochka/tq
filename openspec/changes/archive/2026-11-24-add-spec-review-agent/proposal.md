# Proposal

## Why

The specs are the contract: 4 capabilities, 38 requirements and 85 scenarios, and every test traces to them. Structure is already checked by `openspec validate --strict` and the traceability script, but quality is not. The defects we have actually met are judgment calls no script catches: scenarios that pass before the code exists (three times), overlap between `task-capture` and `due-preview`, and a `task-capture` spec that is about 60% of the corpus and mixes capture with due-time reading. A bad scenario that reaches the test-first step becomes a bad test, so review should happen before that, and again periodically across the whole corpus.

## What Changes

- Add a read-only subagent `.claude/agents/spec-reviewer.md` that reviews specs against a fixed rubric and returns findings only, never edits.
- Add a command `.claude/commands/spec-review.md` that runs the deterministic gates and a candidate script, then hands their output to the agent. Scopes: one change's delta (at propose time), or the whole corpus (periodic).
- Add `scripts/spec_review_candidates.py`: a stdlib-only script that lists mechanical candidates (negative-only THEN lines, implementation terms, requirements without a failure or boundary scenario, terminology counts, per-spec size) and reports archives since the last full review. Unit tested.
- Add a seeded-defect fixture with one planted flaw per rubric dimension, used to unit-test the script and to calibrate the agent.
- Add two lines to `CLAUDE.md` saying when to run the review.
- Out of scope: any spec change, any change to product code, running `tq`, a spec-versus-code probe (a later, separate agent), scheduled or remote runs (no remote exists), permission rules and hooks.

## Capabilities

### New Capabilities
<!-- None: tooling only. The change sets skip_specs: true. -->

### Modified Capabilities
<!-- None. -->

## Impact

- New files: `.claude/agents/spec-reviewer.md`, `.claude/commands/spec-review.md`, `scripts/spec_review_candidates.py`, `tests/unit/test_spec_review_candidates.py`, a fixture under `tests/fixtures/spec_review/`, and a one-line marker file `openspec/.spec-review`.
- Edited: `CLAUDE.md` (two lines).
- No change to `src/`, specs, dependencies, settings, or the database.
