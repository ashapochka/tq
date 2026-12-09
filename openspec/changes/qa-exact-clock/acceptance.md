# Acceptance: qa-exact-clock

## Outcome
QA scenarios can now set the clock that the QA runner's copy of `tq` reads to an exact moment:
`@clock 2026-11-24 09:00`, read in the scenario's `@env TZ` (else UTC). A later `@clock` may move
the clock back, and `@advance N` adds to it. The first clock reading of each command is the pinned
moment itself, and the clock then runs at real speed. Bad values (a date that does not exist, a
moment before 1970, an unknown zone, a time a daylight-saving change skips or repeats) are refused
before anything runs, and a slow (real-clock) scenario may not use `@clock`. With it, QA now
checks three rules on the installed command that only the behavior tests covered before:
`today` refused at exactly 09:00, `midnight` read at 08:00, and `watch --once` at exactly a due
time (QA-233 to QA-235). `tq` itself did not change. ADR-43 records the decision.

## Demo
The three new scenarios, run by ID on the QA runner's own throwaway install and data
(2026-12-09 12:52 UTC, a real day unlike the pinned 24 November 2026):

```
$ uv run python scripts/qa_run.py --ids QA-233,QA-234,QA-235
3 scenarios: 3 passed, 0 known, 0 failed, 0 fixed? in 1 s
```

An excerpt of QA-233 (`qa/scenarios/74-qa-exact-clock.md`), whose expected lines are exact,
not `<TIME>`:

```
@clock 2026-11-24 08:59
$ tq when today
Tue 24 Nov 09:00
@clock 2026-11-24 09:00
$ tq when today
! tq: Today at 09:00 has already passed. Give a time, for example: tq when today 17:00.
[exit 1]
```

## Gates
- `uv sync`: ok (66 packages)
- `uv run ruff check --no-cache`: All checks passed
- `uv run ruff format --check --no-cache`: 1040 files already formatted
- `uv run mypy`: no issues in 163 source files
- `uv run pytest --cov --numprocesses=auto --dist=loadfile`: 6217 passed in 33.02 s, 100% branch coverage
- `uv run python scripts/check_traceability.py`: OK
- `openspec validate --all --strict`: 16 passed, 0 failed
- Verify task (before the review): 7 of 7 gates passed, pytest 6212 passed, 100% coverage; architecture candidates: no TRIGGER.
- QA pass R-64: qa-start scripted pass 5 of 5 passed (141 s); qa-end: baseline unchanged, pack 230 of 230 passed in 269 s, run log ok, 0 open defects.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| solution-architect decide (1 run) | claude-opus-5-5 / medium | 3 | 2 | 0 | 1 | 0 |
| code-reviewer (2 runs) | claude-opus-5-5 / high | 7 | 7 | 0 | 0 | 0 |
| devops-engineer (2 runs) | claude-sonnet-5-5 / medium | 1 | 1 | 0 | 0 | 0 |
| qa-engineer (1 run) | claude-haiku-5-5 / high | 3 | 0 | 2 | 0 | 1 |
| test-engineer (4 runs) | claude-sonnet-5-5 / low | 0 | 0 | 0 | 0 | 0 |
| drafter (1 run) | claude-sonnet-5-5 / medium | 0 | 0 | 0 | 0 | 0 |
| general-purpose (1 run, mutation run) | claude-sonnet-5-5 / medium | 0 | 0 | 0 | 0 | 0 |

## Findings
- F-01 fitness-gap | major | solution-architect: the slow-set check misses a `@clock`-only scenario. auto-fix: already in design D5; a test added at BUILD.
- F-02 cohesion-coupling | minor | solution-architect: `@clock` parsing belongs in its own module (RK-19). auto-fix: design names `clock_directive.py`.
- F-03 fitness-gap | minor | solution-architect: widen driver QS-05 to the QA pack. escalate: sent to the user at G1; the user replied "apply", the recommendation stands (QS-05 unchanged).
- F-01 test-dispute | major | devops-engineer: the fitness test expected `Wed 25 Nov 2026 09:00`, but `tq` leaves out the current year. auto-fix: design D7 was wrong; fixed in the design, and the test engineer fixed the test.
- F-01 error-path | major | code-reviewer: `@clock` before 1970 accepted by the runner, refused by the shim inside `tq` (prints, runs on the real clock). auto-fix: `read_clock` refuses negative seconds (ADR-43 decision 2, design D1, README). Its optional upper bound near year 9999: dismissed, minor, no scenario pins a moment near 9999 and the cause is an untested hypothesis; the reviewer accepted the dismissal.
- F-02 test-weakness | minor | code-reviewer: no test of instant 0. auto-fix: two boundary tests; both mutations caught in the mutation run.
- F-03 readability | minor | code-reviewer: `NOON` holds 09:00. auto-fix: renamed `NINE_AM_UTC`.
- F-04 readability | minor | code-reviewer: docstrings describe the red phase, wrong "twin below". auto-fix: reworded.
- F-05 readability | minor | code-reviewer: walrus in an elif chain. auto-fix: `_clock_directive`.
- F-06 rule-violation | minor | code-reviewer: a 3 s upper bound on a 0.3 s sleep. auto-fix: `< 60`.
- F-07 contract-drift | minor | code-reviewer: task line kept the old expected output. auto-fix: updated. The rerun found nothing new and judged the change ready.
- Observation 1 | rough | qa-engineer: a by-ID FAIL prints only the summary. backlog: B-174.
- Observation 2 | minor | qa-engineer: stale header notes in scenario files 71 and 73. dismissed: records of earlier changes, kept as written.
- Observation 3 | minor | qa-engineer: more exact-time cases `@clock` can now pin. backlog: B-175.
- Mutation run (general-purpose): `sandbox.py:88 if clock_at:` caught by `test_build_env_sets_the_instant_variable_at_the_epoch`; `directives.py:87 if not instant:` caught by `test_clock_at_the_epoch_gives_its_commands_instant_zero`. Also the Lead's mutation `replacement = current` at `clock_shim.py:74` was caught.
- Seen in passing (solution-architect): the README `@env` line left out `QA_`. Fixed.
- Process, minor: the Lead session's first call carried 50,151 tokens of context (above about 50,000): what loads before any work is `CLAUDE.md`, the memory index, the skill and agent lists and the MCP servers' instructions; the session also carried the adhoc B-172 edit before this change and B-173 during it, so its Lead cost is not this change's alone.
- Watchdog: ran for every unattended stretch (at the start, after the interview answer, at "apply"); notices sent: PROPOSE interview, G1; none failed. Time-box overruns: none (0 of 12 runs). No run lacked a work record.
- Reinstalls: none

## Maker edits to watched paths
Changed (`git diff --stat`): 10 files changed, 517 insertions(+), 27 deletions(-)

```
scripts/qa_lib/clock_shim.py                |  53 +++-
scripts/qa_lib/command_run.py               |   4 +-
scripts/qa_lib/directives.py                |  16 +-
scripts/qa_lib/explore.py                   |   2 +-
scripts/qa_lib/model.py                     |   4 +-
scripts/qa_lib/sandbox.py                   |  15 +-
scripts/qa_lib/slow_set.py                  |  16 +-
scripts/qa_lib/transcript.py                |   4 +-
tests/shared/unit/test_fake_clock_shared.py |  12 +
tests/tooling/unit/qa/test_fake_clock.py    | 418 +++++++++++++++++++++++++++-
```

New: `scripts/qa_lib/clock_directive.py` (listed as new).

## Decisions for you
- ADR-43 (proposed): the QA runner can pin its own install's wall clock to an exact instant
  with `@clock`; the clock then runs at the real rate. It amends ADR-28 rules 2, 4, 5 and 8
  (a second shim variable; the clock may move back after a `@clock`; the slow set refuses
  `@clock`; exact time is no longer out of reach), with dated notes in ADR-28 and ADR-12. I
  recommend accepting it, because the code, the tests and the QA scenarios now rest on it.
  "accept" sets it `accepted`.
- RK-22 (the QA fake clock falls out of step with how `tq` reads the time), a change to its
  statement, already in the tree: `- the scenarios that use `@advance`` -> `+ the scenarios
  that use `@advance` or `@clock` (ADR-43)`. I recommend keeping it, because `@clock` scenarios
  rest on the same shim. "accept" keeps it.
- Nothing else waits for you. B-174 and B-175 (from the QA pass) and B-173 (your request) wait
  under the plan's "Not yet placed" with B-171 and B-172: 5 items, so a grooming is due right
  after CLOSE.

## Team cost
```
ok    change cost               0.1s  Total 3.88 over 12 runs
      Agent cost, change qa-exact-clock (USD, API list-price equivalent)

      | Agent | Model | Effort | Runs | Tokens | Cost | Per run |
      |---|---|---|---|---|---|---|
      | code-reviewer | claude-opus-5-5 | high | 2 | 977,170 | 1.21 | 0.60 |
      | devops-engineer | claude-sonnet-5-5 | medium | 2 | 1,755,001 | 0.59 | 0.29 |
      | drafter | claude-sonnet-5-5 | medium | 1 | 476,084 | 0.37 | 0.37 |
      | general-purpose | claude-sonnet-5-5 | medium | 1 | 131,779 | 0.12 | 0.12 |
      | qa-engineer | claude-haiku-5-5 | high | 1 | 2,230,889 | 0.10 | 0.10 |
      | solution-architect | claude-opus-5-5 | medium | 1 | 623,803 | 0.85 | 0.85 |
      | test-engineer | claude-sonnet-5-5 | low | 4 | 1,051,680 | 0.64 | 0.16 |

      Total 3.88 over 12 runs
ok    Lead session cost         0.1s  First call: 50,151 tokens of context.
      Agent cost, run b3d57694-0786-4936-84ef-11f492855b97 (USD, API list-price equivalent)

      | Agent | Model | Effort | Runs | Tokens | Cost | Per run |
      |---|---|---|---|---|---|---|
      | lead | claude-opus-5-5 | high | 1 | 19,081,176 | 7.24 | 7.24 |

      Total 7.24 over 1 runs
      First call: 50,151 tokens of context.
```

```
ok    change KPIs               0.1s  - Time-box overruns: 0%, 0 of 12 runs: met (≤ 10%)
      KPIs of qa-exact-clock (targets: docs/team/kpis.md)
      - Turnaround: 28 min from G1, estimate 10-20: not met
      - Cost per change: $11.12 (agents $3.88, Lead session $7.24), estimate $6-9: not met
      - Escaped defects: counted at retros, once found
      - QA pack time: no qa-end pass
      - QA engineer time: 3.0 min, the longest of 1 run: met (≤ 20 min)
      - Lead's share of cost in other changes: 65%: not met (≤ 40%)
      - Time-box overruns: 0%, 0 of 12 runs: met (≤ 10%)
```

- Turnaround not met: the Lead session's work included adhoc B-172 and B-173 backlog edits; BUILD took three extra small maker runs (the D7 design error, a coverage gap the devops engineer could not see, the review's fix round); the review's major F-01 added a fix round with a mutation run.
- Cost per change not met: the Lead session's $7.24 includes this session's adhoc work before and during the change (B-172 and B-173 backlog edits and their commits) and a full first-call context; the extra maker runs and the review fix round added agent cost.
- Lead's share not met (65%, target <= 40%): one maker task group with three small follow-up runs, each costing Lead checks (fingerprints, red, green), and the adhoc backlog work in the same session.

```
ok    work records              0.1s  Total 3.88 over 12 runs
      Agent work, change qa-exact-clock (USD, API list-price equivalent)

      | Item | Agent | Runs | Cost | Tasks | Findings | Files |
      |---|---|---|---|---|---|---|
      | B-134 | code-reviewer | 2 | 1.21 | - | 7 (1 major, 6 minor) | 0 |
      | B-134 | devops-engineer | 2 | 0.59 | 1.2 | 1 (1 major) | 11 |
      | B-134 | drafter | 1 | 0.37 | 1.1, 1.2, 2.1, 2.2 | - | 3 |
      | B-134 | general-purpose | 1 | 0.12 | - | - | 0 |
      | B-134 | qa-engineer | 1 | 0.10 | - | - | 4 |
      | B-134 | solution-architect | 1 | 0.85 | - | 3 (1 major, 2 minor) | 0 |
      | B-134 | test-engineer | 4 | 0.64 | 1.1 | - | 6 |

      Total 3.88 over 12 runs
```

Estimate against the actuals (design: medium, $6-9, 10-20 min from G1 to G2):
- Size: medium, as estimated (2 task groups, about 20 files, one decision record).
- Cost: $11.12 (agents $3.88, Lead session $7.24), outside $6-9 (above).
- Time: 28 min from G1, outside 10-20 min (above).

## Tier changes
None

Reply "accept", or say what to change.
