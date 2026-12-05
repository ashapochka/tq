# Acceptance: split-test-sets

## Outcome

The gate command has an opt-in `--changed` option. It runs every gate as before, but pytest
runs only the test sets that the uncommitted changes select (product, tooling or records,
always with the shared tests). It prints a `Test sets:` line first, which names the sets, how
many changed files selected them and, when coverage is narrowed, its scope. The makers and the
`green` task use it. A plain run is still the full gate, and the `verify` and `fixes` tasks
run it, so a narrowed run never stands in for acceptance.
The tests that read two areas moved to `tests/shared` (ADR-36 decision 6). The rule is
written in `.claude/rules/testing.md`, and a fitness test checks the import half of it.

## Demo

No product run: the change touches only the team's tooling. Its help text, and the line that
`--changed` prints for sample change sets with the pytest words they run (from `scripts/`):

```
$ uv run python scripts/run_gates.py --help
  --changed    pytest runs only the test sets your uncommitted changes select;
               the other gates run in full
Test sets: product, shared (selected by 1 changed file; coverage of tq only)
    --cov=tq --numprocesses=auto --dist=loadfile tests/product tests/shared
Test sets: tooling, shared (selected by 1 changed file; coverage of scripts only)
    --cov=scripts --numprocesses=auto --dist=loadfile tests/tooling tests/shared
Test sets: records, shared (selected by 2 changed files; no coverage)
    --no-cov --numprocesses=auto --dist=loadfile tests/records tests/shared
Test sets: product, tooling, shared (selected by 2 changed files)
    --cov --numprocesses=auto --dist=loadfile tests/product tests/tooling tests/shared
Test sets: all (selected by 1 changed file)          # pyproject.toml
    --cov --numprocesses=auto --dist=loadfile
Test sets: all (no changed files)
Test sets: all (git could not list the changed files)
```

The samples are `src/tq/cli.py`; `scripts/flow.py`; `BACKLOG.md` and `qa/LOG.md`; the first two
together; `pyproject.toml`; none; and a git failure. The last three run the plain gate's argv.
Set times measured on 2026-12-05 (ADR-36 Context): product only 25.2 s, tooling only 30.2 s,
records only 5.3 s, against about 46 s for the full gate.

## Gates

```
ok    uv sync                 0.0s  Checked 66 packages in 0.51ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.2s  870 files already formatted
ok    mypy                    0.4s  Success: no issues found in 148 source files
ok    pytest --cov           47.1s  5284 passed in 45.96s | TOTAL 6699 0 1698 0 100%
ok    traceability            0.2s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.7s  Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed. Logs: /tmp/gates-nec783wa
```

QA pack: 211 of 211 in 134 s (`fixes-logs3/2-qa-scripted-pass.log`). Defect check: 0 open, 0 blocking.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 12 (2 major, 10 minor) | 12 (round 2 F-03 duplicated prompt-auditor round 2 F-03, counted as fixed) | 0 | 0 | 0 |
| ux-reviewer (2 runs) | opus / medium | 4 (4 minor); rerun found none | 4 | 0 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | 12 (3 major, 9 minor) | 12 | 0 | 0 | 0 |
| solution-architect decide | opus / medium | 0 (drafted ADR-36) | - | - | - | - |
| qa-engineer | haiku / high | 0 (R-48: smoke 3 of 3; qa-end pack 211 of 211 in 136.3 s; 0 open defects) | - | - | - | - |
| test-engineer (10 runs) | sonnet / low | 2 (2 minor) | 2 | 0 | 0 | 0 |
| devops-engineer (3 runs) | sonnet / medium | 2 (2 major, test disputes, both upheld) | 2 | 0 | 0 | 0 |
| Lead | - | 4 (4 minor) | 0 | 1 (B-137) | 0 | 0 |

Mutations (code-reviewer, round 1): 4 proposed (M1..M4); all 4 survived before the fixes (weak tests confirmed) and all 4 were killed after.

## Findings

Round 1:
- code-reviewer F-01 | major | auto-fix: four `_shared` files copy checkers (structure map, arch docs, readme tree, team profile). Fixed (test engineer run H1). Mutations M1, M2 survived: confirmed.
- code-reviewer F-02 | minor | auto-fix: a git failure shown as "no changed files"; missing or hung git gave tracebacks. Fixed: `changed_paths` returns None on any git failure and the line says so (test engineer H2, devops). Merged with ux-reviewer F-02.
- code-reviewer F-03 | minor | auto-fix: the `set()` dedupe was never exercised. Fixed (H2). Mutation M3 survived: confirmed.
- code-reviewer F-04 | minor | auto-fix: no near-miss prefix rows. Fixed (H2). Mutation M4 survived: confirmed.
- code-reviewer F-05 | minor | auto-fix: FT-8 does not follow imports through `tests/support`. Fixed (Lead): ADR-36 decision 8 names the route as review-owned.
- code-reviewer F-06 | minor | auto-fix: two moved files were not watched. Fixed (Lead): the profile's watched paths.
- code-reviewer F-07 | minor | auto-fix: RK-36 cited before it exists. Fixed (Lead): live instructions cite ADR-36 until RK-36 is entered at CLOSE.
- code-reviewer F-08 | minor | auto-fix: `test_sets_line` in a script. Fixed: renamed `sets_line` (test engineer H2, devops).
- code-reviewer F-09 | minor | auto-fix: dead constants in two tooling tests. Fixed (H1).
- ux-reviewer F-01 | minor | auto-fix: narrowed coverage not shown. Fixed: suffix on the Test sets line (design D3; H2, devops).
- ux-reviewer F-02 | minor | auto-fix: git failure as "no changed files". Fixed with code-reviewer F-02.
- ux-reviewer F-03 | minor | auto-fix: help text. Fixed: exact help in design D3 (H2, devops).
- ux-reviewer F-04 | minor | auto-fix: README does not say other paths select all sets. Fixed (Lead, README).
- prompt-auditor F-01 | major | auto-fix: makers chase a narrowed coverage red. Fixed (Lead): both maker files.
- prompt-auditor F-02 | major | auto-fix: the light lane could commit on `--changed`. Fixed (Lead): the skill.
- prompt-auditor F-03 | major | auto-fix: testing.md lacked the old_database exception. Fixed (Lead): testing.md; the profile points to it.
- prompt-auditor F-04 | minor | auto-fix: green after a false red; test-lane save skipped. Fixed (Lead): the skill.
- prompt-auditor F-05 | minor | auto-fix: "must pass in full" ambiguous. Fixed (Lead): the skill.
- prompt-auditor F-06 | minor | auto-fix: verify gate failure, no rerun. Fixed (Lead): the skill.
- prompt-auditor F-07 | minor | auto-fix: the software engineer's Bash list lacks the gate command. Fixed (Lead).
- prompt-auditor F-08 | minor | auto-fix: devops on-call gate form. Fixed (Lead).
- prompt-auditor, seen in passing | minor | auto-fix: design Risks bullet against ADR-36. Fixed (Lead). The dangling RK-36 is code-reviewer F-07.
- test-engineer run A | minor | auto-fix: duplicated helpers. Fixed by design D1 and D2.
- test-engineer run C | minor | auto-fix: records-mix coverage. Fixed: design and ADR-36 amended.
- devops-engineer F-01 | major | auto-fix (test dispute, upheld): hard-coded count 8 in `test_lane_ops_shared.py`. Fixed (test engineer run G).
- devops-engineer F-02 | major | auto-fix (test dispute, upheld): hard-coded count 10 in `test_lane_fingerprint.py`. Fixed (test engineer run G).
- Lead L-F01 | minor | backlog B-137: two notebook-kernel tests (`tests/tooling/unit/team/test_run_notebooks_kernel.py`) failed once each in two gate runs under load ("Kernel didn't respond in 60 seconds"); they pass alone. RK-17 says fix, never rerun; the fix belongs to the notebook runner's tests, another module.
- Lead L-F02 | minor | process: the red check accepted `assert 9 == 8` in `test_lane_ops_shared.py` as the right reason without reading the line; it was a hard-coded count (devops F-01 and F-02, upheld; run G fixed).
- Lead L-F03 | minor | process: code-reviewer round 2 F-01 (major) was fixed before G2, while the policy says a second-round major goes under "Decisions for you" unfixed. It is listed there.
- Lead L-F04 | minor | process: the work records list a `[split-test-sets] drafter` run with items B-123 and B-126 that this session did not start (its brief is not in this session's transcript).

Round 2 (reruns on the fixes):
- ux-reviewer rerun | none: all four resolved.
- prompt-auditor rerun F-01 | minor | auto-fix: maker step 4 coverage rerun. Fixed (Lead).
- prompt-auditor rerun F-02 | minor | auto-fix: the profile's gate-command line. Fixed (Lead).
- prompt-auditor rerun F-03 | minor | auto-fix: the skill's green save folder. Fixed (Lead).
- prompt-auditor rerun F-04 | minor | auto-fix: testing.md, helpers count toward the area. Fixed (Lead).
- code-reviewer rerun F-01 | major | auto-fix: `adr_checks.py` and `profile_checks.py` not watched. Fixed (Lead): the profile.
- code-reviewer rerun F-02 | minor | auto-fix: stale signatures in tasks and design. Fixed (Lead).
- code-reviewer rerun F-03 | minor | auto-fix: the same as prompt-auditor rerun F-03; already fixed.

Watchdog: it ran in the background through BUILD and VERIFY (restarted once, task bw858w5u9).

Notices: none failed.

Reinstalls: none.

## Maker edits to watched paths

Changed (17 files changed, 472 insertions(+), 1141 deletions(-)):

```
scripts/flow.py                             |   6 +-
scripts/flow_qa.py                          |   1 +
scripts/lane_ops.py                         |   1 +
scripts/run_gates.py                        |  46 +++-
tests/records/unit/test_arch_docs.py        |  88 +------
tests/records/unit/test_backlog.py          | 237 +-----------------
tests/records/unit/test_team_profile.py     |  82 +------
tests/shared/unit/test_coverage_gate.py     | 145 +++++++++++
tests/tooling/unit/qa/test_fake_clock.py    |  56 +----
tests/tooling/unit/test_flow.py             |  35 +--
tests/tooling/unit/test_guard_makers.py     |  28 +++
tests/tooling/unit/test_lane_fingerprint.py |   2 +-
tests/tooling/unit/test_maker_commands.py   | 145 +----------
tests/tooling/unit/test_maker_lanes.py      | 188 +--------------
tests/tooling/unit/test_qa_files.py         | 356 +---------------------------
tests/tooling/unit/test_run_gates.py        | 192 +++++++++++++--
tests/tooling/unit/test_traceability.py     |   5 -
```

New:
- `tests/tooling/unit/test_gate_sets.py`
- `scripts/gate_sets.py`
- `tests/product/unit/test_clock_reads.py`
- `tests/records/unit/test_qa_records.py`
- `tests/shared/unit/test_arch_docs_shared.py`
- `tests/shared/unit/test_backlog_shared.py`
- `tests/shared/unit/test_fake_clock_shared.py`
- `tests/shared/unit/test_flow_shared.py`
- `tests/shared/unit/test_maker_commands_shared.py`
- `tests/shared/unit/test_maker_lanes_shared.py`
- `tests/shared/unit/test_qa_files_shared.py`
- `tests/shared/unit/test_run_gates_shared.py`
- `tests/shared/unit/test_team_profile_shared.py`
- `tests/shared/unit/test_test_areas.py`
- `tests/shared/unit/test_traceability_shared.py`
- `tests/support/adr_checks.py`
- `tests/support/backlog_checks.py`
- `tests/support/command_tables.py`
- `tests/support/maker_checks.py`
- `tests/support/profile_checks.py`
- `tests/support/qa_checks.py`

## Decisions for you

1. **ADR-36 (proposed):** "A plain gate run stays full; `--changed` runs only the test sets
   the working tree's changes select, for the makers and `green`; VERIFY and `fixes` run the
   full gate". I recommend accepting it, because it records the two choices you made at
   PROPOSE. "accept" accepts it with `supersedes: ADR-26`, and sets ADR-26 to `superseded`.
2. **Risk register** ("accept" applies these):
   - RK-35: status `open` -> `mitigating`; likelihood medium -> low; mitigation -> "reduce:
     done in split-test-sets: the two-area tests moved to `tests/shared` (ADR-36 decision 6),
     the import half is checked by FT-8, review owns file reads, subprocesses and imports
     through `tests/support/`; VERIFY's full gate stays the backstop (ADR-36 decision 7)";
     review -> "when a VERIFY gate fails in a test whose set the changed files did not
     select"; links: + ADR-36.
   - RK-08: mitigation, step 2 -> "area sets by `run_gates.py --changed` for the makers and
     `green` (ADR-36, done in split-test-sets: product only 25.2 s, tooling only 30.2 s,
     records only 5.3 s against about 46 s)"; review: + "or a set's `--changed` median
     above 30 s"; links: + ADR-36.
   - RK-17: links + ADR-36, B-137 (two notebook-kernel tests that time out under load).
   - New RK-36 "A narrowed run fails on coverage the full gate meets": status open,
     likelihood low, impact low, since 2026-12-05 (split-test-sets); statement: "If a line of
     `src/tq` or `scripts` is covered only by another set's tests, then a `--changed` run
     fails on the coverage floor where the full gate passes, and a maker chases a false red
     or removes a needed line, against the lifecycle's turnaround"; mitigation: "reduce: each
     set reached 100% on its own at split-test-sets; the makers' step 3 and `green` check
     a coverage-only failure with one plain run first (ADR-36 Consequences)"; owner:
     solution architect; review: "when a `--changed` run fails on coverage alone"; links:
     ADR-36, ADR-18, B-98.
3. **A second-round major finding that I fixed instead of bringing to you.** The code
   reviewer's rerun found that two checkers moved out of watched test files into
   `tests/support/adr_checks.py` and `profile_checks.py`, which were not watched. The fix
   added both to the profile's watched-at-G2 line, next to `backlog_checks.py` and
   `qa_checks.py`, which are already there. The skill says a second-round major goes to you
   unfixed. I recommend keeping the fix, because it is a two-path addition that follows the
   existing pattern. Reply "revert watched" if you want it undone.

## Team cost

```
Agent cost, change split-test-sets (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 3,049,661 | 2.54 | 1.27 |
| devops-engineer | claude-sonnet-5-5 | medium | 3 | 1,094,521 | 0.53 | 0.18 |
| drafter | claude-sonnet-5-5 | medium | 3 | 4,448,751 | 1.82 | 0.61 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 1,304,042 | 1.33 | 0.66 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 355,713 | 0.01 | 0.01 |
| solution-architect | claude-opus-5-5 | medium | 1 | 189,628 | 0.71 | 0.71 |
| test-engineer | claude-sonnet-5-5 | low | 10 | 10,077,792 | 4.09 | 0.41 |
| ux-reviewer | claude-opus-5-5 | medium | 2 | 270,576 | 0.58 | 0.29 |

Total 11.61 over 24 runs
```

Lead session:

```
Agent cost, run ad48c9ce-bd4e-43e0-8454-88d9a4468a6a (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 39,526,441 | 14.15 | 14.15 |

Total 14.15 over 1 runs
First call: 45,333 tokens of context.
```

The change's KPIs (the `report` task's `change KPIs` step):

```
KPIs of split-test-sets (targets: docs/team/kpis.md)
- Turnaround: 46 min from G1, estimate 50-100: met
- Cost per change: $25.76 (agents $11.61, Lead session $14.15), estimate $18-34: met
- Escaped defects: counted at retros, once found
- QA pack time: 118 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.8 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 55%: not met (≤ 50%)
- Time-box overruns: 0%, 0 of 24 runs: met (≤ 10%)
```

Lead's share of cost 55%: not met. Cause: the Lead made the instruction and docs edits for three review rounds itself (about 20 files, in its lane), and the session ran long enough to be compacted once.

The work table:

```
Agent work, change split-test-sets (USD, API list-price equivalent)

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-123 | drafter | 1 | 0.87 | - | - | 0 |
| B-126 | drafter | 1 | 0.87 | - | - | 0 |
| B-98 | code-reviewer | 2 | 2.54 | - | 12 (2 major, 10 minor) | 0 |
| B-98 | devops-engineer | 3 | 0.53 | 2.1, 3.2 | 2 (2 major) | 7 |
| B-98 | drafter | 3 | 1.82 | - | - | 3 |
| B-98 | prompt-auditor | 2 | 1.33 | - | 12 (3 major, 9 minor) | 0 |
| B-98 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-98 | solution-architect | 1 | 0.71 | - | - | 0 |
| B-98 | test-engineer | 10 | 4.09 | 1.1, 1.2, 2.1, 3.1, 3.2 | 2 (2 minor) | 76 |
| B-98 | ux-reviewer | 2 | 0.58 | - | 4 (4 minor) | 0 |

Total 11.61 over 24 runs
```

Estimate against the actuals (design estimate: medium, $18-34, 50-100 min):
- **Size:** medium, as estimated (one new script, one option, four workflow and guard edits, 18 moved or split test files and 6 support modules; the fixes added no new driver).
- **Cost:** $25.76 against $18-34: inside the range.
- **Time:** 46 minutes from G1 to G2, against 50-100: outside, below the range (faster than estimated).
- The drafter rows for B-123 and B-126 come from a `[split-test-sets]` run this session did not start (see L-F04).

## Tier changes

None.

Reply "accept", or say what to change.
