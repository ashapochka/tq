# Acceptance: add-security-architect

## Outcome
The team has a security architect. It is a read-only agent on opus/medium with its own skill, `security-review`, and it reviews in two modes:
- **Full:** at every retro (`team-retro` step 7).
- **Focused:** at PROPOSE, before a change that adds network access, a secret or a dependency (`propose.md` step 5).

Its findings cite OWASP ASVS, the OWASP Top 10, the CWE Top 25, the OWASP Top 10 for LLM apps, NIST SSDF and LINDDUN. It proposes probes, and the Lead has them run on a throwaway folder in the scratchpad. Each report is saved as a record in `docs/reviews/security/`.

A blocker it finds holds the change's G2 until it is fixed or you waive it, also in a run you picked. The phase guard refuses the archive while `acceptance.md` lists an open blocker. After a waiver, only your own "accept" opens CLOSE.

The gates gained a secret scan: gitleaks v8.30.1 from a hash-pinned wheel, run by `scripts/secret_scan.py` over the files a commit could carry. Before each run it checks the binary's sha256. It ignores any config, ignore file or `GITLEAKS_*` variable the repository or the environment could use to silence it (ADR-46, proposed). The one-time scan of the whole history found no leaks in 308 commits.

This change's own first focused review found 2 major and 6 minor findings, and no blocker. Seven were fixed and one dismissed.

The edited agent file `.claude/agents/security-architect.md` takes effect from the next session: this session runs the text it loaded.

## Demo
Not a product change: `tq` is untouched (QA pack 244 of 244). The gate's two modes, run on 2026-12-13T13:32Z:

```
$ uv run python scripts/secret_scan.py
secret scan: no leaks in 1346 files
exit 0
$ uv run python scripts/secret_scan.py --history
secret scan: no leaks in 308 commits
exit 0
```

## Gates
Last gate run (fixes task, after the user's 1a fixes), logs in /tmp/gates-z5u73995: 8 of 8 gates passed.

- uv sync: resolved 73 packages, checked 70 packages
- ruff check: All checks passed!
- ruff format --check: 1197 files already formatted
- mypy: Success: no issues found in 182 source files
- secret scan: no leaks in 1347 files; history run: no leaks in 308 commits
- pytest --cov: 6892 passed in 87.94s; total coverage 100.00% (required 100.0% reached)
- traceability: OK, every checked spec scenario has a Gherkin scenario
- openspec validate --all --strict: 16 passed, 0 failed (16 items)

QA: scripted pass 244 scenarios, 244 passed, 0 known, 0 failed, 0 fixed? (the QA runner's own wording for scenarios that may have been fixed). Defect check: 0 open, 0 blocking. QA engineer smoke: 3 of 3, no defect.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| security-architect (focused review, 1 run) | opus / medium | 8 (2 major, 6 minor) | 7 | 0 | 0 | 1 |
| code-reviewer (2 runs) | opus / high | 17 (2 major, 15 minor) | 14 | 0 | 2 | 1 |
| solution-architect review (2 runs) | opus / medium | 8 (2 major, 6 minor) | 7 | 0 | 1 | 0 |
| prompt-auditor (2 runs) | opus / high | 15 (5 major, 10 minor) | 13 | 0 | 2 | 0 |
| qa-engineer (1 run) | haiku / high | 0 | 0 | 0 | 0 | 0 |
| devops-engineer (5 runs) | sonnet / medium | 3 (3 minor) | 3 | 0 | 0 | 0 |
| test-engineer (7 runs) | sonnet / low | 2 (2 minor) | 1 | 0 | 0 | 1 |
| general-purpose, no backlog item (6 runs) | sonnet / medium | 9 (4 blocker, 2 major, 3 minor) | 0 | 0 | 0 | 9 |

The counts come from the Lead's triage list and the report task's work-records table. The devops engineer's three were gaps it reported (a map line naming `.gitleaksignore`, a records test reading `scripts/`, an import order): all fixed. The test engineer's two doubts: the tree-copy function now has a name (`copy_tree`), fixed; the absolute-fingerprint row may pass for another reason, dismissed: the copy's listing test now checks directly that no `.gitleaksignore` is loaded. The no-item general-purpose findings are the outputs of the evals' runs (`evals.md`: the security architect's baseline and with-file runs on planted prompts), not findings on this change: dismissed. A mutation run (general-purpose, sonnet) was blocked at step 1 by the auto-mode check; 9 mutations were not run.

## Findings
Security review (record docs/reviews/security/2026-12-11-add-security-architect.md; no blocker):
- F-01 major, F-02 major: auto-fixed. F-03, F-04, F-06, F-07, F-08 minor: auto-fixed.
- F-05 minor: dismissed. The scan is a check input watched at G2; protecting it would break ADR-31.
- Probes P1 and P2 were run by the Lead on throwaway repos and both confirmed the findings.

Code reviewer:
- Round 1: F-01..F-07 and F-09 minor, auto-fixed. F-08 minor dismissed: the blank docstring line was removed on purpose to keep guard_makers.py at the 200-line limit, and the docstring is never rendered.
- Round 2: F-01 major escalated (the shared blocker test fails from PROPOSE to G2 when a blocker exists, since there is no acceptance report yet). F-02 major escalated (the -r2 record name). F-03..F-08 minor auto-fixed (one list-mark definition; .gitleaksignore copied under another name and scanned; stricter unreadable-binary assertion; broken() and ROOT reuse; pin test renamed; docstring typo).

Solution architect:
- Round 1: F-01 major auto-fixed (waiver contract into the ADR-42 note, accept.md and its own denial). F-02..F-06 minor auto-fixed (F-06: the scan split by job into secret_scan_files.py). ADR-46 proposed; RK-53 proposed.
- Round 2: F-07 major escalated (the same as code reviewer round 2 F-02, the -r2 name). F-08 minor auto-fixed in the shared test.

Prompt auditor:
- Round 1: F-01, F-02, F-03 major and F-04..F-12 minor, all auto-fixed.
- Round 2: F-01 major escalated (a waiver does not update the record's Decisions line, which the shared test checks). F-02 major escalated (`<record file>` must be the bare file name). F-03 minor auto-fixed.

Process findings (all minor):
- Time-box overrun: devops-engineer 731.9 min against a box of 10. Cause: the session was paused about 12 hours while it ran; it finished within its box after the resume. Dismissed: the session's pause, not the run, caused it.
- 4 runs without a work record, all marked `missing` in records/team/work-records.csv. They had no backlog item because they had no record. Dismissed as one-offs, counted by the retro's KPIs: the three general-purpose runs are the evals' runs, which the Lead started without the work-record instruction (the Lead's finding); the test engineer's run left out its record (the agent's).
  - general-purpose, run a2ee404a4aa36a73f, 2026-12-11: missing.
  - general-purpose, run a95592f8d496f92a7, 2026-12-11: missing.
  - general-purpose, run aad12261db0109a27, 2026-12-11: missing.
  - test-engineer, run ae7c62e1f12acc591, 2026-12-13: missing (it wrote 5 test files).
  - The mutation run's record has `backlog: B-172` (a general-purpose row with a record), so it is not among them.
- Mutation run blocked at step 1 by the auto-mode check (bulk copy into its worktree); 9 mutations not run; waits for the user. Went to: Decisions for you, item 2.
- Watchdog: it ran for every unattended stretch of this session part and was alive across the pause. No notice failed.
- Reinstalls: none.
- Minor note (devops, not a reviewer finding): a real top-level file named gitleaksignore.txt would collide with the copy of .gitleaksignore. This is rare and left as is.

## Security
The focused review (`2026-12-11-add-security-architect.md`) rated no finding blocker: no line is owed here.

## Maker edits to watched paths
Changed (`git diff --stat`): 10 files changed, 150 insertions(+), 7 deletions(-)

```
 pyproject.toml                                 |   1 +
 scripts/lane_ops.py                            |   2 +
 scripts/run_gates.py                           |   1 +
 tests/records/unit/test_team_docs.py           |   1 +
 tests/shared/unit/test_maker_lanes_shared.py   |   2 +
 tests/shared/unit/test_run_gates_shared.py     |   2 +-
 tests/shared/unit/test_structure_map_shared.py |   1 +
 tests/tooling/unit/test_guard_makers.py        |   1 +
 tests/tooling/unit/test_guard_phase.py         | 128 ++++++++++++++++++++++++-
 tests/tooling/unit/test_run_gates.py           |  18 +++-
```

New:

```
tests/tooling/unit/test_secret_scan.py
scripts/secret_scan.py
scripts/secret_scan_files.py
tests/records/unit/test_security_reviews.py
tests/shared/unit/test_gitleaks_pin_shared.py
tests/shared/unit/test_security_reviews_shared.py
```

## Decisions for you
1. **The new records check that ties a review's blockers to the acceptance report** (`tests/shared/unit/test_security_reviews_shared.py`, added in VERIFY at the solution architect's request). The second review round found four gaps in it and in the wording of `accept.md` it reads. By the findings policy, second-round majors are not fixed without you:
   - It fails the gate from PROPOSE until G2 whenever a review has a blocker, because no acceptance report exists yet (code reviewer F-01).
   - It reads a second same-day record `<date>-<change>-r2.md` as change `<change>-r2`, so it can never settle that record's blockers (code reviewer F-02, solution architect F-07).
   - `accept.md` tells me to rewrite the acceptance line after your waiver, but not the record's decision line, which the check compares (prompt auditor F-01).
   - `<record file>` does not say "the bare file name, no backticks", and the check compares it word for word (prompt auditor F-02).
   No real record has a blocker today, so nothing fails now; the first real blocker would.
   I recommend fixing all four in this change because each is small: skip a live change that has no report yet, strip `-rN` from the name, and add two sentences to `accept.md`. That is one test-engineer run, my wording, and a gate run; about $3-5 and 15-25 min.
2. **The mutation run.** Auto mode's check denied its first step: copying the 49 changed files from `~/prj/tq` into its own throwaway git worktree and running `uv sync` there. None of its 9 mutations ran. Without them, the proof that this round's test fixes can fail is missing:
   - the records checker's two rules;
   - the guard's list-mark, bold and waiver rules;
   - the scan's `.gitleaksignore`, symlink and `GITLEAKS_*` rules.
   I recommend approving that copy, so the run proves them before CLOSE.
3. **ADR-46, "Secret scan with gitleaks" (proposed).** It records the pinned wheel, the hash check, the scan modes and the anti-silencing rules. I recommend accepting it: the spike, the probes and the tests back it. "accept" sets it to accepted.
4. **The risk register** (already written in `docs/architecture/risks.md` as drafts; "accept" keeps them, anything else takes them out).
   - New RK-53, the third-party gitleaks wheel: likelihood low, impact high. Mitigated by `uv.lock`'s hash pin, the binary's sha256 check, and the test tying the pin to `GITLEAKS_VERSION`. Owner: Lead.
   - RK-21 and RK-41 gain the secret-scan gate and the security reviews in their mitigation lines.
   I recommend accepting all three; "accept" applies them.

## Team cost
Agent cost, change add-security-architect (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,230,837 | 2.02 | 1.01 |
| devops-engineer | claude-sonnet-5-5 | medium | 5 | 1,895,097 | 0.96 | 0.19 |
| drafter | claude-sonnet-5-5 | medium | 4 | 2,092,754 | 1.55 | 0.39 |
| general-purpose | claude-sonnet-5-5 | medium | 9 | 1,186,021 | 1.20 | 0.13 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 778,816 | 1.45 | 0.72 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 359,715 | 0.01 | 0.01 |
| security-architect | claude-opus-5-5 | medium | 1 | 327,932 | 0.70 | 0.70 |
| solution-architect | claude-opus-5-5 | medium | 2 | 1,560,812 | 1.59 | 0.79 |
| stack-evaluator | claude-opus-5-5 | high | 1 | 1,112,700 | 1.21 | 1.21 |
| test-engineer | claude-sonnet-5-5 | low | 7 | 4,098,165 | 2.08 | 0.30 |

Total 12.77 over 34 runs

Lead session cost, run 4f01a4fd-7f4d-48d9-a6e5-93c523e28c5b (first call: 47,593 tokens of context):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 105,595,546 | 42.40 | 42.40 |

Total 42.40 over 1 runs

change KPIs:
```
KPIs of add-security-architect (targets: docs/team/kpis.md)
Lead: $22.45, this change's part of session 4f01a4fd ($42.40 in all)
- Turnaround: 2702 min from G1, estimate 55-110: not met
- Cost per change: $35.23 (agents $12.77, Lead $22.45), estimate $25-45: met
- Escaped defects: counted at retros, once found
- QA pack time: 132 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.6 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost in team changes: 64%: met (≤ 70%)
- Time-box overruns: 3%, 1 of 34 runs: met (≤ 10%); over: devops-engineer 731.9 min (box 10)
```

KPIs not met:
- Turnaround, 2702 min against 55-110: the session was paused about 12 hours (and over two calendar days) while a devops run was in flight; the work itself took far less.
- Time-box overrun of the devops-engineer (731.9 min, box 10): the same pause; the run finished within its box once the session resumed.

Agent work, change add-security-architect (USD, API list-price equivalent):

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-172 | code-reviewer | 2 | 2.02 | - | 17 (2 major, 15 minor) | 0 |
| B-172 | devops-engineer | 5 | 0.96 | 1.2 | 3 (3 minor) | 10 |
| B-172 | drafter | 4 | 1.55 | 3.3, 3.4 | - | 4 |
| B-172 | general-purpose | 3 | 0.42 | - | - | 0 |
| B-172 | prompt-auditor | 2 | 1.45 | - | 15 (5 major, 10 minor) | 0 |
| B-172 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-172 | security-architect | 1 | 0.70 | - | 8 (2 major, 6 minor) | 0 |
| B-172 | solution-architect | 2 | 1.59 | - | 8 (2 major, 6 minor) | 0 |
| B-172 | stack-evaluator | 1 | 1.21 | - | - | 0 |
| B-172 | test-engineer | 6 | 1.83 | 1.1, 2.1 | 2 (2 minor) | 22 |
| no item | general-purpose | 6 | 0.78 | - | 9 (4 blocker, 2 major, 3 minor) | 0 |
| no item | test-engineer | 1 | 0.25 | - | - | 5 |

Total 12.77 over 34 runs; 4 runs without a record (named under Findings).

Estimate against actuals (design.md, Estimate: large, $25-45, 55-110 min):
- Size: large, as estimated.
- Cost: $35.23 (agents $12.77, Lead $22.45), inside $25-45.
- Time: 2702 min, outside 55-110 (the session pause, as above).

## The user's answers (2026-12-13)

"1a, 2a, accept":
- 1a: the four gaps were fixed in this change. The records check skips a live change that has no acceptance report yet (an empty one still fails), and reads `<change>` from `<date>-<change>-rN.md`. `accept.md` says that `<record file>` is the bare file name and that a waiver also rewrites the record's decision line. The prompt auditor checked that edit before the commit.
- 2a: the mutation run ran after the 1a fixes and caught 10 of 11 mutations. Mutation 8 survived: it keeps the `GITLEAKS_*` variables, but `--config` already wins over `GITLEAKS_CONFIG`. A new test, `test_no_gitleaks_variable_reaches_the_binary`, now pins the filter design D3 states; the Lead ran mutation 8 against it, and it was caught. A gate run during the mutation run read the run's worktree under `.claude/worktrees/` and failed two tests; both now skip that folder (`test_gitleaks_pin_shared.py`, and the older `test_arch_docs_shared.py`).
- accept: ADR-46 set to accepted. RK-53 and the RK-21 and RK-41 lines kept.

## Tier changes
None. The security architect's tier, opus / medium, is the one you chose in the interview (9b).

Reply "accept", or say what to change.
