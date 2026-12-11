# Proposal

## Why

No team file gives a method for finding a defect's cause when it is not plain (the research of
2026-12-08, `research-debugging-skill`, Comparison: ideas 3, 5, 6 and 8 are nowhere, and idea 2's
no-fix-before-cause half is missing). A maker who meets a test that fails one run in four, a
regression of unknown cause or a fix that does not turn the test green has no steps to follow,
and tends to try fixes one after another. `exploratory-testing`'s "Reproduce minimally" shrinks a
repro by hand and says nothing of how to report a repro that fails in only some runs (B-167,
which merged B-168).

## What Changes

- **A section in `tdd-red-green`** (design D1): "When the cause is not plain", between "Rules"
  and "Who does which step", about 40 lines: a reliable red first, or stop and report, with
  halving the tests for a polluting test; `git bisect run` for a regression; 3 to 5 hypotheses
  that can be proved false, each probe tied to a prediction, one change at a time; no fix
  before a probe confirms the cause, and tagged probes removed; the original reproduction run
  again after the fix and the confirmed cause in the report and the commit message; stop and
  report after 3 failed fixes. "Who does which step" says that the Lead runs the steps a
  maker's tools do not allow.
- **Two additions to `exploratory-testing`** (D2), section "Reproduce minimally": shrink a repro
  by halves (smaller pieces when neither half fails alone), and report a repro that fails in
  only some runs with how often it failed in how many runs, written in its repro; a half of
  such a repro counts as passing only after enough runs for its rate.
- **Evals first** for the new section (D3), recorded in `evals.md` of this change.
- No whole debugging skill (D4).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` and its specs do not change (`skip_specs: true`).

## Impact

- Backlog: B-167 (merged B-168)
- Lead: `.claude/skills/tdd-red-green/SKILL.md`, `.claude/skills/exploratory-testing/SKILL.md`
- New in the change folder: `evals.md`
- Not changed: the product, its specs, `src/`, `scripts/`, `tests/`, the gate command; no ADR,
  no new skill or agent file.

## Assumptions

The run's interview of 2026-12-11 is in the design; this change asked no question of its own.
Everything else is an assumption.

- A1 The ideas come from Pocock's `diagnosing-bugs`, superpowers' `systematic-debugging` (both
  MIT) and Zeller's delta debugging; the text is paraphrased, with no project facts in it
  (`skill-authoring`).
- A2 The makers load `tdd-red-green` and the QA engineer loads `exploratory-testing`, so no
  loader changes.
- A3 The Lead passes G1 and G2 under the standing authorization of the run (L-73).
