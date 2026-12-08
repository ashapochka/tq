---
description: Run the QA engineer: scripted scenarios for what changed, then the gaps the Lead names and a report
argument-hint: [all | since <rev> | <change-name>]
allowed-tools: Bash(uv run python scripts/qa_run.py *) Bash(git status *) Bash(git diff *) Bash(git log *) Read Grep Glob
---

Run a QA pass on `tq`. Scope: `$ARGUMENTS` (empty means the files changed since the last
commit; `all` means every scenario; `since <rev>` means what changed since that commit; any
other word is the name of a change: the QA engineer reads its proposal and specs, and the
scripted pass covers what the change touched since the commit before its first commit).

Where the project wires the phase guard (profile: Scripts), first read
`.claude/skills/change-lifecycle/agents.md` and `.claude/skills/change-lifecycle/verify.md`
in full if this session has not: the guard holds the agent start and the QA tasks until then
(change-lifecycle, Phase files).

1. Record the baseline and run the scripted pass in one call, with a new folder in the
   session scratchpad, which the task creates (ADR-23, L-42):
   - `all`: `uv run python scripts/flow.py qa-start <folder> --all`
   - `since <rev>`: `uv run python scripts/flow.py qa-start <folder> --since <rev>`
   - empty: `uv run python scripts/flow.py qa-start <folder>` (since `HEAD`)
   - a change name: `uv run python scripts/flow.py qa-start <folder> --change <name>` (since
     the commit before the change's first commit, or `HEAD` when it has none)
   It saves `git status --short -- . ':!qa'` (what is changed outside `qa/`) to the folder,
   then shows the scripted pass in full: which scenarios it selected and why, then the
   results. Keep that output for step 2.
2. Start the `qa-engineer` agent, with the run description `[<change-name>] qa` (`[adhoc]`
   without a change). Give it: the scope, the change name if there is one (its
   `openspec/changes/<name>/` or the archived folder holds the intent), the scripted pass's full output,
   the gaps to cover, each named by the Lead from the scripted pass and the change: a FAIL
   or FIXED? to pin down, and each behavior the change adds or changes that no selected
   scenario covers (a scenario to write); with none, say so, and the agent only logs the
   run and reports. Give it the instruction to cover only those gaps, with no open
   exploration, add scenarios, run by ID only the scenarios it adds, changes or must pin
   down (never the pack), log defects, append to `qa/LOG.md` and report. Do not ask for
   open exploration while the QA engineer runs on haiku: it is too slow and too loose for it
   (L-52); exploration is asked for only on a tier the roster's "Raised by the Lead" column
   allows for the QA engineer (today: opus for a pre-release audit), within its usual time
   box (`change-lifecycle`, Starting agents). Give it also the backlog line (`Backlog items this run serves: <IDs>`, see `change-lifecycle`, Starting agents; `none` without a change). Do not give it your opinions of the code or this conversation.
3. When it returns, run `uv run python scripts/flow.py qa-end <folder> --since <rev>`, with
   the revision step 1 compared with (for a change, the commit before its first commit, or
   `HEAD`; `HEAD` for an empty scope or `all`). It confirms that nothing outside `qa/` changed
   since the baseline (the agent may change only `qa/`), then runs the pack,
   `uv run python scripts/qa_run.py --pack <rev>` (every scenario outside the slow set, and the
   slow set when the changes since `<rev>` select it; ADR-28), and `--check-defects`; a failing
   scripted pass shows `FAIL` but the defect check still runs. If its baseline check fails, say what changed
   first and stop; otherwise show the summaries.
4. Show the agent's report as it is, then add a short list: defects to triage (with severity),
   and whether the archive gate (`--check-defects`) passes. Outside a change, apply nothing;
   inside one, the Lead triages by the `change-lifecycle` skill (ADR-15). Each defect is fixed
   through an OpenSpec change, starting with a failing automated test, and the QA engineer
   verifies the fix afterwards.
