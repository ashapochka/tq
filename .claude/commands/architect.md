---
description: Architecture review of a change, an audit of the whole application, or an ADR draft, with the solution-architect agent
argument-hint: [review [<change-name> | since <rev>] | audit | decide <question>]
allowed-tools: Bash(uv run python scripts/architecture_candidates.py *) Bash(uv run python scripts/review_diff.py *) Bash(git log *) Bash(uv run pytest tests/records/unit/test_arch_docs.py) Read Grep Glob
---

Run the solution architect. Scope: `$ARGUMENTS`. The first word is the mode: `review`
(the default when empty), `audit` or `decide`.

1. Choose what to compare with, for the structural trigger:
   - `review` with no more words: `--since HEAD` (the working tree and untracked files);
   - `review since <rev>`: `--since <rev>`;
   - `review <change-name>`: find its first commit with
     `git log --reverse --format=%h -- openspec/changes/<name> 'openspec/changes/archive/*-<name>'`
     and use `--since <that commit>~1`; if the change has no commit yet, use `--since HEAD`;
   - `audit` and `decide`: add `--no-git`.
2. Run `uv run python scripts/architecture_candidates.py` with those flags and keep its output.
   For a review, say at the top whether it printed any `TRIGGER` line. If it printed none, show
   the output and stop: nothing structural changed, so no review is needed; the user can ask for
   one anyway. An audit and a decision draft always continue.
3. Start the `solution-architect` agent, with the run description `[<change-name>] architect`
   (`[adhoc]` without a change). Give it the mode, the scope (the change name or
   revision range, or the question for `decide`), the full output of step 2, and
   the backlog line (`Backlog items this run serves: <IDs>`, see `change-lifecycle`, Starting agents; `none` without a change). For `review`,
   also the path of the diff: reuse the code review's diff file if the change has one,
   otherwise write it with `uv run python scripts/review_diff.py full <base> <out> <snapshot>`
   in the session scratchpad, `<base>` the `--since` value of step 1 (`<first commit>~1`,
   `<rev>` or `HEAD`). For a rerun after fixes, give instead the diff since the review
   snapshot (`uv run python scripts/review_diff.py since <snapshot> <out>`) and the list of
   findings fixed. For `decide`,
   also give it the reading list: the files the question names, the ADRs it extends,
   `docs/architecture/drivers.md` and `docs/architecture/risks.md`; tell it to read, beyond
   the files its definition names for `decide`, other files only where one of those cites
   them (an unbounded `decide` once cost 66 tool calls). Do not give it
   your opinions of the code or this conversation.
4. Show the agent's report as it is, then add one line saying how many findings there are (or
   that it drafted a record).
5. Outside a change, apply nothing: list what needs the user's decision, and do each part only
   after they decide. Inside a change, the Lead triages by the `change-lifecycle` skill (ADR-15)
   and a record it drafts stays `proposed` until the user's answer at a gate:
   - an ADR draft they accept: write `docs/architecture/decisions/NN-slug.md` and add its row to
     the index in `docs/architecture/README.md`; `uv run pytest tests/records/unit/test_arch_docs.py`
     checks both;
   - a finding they accept: it becomes an OpenSpec change that starts with a failing test (a
     fitness test where the report proposes one);
   - a finding they decline or defer: add an item to `BACKLOG.md` (kind `code` or `decision`,
     origin this review's date, and a trigger) and report its ID;
   - after an accepted audit: append the next `## H-nn` entry to `docs/architecture/health-log.md`
     with the candidate counts and what came of each finding, then run
     `uv run python scripts/architecture_candidates.py --mark`;
   - a proposed register entry they accept (from a review or an audit): write it to
     `docs/architecture/risks.md` with the next `RK` number, and apply each accepted change
     to an existing entry; `uv run pytest tests/records/unit/test_arch_docs.py` checks the register.
