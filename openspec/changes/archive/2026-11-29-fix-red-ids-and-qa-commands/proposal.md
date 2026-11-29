# Proposal

## Why

Two small tooling gaps were found in tune-test-engineer-briefs, and the user asked for a
third fix at this change's PROPOSE.

- **B-87.** The workflow script's `red` task (ADR-23) reported `MISSING (no test ran)` for
  parametrized ids such as `test_each_problem_is_reported_alone[no heading]`, although
  pytest ran and passed them. The judge reads pytest's `-rA` summary lines with the pattern
  `OUTCOME (\S+)( - message)?`, so an id that holds a space does not fit and its line is
  skipped. Reproduced on 2026-11-29:
  `PASSED tests/unit/test_maker_commands.py::test_each_problem_is_reported_alone[no heading]`
  is printed and not read. The Lead had to check those tests by hand, which ADR-23 was meant
  to save (RK-07 is the related risk).
- **B-88.** In QA run R-21, the QA hook denied `git -C <dir> diff` and a `cd` chained with
  `&&`. The makers got a table of denied commands with replacements, tested against their
  guard (L-44). The QA engineer did not.
- **B-89.** The real-data guard asked the user again about a Lead command that did not run
  `tq`: a `python -c` check whose strings began with `tq list`. This is the third time,
  after L-20 and L-43. Each earlier fix narrowed what counts as running `tq`, and the
  questions kept coming. The user: "Can you just create a separate database solely for
  testing purposes!?" (L-45).

## What Changes

- **The red judge reads a parametrized id whole, spaces included.** An id is either a run of
  non-space characters, or one that ends in a bracketed parameter part holding spaces. The
  parameter part runs up to the first `]` followed by the end of the line or by ` - ` and the
  message. A message that holds brackets is still read as the message.
- **A table of the commands the QA hook denies,** each with a replacement the hook allows,
  in `.claude/agents/qa-engineer.md`: `git -C`, `cd ... &&`, a double-quoted `grep`, a pipe,
  `2>&1` and `sed -n`. Revised in BUILD: no row runs the product or the QA runner, since the
  agent file belongs to the team core, which may not name them (design D3). The file's
  existing text already says to run the product only through the runner.
- **The table test covers the QA engineer.** `tests/unit/test_maker_commands.py` checks the
  QA engineer's table against the QA guard (`qa-bash`), with the forms the QA table must
  show.
- **A test database for every command the guard reads as running `tq`.** The project hook
  no longer asks. It rewrites the command to start with
  `export XDG_DATA_HOME=<home>/.local/share/tq-test`, so `tq` uses its own test database,
  `~/.local/share/tq-test/tq/tq.db`, and the real one is never reached by default. The
  database stays between sessions. Claude Code applies the rewritten command through the
  normal permission flow (the hook gives no permission decision).
- **The guard asks only when a command may reach the real data anyway:** a command that
  runs `tq` and clears the environment, or mentions `XDG_DATA_HOME` other than by reading
  it or setting it to an absolute value that is not the real data home. Unsetting it, or
  setting it to the real, an empty or a relative value, all ask (corrected during apply,
  code review F-01, F-02). A broken guard still asks (it fails safe).
- **The docs and records say so:** `CLAUDE.md` (Safety), the profile (Running safely),
  `STRUCTURE.md`, L-44's adapter line (every hooked agent's table), L-45, and the new risk
  RK-09.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This change edits guard scripts, one agent file, three tests and the records. `tq`'s
behavior and specs are unchanged.

## Impact

- Backlog: B-87, B-88, B-89
- Tests (test engineer): `tests/unit/test_flow_red.py`, `tests/unit/test_maker_commands.py`,
  `tests/unit/test_claude_guard.py`, `tests/unit/test_guard_makers.py` (corrected during
  apply).
- Code (Lead: guard scripts are outside the software engineer's lane): `scripts/flow_red.py`,
  `scripts/claude_guard.py`, `scripts/guard_shell.py`, the new `scripts/guard_real_data.py`
  and `scripts/guard_makers.py`'s protected list (corrected during apply: the size limit
  split the guard, and the review widened the real-data ask, design D5).
- Decision note (Lead): ADR-12 gains a dated note on how the hook now protects the data.
- Instructions (Lead): `.claude/agents/qa-engineer.md`, `CLAUDE.md`, `docs/team/profile.md`,
  `docs/team/lessons.md` (L-44's adapter line, L-45).
- Records (Lead): `STRUCTURE.md`, `docs/architecture/risks.md` (RK-09), `BACKLOG.md`,
  `PLAN.md`, `docs/team/estimates.md`.
- Not changed: `.claude/settings.json` (the hook's command stays the same; the script
  changes its answer), the QA and maker hooks, permissions, the tiers, the specs.
- Decisions: none. ADR-12 keeps real-data safety in a project hook; how the hook protects
  the data is this change's choice, recorded in L-45 and the design.

## Assumptions

- A parametrized id whose parameter part itself holds `] - ` is not read correctly. No
  pytest id in this project does. The judge then reports the id `MISSING`, which the Lead
  sees, so it fails safe.
- The edited QA agent file takes effect from the next session (L-37). This change's own QA
  run uses the agent as loaded.
- The project hook's edited script takes effect at once, since the hook runs it afresh for
  every command.
- Exporting the test data home in a rewritten command also moves the data of the other
  programs in that command. Checked on 2026-11-29: `uv run` uses the project's environment
  and `openspec` works. Only commands the guard reads as running `tq` are rewritten.
