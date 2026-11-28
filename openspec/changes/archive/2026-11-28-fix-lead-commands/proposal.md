# Proposal

## Why

The Lead's own commands have a list of small faults, collected by reviews and gate runs
since speed-up-change-turnaround (B-46, with B-47, B-42, B-51 and B-14 merged into it, and
three items added at grooming and during route-external-reads-through-storage):

- The prompt audit gets the diff of the agent, skill and team-record files only, but the
  review-diff command has no path filter, so the Lead builds that diff by hand.
- The gate command decodes gate output with the locale's encoding; the fingerprint
  command hides git's own reason for a failure; the move guard's standard-library rule
  refuses any extension, which is right but unstated and untested (a mutation survived all
  340 guard tests).
- A failed write of the work records after the ledger was written leaves harvest half
  done and ends in a traceback.
- The estimates checker's date guards can be dropped without a test failing.
- The real-data guard asks the user about a command that only mentions `tq` in quoted text
  or a here-document, as when the Lead writes a file with `cat > f <<EOF`; every question
  makes the team wait (L-20). Meanwhile it lets `bash -c 'tq list'` through.
- The maker guard refuses `ruff check --fix` and `ruff format` even on a maker's own files,
  so 63 mechanical rewrites were made by hand in route-external-reads-through-storage.
- Nothing checks that `PLAN.md` names every open backlog item, which L-32 requires.

And B-36: open and fixed-but-unverified defects should never live only in `qa/DEFECTS.md`;
today the link to a backlog item is written by hand and nothing requires it.

## What Changes

- **Review diff path filter (B-46).** `review_diff.py full` and `since` take optional paths
  after `--`; the lifecycle's prompt audit uses them instead of a hand-built diff.
- **Harvest finishes or says what it left (B-42 in B-46).** A failed ledger or work-records
  write prints which file was not written and exits 3, with no traceback.
- **Gate, fingerprint and move-guard fixes (B-47 in B-46).** The gate command reads gate
  output as UTF-8 and assigns status and output on two lines; the fingerprint command
  appends git's own error text; the move guard's docstring states that a name in
  `scripts/` with any extension, or none, is refused when its stem is a standard-library
  module, and tests pin it.
- **Estimates checker test (B-51 in B-46).** A malformed Archived date gives exactly one
  problem.
- **Real-data guard reads quoted text and here-documents as data (B-46).** Single-quoted
  text and here-document bodies are data, unless that text is run: given to a shell's
  `-c`, to `eval`, to `python -c`, fed to a shell or Python as a here-document, or inside a
  command substitution. `xargs`, `timeout` and `find -exec` count as running their command.
- **Maker guard allows ruff's fixes on the maker's own files (B-46).** `uv run ruff check
  --fix` and `uv run ruff format` are allowed when every path they name is in the maker's
  lane, as for moves.
- **Plan test (B-46, L-32).** A test that `PLAN.md` names every open backlog item exactly
  once and no closed one, and that exactly one change is `next` or `in progress`.
- **Every outstanding defect names its work (B-36).** An open defect names `deferred: B-nn`
  or `fixing: <change in progress>`; a fixed defect whose change is archived (waiting for
  QA's verification) names `deferred: B-nn`; a `deferred` item must be open and mention the
  defect's ID. The Lead fills the field in at triage; `qa/README.md` says so.
- **Dropped: the backlog listing script (B-14 in B-46).** `PLAN.md` now groups every open
  item by change, and the plan test keeps it true; the user dropped the script at PROPOSE.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This change edits only the team's tooling and records; `tq`'s behavior and specs
are unchanged.

## Impact

- Backlog: B-46, B-36 (completed by this change)
- Scripts (software engineer): `scripts/review_diff.py`, `scripts/agent_costs.py`.
- Guard and gate scripts (Lead, ADR-19): `scripts/guard_shell.py`, `scripts/guard_embedded.py`
  (new, corrected during apply), `scripts/guard_makers.py`,
  `scripts/guard_moves.py`, `scripts/run_gates.py`, `scripts/lane_fingerprint.py`.
- Tests (test engineer): `tests/unit/test_review_diff.py`, `tests/unit/test_agent_costs.py`,
  `tests/unit/test_guard_makers.py`, `tests/unit/test_run_gates.py`,
  `tests/unit/test_lane_fingerprint.py`, `tests/unit/test_team_docs.py`,
  `tests/unit/test_qa_files.py`, `tests/unit/test_claude_guard.py`, `tests/unit/test_maker_lanes.py`,
  a new `tests/unit/test_plan.py` and a new `tests/unit/test_guard_embedded.py`.
- Docs (Lead): `.claude/skills/change-lifecycle/SKILL.md`, `docs/team/profile.md`,
  `qa/README.md`, `STRUCTURE.md` (the new test file), `BACKLOG.md`, `PLAN.md`.
- ADRs: none needed. ADR-19 (maker lanes) is kept: ruff writes only paths inside the
  maker's own lane, by the same rule as its moves. No accepted ADR is contradicted.
- No change to `src/tq/`, the specs or the user docs.
