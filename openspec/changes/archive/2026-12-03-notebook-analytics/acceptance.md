# Acceptance: notebook-analytics

## Outcome

The team's analytics are one executable Jupyter notebook, `notebooks/team-analytics.ipynb`,
committed with its 16 charts and drawn again from committed records by one command:

- **Costs**: the actual cost per change, agent cost by role, cost per day (Lead and agents)
  and cost by model.
- **Work**: agent runs by role and work record, findings by role and severity.
- **Estimates**: cost and G1-to-G2 minutes against each change's range, with the
  below/inside/above counts. Today: cost 16 below, 13 inside, 2 above; minutes 12 below,
  13 inside, 6 above.
- **Team time**: agent minutes by role and per change, and where the time of the last 8
  changes goes.
- **Suite time**: test time by layer and by area, the 15 slowest tests, QA time by area,
  and the 12 slowest QA scenarios.

These are R-07's eight charts and eight more. You can open the notebook in VS Code with
the project's `.venv`; `notebooks/README.md` says how.

- The harvest also writes how long each agent run and each Lead command took
  (`docs/team/agent-times.csv`: 578 runs; `lead-calls.csv`: 1,946 calls). A command counts
  only when it runs a tool, not when it merely mentions one. The harvest takes 6.2 s,
  against 5.2 s before.
- `scripts/suite_times.py` times one serial test run and every QA scenario alone
  (`test-times.csv`: 4,713 tests; `qa-times.csv`: 207 scenarios, 258 s).
- `scripts/run_notebooks.py` runs the notebook. It fails on a cell error, a stderr line, a
  dead or unstartable kernel or a cell timeout, naming the cell. It writes the notebook with
  its run metadata cleaned, and two runs give the same bytes.
- Each retro refreshes all of this (team-retro step 1). The `agent_costs.py` text reports
  stay for G2, and R-07's five one-off chart scripts are deleted.
- The logic lives in typed, covered code: `scripts/team_lib` (standard library only) and
  `scripts/team_charts.py`. Every notebook cell is a call. ADR-33 (proposed) records this,
  and fitness tests check it.

## Demo

On the committed snapshot, into a throwaway folder:

```
$ uv run python scripts/run_notebooks.py --records $PWD/tests/fixtures/team-records --out $(mktemp -d)
ran team-analytics in 3.1 s
notebooks run: 1, failed: 0
$ uv run python scripts/run_notebooks.py --notebooks tests/fixtures/notebooks --records $PWD/tests/fixtures/team-records --out $(mktemp -d) fails stderr ok
fails: cell 3 failed: ValueError: boom
stderr: cell 1 wrote to stderr: careful: noise
ran ok in 0.7 s
notebooks run: 3, failed: 2
```

## Gates

```
ok    uv sync, ruff check, ruff format --check (777 files), mypy (134 source files)
ok    pytest --cov   4713 passed | TOTAL 5804 0 1422 0 100%
ok    traceability, openspec validate (16 passed)
7 of 7 gates passed.
```

- **QA:** the scripted pass selected smoke only, 3 of 3 passed. The pack passed 205 of 205,
  first after the QA engineer's run (R-42) and again in the `fixes` task after the review
  fixes (133 s). 0 open and 0 blocking defects. `tq` itself is unchanged.
- **Gate pytest time** (task 5.4; median of 3 alternating runs against the parent, which
  varied from 32 to 43 s on its own):
  - first measurement: +11.9 s;
  - after spreading the kernel tests over files: +7.0 s (32.3 s against 39.4 s).
  - See "Decisions for you".

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 17 (2 major, 15 minor) | 16 | 0 | 1 | 0 |
| solution-architect review (2 runs) | opus / medium | 7 (2 major, 5 minor), 2 register proposals | 6 | 0 | 1 (same as the code reviewer's) | 0 |
| prompt-auditor (2 runs) | opus / high | 5 (2 major, 3 minor) | 4 | 0 | 1 (same) | 0 |
| qa-engineer | haiku / high | 0 defects | - | - | - | - |
| stack-evaluator (PROPOSE) | opus / high | ADR-33's options table | - | - | - | - |
| test-engineer (11 runs) | sonnet / low | 2 doubts, both settled in the design | - | - | - | - |
| devops-engineer (8 runs) | sonnet / medium | 4: disputes and gaps, all settled | - | - | - | - |

## Findings

**Found by the Lead during BUILD** (each fixed test-first):
- A run with no name crashed (`zip()`).
- The kind rules counted 1,045 commands that only mention `openspec` and 324 that only
  mention pytest. The first harvest's Lead-call record was deleted and harvested again.
- Long test ids broke `tight_layout`: labels are now cut to 60 characters.
- Legends covered bars: they now sit outside the plot.

**Code review, round 1** (13 findings, all fixed):
- F-01 | major | error-path: a dead or unstartable kernel gave a traceback. Now
  `the kernel died in cell <n>` or `cannot start the kernel: <error>`, and the run goes on.
- F-02 | minor: `--out` is checked first: `no output folder <path>`, exit 2.
- F-03 | minor | correctness: every script row of `kind_of` matches only a command that runs
  the script (new `team_lib/kinds.py`).
- F-04 | minor: only the font-cache lines are dropped, never a whole stderr output.
- F-05, F-06, F-07 | minor | test-weakness: each proposed mutation survived. After the
  fixes, each one fails its test (relative `--records`, the timed-out cell's number, the QA
  seconds).
- F-08 | minor: a test run with no durations exits 1 and writes nothing.
- F-09 | minor: no `mock.patch.dict` in production code; the kernel gets `env=`.
- F-10, F-11 | minor | readability: a plain loop, and explicit branches instead of
  `getattr`.
- F-12 | minor | docs: `harvest.py` and the fixtures are in the design and tasks; D1's table
  is whole again.
- F-13 | minor | simplification: one copy of the notification text.

**Architecture review, round 1** (5 findings, all fixed):
- F-01 | major | fitness-gap: a user `python3` kernel spec could outrank the environment's.
  Checked here: the `.venv` spec ranks first, and jupyter_client runs its `python` as the
  runner's interpreter. A guard test now asserts `sys.executable`, and RK-30 is added
  (low/medium).
- F-02 | minor: ADR-33 rule 1 had no check, and cell 15 held a loop. Now `outcome_lines`;
  `problems` flags compound statements, imports from outside the standard library and
  `team_lib`/`team_charts`, and cells that don't parse; and fitness tests check `team_lib`
  (standard library only) and matplotlib (only `team_charts` imports it).
- F-03 | minor: a fitness test that `src/tq` imports only the standard library and `tq`
  (ADR-01).
- F-04 | minor: ADR-33 and RK-29 count all the kernel tests, which are spread over 8 test
  files.
- F-05 | minor | layer-leak: `harvest(files: HarvestFiles)`; the library no longer reads the
  script's options.
- Dismissed: the module-scoped kernel fixtures run before `data_home`. Kernels never run
  `tq`, and jupyter_client removes its connection files at shutdown.

**Prompt audit, round 1** (3 findings, all fixed):
- F-01 | major: the retro's pytest step had no baseline. It now uses the kernel tests' sum
  in the test-times record.
- F-02 | minor: no `pytest` wording in the skill.
- F-03 | minor: step 6 commits step 1's records and notebook.
- Dismissed: the watched-at-G2 line lacks `suite_times.py` and `team_charts.py`; only the
  runner holds the fitness check.

**Round 2** (minor findings fixed; no third review):
- Code review F-15: the `NoSuchKernel` half of the catch is tested, and its mutation fails.
- F-16 (and the architect's F-02): `try/except*` is flagged.
- F-17 (and the devops gap): a cell that doesn't parse gives
  `not plain Python (line <k>)`.
- Architect F-02: a cell's imports are checked.
- Seen in passing: a `RuntimeError` after a cell started is named as that cell's failure,
  and the dead-kernel test file's docstring is corrected.
- Prompt audit F-05: the kernel test files are named exactly in the profile.
- Known edge, not fixed: a timeout or dead kernel before any cell started would say "cell
  0". It cannot happen in practice, because a cell has always started by then.

**Escalated**: code review F-14 = architecture F-01 = prompt audit F-04 (round 2, major).
See "Decisions for you".

**Process** (minor):
- The Lead edited `design.md` during a test-engineer run, then undid it before the run's
  fingerprint check, which passed.
- The first refresh needed a header-only `test-times.csv`: two docs tests require the file,
  while `suite_times.py tests` needs a green suite. This only matters once; later retros
  find the file in place.
- `suite_times.py` does not say which test failed when the run fails. It surfaced once,
  during that bootstrap.
- A test-engineer run left a bare `qa-start` case contradicting the new kind rule, and an
  unused import in a fixture. Both went back to it and were fixed.

**Watchdog**: it ran through every unattended stretch. The mid-VERIFY progress notice
stopped it, and it was restarted at once. No notice failed. Overruns: none. Reinstalls:
none.

## Maker edits to watched paths

Changed (`git diff --stat HEAD`): `pyproject.toml` (+5: nbclient, ipykernel and matplotlib as
dev dependencies; the `notebooks/**` docstring exception; `untyped_calls_exclude = ["nbformat"]`
with ADR-33 as reason), `scripts/agent_costs.py` (harvest moved to `team_lib/harvest.py`,
`--agent-times`/`--lead-calls`), `scripts/team_lib/transcripts.py` (`files()`,
`TranscriptFile`), `tests/unit/test_architecture.py` (+24: the ADR-01 fitness test).
New: `tests/unit/test_notebooks.py`, `scripts/run_notebooks.py`, and `scripts/team_lib/`
`analysis.py`, `estimates.py`, `harvest.py`, `kinds.py`, `notebook_rules.py`, `records.py`,
`time_analysis.py`, `times.py`. No gate was loosened. The lock gained the Jupyter stack,
and the `.venv` grew by about 220 MB.

## Decisions for you

1. **The retro's kernel-test check** (all three reruns, major). Step 1 compares the kernel
   tests' serial sum (27.0 s today) with ADR-33's 5 s, but ADR-33 means 5 s of *growth*.
   As written, the check fires at every retro. I recommend the reviewers' fix: "Sum the
   kernel tests' rows in the test times record; a growth of more than 5 s over the sum in
   the last retro-log entry goes to the user (ADR-33, RK-29); this change's sum, 27.0 s,
   is the first baseline". RK-29's mitigation gets the same wording. "accept" applies both.
2. **The gate's growth: +7.0 s against ADR-33's 5 s** (32.3 s to 39.4 s, the median of 3).
   The notebook stack and about 12 kernel starts cost this much even when spread across
   the workers, and the parent's own runs vary by 10 s. I recommend accepting 7 s. ADR-33's
   consequence would say "about 7 s; more than 5 s of further growth goes to the user", and
   a backlog item would cut kernel starts (one runner call per fixture group) when the
   kernel tests next change. The alternative is to cut them now: about $3-6 and 20 minutes
   more.
3. **ADR-33** (proposed): analytics notebooks run by nbclient, matplotlib PNG charts,
   committed cleaned outputs, a fitness check. I recommend accepting it.
4. **Register entries**:
   - **RK-29** (new at PROPOSE): a Jupyter upgrade breaks or slows the gate's notebook
     run, medium/medium.
   - **RK-30** (from the review): the kernel resolves to an interpreter outside the
     project, low/medium.

   I recommend accepting both.
5. **RK-19's widening** (architect): statement "... a module near its 200-line limit, in
   `src/` or `scripts/` (notebook-analytics split `agent_costs.py`, `times.py` and
   `run_notebooks.py` mid-BUILD) ..."; review "the PROPOSE of every change that touches a
   module above 170 lines, in `src/` or `scripts/`". I recommend accepting it, because this
   change hit the risk three times.

## Team cost

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 2,166,453 | 2.47 | 1.24 |
| devops-engineer | claude-sonnet-5-5 | medium | 8 | 8,238,228 | 2.90 | 0.36 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 504,338 | 0.85 | 0.42 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 450,110 | 0.01 | 0.01 |
| solution-architect | claude-opus-5-5 | medium | 2 | 2,627,599 | 2.27 | 1.14 |
| stack-evaluator | claude-opus-5-5 | high | 1 | 1,408,149 | 1.42 | 1.42 |
| test-engineer | claude-sonnet-5-5 | low | 11 | 6,784,508 | 3.32 | 0.30 |

- **Agents:** $13.25 over 27 runs. Every run has a work record, and every run serves B-114.
- **Lead session:** $23.22, covering this change from PROPOSE on. Its first call held
  45,951 tokens of context.

Estimate against actuals:
- **Size:** large, as estimated: 5 task groups and 16 charts. 8 new `team_lib`/script
  modules became 10 after splits for size.
- **Cost:** about $36.5, inside $28-48. The 8 devops and 11 test-engineer runs, more than
  planned, came from the BUILD findings and two review rounds.
- **Time:** about 95 minutes from G1 (10:16 UTC) to this report, inside 60-130.

## Tier changes

None.

Reply "accept", or say what to change.
