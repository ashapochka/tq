# Acceptance: tidy-test-support

## Outcome

- **The `/mnt` scenarios can no longer write to a Windows drive** (B-96). They point at
  `/mnt/tq-test-no-such-drive/data`, which no user can create, so a broken refusal fails the
  tests and writes nothing. Their GIVEN lines and the requirement now name the boundary the
  product already uses: a data location that is `/mnt` or inside it. No behavior changed.
- **Shared test support** (B-77): one CLI runner fixture, one hermetic git helper (no
  inherited `GIT_*` variable, its own `HOME` and `XDG_CONFIG_HOME`, no system or global
  configuration), the QA runner fakes and the hook payloads, named in `testing.md`. A
  fitness test makes every test that writes to a git repository use the helper.
- **The layer tests check ADR-04's allowed edges** (B-48), including `from tq import ...`
  and relative imports.
- **B-100 is solved: a test hazard, not a product defect.** The `watch` Ctrl-C test hung
  whenever the test run was started with SIGINT ignored (a background job of a
  non-interactive shell, nohup, some CI runners). It reproduced in 198 of 200 stress runs.
  The test now starts `tq watch` with the default disposition and passes under the same
  condition.

## Demo

```
$ uv run python -c "import signal,subprocess; signal.signal(signal.SIGINT, signal.SIG_IGN); \
    print(subprocess.run(['uv','run','pytest','-q','-p','no:cacheprovider','--no-cov', \
    'tests/e2e/test_watch_e2e.py'],capture_output=True,text=True).stdout.splitlines()[-1])"
1 failed in 20.38s        # before (the Ctrl-C test)
5 passed in 0.96s         # after
$ ls /mnt                 # unchanged by every run: no test location exists there
c  wsl  wslg
```

## Gates

```
ok    uv sync                 0.0s  Checked 24 packages in 0.19ms
ok    ruff check              0.0s  All checks passed!
ok    ruff format --check     0.1s  537 files already formatted
ok    mypy                    0.2s  Success: no issues found in 94 source files
ok    pytest --cov           16.4s  3440 passed in 15.86s | TOTAL 3939 0 948 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.8s  Totals: 11 passed, 0 failed (11 items)
7 of 7 gates passed.
```

QA: the `fixes` task's scripted pass, 151 scenarios: 151 passed, 0 known, 0 failed;
`--check-defects`: 0 open, 0 blocking.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer | opus / medium | 1 (minor) | 1 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 12 (1 major, 11 minor) | 12 | 0 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | 1 (minor) | 1 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 defects, 4 observations | 1 (README) | 1 (B-99) | 0 | 2 (observation 1: wording, done with F-06; 4: as specified) |

## Findings

- spec review F-01 ambiguous-wording minor: "under `/mnt`" left `/mnt` itself open.
  Fixed: the requirement says "a data location that is `/mnt` or inside it", the product's
  own boundary (report `docs/reviews/spec-review/2026-11-30-tidy-test-support.md`).
- code review F-01 test-weakness major: the edge check missed `from tq import render` and
  relative imports. Fixed; mutations adding either form to a storage module are caught.
- code review F-02 correctness minor: the git helper kept inherited `GIT_*` variables.
  Fixed; the helper test with `GIT_CONFIG_COUNT` signing was red on the old helper (exit
  128), then green.
- code review F-03 rule-violation minor: the helper's home was outside `tmp_path`. Fixed
  (the repository folder).
- code review F-04 test-weakness minor: the git fitness check missed bare, string and
  variable forms. Fixed; mutations with a bare `run`, `os.system`, a reassigned and an
  annotated variable are caught. Known limit: an aliased import (`run as r`) is not
  caught. No test does that.
- code review F-05 error-path minor: `preexec_fn` is unsafe with threads. Fixed: the test
  sets `default_int_handler` around `Popen` when SIGINT is ignored.
- code review F-06 rule-violation minor: the records did not match the build. Fixed.
- code review F-07, F-08 readability and simplification minor. Fixed.
- code review round 2, F-01 to F-04 (minor): the `XDG_CONFIG_HOME` line untested, the name
  lookup keeping one value, the helper docstring, and the sort order. Fixed. The
  `XDG_CONFIG_HOME` mutation and the two variable mutations are caught.
- prompt audit F-01 minor: the runner line did not name `make_runner` for another clock.
  Fixed.
- QA R-29 observations: 1 (the proposal said "under `/mnt`" while the requirement says
  "`/mnt` or inside it") is fixed with code review F-06; 2 (README said "refuses /mnt/") is
  fixed; 3 (the `/mnt` refusal comes after the `add` prompt) went to B-99; 4 (`tq when` is
  not refused) matches the spec.
- Seen in passing (code review): QA-155 and QA-156 named run R-26 as their origin. The Lead
  corrected it to R-29.
- Mutations run by the Lead: 14, all caught except the aliased import above. No mutation
  of the `/mnt` refusal was run.
- Process findings, minor (the Lead's): two stress loops of mine were malformed. One set
  its folder variable only inside the background job. The other waited on a pattern that
  matched its own command line, which wasted about 10 minutes. The working script is
  `/tmp/claude-1000/-home-asher-prj-openspectest/41abb679-0d85-41ab-b3f1-53f9cedb28c0/scratchpad/s3/stress.sh`.
- Process: no agent passed its time box.

## Maker edits to watched paths

Changed by the test engineer, each from this change's tasks or findings:
`tests/unit/test_architecture.py`, `tests/unit/test_claude_guard.py`,
`tests/unit/test_guard_makers.py`, `tests/unit/test_lane_fingerprint.py`,
`tests/unit/test_review_diff.py` (helper moves and the edge check). New: none in the
watched list.

## Decisions for you

None.

## Decisions made for you

Taken under the wave-4 authorization (L-51), each reversible:

- **The `/mnt` scenarios' wording changed.** The six GIVEN lines say "under `/mnt`", and
  the requirement says "a data location that is `/mnt` or inside it". This is a contract
  wording change, which would normally come to you. It matches the product exactly and
  changes no behavior.
- **B-100 closed as a test fix.** `tq watch` started with SIGINT ignored keeps ignoring
  Ctrl-C, as Unix programs do. I did not change the product.
- **The checker logic in `test_qa_files.py` stays in that test file**, as the other record
  checkers do. B-77's mention of it is closed for that reason.

## Team cost

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,140,116 | 1.57 | 0.79 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 160,417 | 0.31 | 0.15 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 5,679,570 | 0.24 | 0.24 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 117,454 | 0.27 | 0.27 |
| test-engineer | claude-sonnet-5-5 | low | 6 | 2,674,097 | 1.26 | 0.21 |

Total 3.66 over 12 runs. The work report counts 12; the last test-engineer run reports
after it and is in the ledger at CLOSE. The Lead's session went from 15.28 to 25.04 USD,
so about 9.76 USD for this change; the first call was 44,395 tokens of context. This one
long session now carries three changes (L-01).

Estimate against actuals: size medium (as estimated); cost about $13.42 against $16-32,
below the range; time about 57 min from G1 (16:03) to G2 (17:00) against 40-95, inside.

## Tier changes

None.

Accepted by the Lead under L-51.
