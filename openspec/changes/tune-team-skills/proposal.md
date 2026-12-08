# Proposal

## Why

The research-team-skills change (2026-12-07) ranked outside skill practices against the
team's skills, and the user chose three small gaps at its G2. First, the project's rules say
which outside inputs a test pins but not that a test goes through the public interface and
never replaces the code's own internals (rank 5, Matt Pocock's tdd skill, MIT; B-150).
Second, every listed skill costs context on every turn (Claude Code skills docs), and the
retro's step 5 counts lines but no record shows which skills go unused (rank 6; B-151).
Third, the exploratory-testing skill lacks the SFDPOT heuristic (rank 7, testland's
exploratory-testing, MIT; B-152).

## What Changes

- **A test's boundary** (design D1): `tdd-red-green`, Rules, gets a bullet after the
  hermetic-test bullet: a test goes through the public interface and patches only what lies
  outside the unit under test.
- **Skill cost at the retro** (D2): `team-retro` step 5 asks the user to run `/skill-doctor`
  and records each skill's context cost and the skills no run invoked, as evidence for
  pruning.
- **SFDPOT** (D3): `exploratory-testing`, "Heuristics for corner cases", gets a last bullet,
  with the cheapest tier limited to the gaps the brief names (L-52).
- No script, no test, no code and no spec change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` and its specs do not change (`skip_specs: true`).

## Impact

- Backlog: B-150, B-151, B-152
- Lead: `.claude/skills/tdd-red-green/SKILL.md`, `.claude/skills/team-retro/SKILL.md`,
  `.claude/skills/exploratory-testing/SKILL.md`.
- Not changed: the product, its specs, `src/`, `scripts/`, `tests/`, the gate command; no ADR,
  no new agent file.

## Assumptions

The unattended run (2026-12-08, L-70) asked no question for this change. Everything else is
an assumption.

- A1 The Lead passes G1 and G2 under L-70 (unattended run).
- A2 Three small edits to skill text need no evals (`skill-authoring`, Which files this
  covers).
