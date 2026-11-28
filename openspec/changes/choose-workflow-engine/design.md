# Design

## Context

B-66 asks for a lightweight engine that runs the team's workflow in place of the Lead, to cut
the Lead's cost per change. This change only evaluates and decides; adopting the engine is a
later change. The evaluation runs through `/stack` (the `stack-evaluator` agent, opus / high,
read-only with web search), which returns a proposed ADR with an options table and a
recommendation.

## Interview

- **Scope (2026-11-28):** "Compare both levels": the evaluation scores the candidates at
  level 1 (scripted steps only) and level 2 (also starting agents headlessly and chaining a
  phase), and recommends one, with the ADR consequences of each.
- **Remote CI:** "Local only": no remote CI service; the engine runs locally under WSL.

## Decisions

### D1 The question and the drivers handed to `/stack`

The question, as the Lead passes it (with no preferred option, as the stack command says):

> Which local workflow engine, if any, should run this repository's development workflow
> (its quality gates and the agent team's scripted lifecycle steps) so that the AI
> coordinator makes fewer calls per change? Compare candidates at two levels: level 1 runs
> only the scripted steps as named multi-step tasks; level 2 can also start AI agents
> headlessly and chain a phase of the lifecycle. Include "no engine: extend the repository's
> own Python scripts" as an option.

Drivers (from B-66's text, the interview and `docs/architecture/drivers.md`):

1. Minimal: few concepts, a small configuration, little to learn for a reviewer who is not
   a low-level specialist (drivers: readable for the reviewer).
2. Installed as a project development dependency managed by uv, or a script in the
   repository; never a runtime dependency (constraint: standard library only at run time,
   ADR-01).
3. Configured in a file in the repository, readable in a diff.
4. Started and controlled by the AI from the command line, non-interactively, with
   machine-readable results (exit status and a parseable summary per step).
5. Able to run the existing gate command and the lifecycle's scripted steps unchanged
   (`scripts/run_gates.py`, `scripts/lane_fingerprint.py`, `scripts/review_diff.py`,
   `scripts/agent_costs.py`, `scripts/qa_run.py`).
6. Runs locally under WSL (Linux); no network service, no remote CI.
7. Measured by the Lead's cost per change in the cost ledger: how many Lead calls a typical
   change would save at each level.
8. Level 2 only: how agents are started (for example a headless `claude -p` run), how
   their results come back, what it costs per run, and how the agent team's guarantees
   hold: the maker lanes enforced by hooks, the Lead confirming red before green, the two
   user gates (ADR-15, ADR-19).

Not handed to the agent: this conversation, the Lead's opinions, project or personal
details.

### D2 What this change writes

- Before the reviews: `docs/architecture/decisions/23-workflow-engine.md` as `proposed`,
  and its row in the index of `docs/architecture/README.md`, in the format
  `.claude/rules/adr.md` gives. At G2 "accept" accepts it (CLOSE step 1), or the user keeps
  it `proposed` while a spike runs. If the user declines it, the file and row are removed,
  and the question becomes a backlog item (kind `decision`) as the stack command says.
- Two backlog items, with estimates (L-39), under the plan's "Not yet placed" (corrected
  during apply: the evaluation deferred level 2, which needs an item of its own):
  - B-72 "Adopt ADR-23: run the lifecycle's scripted steps as named tasks in one guard
    script" (kind `tooling`). Its trigger waits for the user to place it at this change's
    G2 or at the next grooming, since placing a new planned change is the user's call.
  - B-73 "Decide level 2 of ADR-23: an engine that also starts agents headlessly" (kind
    `decision`), triggered by the first retro after B-72's change if BUILD still takes more
    than level 1's floor of four Lead calls per task group.
- B-66 moves to Done at CLOSE with this change's commit.

### D3 Test strategy and gates

No product code, test or spec changes, so no test is written: unit, behavior and
end-to-end layers are unchanged. `tests/unit/test_arch_docs.py` checks the new ADR and its
index row; `tests/unit/test_backlog.py` and `tests/unit/test_plan.py` check the records.
Lint (ruff, with `--no-cache`), types (mypy strict) and the 100% branch-coverage floor are
unchanged and must still pass through the gate command. No package tree change.

### D4 Reviews

- **Code review:** the `code-reviewer` on the diff (ADR, index, records), as the lifecycle
  says.
- **Architecture:** the candidates script decides whether `/architect review` runs (expected:
  no TRIGGER, since no code moves). The proposed ADR is itself the architecture output.
- **QA:** `/qa` as a confirmation run, since the product is unchanged.
- **No UX review** (no user-visible text path) and **no prompt audit** (no agent, skill,
  command or team-record file is edited).

## Estimate

- Task groups 2, all the Lead's; maker runs 0; one `stack-evaluator` run (with web searches),
  then the code reviewer, QA and possibly the architect.
- Files about 7: the ADR, the decision index, `BACKLOG.md`, `PLAN.md`, the change's own
  proposal, design, tasks and acceptance report.
- Scenarios: none. New public functions: none. A decision draft: yes. No guard or gate
  script.
- Size: **medium** (a decision draft rules out small).
- Comparables: no stack evaluation recorded; the nearest are the small and review-only
  changes use-sqlite-error-codes ($7.12, 14 min), improve-review-tooling ($15.32, 18 min)
  and add-architecture-method-skills ($15.49, 21 min). Comparing two levels adds about one
  evaluator run's worth. Fewer than three true comparables, so widened by half.
- **Estimate: medium, $8-16, 20-45 min from G1 to G2** (the plan row's $6-14, 15-40 min
  raised for the two-level comparison).

## Risks

- **This change: sources may be stale or vendor-written.** The evaluator cites web pages
  whose claims about start-up, configuration or headless agent runs may be outdated.
  Likelihood medium, impact low (the ADR is proposed, and adoption is its own change with
  a spike). Mitigation: the stack command requires sourced evidence; the G2 report lists
  any claim the recommendation rests on that has a single source.
- **Outlives the change, for level 2 only: headless agents outside the Lead's checks.** If a
  later adoption lets an engine start makers, a maker could run without the Lead's
  fingerprint check or red confirmation. Likelihood low now (nothing is adopted), impact
  high. Not entered in the risk register now: the ADR's consequences state it, and the
  adoption item names it for that change's risk rating.
