---
description: Run the QA engineer: scripted scenarios for what changed, then exploration and a report
argument-hint: [all | since <rev> | <change-name>]
allowed-tools: Bash(uv run python scripts/qa_run.py *) Bash(git status *) Bash(git diff *) Bash(git log *) Read Grep Glob
---

Run a QA pass on `tq`. Scope: `$ARGUMENTS` (empty means the files changed since the last
commit; `all` means every scenario; `since <rev>` means what changed since that commit; any
other word is the name of a change: the QA engineer reads its proposal and specs, and the
scripted pass covers what the change touched since the commit before its first commit).

1. Record the baseline: `git status --short -- . ':!qa'` (what is changed outside `qa/`).
2. Run the scripted pass and keep its output:
   - `all`: `uv run python scripts/qa_run.py --all`
   - `since <rev>`: `uv run python scripts/qa_run.py --since <rev>`
   - empty: `uv run python scripts/qa_run.py --since HEAD`
   - a change name: find its first commit with
     `git log --reverse --format=%h -- openspec/changes/<name> 'openspec/changes/archive/*-<name>'`
     and run `uv run python scripts/qa_run.py --since <that commit>~1`; if the change has no
     commit yet, use `--since HEAD`
   It prints which scenarios it selected and why, then the results.
3. Start the `qa-engineer` agent, with the run description `[<change-name>] qa` (`[adhoc]`
   without a change). Give it: the scope, the change name if there is one (its
   `openspec/changes/<name>/` or the archived folder holds the intent), the full output of step 2,
   and the instruction to explore the touched areas, add scenarios, log defects, append to
   `qa/LOG.md` and report, and the backlog line (`Backlog items this run serves: <IDs>`, see `change-lifecycle`, Starting agents; `none` without a change). Do not give it your opinions of the code or this conversation.
4. When it returns, repeat the command of step 1 and confirm the result is identical: the agent
   may change only `qa/`. If anything else changed, say so first and stop.
5. Run `uv run python scripts/qa_run.py --all` and `uv run python scripts/qa_run.py --check-defects`,
   and show their summaries.
6. Show the agent's report as it is, then add a short list: defects to triage (with severity),
   and whether the archive gate (`--check-defects`) passes. Outside a change, apply nothing;
   inside one, the Lead triages by the `change-lifecycle` skill (ADR-15). Each defect is fixed
   through an OpenSpec change, starting with a failing automated test, and the QA engineer
   verifies the fix afterwards.
