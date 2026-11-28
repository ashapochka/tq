# Proposal

## Why

The Lead is 68% of the team's cost (retro R-04), and 25 to 56 of its 92 to 177 calls per
change only run a repository script or a test: fingerprints, red runs, gate runs, review
diffs, the QA runner, the cost reports. Each call re-reads the Lead's whole context. ADR-23
(accepted at the G2 of choose-workflow-engine) chooses one standard-library script that
runs these steps as named sequences, so that one call does what several do today. B-72
adopts it.

## What Changes

- **A workflow script, `scripts/flow.py`**, with two helper modules, runs seven named tasks.
  Each task is a short sequence of the existing scripts and commands, run unchanged:
  - `red`: after the test engineer's run;
  - `green`: after the software engineer's run;
  - `verify`: the VERIFY preparation;
  - `fixes`: after review fixes that changed code;
  - `qa-start` and `qa-end`: around the QA engineer's run;
  - `report`: the G2 figures.

  It prints one line per step and a total, and writes each step's full output to a log. It
  stops at the first step whose result is not the expected one.
- **The red step expects failure.** It passes only when every red test fails (or, for a test
  named as passing by design, passes). It prints each test's id and failure line, so the
  Lead still compares each failure with its stated reason (ADR-19).
- **The script becomes a guard script.** Its three files join the protected list, so no maker
  can edit the sequences that check the makers' lanes. The software engineer writes it
  first, while it is still in its lane; the Lead protects it in the next task group (the
  user's choice at the PROPOSE interview).
- **The lifecycle requires the tasks** (the user's choice). These name the tasks in place of
  the separate commands:
  - BUILD, VERIFY and G2 in `change-lifecycle`;
  - the QA command;
  - the profile's Scripts.

  The separate commands stay in the profile for a restore or a rerun.
- **The makers may search (added during BUILD, the user's request, L-41).** A new guard
  script, `scripts/guard_search.py`, lets the test and software engineers run one read-only
  search command (`grep`, `find` without actions, `ls`, `cat`, `head`, `tail` without `-f`,
  `wc`). This Claude Code version has no Grep or Glob tool, and the maker guard refused
  every search. ADR-19 gains a dated amendment.
- **A baseline for the measure.** B-73's trigger and the next retro compare against it:
  the Lead's scripted calls per change, and per task group, in the four changes of R-04.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This change edits only the team's tooling and records. `tq`'s behavior and specs are
unchanged.

## Impact

- Backlog: B-72 (completed by this change)
- Scripts (software engineer, then protected): `scripts/flow.py`, `scripts/flow_steps.py`,
  `scripts/flow_red.py`.
- Tests (test engineer): `tests/unit/test_flow.py`, `tests/unit/test_flow_red.py`,
  `tests/unit/test_guard_makers.py` (the new files are protected; the search rows), `tests/unit/test_guard_search.py`.
- Guard (Lead): `scripts/guard_makers.py` (`PROTECTED_SCRIPTS`, the search check and reasons), the new `scripts/guard_search.py`, and ADR-19's amendment.
- Docs and instructions (Lead):
  - `docs/team/profile.md` (the guard list and Scripts);
  - `.claude/skills/change-lifecycle/SKILL.md`;
  - `.claude/commands/qa.md`;
  - `STRUCTURE.md`;
  - `docs/team/lessons.md` (a new practice, on trial);
  - `docs/architecture/risks.md` (a new entry);
  - `BACKLOG.md` and `PLAN.md`.
- Decisions: ADR-23 is applied; no new ADR. Under ADR-17 the script is adapter, and the core
  skill names its tasks only through the profile.
- Not changed: settings and permissions, including the QA command's `allowed-tools` line
  (CLAUDE.md: only on the user's request).
