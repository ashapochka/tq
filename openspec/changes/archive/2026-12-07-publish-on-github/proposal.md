# Proposal

## Why

B-113: the user asked (2026-12-02) to "rename project dir to tq and publish it on github". The
repository has no remote and its folder is still named after the OpenSpec trial
(`openspectest`). Publishing is outward-facing and cannot be taken back once pushed, so the
files and the whole history are checked first, and each step that sends something out waits for
the user's go-ahead at that time.

- The repository has no LICENSE file and `pyproject.toml` has no license field, so a public copy
  would carry no terms.
- `scripts/team/team_lib/transcripts.py` derives the Claude project folder from the repository's
  path (`~/.claude/projects/-home-asher-prj-openspectest`), which holds the session transcripts
  (the cost ledger's source) and the auto-memory. A rename that does not move that folder loses
  both.

The user's decisions at this PROPOSE (2026-12-07) are in design `## Interview`.

## What Changes

1. **A pre-publication check** (D1): the working tree and the whole history are searched for
   secrets, tracked data files and the user's own email; a clean clone of HEAD passes the full
   gate command. Findings go to `acceptance.md`.
2. **The files** (D2): a `LICENSE` (MIT); two additions to `README.md` (an install line from
   GitHub, a short "License" section); a top-level entry for `LICENSE` in `STRUCTURE.md`.
3. **The publication** (D3): `gh repo create ashapochka/tq --public` with the first push, on the
   user's go-ahead.
4. **The rename** (D4): the user renames the folder and the Claude project folder from a shell
   outside Claude Code, and reinstalls what holds the old path.
5. **The checks in the new session** (D5): the remote, the gates, the cost report's history, the
   reinstalled `tq` command and the memory index.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is a tooling and documentation change (`skip_specs: true`): `tq` and its specs do
not change.

## Impact

- Backlog: B-113. A new item, B-142 (run the gates on GitHub Actions), is added from the
  interview ("not now").
- Risks: one risk outlives the change (design `## Risks`, c); the Lead adds it to the register
  as RK-41.
- Files: `LICENSE` (new), `README.md`, `STRUCTURE.md`; `acceptance.md` (the check's findings).
- Outward: one new public repository, `ashapochka/tq`.
- The change spans two Lead sessions: G1 to the push in this one; the rename, its checks and G2
  in a new session started in `~/prj/tq`.
- Out of scope: continuous integration (B-142); rewriting history; a license field in
  `pyproject.toml`; publishing the package on PyPI.
- Not changed: the product and its specs.

## Assumptions

- `pyproject.toml` gets no license field: GitHub detects the LICENSE file and the package is not
  on PyPI.
- No new test: the existing structure map test
  (`tests/shared/unit/test_structure_map_shared.py`) fails while `LICENSE` has no entry in
  `STRUCTURE.md`; that is group 1's red.
- No QA pass: no product behavior changes (design, Test strategy).
- Nine tracked files name `/home/asher/prj/openspectest` (old spec-review reports, two archived
  acceptance reports, `records/team/test-times.csv`); they stay as they are (Interview).
