# Acceptance: tune-test-engineer-briefs

## Outcome

The two maker agents now get briefs that name what a run needs. Each task group lists
`Tests:`, `Reuse:`, `Design:`, `Signatures:` and `Run:` lines (and `Code:` for the software
engineer), and the BUILD briefs copy those lines. The agents read the brief's files first
and report each extra read with its reason (`Widened`). They run only their own tests
(`-q --tb=line -rf`), lint their own files with ruff's fixing forms (the guard has allowed
these inside the lane since fix-lead-commands), and edit in few, whole-block calls. Each
agent file has a table of the commands its hook denies, each with a replacement that works.
`tests/unit/test_maker_commands.py` runs every row through the real guard, so the tables
cannot drift from it. A test-engineer run is capped at about 8 test files, and a mechanical
migration is split into one run per test layer. A follow-up goes to a fresh run unless the
finished one took fewer than about 20 tool calls. `openspec/config.yaml` points to the
lifecycle for grouping instead of restating the old five-file rule. L-44 records the
practice, on trial until R-05.

The edited agent files take effect from the next session (L-37). This change's
test-engineer run and its two resumed rounds used the agent as loaded, briefed the new way
by the Lead. The first change after this one is the real trial.

## Demo

No product behavior changed, so there is no `tq` transcript. The new check, run against the
two agent files:

```
$ uv run pytest tests/unit/test_maker_commands.py -q --no-cov
...................                                                      [100%]
19 passed
```

Mutations proved the checker's tests can fail:
- the denied check inverted;
- the replacement check inverted;
- the `\|` escape left in place;
- the separator check dropped;
- the problem order changed;
- the cells of a row checked in reverse order;
- the header-on-the-last-line bound dropped.

Each was killed by its test.

## Gates

```
ok    uv sync                 0.0s  Checked 22 packages in 0.16ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.1s  459 files already formatted
ok    mypy                    0.1s  Success: no issues found in 88 source files
ok    pytest --cov           57.2s  3518 passed in 56.58s | TOTAL 3814 0 992 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.6s  Totals: 9 passed, 0 failed (9 items)
7 of 7 gates passed.
```

QA, run before the fixes: the scripted pass ran 3 of 93 scenarios (smoke only), 3 passed.
The full pack was 92 passed, 1 known (QA-085, D-11), 0 failed. The defect check showed 1
open, 0 blocking. After the review fixes, the `fixes` task's QA pass gave the same results
(L-34).

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 11 (11 minor) | 11 | 0 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | 6 (3 major, 3 minor) | 6 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 defects, 1 observation | – | 1 | 0 | 0 |

The architecture candidates printed no TRIGGER, so no architecture review ran. No UX review
ran (no user-visible text path), and no calibration (the spec reviewer's files are
unchanged).

## Findings

Round 1, code-reviewer (all minor, auto-fixed by the test engineer unless named):
- F-01 test-weakness: the escape test could not fail. It now asserts on the parsed cells
  (mutation killed).
- F-02 test-weakness: the order across problem kinds was untested. There is now a test of the
  full list in order (mutation killed).
- F-03 test-weakness: no sample had the heading without a table. One added.
- F-04 error-path: a row of three cells crashed the checker. It now gives
  `row <n>: expected 2 cells, got <k>`.
- F-05 correctness: the separator was not checked, and a table under a later heading was read.
  Both are fixed (mutation killed).
- F-06 test-weakness: the required forms missed `|`, `2>&1` and `cd `. They are added.
- F-07 docs-sync: design D2 and D4 quoted text that differed from what was built. The design
  now quotes the built text, with "corrected during apply" notes (Lead).
- F-08 readability: the checker's tuple loop and two unexplained constructs. There is now a
  `cell_command` helper and why-comments.

Round 1, prompt-auditor (auto-fixed by the Lead):
- F-01 ambiguous-instruction, major: one `Files:` label for two lists. It became `Tests:` and
  `Code:`.
- F-02 unfollowable-step, major: BUILD copied lines that PROPOSE never asked for. PROPOSE
  step 3 now lists them.
- F-03 duplicate-drift, major: `openspec/config.yaml` kept the old five-file rule. It now
  points to PROPOSE step 3.
- F-04 core-leak, minor: the test engineer named `.claude/rules/testing.md`. The profile gained
  a `testing conventions` path, and the agent names it through the profile.
- F-05 ambiguous-instruction, minor: the allow-lists said the formatter runs only with
  `--check`. Both now name the in-lane fixing forms.

Round 2, fixed before G2 with no third review (L-38), each test fix proved by its mutation:
- code-reviewer F-01 test-weakness, minor: both cells of a row bad, Denied first. Case added;
  the reversed-order mutation is killed.
- code-reviewer F-02 test-weakness, minor: the header on the last line. Case added; the
  dropped-bound mutation is killed.
- code-reviewer F-03 readability, minor: the comment above the mode regex now shows the
  `\"`.
- code-reviewer, in the report's text: D1 now lists `openspec/config.yaml` and the profile's
  new path, and PROPOSE step 3's `Run:` line names `-q --tb=line -rf` again (Lead).
- prompt-auditor F-01 ambiguous-instruction, minor: the software engineer's tidy step now
  runs the two fixing commands again before the gate rerun (Lead).

QA and the Lead's own:
- QA observation, minor: the QA hook refuses `git -C <dir>` and a `cd` chained with `&&`, and
  the QA agent has no table of replacements. Backlog: B-88.
- Lead, process, minor: the `red` task reported `MISSING (no test ran)` for parametrized ids
  holding spaces, although pytest ran them. The Lead checked those 7 cases by hand and ran
  the mutations outside the task. Backlog: B-87.
- During BUILD, `tests/unit/test_team_profile.py` refused the design's tables, which named
  `src/tq` and the gate script in core files (ADR-17). The rows now use `src` and
  `scripts/example.py`, and the gate command is named through the profile. The design
  records the correction.

Overruns: none. Every run reported inside its time box: the test engineer's three rounds
took under a minute each, the checkers 1 to 2.5 minutes, and QA 1.4 minutes.

## Maker edits to watched paths

- `tests/unit/test_maker_commands.py`: new (235 lines), written by the test engineer as task
  1.1. The Lead added it to the profile's watched paths in this change. No other watched
  path changed.

## Decisions for you

None. B-87 and B-88 wait under "Not yet placed" in `PLAN.md`. A grooming is due when a
third item joins them.

## Team cost

Agent cost, change tune-test-engineer-briefs (USD, API list-price equivalent):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 495,739 | 0.99 | 0.49 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 1,047,185 | 1.06 | 0.53 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 594,454 | 0.02 | 0.02 |
| test-engineer | claude-sonnet-5-5 | low | 1 | 582,434 | 0.37 | 0.37 |

Total 2.43 over 6 runs. The test engineer's two follow-up rounds resumed its first run,
which took 18 tool calls, so the ledger counts them as one run.

Lead session (a session total, from PROPOSE to this report):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 12,396,592 | 6.03 | 6.03 |

The first call held 44,039 tokens of context, below the 50,000 to look into.

Work per backlog item:

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-74 | code-reviewer | 2 | 0.99 | - | 11 (11 minor) | 0 |
| B-74 | prompt-auditor | 2 | 1.06 | - | 6 (3 major, 3 minor) | 0 |
| B-74 | qa-engineer | 1 | 0.02 | - | - | 2 |
| B-74 | test-engineer | 1 | 0.37 | 1.1 | - | 1 |
| B-76 | code-reviewer | 2 | 0.99 | - | 11 (11 minor) | 0 |
| B-76 | prompt-auditor | 2 | 1.06 | - | 6 (3 major, 3 minor) | 0 |
| B-76 | qa-engineer | 1 | 0.02 | - | - | 2 |

Every run ended with a work record.

The test engineer's run held about 28k tokens and took 18 tool calls. That is inside the
21k-33k of the review's well-briefed runs, and far below the 127k-133k of the runs briefed
with paths only.

Estimate against actuals:
- Size: medium, as estimated.
- Cost: about $8.46 (agents $2.43, Lead $6.03), below the $10-18 range. With no
  software-engineer run, the Lead's share was 71%.
- Time: about 16 minutes from G1 (06:59 UTC) to this report (07:15 UTC), below the 20-45 min
  range.

## Tier changes

None. The test engineer's sonnet / low trial continues. This change was its first run on it
since R-04 with a full brief, and it used the agent file as loaded.

Reply "accept", or say what to change.
