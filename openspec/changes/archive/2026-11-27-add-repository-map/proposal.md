# Proposal

## Why

Where things live is spread over several places:
- `README.md` describes only the package tree of `src/tq`;
- `docs/team/profile.md` lists only the paths the agents need;
- `CLAUDE.md` and `.claude/rules/` add a few more;
- the folders themselves are the rest.

A new session, a person or an agent has to search to learn where a kind of record is kept and which file is its source of truth. The user asked for this before a session restart, so the knowledge of the current structure is written down and kept complete (B-33).

## What Changes

- **New `STRUCTURE.md` in the repository root.**
  - It describes every tracked top-level folder and file, and every entry one level down in the container folders (`.claude/`, `docs/`, `openspec/`, `qa/`, `scripts/`, `src/`, `tests/`).
  - It also covers each kind of record: specs, changes and archives, decisions, backlog, QA scenarios and defects, the cost ledger, the retro log, agents, skills, commands, rules, scripts and tests.
  - For each, it says what it holds and which file is the source of truth.
- **A new unit test keeps the map complete and true.** It fails when a tracked entry at those levels is not described, or when the map names a path that does not exist.
- **Pointers.** `CLAUDE.md`, `README.md` and `docs/team/profile.md` point at the map instead of repeating it. The profile keeps the paths the agents need, because they are facts the team reads.
- Nothing in `tq` changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is documentation and tooling, so the change sets `skip_specs: true`.

## Impact

- New files: `STRUCTURE.md` and `tests/unit/test_structure_map.py`. Small pointer lines in `CLAUDE.md`, `README.md` and `docs/team/profile.md`.
- Backlog:
  - completes B-33;
  - B-36 (every outstanding defect names its backlog item) has B-33 as a trigger, but stays its own change;
  - B-30 (per-agent work records) follows.
- No decision outlives this change beyond B-33 itself, so there is no ADR.
- This is the first change built with the builder agents (ADR-19):
  - the test engineer writes the test;
  - `STRUCTURE.md` and the pointers are docs, outside both lanes, so the Lead writes them;
  - the fingerprints, the red check and the gates follow the BUILD loop.
