---
description: Review spec quality with the spec-reviewer agent (one change's delta, or all specs)
argument-hint: [change-name | all | calibrate]
allowed-tools: Bash(openspec validate *) Bash(uv run python scripts/check_traceability.py) Bash(uv run python scripts/spec_review_candidates.py *) Read Grep Glob
---

Review the quality of the OpenSpec specs. Scope: `$ARGUMENTS` (empty or `all` means every
spec under `openspec/specs/`; `calibrate` runs step 6 instead of steps 2 to 5; any other
word is the name of an in-progress change).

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
   step 2, the known-and-accepted list (`openspec/spec-review-accepted.md`), and the backlog line (`Backlog items this run serves: <IDs>`, see `change-lifecycle`, Starting agents; `none` without a change). Do not give it your own opinions of the specs or this conversation.
4. Save the agent's report before showing it, as
   `docs/reviews/spec-review/<YYYY-MM-DD>-<scope>.md` (scope: the change name or `all`;
   a second report of the same day and scope adds `-r2`, `-r3`, which no change name ends in: `change-lifecycle`, GROOM step 4), in this shape:

   ```
   # Spec review: <scope>, <YYYY-MM-DD>

   - run: `[<change-name>|adhoc] spec review`, spec-reviewer, <model> / <effort>
   - specs: <the spec files in scope, backticked, separated by commas>
   - candidates: <each heading of the candidate script with its line count>

   ## Report

   <the agent's report, as it is, work record included>

   ## Decisions

   Decisions pending.
   ```

   Show the report to the user as it is, then add one line saying how many findings
   there are. Outside a change, apply nothing: accepted findings become an OpenSpec
   change. Inside one, the Lead triages by the `change-lifecycle` skill (ADR-15).
   When the findings are decided, replace `Decisions pending.` with one line per finding:
   `F-nn: accepted, fixed in <change>`, `F-nn: accepted, becomes a change`,
   `F-nn: declined, A-nn`, `F-nn: deferred, B-nn` or `F-nn: dismissed: <reason>`.
   For each finding the user declines, add an entry to the known-and-accepted list in the
   shape its header shows; for each the user defers, add an item to `BACKLOG.md` (kind
   `spec`, origin this review's date, and a trigger). Report each new ID. The agent stays
   read-only; you write the entries after the user decides.
5. For a full review only, mention the "archives since the last review" line from step 2.
   After the user accepts the review as done, `uv run python scripts/spec_review_candidates.py --mark`
   records the current archives as reviewed.
   When the user accepts the decisions (a review of either scope), commit the report, its
   decisions and the entries they made, and push, without asking again: the user's
   acceptance is the request to commit and push (L-57, L-64).
6. **Calibrate** (scope `calibrate`): check the agent against the planted defects of the
   calibration key, `docs/reviews/spec-review/calibration-key.md`, which states the bar.
   Never give the key to the agent. Start the `spec-reviewer` twice, as in step 3, once
   per fixture:
   - seeded: `tests/fixtures/spec_review/seeded/openspec/specs/demo/spec.md`, with the
     output of `uv run python scripts/spec_review_candidates.py --root tests/fixtures/spec_review/seeded`;
   - clean: `tests/fixtures/spec_review/clean/openspec/specs/tidy/spec.md`, with the
     output of `uv run python scripts/spec_review_candidates.py --root tests/fixtures/spec_review/clean`.

   Tell each run that the review covers only that one spec, read in full, and no main
   spec, and give it "Known-and-accepted list: none for this run" in place of the list.
   When the spec reviewer's agent file was edited during this session, start each run as
   a stand-in (`change-lifecycle`, Starting agents).
   Save the reports as in step 4 with the scopes `calibration-seeded` and
   `calibration-clean`. In the seeded report's Decisions, write one line per key item,
   `K-n: named by F-nn` or `K-n: missed`; in the clean report's, one line per finding,
   `F-nn: <confidence>`. End each with `Result: pass` or `Result: fail: <why>`, judged by
   the key's bar. A failed calibration is a major finding against the spec reviewer's
   instructions. Inside a change: fix them in the same change and calibrate once more; a
   second failure is escalated to the user. Outside a change: report the failure and
   propose a change that fixes them.
