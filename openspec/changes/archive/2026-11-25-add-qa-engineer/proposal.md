# Proposal

## Why

All our tests were written by the same side that wrote the code, from the same specs, so they check what we expected. A black-box pass on the installed `tq` in a sandbox found five defects in minutes that no test or spec covers: a huge task ID, more than about 32000 IDs, a read-only data directory and a corrupt database file each end in a Python traceback, and `tq list | head -0` leaves a `BrokenPipeError` and exit status 120. There is also no standing place to record corner-case scenarios, no routine for re-testing after a feature, fix or refactoring, and no explicit defect tracking. Real-database safety is also only advisory (`CLAUDE.md`), and a QA engineer who runs commands raises the stakes.

## What Changes

- A **QA engineer**: a project subagent (`.claude/agents/qa-engineer.md`) and a command `/qa [change-name | all]`. It tests the installed `tq` as a user would, from the README and specs, without reading `src/`. It keeps a scenario log, adds scenarios for new features, runs the ones that cover what was touched, tracks defects, and reports to the main session. It reports; it does not fix.
- A **`qa/` folder** the agent may write to (and nothing else):
  - `qa/scenarios/*.md`: executable transcripts (`$ tq add ...`, expected output, wildcards such as `<TIME>`), each with an ID, area tags and an origin;
  - `qa/charters.md`: exploration missions and a checklist of corner-case classes (input, IDs, state combinations, storage, interruption, concurrency, environment, output);
  - `qa/areas.json`: which source paths and spec capabilities belong to which areas;
  - `qa/DEFECTS.md`: the defect log (`D-nn`: severity, exact repro, expected and actual, status, fix, regression scenario);
  - `qa/LOG.md`: an append-only run log (date, commit, trigger, what ran, results).
- Scripts: `scripts/qa_run.py` runs scenarios in a fresh sandbox per scenario against a throwaway install of the command (never your data directory), selects the scenarios for a change from the git diff and `areas.json`, and can check open defects. `scripts/claude_guard.py` is the hook logic.
- **Real-database protection** (this is the safety half of backlog item B-04): the first project `.claude/settings.json`, with a `PreToolUse` hook for Bash that makes Claude Code **ask you first** whenever a command would run `tq` against your real data directory. Inside the QA agent, stricter hooks apply: Bash only for the QA scripts and read-only `git` commands, and Write/Edit only under `qa/`.
- **Routine**: `CLAUDE.md` says to run `/qa` after each feature, defect fix or refactoring and before archive; `openspec/config.yaml` adds a QA step to the tasks rule and the archive guidance; an open crash-severity defect blocks archive unless it is deferred to a backlog item.
- **Tests** for the transcript parser and matcher, the sandbox, the selection logic, the guard decisions, and the defect and area file formats. The size test is extended to `scripts/`.
- The agent's **first run** writes the initial scenario pack and logs the five defects above as D-01 to D-05. Fixing them is a separate change (backlog B-18).
- Out of scope: fixing any defect found, controlling the clock of the real binary (not possible: no `faketime`, and `tq` has no clock option), a CI setup, a formatter hook (B-04 keeps that part).

## Capabilities

### New Capabilities
<!-- None: tooling and process only. The change sets skip_specs: true. -->

### Modified Capabilities
<!-- None. -->

## Impact

- New: `.claude/agents/qa-engineer.md`, `.claude/commands/qa.md`, `.claude/settings.json`, `qa/` (scenarios, charters, areas, defects, log), `scripts/qa_run.py`, `scripts/claude_guard.py` and the modules they need, unit tests under `tests/unit/`.
- Edited: `CLAUDE.md` (a bullet), `openspec/config.yaml` (tasks rule, archive guidance), `.gitignore` (`qa/scratch/`), `BACKLOG.md` (B-04 narrowed to the formatter hook; B-18 already added), the size test (covers `scripts/`).
- Settings: this change creates `.claude/settings.json` with one hook, because you asked for the protection to be built together with the QA role.
- No product code, no specs, no dependencies, no database change.
