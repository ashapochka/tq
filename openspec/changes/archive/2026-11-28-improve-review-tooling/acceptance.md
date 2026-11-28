# Acceptance: improve-review-tooling

## Outcome

- Spec reviews are quieter. The candidate script no longer prints `no-failure-scenario`,
  which flagged 37 of the 68 requirements.
- A finding you decline goes into `openspec/spec-review-accepted.md` and is not reported
  again. A test fails the gates when an entry's spec, requirement or quote no longer
  stands.
- Every spec-review report is saved under `docs/reviews/spec-review/`, with the decision on
  each finding.
- `/spec-review calibrate` checks the reviewer against a written key. It ran here: the
  first attempt failed on K-5, the second passed (see Findings).
- The prompt audit has its own read-only `prompt-auditor` agent (opus / high, a roster
  row, under the retro rules) and a `prompt-audit` rubric skill.
- The lifecycle now tells agent briefs to name relevant and irrelevant areas (L-31). It
  also says how to run an agent that was defined or edited during the session.

## Demo

The candidate script on the real specs (no `tq` run). Each heading with its line count:

```
$ uv run python scripts/spec_review_candidates.py
## negative-only-outcome        3 lines
## implementation-term          2 lines
## terminology                  none
## sizes                        8 lines
## archives-since-last-review   1 line
```

Before this change there was also `## no-failure-scenario` with 37 lines.

Calibration, as saved in `docs/reviews/spec-review/`:

- `2026-11-28-calibration-seeded.md`: `Result: fail: K-5 missed` (old instructions loaded).
- `2026-11-28-calibration-clean.md`: `Result: pass` (old instructions loaded).
- `2026-11-28-calibration-seeded-2.md`: `Result: pass` (stand-in, edited instructions).
- `2026-11-28-calibration-clean-2.md`: `Result: pass` (stand-in, edited instructions; no
  findings).
- `2026-11-28-calibration-seeded-3.md`: `Result: pass`, after the G2 answer. K-7, a
  30-day boundary gap of a kind the reviewer's examples do not name, was found by F-06
  at medium confidence.

## Gates

```
ok    uv sync                 0.0s  Checked 22 packages in 0.16ms
ok    ruff check              0.0s  All checks passed!
ok    ruff format --check     0.1s  414 files already formatted
ok    mypy                    0.1s  Success: no issues found in 78 source files
ok    pytest --cov           43.9s  3087 passed in 43.37s | TOTAL 3254 0 850 0 100%
ok    traceability            0.0s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.5s  Totals: 9 passed, 0 failed (9 items)
7 of 7 gates passed.
```

After the fixes the user asked for at G2 (08:26): 7 of 7 gates passed, pytest 3092 passed,
100% branch coverage.

QA rerun after the fixes: `--all` 82 scenarios: 82 passed, 0 known, 0 failed, 0 fixed?;
`--check-defects` 0 open, 0 blocking.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 15 | 15 (4 after the G2 answer) | 0 | 0 | 0 |
| prompt audit, general-purpose stand-in (3 runs) | opus / high | 20 | 20 (12 after the G2 answer) | 0 | 0 | 0 |
| spec-reviewer calibration (2 runs, old instructions) | opus / medium | 12 (fixture) | – | – | – | – |
| spec-reviewer calibration, general-purpose stand-ins (3 runs) | opus / medium | 21 (fixture) | – | – | – | – |
| qa-engineer | haiku / high | 0 defects, 5 observations | 0 | 2 (into B-20) | 0 | 3 |
| solution-architect | not run | no TRIGGER | – | – | – | – |
| ux-reviewer | not run | no user-visible text path | – | – | – | – |

The calibration findings are about the fixture specs, so they are not triaged. Each run is
judged against the key (Demo).

## Findings

Code review, first round (all auto-fixed by the test engineer, except F-08 by the Lead;
the Lead ran the mutations for F-01, F-02 and F-04, each survived before the fix and fails
after it):
- CR F-01 test-weakness | minor | the two-digit rule had no sample.
- CR F-02 test-weakness | minor | the categories were compared one way only.
- CR F-03 test-weakness | minor | nothing checked the key against the fixture.
- CR F-04 test-weakness | minor | the spec path accepted any file under `openspec/specs/`.
- CR F-05 readability | minor | an `""` sentinel; an empty spec skipped the checks.
- CR F-06 correctness | minor | a malformed entry heading went unchecked.
- CR F-07 test-weakness | minor | the real-folder test globbed only `*.md`.
- CR F-08 docs-sync | minor | the STRUCTURE fixtures line.
- CR F-09 test-weakness | minor | calibration reports needed no Result line.
- Seen in passing: the profile's Scripts line lacked `--root` and `--mark`. Fixed.

Prompt audit, first round (all auto-fixed by the Lead):
- PA F-01 unfollowable-step | major | the stand-in rule ignored hooks, tools and skills.
- PA F-02 unfollowable-step | major | the calibration could test the old reviewer text.
- PA F-03 stale-reference | minor | core and adapter were defined nowhere the auditor reads.
- PA F-04 unfollowable-step | minor | the brief lacked the design and the format tests.
- PA F-05 ambiguous-instruction | minor | the calibration run's reading scope.
- PA F-06 contradiction | minor | the profile led the reviewer to the key.
- PA F-07 ambiguous-instruction | minor | calibration outside a change; its order after
  the audit.
- PA F-08 ambiguous-instruction | minor | no blocker level.
- Seen in passing: the key's bar for terminology drift. Fixed.

Calibration (Lead):
- LEAD | major | the first seeded run missed K-5 (a pin of a note that does not exist).
  Both first runs loaded the spec reviewer's old instructions: their transcripts hold the
  old coverage-gap line, not the new one. Fix: a concrete coverage-gap line, a bar that
  requires the item's defect, and both runs again as stand-ins. Both pass. Caveat (prompt
  audit rerun, seen in passing): the new line's example "an ID that does not exist" is
  close to K-5, so that pass does not show the reviewer's own judgment.
- LEAD | minor | my design assumed a new agent cannot start until the next session. In
  fact `prompt-auditor` became available partway through, while the edited spec reviewer
  still ran its old text. The lifecycle, L-37 and the design now say "defined or edited,
  not yet loaded".

Second round: shown at the first G2. The user answered "fix then accept", so all are
fixed. CR F-10, F-11, F-12 and F-15 went to the test engineer. The Lead ran the F-10 and
F-11 mutations, and each fails a test; F-12 and F-15 were seen red first. PA2 F-01 to F-05
were fixed by the Lead, as proposed:
- CR F-10 test-weakness | minor | the `Demo/spec.md` sample fails on the missing file,
  not the lowercase rule.
- CR F-11 test-weakness | minor | no near-miss Result lines (`Result: fail`,
  `Result: passed`).
- CR F-12 correctness | minor | a list without an exact `## Entries` line is checked as
  empty.
- CR F-13 contract-drift | minor | the design lagged the checkers. Auto-fixed (Lead, design
  "corrected during apply").
- CR F-14 readability | minor | STRUCTURE said "equal". Auto-fixed.
- CR F-15 correctness | minor | any scope starting `calibration-` needs a Result line;
  name the two scopes.
- PA2 F-01 unfollowable-step | minor | a stand-in may lack Grep and Glob (this one did); allow
  read-only shell searches.
- PA2 F-02 unfollowable-step | minor | a new agent with hooks that cannot start yet has no
  next step; escalate.
- PA2 F-03 ambiguous-instruction | minor | step 6's parenthesis makes "calibrate once more"
  read as applying outside a change.
- PA2 F-04 ambiguous-instruction | minor | a fix after a failed calibration should join the
  prompt-audit rerun.
- PA2 F-05 duplicate-drift | minor | the skill's core and adapter lists are narrower than
  ADR-17's.

Third pass, a bounded prompt audit of the new L-38 text and the PA2 fixes (all fixed by the
Lead, as proposed, under L-38):
- PA3 F-01 contradiction | major | L-38's "only" overrode the escalate row; a minor fix
  needing a scenario change now goes to the user (lifecycle and `CLAUDE.md`).
- PA3 F-02 ambiguous-instruction | minor | the second-round sentence (blockers, majors,
  mutations).
- PA3 F-03 contradiction | minor | the backlog row's "nice-to-have" and the paragraph's last
  sentence.
- PA3 F-04 duplicate-drift | minor | `CLAUDE.md` lacked the backlog exception.
- PA3 F-05 ambiguous-instruction | minor | hold the prompt audit's rerun for the
  calibration's Result.
- PA3 F-06 contradiction | minor | `core-leak` and ADR-17's `hooks:` exception.
- PA3 F-07 ambiguous-instruction | minor | a new hooked agent that cannot start: stop and
  resume in a new session.
- Seen in passing: the design's copy of K-7. Fixed.

QA (R-16):
- Observations 1 and 2 (backlog, into B-20): D-01, D-02, D-03, D-07 and D-08 lack a
  `commits:` line, which no check catches; `openspec/spec-review-accepted.md` is not in
  `qa/areas.json`.
- Dismissed: observations 3 to 5 (the `--explore` heading note corrects R-15; a hook path
  note; an undocumented title length, no limit specified).

Process: the work-record footer counts no run without a record.

## Maker edits to watched paths

```
 scripts/spec_review_candidates.py | 25 ++-----------------------
 tests/unit/test_team_docs.py      | 14 ++++++++++----
 tests/unit/test_team_profile.py   |  8 +++++++-
 3 files changed, 19 insertions(+), 28 deletions(-)
```

New: `tests/unit/test_spec_review_records.py`, added to the watched list by this change.
The edits to the team-docs and profile tests only add `prompt-auditor` to the reviewer
lists and rename three tests. None is loosened.

## Decisions for you

At the first G2 there were two decisions: fix the second-round findings, and plant K-7.
The user answered: "fix then accept and make it rule that minor issues are typically
fixed before acceptance, ask about them only if there is a serious doubt on whether and
how to fix, or they are truly major or critical". Both are done. The rule is L-38, in the
lifecycle's Findings policy, its second-round sentence and `CLAUDE.md`.

No decision is open. No ADR was drafted, and no register entry was proposed.

## Team cost

```
Agent cost, change improve-review-tooling (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 916,513 | 1.29 | 0.64 |
| general-purpose | claude-opus-5-5 | high | 3 | 3,691,455 | 2.98 | 0.99 |
| general-purpose | claude-opus-5-5 | medium | 3 | 344,761 | 0.67 | 0.22 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 1,096,457 | 0.10 | 0.10 |
| software-engineer | claude-sonnet-5-5 | medium | 1 | 65,941 | 0.07 | 0.07 |
| spec-reviewer | claude-opus-5-5 | medium | 2 | 58,781 | 0.29 | 0.14 |
| test-engineer | claude-sonnet-5-5 | medium | 3 | 1,444,739 | 0.78 | 0.26 |

Total 6.17 over 15 runs
```

These are the final figures, harvested after the fixes the user asked for at G2. The first
G2 showed 4.73 over 12 runs.

The general-purpose rows are the prompt-audit stand-ins (opus / high) and the calibration
stand-ins (opus / medium).

Lead, this session (`report --run 324283fd-5172-46f7-8995-1844cd40f281`): 9.15 USD, opus /
high (7.00 at the first G2). First call: 43,462 tokens of context, under the 50,000 mark.

```
Agent work, change improve-review-tooling

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-11 | code-reviewer | 2 | 1.29 | - | 15 (15 minor) | 0 |
| B-11 | general-purpose | 6 | 3.65 | - | 41 (16 major, 25 minor) | 0 |
| B-11 | qa-engineer | 1 | 0.10 | - | - | 3 |
| B-11 | software-engineer | 1 | 0.07 | 1.2 | - | 1 |
| B-11 | spec-reviewer | 2 | 0.29 | - | 12 (7 major, 5 minor) | 0 |
| B-11 | test-engineer | 3 | 0.78 | 1.1, 2.1, 3.1 | - | 8 |
| B-60 | code-reviewer | 2 | 1.29 | - | 15 (15 minor) | 0 |
| B-60 | general-purpose | 3 | 2.98 | - | 20 (3 major, 17 minor) | 0 |
| B-60 | qa-engineer | 1 | 0.10 | - | - | 3 |
| B-60 | test-engineer | 1 | 0.37 | 1.1, 2.1, 3.1 | - | 4 |

Total 6.17 over 15 runs
```

The general-purpose findings include the calibration stand-ins' findings on the fixture
(21 of them), which are not triaged.

Estimate against actuals:

| Measure | Estimate | Actual | Verdict |
|---|---|---|---|
| Size | large (about 22 files) | large | inside |
| Cost | $14-22 | $15.32 ($6.17 agents + $9.15 Lead), final | inside |
| Time, G1 to G2 | 20-45 min | 18 min (07:56 to 08:14); the fixes after it took 12 min more | below the range |

The time came in below its range because there was little code: one 7-cent
software-engineer run, with the Lead writing the agent, skill and records files itself.
The fixes after G2 brought the cost back into its range.

## Tier changes

None. A new roster row was added: `prompt-auditor`, a checker on opus / high, by your
choice at PROPOSE. Its first runs were general-purpose stand-ins on that tier.

Reply "accept", or say what to change.
