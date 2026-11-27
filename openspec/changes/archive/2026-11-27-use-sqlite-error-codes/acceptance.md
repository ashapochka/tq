# Acceptance: use-sqlite-error-codes

## Outcome

`tq` now recognizes storage failures by SQLite's error codes instead of its message wording,
so a future Python or SQLite release that rewords a message can no longer turn a one-line
refusal into a traceback (RK-02). Every message and exit status stays the same, with one
improvement found in review: a database file with damaged pages used to end in a Python
traceback (the old check looked for the words only on the wrong exception class); it now gets
the one-line "could not be used" message that failure-reporting already requires.

## Demo

Throwaway data directory (`XDG_DATA_HOME` under the scratchpad), never the real one.

```
$ tq add call dentist          # data folder made read-only
tq: Cannot write the task data in <tmp>/tq: check that you may write to that folder and the files in it.
exit 1
$ tq list                      # tq.db replaced by a text file
tq: <tmp>/tq/tq.db is not a tq task database. It has not been changed; move it aside to start a new one.
exit 1
$ tq list                      # pages after the header of tq.db damaged
tq: The task database <tmp>/tq/tq.db could not be used: database disk image is malformed. Check the file and the disk it is on, then try again.
exit 1
--- the same damaged file before this change (HEAD):
sqlite3.DatabaseError: database disk image is malformed      (end of a traceback)
exit 1
```

## Gates

```
ok    uv sync                 0.0s  Checked 22 packages in 0.17ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.1s  394 files already formatted
ok    mypy                    0.1s  Success: no issues found in 77 source files
ok    pytest --cov           44.7s  2787 passed in 44.23s | TOTAL 3097 0 778 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.6s  Totals: 9 passed, 0 failed (9 items)
7 of 7 gates passed.
```

2768 tests before the change, 2787 after (19 added). QA runner: `--all` 82 scenarios, 82
passed (79 before, QA-080 to QA-082 added); `--check-defects` 0 open, 0 blocking (rerun after
the review fixes). No architecture TRIGGER.

Mutations (Lead), each caught and restored:

| Mutation | Caught by |
|---|---|
| D6.1 drop `& 0xFF` in `primary_code` | 4 tests, including the real read-only-folder unit, behavior and end-to-end tests |
| D6.2 drop `SQLITE_LOCKED` from `_LOCKED` | the `SQLITE_LOCKED` coded case |
| D6.3 drop `SQLITE_FULL` from `_FAILED_FILE` | 3 tests, including the real full-database test |
| D6.4 `is_locked` always true in the WAL retry | `test_an_error_other_than_a_lock_is_not_retried` |
| review: drop `SQLITE_CORRUPT` from `_FAILED_FILE` | 3 tests, including the real damaged-page test |
| review: constant detail instead of `str(error)` | the real full-database and damaged-page tests |

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 5 | 4 | 0 | 1 (F-04, second round) | 0 |
| ux-reviewer | opus / medium | 1 | 1 | 0 (its wording part is B-68) | 0 | 0 |
| prompt audit (general-purpose, 2 runs) | opus / high | 3 | 3 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 defects, 2 observations | 0 | 1 | 0 | 1 |

## Findings

- code-reviewer F-01 contract-drift | major | auto-fix: a real damaged database (`SQLITE_CORRUPT`, raised as `DatabaseError`) used to end in a traceback and is now reported in one line, so "no behavior changes" was false. The new behavior is what failure-reporting's "SHALL print no program traceback" already requires. Fixed: proposal, design D2 and D5 and ADR-16 record it; the "malformed" test row raises `DatabaseError`; a real damaged-page test was added. The advice wording for a damaged file is backlog B-68.
- ux-reviewer F-01 contract-drift | major | auto-fix: the same finding as code-reviewer F-01, with the advice point ("then try again" does not mend a damaged file) sent to B-68.
- code-reviewer F-02 test-weakness | minor | auto-fix: the full-database test matched "full", which the path also held; it now matches SQLite's detail on `limited.db`.
- code-reviewer F-03 simplification | minor | auto-fix: `SQLITE_CANTOPEN` joined `_FAILED_FILE`; one branch instead of two.
- code-reviewer F-05 contract-drift | minor | auto-fix (Lead): the design's code block now shows the shipped constant; a sentence moved out of a list.
- code-reviewer F-04 readability | minor | auto-fix after "accept" (Decisions 1; one software-engineer run, fingerprint unchanged, gates 7 of 7): `DatabaseFailedError`'s docstring and the `Raises:` line of `reported_as_tq_errors` say "read or written", the constant says "open, read or write".
- prompt audit F-01, F-02, F-03 | minor | auto-fix (Lead): the storage rule says "primary result code", warns off comparing `sqlite_errorcode` directly, says an error without a code is left alone, and names `is_locked` as the WAL-retry condition. The rerun found no findings.
- qa-engineer observation 1 | dismissed: nine storage branches the runner cannot produce (permissions on one file, locks, full disk, I/O errors) are checked only below the QA layer; the unit tests and the mutations above cover them, and the runner gaps are B-20.
- qa-engineer observation 2 | backlog B-20 (added to its why): `PLAN.md` and `STRUCTURE.md` are not in `qa/areas.json`, so a plan edit makes `--since` run every scenario.
- code-reviewer, seen in passing | backlog B-20 (added): QA-082's second command runs with an open pipe and repeats QA-080.
- Process: the first software-engineer run did not run the red tests alone before coding (it ran the full gates after); the Lead had run them red, so nothing was lost.

## Maker edits to watched paths

None (`git diff --stat` and new files for the profile's watched paths are empty).

## Decisions for you

1. **F-04 (two docstrings).** I recommend that "accept" includes a one-run software-engineer fix
   before the CLOSE commit ("The file could not be opened, read or written" in both places),
   about 0.10 USD, because it is a two-line, in-scope wording fix and the lifecycle sends a
   second round of findings to you rather than fixing it unasked.
2. **The damaged-database change.** I treated it as a fix under the existing requirement (no
   new scenario now), because the requirement already forbids the traceback; B-68 adds the
   scenario and decides the advice in close-spec-gaps. Say if you would rather keep this change
   strictly behavior-neutral (drop `SQLITE_CORRUPT`, back to the traceback).
3. **RK-02**, a change to an existing register entry: `status: accepted` -> `status: closed`,
   with the change's commit (L-30). "accept" applies it.

## Team cost

Agent cost, change use-sqlite-error-codes (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 556,916 | 0.99 | 0.49 |
| general-purpose | claude-opus-5-5 | high | 2 | 204,060 | 0.46 | 0.23 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 845,371 | 0.03 | 0.03 |
| software-engineer | claude-sonnet-5-5 | medium | 2 | 163,737 | 0.15 | 0.08 |
| test-engineer | claude-sonnet-5-5 | medium | 2 | 290,551 | 0.30 | 0.15 |
| ux-reviewer | claude-opus-5-5 | medium | 1 | 163,591 | 0.29 | 0.29 |

Total 2.22 over 10 runs

Lead (session ba05614c-81c3-412d-9e6c-1696fc509b9d, whole session including PROPOSE): 1 run,
8,248,037 tokens, 3.71 USD. First call: 43,473 tokens of context (below 50,000).

Agent work, change use-sqlite-error-codes

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-65 | code-reviewer | 2 | 0.99 | - | 5 (1 major, 4 minor) | 0 |
| B-65 | general-purpose | 2 | 0.46 | - | 3 (3 minor) | 0 |
| B-65 | qa-engineer | 1 | 0.03 | - | - | 4 |
| B-65 | software-engineer | 2 | 0.15 | 1.2 | - | 4 |
| B-65 | test-engineer | 2 | 0.30 | 1.1 | - | 4 |
| B-65 | ux-reviewer | 1 | 0.29 | - | 1 (1 major) | 0 |

Every run has a work record.

QA trial (haiku / high, first of two changes): 1 run, 0.03 USD (the last six sonnet runs in the
ledger cost 0.09 to 0.70 USD each), 845k tokens; 3 scenarios added, no defects, two useful observations.
No escape in its lane: the damaged-page path is one the runner cannot produce (B-20, B-68).

Estimate against actuals:

| | Estimate | Actual | |
|---|---|---|---|
| Size | small | small (1 group, 2 maker pairs counting the review fixes, 12 files besides the change's own and the ledgers) | inside |
| Cost | 7-13 USD | 5.93 USD (agents 2.22 + Lead 3.71) | below the range |
| Time, G1 to G2 | 25-60 min | 14 min | below the range |

Both fell below the range because the agent runs were cheap (QA on haiku, small diffs); the
comparables were larger changes with older tiers.

## Tier changes

None in this change. The QA engineer's haiku / high trial was set at the grooming after R-03;
this is its first run.

Reply "accept", or say what to change.

- Final cost after the F-04 fix and CLOSE harvest: agents 2.27 USD over 11 runs, Lead
  4.85 USD (whole session): 7.12 USD, inside the 7–13 estimate.

Accepted by the user, with the Lead's recommendations (F-04 fixed before the commit; the
damaged-database fix kept under the existing requirement, B-68; RK-02 closed).
