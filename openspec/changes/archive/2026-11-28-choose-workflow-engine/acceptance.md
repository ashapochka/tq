# Acceptance: choose-workflow-engine

## Outcome

There is now a decision on how to cut the Lead's share of the cost, and nothing in `tq`
changes. ADR-23 (proposed) chooses **no engine**: one small standard-library script in
`scripts/` that runs the lifecycle's scripted steps as named sequences. Examples are "after
a red run" (check the test lane, run the red test ids expecting each to fail, save the code
lane), "after a green run", the VERIFY preparation, the QA pass and the G2 report. It prints
one line per step and stops at the first unexpected result. The Lead still starts every
agent and still confirms red. Level 2 (an engine that also starts agents headlessly with
`claude -p --agent`) is deferred: it would save only about 4 to 6 more calls per change, and
it puts the lane hooks, the red confirmation and the cost attribution at risk.

The evidence behind it: in the last four changes, 25 to 56 of the Lead's 92 to 177 calls per
change (about 30%) ran a repository script or a test. Fusing them could save about 12 to 28
calls, roughly $0.7 to $2.7 per change. This is an estimate; the adoption change measures it.

Adoption is B-72. The deferred level 2 is B-73.

## Demo

No product change, so there is no `tq` transcript. The decision's evidence, counted from the
Lead's transcripts of the four R-04 changes:

```
ba05614c bash=59  scripted=25  (use-sqlite-error-codes)
66149f75 bash=99  scripted=50  (fix-lead-commands)
324283fd bash=97  scripted=37  (improve-review-tooling)
b2ac858d bash=122 scripted=56  (close-qa-runner-gaps)
```

The QA confirmation run (R-18) explored `tq` on throwaway data directories; every output
matched the README.

## Gates

```
ok    uv sync                 0.0s  Checked 22 packages in 0.13ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.0s  434 files already formatted
ok    mypy                    0.1s  Success: no issues found in 83 source files
ok    pytest --cov           50.7s  3283 passed in 50.23s | TOTAL 3506 0 918 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.5s  Totals: 9 passed, 0 failed (9 items)
7 of 7 gates passed.
```

QA: the scripted pass `--since HEAD` gave 3 of 3 passed. `--all` gave 93 scenarios: 92
passed, 1 known (QA-085, D-11), 0 failed. `--check-defects` gave 1 open, 0 blocking.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| stack-evaluator | opus / high | the proposed ADR (not triaged as findings) | – | 2 items (B-72, B-73) | 0 | 0 |
| code-reviewer | opus / high | 8 | 8 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 defects, 2 observations | 0 | 2 (already in B-52 and B-71) | 0 | 0 |
| solution-architect | not run | no TRIGGER | – | – | – | – |
| ux-reviewer, prompt audit | not run | no user-visible text path; no instruction file edited | – | – | – | – |

## Findings

Stack evaluation (Lead triage):
- The evaluator's spike 1 (count the Lead's real scripted calls) was run by the Lead before
  the ADR was written. The count, 25 to 56 per change, is about twice the evaluator's
  estimate from the lifecycle text. It went into the ADR's Context and Consequences. The
  "keep the current choice" condition (fewer than about 6) does not hold.
- Claims resting on one source, all carried into the ADR as such:
  - frontmatter hooks fire under `claude -p --agent` (the claim level 2 depends on most);
  - a `-p` run denies calls that need approval;
  - workflows have no shell access;
  - poethepoet's sequence behavior;
  - go-task-bin is a third-party repackaging;
  - taskipy's last release date;
  - the Agent SDK has no named-agent option.
- Not verified: whether `effort` and `skills` apply under `--agent`; invoke and nox (not
  researched).

Code review (all auto-fixed by the Lead, all in records the Lead writes):
- F-01 correctness | major | the red-run step "stops at the first failing step", but a
  correct red run fails, and a one-line summary hides the failures the Lead must compare
  (ADR-19). Fixed: a step can expect failure; the red run passes only when every red id
  fails and prints each id with its failure line; the ADR and B-72 say so.
- F-02 correctness | minor | `run_gates.py` does not stop at the first failure; only its
  report format is the precedent. Fixed.
- F-03 correctness | minor | harvest counts every subagent transcript as an agent run; the
  prefix only sets the change. Fixed.
- F-04 correctness | minor | `tests/unit/test_maker_lanes.py` is the test that pins the
  profile's guard list. Named in the ADR and B-72.
- F-05 readability | minor | "D3 weighted above D1" pointed at the evaluator's numbering.
  Fixed: the drivers are named.
- F-06 contract-drift | minor | design D2 and the proposal described one backlog item. Fixed
  ("corrected during apply").
- F-07 correctness | minor | B-73's trigger had no baseline, and "above about 4" would fire
  every time. Fixed: B-72 measures BUILD's Lead calls per task group, and the trigger reads
  "above level 1's floor of four" after the change that closes B-72.
- F-08 readability | minor | a double blank line in `PLAN.md`. Fixed.
- Seen in passing, fixed: the adoption change says whether a sequence that mixes core
  tooling (`agent_costs.py`) and adapter steps is core or adapter (ADR-17).
- Seen in passing, dismissed: a prompt audit for `BACKLOG.md` and `PLAN.md`. The lifecycle
  names the roster, the profile, the lessons record and the instruction files; the backlog
  and the plan are records, not instructions.
- Not rerun: the fixes changed records, not code, so by the lifecycle neither the code
  reviewer nor QA's scripted pass reruns. Fix diff: 4 files, +36 -19. Gates 7 of 7 after it.

QA (R-18):
- Observation 1: `tq done 1 1` prints one line for an ID given twice in one command. Already
  B-52 (F-04 of the whole-spec review); no new item.
- Observation 2: a reader waits for another program's write lock (carried from R-17).
  Already B-71.

Time boxes: none passed. The stack evaluator took about 6.5 min (box 20), QA about 2 (box
20) and the code reviewer about 3 (box 10).

## Maker edits to watched paths

None (no maker ran in this change).

## Decisions for you

1. **ADR-23 (proposed).** "accept" accepts it. I recommend accepting it, because the
   counted 25 to 56 scripted calls per change make level 1 worth doing, and a Python script
   needs no new dependency and is code you already review. Note that it goes against B-66's
   soft wish for "a project dependency"; poethepoet, configured in `pyproject.toml`, was a
   close second (25 against 29). Say "poe" if you prefer it, and I'll revise the record before
   CLOSE.
2. **Where B-72 goes.** I recommend a new planned change, `add-workflow-script` (B-72; large,
   $15-25, 20-50 min), right after this one and before review-test-suite, because it attacks
   the Lead's 68% share directly. B-73 would be parked until the first retro after it. Say
   "accept" to take this placement, or name another place.
3. **A note for later, not a decision now.** When B-72 is built, the Lead may need an allow
   rule for the new command. That is a settings change, so it will wait for you to ask for
   it.

## Team cost

```
Agent cost, change choose-workflow-engine (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 1 | 982,034 | 0.90 | 0.90 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 1,360,457 | 0.03 | 0.03 |
| stack-evaluator | claude-opus-5-5 | high | 1 | 2,301,115 | 1.72 | 1.72 |

Total 2.65 over 3 runs
```

Lead, this session (`report --run fb9f945a-a110-4825-b843-e9bd6630d3d8`): 5.34 USD, opus /
high. That total also covers retro R-04 and its grooming, which ran first in this session.
First call: 44,020 tokens of context, under the 50,000 mark.

```
Agent work, change choose-workflow-engine

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-66 | code-reviewer | 1 | 0.90 | - | 8 (1 major, 7 minor) | 0 |
| B-66 | qa-engineer | 1 | 0.03 | 2.3 | - | 3 |
| B-66 | stack-evaluator | 1 | 1.72 | - | - | 0 |

Total 2.65 over 3 runs
```

Every run ended with a work record.

Estimate against actuals (medium, $8-16, 20-45 min):
- **Size:** medium, inside. 2 task groups, about 8 files.
- **Cost:** $7.99 ($2.65 agents + $5.34 Lead session), just under the range. The Lead figure
  includes the retro and grooming, so the change alone cost less.
- **Time:** 14 min from G1 (14:07) to the reviews' end (14:21), below the range. One
  evaluator run with no maker runs is faster than the review-only comparables.

## Tier changes

- Retro R-04 confirmed the QA engineer on haiku / high.
- The test engineer runs on sonnet / low on trial for 2 changes. This is your decision at
  the grooming, outside the retro rules' medium floor. It ran no runs in this change, and
  its frontmatter edit takes effect from the next session.
- The test engineer's time box is now 15 min (R-04).

Reply "accept", or say what to change.
