# Acceptance: add-workflow-script

## Outcome

Two things changed for the team. Nothing in `tq` changed.

1. **The workflow tasks (ADR-23, B-72).** `uv run python scripts/flow.py <task>` runs the
   steps I used to run one by one:
   - `red`: after the test engineer's run;
   - `green`: after the software engineer's run;
   - `verify`: the review diff and the architecture candidates;
   - `fixes`: the gates, QA's full pass, the defect check and the diff for the rerun;
   - `qa-start` and `qa-end`: around the QA run;
   - `report`: the G2 figures.

   Each task prints one line per step and stops at the first unexpected result. The QA pass
   in `fixes` and `qa-end` is the exception: it reports FAIL and lets the defect check still
   run. The `red` step expects every red test to fail and prints each failure line. The
   lifecycle, the QA command and the profile now require the tasks. The script's three files
   are protected guard scripts.
2. **The builders can search (your request during BUILD, L-41).** The test and software
   engineers may now run one read-only search command: `grep`, `ls`, `cat`, `head`, `wc`,
   `find` without its acting options, and `tail` without `-f`. Shell characters are allowed
   only inside single quotes. Before this, their Bash guard refused every search, so they
   read whole files. The new guard is `scripts/guard_search.py`, and ADR-19 has a dated
   amendment. Their agent files say so, from the next session (L-37). The QA engineer keeps
   its narrower shell, since it is black-box (ADR-12).

## Demo

This change's own VERIFY ran through the new tasks:

```
$ uv run python scripts/flow.py verify HEAD <scratchpad>/awf-verify
ok    review diff                 0.1s  wrote .../awf-verify/review.diff: 19 files, +1457 -54
ok    architecture candidates     0.1s  no TRIGGER
2 of 2 steps passed.

$ uv run python scripts/flow.py qa-end <scratchpad>/awf-qa
ok    qa baseline check     0.0s  unchanged since the baseline
ok    qa scripted pass     28.8s  93 scenarios: 92 passed, 1 known, 0 failed, 0 fixed?
ok    qa defect check       0.0s  1 open, 0 blocking
3 of 3 steps passed.

$ uv run python scripts/flow.py fixes <scratchpad>/awf-verify/review.snap <scratchpad>/awf-fix2.diff
ok    gates                51.8s  7 of 7 gates passed.
ok    qa scripted pass     29.5s  93 scenarios: 92 passed, 1 known, 0 failed, 0 fixed?
ok    qa defect check       0.1s  1 open, 0 blocking
ok    review diff since     0.0s  wrote .../awf-fix2.diff: 15 files, +139 -66
4 of 4 steps passed.
```

The G2 figures below come from one `report` call.

## Gates

```
ok    uv sync                 0.0s  Checked 22 packages
ok    ruff check              0.0s  All checks passed!
ok    ruff format --check     0.0s  445 files already formatted
ok    mypy                    0.1s  Success: no issues found in 87 source files
ok    pytest --cov           51.8s  3451 passed | TOTAL 3776 0 980 0 100%
ok    traceability            0.1s  Traceability OK
ok    openspec validate       0.5s  Totals: 9 passed, 0 failed (9 items)
7 of 7 gates passed.
```

QA, through `qa-start` and `qa-end`:
- scripted pass `--since HEAD`: 3 of 3 passed;
- `--all`: 93 scenarios, 92 passed, 1 known (D-11), 0 failed;
- `--check-defects`: 1 open, 0 blocking.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| test-engineer (3 runs, two resumed) | sonnet / low (trial) | 0 disputes | – | – | – | – |
| software-engineer | sonnet / medium | 0 (2 design gaps reported, both corrected in the design) | – | – | – | – |
| code-reviewer (2 runs) | opus / high | 13 (1 blocker, 1 major, 11 minor) | 13 | 0 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | 9 (2 major, 7 minor) | 8 | 0 | 1 (F-07, a permission change) | 0 |
| qa-engineer | haiku / high | 0 defects, 2 observations | 0 | 1 (already B-69) | 0 | 1 |
| solution-architect | not run | no TRIGGER | – | – | – | – |
| ux-reviewer | not run | no user-visible text path | – | – | – | – |

## Findings

Code review, first round (all auto-fixed: tests by the test engineer, seen red first; the
code by the Lead, because the files are protected):
- **F-01 security | major.** The search guard could be bypassed with `grep "x'$(touch y)'z" f`
  or `grep \'$(touch y)\' f`, which run the substitution.
  - The reviewer suggested escalating, because the hole was in design D10's own rule.
  - I fixed it myself: D10 is the design, my lane, not a spec, and the fix only tightens the
    guard you asked for. Double quotes and backslashes are now refused outside single
    quotes.
  - The `shlex.split` error branch became unreachable and was removed.
- **F-02 error-path | blocker.** `qa-start` crashed with a traceback, and `verify` failed, on
  the new folder the QA command names. Both now create their folders.
- **F-03 security | minor.** `tail --f` (a `--follow` abbreviation) slipped through. Now any
  option word holding `f` or `F` is refused.
- **F-04 readability | minor.** The `red` and `green` folder arguments read as lane roots. They
  are now named fingerprint folders in the code, the profile and the tests.
- **F-05 correctness | minor.** A folder id matched none of its tests. `covers` now takes one.
- **F-06 test-weakness | minor.** The `OSError` test is parametrized with `PermissionError`.
  Its proposed mutation (`except FileNotFoundError`) now fails a test.
- **F-07 rule-violation | minor.** The three new test files joined the profile's watched list.
- **F-08 rule-violation | minor.** Design D6 says CLOSE is unchanged: its harvest is one call.
- **F-09 readability | minor.** The guard's docstring and design D10 now describe where the
  search check sits.

Code review, second round (minor, fixed before G2):
- F-01: `flow.py`'s usage text uses the fingerprint-folder names.
- F-02: `flow_steps.py`'s module docstring and the design's `run_steps` line mention
  `stop=False`.
- F-03: the profile says ids may be folder, file or node ids.
- F-04: `_steps`' docstring says `verify` creates its out-dir.

Mutations run by the Lead, each caught:
- the `shlex` error branch kept with `return True` (before it became unreachable);
- `except FileNotFoundError`;
- reverting `failed = not verdict.ok and step.stop`;
- removing `verify`'s `mkdir`.

Prompt audit, first round:
- **F-01 contradiction | major.** Both builder agent files still said their Bash could not
  search. Fixed in both, and in L-41's applied in.
- **F-02 contradiction | major.** A failing QA pass, such as a known defect that was just
  fixed, would stop `fixes` and `qa-end` before the defect check and the diff. Fixed in code:
  a `Step.stop` field, with `stop=False` on that pass, and the lifecycle and QA command say so.
- **F-03 minor.** The profile names `verify`'s snapshot path.
- **F-04 minor.** Folder creation is done in code (code review F-02).
- **F-05 minor.** The `red` save sentence now separates a failed red run from a failed
  fingerprint check (step 4).
- **F-06 minor.** The gates rerun and the reruns' diffs are now unambiguous.
- **F-07 minor, escalated.** The QA command's `allowed-tools` line does not list `flow.py`. See
  Decisions.
- **F-08 minor.** The profile's guard roles name `scripts/guard_search.py`.

Prompt audit, second round:
- F-01 minor: the builders' agent files now list every shell character a pattern must
  single-quote, and the "no `$` or parentheses" rule notes the exception. Fixed.

Seen in passing:
- Dismissed: L-41 is `applied` from the start, as user corrections are (L-40 was too).
- Noted: the makers' frontmatter still lists `Grep` and `Glob`, which this Claude Code version
  does not provide. Harmless, and left as is.

QA (R-19):
- Observation 1, the done-view tie order: already B-69 (F-02 of the whole-spec review).
- Observation 2, `--explore` takes relative paths only: dismissed, a runner note already in
  R-16.

Found during BUILD (Lead and makers):
- `flow.py` reached 237 lines, so three helpers moved to `flow_steps.py` (design D1, corrected
  during apply).
- pytest prints a test outside the current folder by a relative path, which `red_judge` now
  makes absolute (D3, corrected).
- Ruff counts a new module as first-party only once it exists, so each test file's import
  order needed one follow-up run.
- One coverage gap (an unbalanced quote) needed one row, proven by a mutation.
- `guard_makers.py` hit the complexity limit, so the search check moved to `maker_allows`.
- `test_claude_guard.py` used `ls` as its denied example, which is now allowed; it uses
  `sed -i`.
- Process: you asked mid-BUILD for the builders to be able to search. It was folded into this
  change as task group 5, with your correction recorded as L-41.

Time boxes: none passed:
- test engineer: 2.9, 0.6 and 0.9 min, plus two short resumed runs;
- software engineer: 6.4 min;
- code reviewer: 4.7 and 1.6 min;
- prompt auditor: 4.8 and 1.4 min;
- QA: 1.5 min.

## Maker edits to watched paths

From the `report` task:
- `tests/unit/test_guard_makers.py` (+35 -1): search rows, reasons, the protected list (task 2.1
  and group 5).
- `tests/unit/test_claude_guard.py` (+1 -1): the denied example changed from `ls` to
  `sed -i s/a/b/ x`, since `ls` is now an allowed search (D10).
- New: `tests/unit/test_flow.py`, `tests/unit/test_flow_red.py`,
  `tests/unit/test_guard_search.py`.

## Decisions for you

1. **The QA command's `allowed-tools` (prompt audit F-07).** Its line still pre-approves
   `qa_run.py` and `git status`, but its steps now run `flow.py qa-start` and `qa-end`. In this
   session's mode no prompt appeared. I recommend leaving it as it is, unless a `/qa` run
   prompts, because changing it is a permission change and CLAUDE.md reserves those for your
   request. Say "allow flow in qa" and I'll replace `Bash(uv run python scripts/qa_run.py *)
   Bash(git status *)` with `Bash(uv run python scripts/flow.py *) Bash(uv run python
   scripts/qa_run.py *)`.
2. **The search guard was tightened on my own call (code review F-01).** I fixed the hole
   instead of escalating it. A pattern with `"` or `\` must now be single-quoted. Say if you
   would rather have looked at it first.
3. **RK-07 (written at PROPOSE):** the red step reads pytest's summary format. It is open,
   low/medium, owner the Lead, reviewed when pytest is upgraded. "accept" keeps it.
4. **ADR-19's dated amendment** (the makers' read-only search). "accept" keeps it; no new ADR.

## After your G2 answer

You answered "accept in general" and asked for two more things. Both are built:

- **Group 6: every hooked agent can search.** The QA engineer's shell (`qa-bash`) gets the same
  one read-only search as the builders. Its black-box rule stays an instruction: it never
  searches the source or the tests, and its Read tool was never hooked anyway. ADR-12 has a
  dated amendment, and L-41 records your words.
  - One guard test had pinned that QA may not `cat` the real database. Reading cannot change
    the database, so the row became a write to it (`sed -i ...`), which stays denied.
- **Group 7: no more false prompts from the real-data guard.** All three prompts this session
  came from my own `python3 - <<'EOF'` edits whose text mentioned `tq` in prose.
  - The guard now reads Python code by its tokens, in a new protected
    `scripts/guard_python.py`. A string counts when tq is a command word in it: at the start,
    after `;`, `&&`, `|`, `(` or `$(`, or after a wrapper such as `uv run`, `env`, `sudo` or
    `timeout 60`. It also counts when it names `tq.cli`, `-m tq`, `import tq` or `from tq`.
    Prose such as "every `tq` run" passes.
  - I no longer use heredoc edits (L-43, and my memory note).

Reviews of groups 6 and 7 (code reviewer, 1 run and 1 rerun):
- **F-01 correctness | major.** My first D12 rule only counted a string starting with tq, so
  `os.system("uv run tq list")` and `runpy.run_module("tq.cli")` would have run without a
  prompt. Fixed (the patterns moved to `guard_python.py`), with 11 rows seen red first. The
  mutation that drops the new rule fails 15 tests.
- **F-02 test-weakness | minor.** String prefixes, triple quotes and leading spaces had no
  rows. Fixed.
- **F-03 | minor, dismissed.** The f-string branch needs Python 3.12. The gates run on 3.13,
  and under 3.11 f-strings take the plain-string rule.
- **F-04 docs-sync | minor.** The `guard_embedded` and `guard_search` docstrings, and the
  profile's guard roles and QA guard line. Fixed.
- **R-01 correctness | major, second round.** Forms still let through: a wrapper with a value
  (`timeout 60 tq`), an escaped `\n`, `from tq import`, a nested f-string, `tq>out`. I asked
  you; you chose "fix it now". Fixed, with 9 rows seen red first.
- **R-02 test-weakness | minor.** No test named `guard_python.py` as protected. It is named
  now, and its test file joined the watched list.

Gates after the last fix: 7 of 7 (pytest 3496 passed, 100% branch coverage). QA's full pass:
93 scenarios, 92 passed, 1 known, 0 failed. Defect check: 1 open, 0 blocking (the `fixes`
task).

## Team cost

```
Agent cost, change add-workflow-script (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,590,245 | 1.75 | 0.87 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 2,422,680 | 1.73 | 0.87 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 698,512 | 0.02 | 0.02 |
| software-engineer | claude-sonnet-5-5 | medium | 1 | 1,929,184 | 0.67 | 0.67 |
| test-engineer | claude-sonnet-5-5 | low | 3 | 1,581,738 | 0.97 | 0.32 |

Total 5.13 over 9 runs
```

Lead, this session (`report --run fb9f945a-a110-4825-b843-e9bd6630d3d8`): $19.39, opus / high,
first call 44,020 tokens. The session also ran retro R-04, its grooming and
choose-workflow-engine, which had used $5.34 by that change's G2. That leaves about $14.05
for this change.

```
Agent work, change add-workflow-script

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-72 | code-reviewer | 2 | 1.75 | - | 13 (1 blocker, 1 major, 11 minor) | 0 |
| B-72 | prompt-auditor | 2 | 1.73 | - | 9 (2 major, 7 minor) | 0 |
| B-72 | qa-engineer | 1 | 0.02 | - | - | 2 |
| B-72 | software-engineer | 1 | 0.67 | 1.2 | - | 3 |
| B-72 | test-engineer | 3 | 0.97 | 1.1, 2.1, 5.1 | - | 9 |

Total 5.13 over 9 runs
```

Every run ended with a work record.

**The test engineer's sonnet / low trial, first change.** It made 3 runs, plus two short
resumed runs, at $0.32 a run, against $0.50 at R-04 on medium. Every red test was red for its
stated reason, and it raised no dispute. The two follow-ups it needed came from new modules
(the import order) and one coverage row, not from misread scenarios.

Estimate against actuals (medium, $15-25, 20-50 min):
- **Size:** medium, inside. 4 task groups were planned as 3, with group 5 added at your
  request. About 25 files.
- **Cost:** about $19.18 ($5.13 agents + about $14.05 Lead), inside.
- **Time:** 36 min from G1 (20:46) to G2 (21:22), inside, with group 5 and two review rounds
  included.

Final figures, with groups 6 and 7 that you asked for after G2 (harvested at 21:54):
- **Agents:** $7.05 over 13 runs:
  - code reviewer: 3 runs, $3.21;
  - prompt auditor: 2 runs, $1.73;
  - QA: 1 run, $0.02;
  - software engineer: 1 run, $0.67;
  - test engineer: 6 runs, $1.43, at $0.24 a run on low.
- **Lead:** $28.59 for the whole session, about $23.25 of it for this change.
- **Size:** large in the end: 6 task groups and about 30 files.
- **Cost:** about $30.30, above the $15-25 range.
- **Time:** 68 min from G1 to the end (21:54), above the 20-50 range.
- **Why outside the range:** both overruns come from the scope added after G1 (groups 5, 6
  and 7, all at your request) and the two review rounds of the real-data guard. On the scope
  estimated at G1, the change came in inside (above).

## Tier changes

- The test engineer is on sonnet / low on trial (your decision at the grooming after R-04).
  This change was its first: passed as low per spawn, because the edited frontmatter loads
  from the next session.
- The test engineer's time box is 15 min (R-04). No other change.

Reply "accept", or say what to change.
