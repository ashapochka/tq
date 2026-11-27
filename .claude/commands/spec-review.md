---
description: Review spec quality with the spec-reviewer agent (one change's delta, or all specs)
argument-hint: [change-name | all]
allowed-tools: Bash(openspec validate *) Bash(uv run python scripts/check_traceability.py) Bash(uv run python scripts/spec_review_candidates.py *) Read Grep Glob
---

Review the quality of the OpenSpec specs. Scope: `$ARGUMENTS` (empty or `all` means every
spec under `openspec/specs/`; any other word is the name of an in-progress change).

1. Run the gates and stop, reporting the output, if either fails:
   - `openspec validate --all --strict`
   - `uv run python scripts/check_traceability.py`
2. Run the candidate script and keep its output:
   - all specs: `uv run python scripts/spec_review_candidates.py`
   - one change: `uv run python scripts/spec_review_candidates.py --change <name>`
3. Start the `spec-reviewer` agent, with the run description `[<change-name>] spec review`
   (`[adhoc]` without a change). Give it the list of spec files in scope (for one
   change: that change's `specs/**/spec.md` files plus the main spec of every capability
   they modify, `openspec/specs/<capability>/spec.md`, read for its Purpose and headings
   as the agent's delta reading says), the candidate output from
   step 2, and the backlog line (`Backlog items this run serves: <IDs>`, see `change-lifecycle`, Starting agents; `none` without a change). Do not give it your own opinions of the specs or this conversation.
4. Show the agent's report to the user as it is, then add one line saying how many
   findings there are. Outside a change, apply nothing: accepted
   findings become an OpenSpec change. Inside one, the Lead triages by the `change-lifecycle`
   skill (ADR-15).
   For each finding the user declines or defers, add an item to `BACKLOG.md` (kind
   `spec`, origin this review's date, and a trigger) and report its ID. The agent stays
   read-only; you write the item after the user decides.
5. For a full review only, mention the "archives since the last review" line from step 2.
   After the user accepts the review as done, `uv run python scripts/spec_review_candidates.py --mark`
   records the current archives as reviewed.
