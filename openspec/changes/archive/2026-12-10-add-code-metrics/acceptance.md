# Acceptance: add-code-metrics

## Outcome

The team now measures its code at every CLOSE and keeps the figures as a trend (B-186).

- `uv run python scripts/team/code_metrics.py record --change <name>` measures `src/`, `scripts/`
  and `tests/` with radon (lines, code lines, functions, cyclomatic complexity, maintainability
  index) and reads the gate's own coverage data (statements and branches, measured and
  covered). It writes one dated row per area to `records/team/code-metrics.csv`, then prints a
  comparison with the previous change's run. A rerun for the same change replaces its rows.
- It refuses coverage data it cannot trust: data that is missing, older than a source file, or
  partial (a `--changed` gate run writes partial data). The refusal says what to do.
- `backfill` measured every archived change from git history. The record already holds 82
  changes, 246 rows, without coverage.
- The team-analytics notebook has a seventh section, "Code metrics": one chart per measure and
  one line per area over the runs. About 20 change names are labelled, and each area keeps the
  same colour in every panel.
- CLOSE step 3 now writes the rows, and the retro's gathering reads them. The adoption skill
  names radon among the core's dependencies, and a fitness test keeps that list complete.

## Demo

Recorded 2026-12-10T15:35:44Z against a scratchpad copy of the record. The command ran on this
working tree, with the coverage data the full gate had just written.

```
$ uv run python scripts/team/code_metrics.py record --change add-code-metrics --record <scratch copy of records/team/code-metrics.csv>
Code metrics of add-code-metrics at 72940c1 with uncommitted changes, against add-performance-review at 119a2b7:
area         files    functions     code lines       cc mean  cc max        mi mean  statements  branches  branch %
src         60 (0)      238 (0)       2275 (0)  2.50 (+0.00)  12 (0)  83.41 (+0.00)        1823       328     100.0
tests    274 (+15)  4832 (+211)  39884 (+2004)  2.86 (+0.00)  21 (0)  53.22 (+0.56)           -         -         -
scripts   118 (+7)    712 (+53)    8792 (+714)  4.36 (+0.02)  27 (0)  65.22 (-0.38)        6992      1988     100.0
Wrote 3 rows to /tmp/claude-1000/s/944902884008/scratchpad/demo-metrics.csv.
exit 0
$ (the same again: a rerun replaces the rows)
Replaced 3 rows of add-code-metrics with 3 rows in /tmp/claude-1000/s/944902884008/scratchpad/demo-metrics.csv.
exit 0
```

This was recorded before round 2. Round 2 changed only refusal texts and the chart, not these
lines. The rendered chart is in `notebooks/team-analytics.ipynb`, section "Code metrics".

## Gates

The final full gate, run by the `fixes` task after round 2's fixes (`uv run python scripts/run_gates.py`, logs `/tmp/gates-wr2lom0k`):

- uv sync: Resolved 74 packages, checked 69.
- ruff check --no-cache: All checks passed!
- ruff format --check --no-cache: 1107 files already formatted.
- mypy (strict): Success: no issues found in 179 source files.
- pytest --cov: 6569 passed in 40.40s; TOTAL 8817 statements, 0 missed, 2316 branches, 0
  partial: 100%.
- traceability: OK, every checked spec scenario has a Gherkin scenario.
- openspec validate --all --strict: 16 passed, 0 failed.

QA (R-69, run before the fixes, L-34) had nothing to report:
- the scripted pass: 3 scenarios, 3 passed (every changed path maps to no QA area, so smoke
  only);
- the pack, run twice after the fixes: 228 scenarios, 228 passed;
- defects: 0 open, 0 blocking.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 20 (3 major, 17 minor) | 20 | 0 | 0 | 0 |
| solution-architect review (2 runs) | opus / medium | 7 (1 major, 6 minor) | 7 | 0 | 0 | 0 |
| ux-reviewer, text (2 runs) | opus / medium | 10 (10 minor) | 10 | 0 | 0 | 0 |
| ux-reviewer, rendered notebook (2 runs) | opus / medium | 7 (1 major, 6 minor) | 7 | 0 | 0 | 0 |
| prompt-auditor (2 runs) | opus / high | 7 (2 major, 5 minor) | 7 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 | 0 | 0 | 0 | 0 |
| makers (test-engineer, devops-engineer), BUILD and VERIFY | sonnet | 9 (2 major, 7 minor) | 9 | 0 | 0 | 0 |

Before G1, the stack evaluator (opus / high) recommended radon. A general-purpose trial agent
(sonnet) then ran radon beside its fallback on this repository's real tree (L-75). Every
reviewer was told whether an architecture review ran.

## Findings

Round 1. All were fixed, each with a failing test first; the design (D4 to D7, D10) and ADR-44
were updated to match.

- code-reviewer:
  - F-01 correctness, major: `record` accepted partial coverage data from a `--changed` gate.
    It now refuses it (D6).
  - F-02 error-path, major: coverage.py's reason printed on standard output was lost. The
    reason now comes from standard error, else standard output, else the exit status.
  - F-03 test-weakness, major: `logical`, `mi_mean`, `mi_min` and the complexity mean could
    not fail. They are now pinned by literals, on a skewed fixture, and the reviewer's three
    mutations now fail.
  - F-04 correctness: a second `backfill` measured again the changes recorded at CLOSE. It
    now skips any row of the change's name.
  - F-05 to F-10: a subprocess test of the command, empty-input guards, dead `+ 0.0` code,
    readability, the not-a-number error naming its row and column, and the shared
    `fake_interpreter` helper.
- solution-architect:
  - F-01 major: radon was missing from the adoption skill's dependency list. It is added.
  - F-02: a fitness test now ties that list to the core's imports.
  - F-03: ADR-44 Decision 3 now matches the code.
  - F-04: coverage's `data_file` is read from `pyproject.toml`, and coverage reading moved to
    its own module.
  - F-05: ADR-44 records the figure's PNG size.
  - Also fixed: `TIME_FORMAT` defined once, one import style, a tar extraction that runs on
    Python 3.11.0.
- ux-reviewer, text: F-01 the `code_metrics:` prefix; F-02 and F-03 the CLOSE step's code
  block and coverage refusals; F-04 singular forms; F-05 the help text; F-06 a rerun replaces
  the change's rows.
- ux-reviewer, notebook:
  - F-01 major: 82 overlapping x labels. Now at most 20, a minor tick per run.
  - F-02 to F-06: one colour per area, the contents list and sources, no y ticks on the empty
    panel, how to read the figure, code lines in thousands.
- prompt-auditor:
  - F-01 major: the L-75 tool trial came after the drafts it must precede. It moved to
    `propose.md` step 2.
  - F-02 major: a CLOSE gate rerun could overlap the drafter's run. Step 2 now waits for the
    code metrics rows.
  - F-03 and F-04: the trial names its fallback, and a blank retro column reads `n/a`.
- devops-engineer:
  - test-dispute, major: the map-key fitness test forbade the literal `pyproject.toml`.
    Upheld for the maker. `pyproject.toml` joined `ALWAYS_NAMEABLE`, since PEP 518 and
    coverage.py fix its name and place (ADR-39 rule 9 is about paths a copy may lay out
    differently). The architect's rerun agreed.
  - An earlier BUILD dispute (an `ArtistList` compared with `[]`) was also upheld, and the
    test fixed.
- test-engineer:
  - spec-doubts on D4's map exit status and D7's panel titles: the design was fixed.
  - "the no-area refusal is tested only through `main`": accepted, since `main` is its only
    path.
  - where the help text goes: settled in the maker's brief.
- The Lead's real runs: two defects found and fixed test-first. The backfill counted a
  `.gitkeep` file as a change. The empty coverage panel wrote a legend warning to standard
  error, which fails the notebook.

Round 2 (L-38): 20 minor findings, all fixed with no third review. The four test fixes were
proven by one worktree mutation run: all 4 mutations CAUGHT.

- code-reviewer:
  - F-01: a refused `pyproject.toml` now names the file.
  - F-02: the checked data file is passed as `--data-file`, so `COVERAGE_FILE` cannot change
    it.
  - F-03 to F-06: tests for an area that is gone, a same-name backfill row, exactly 20 ticks,
    and whole-name matching in the adoption test.
  - F-07: `trends`' docstring.
  - F-08: the CLOSE step names partial data.
  - F-09: the tasks corrected during apply.
  - F-10: a no-op `env=` removed.
- solution-architect:
  - F-01: the import cycle. The shared parts moved to `metrics_tools.py` and no module
    re-exports a name (D10).
  - F-02: line style travels in the data `(label, group, dashed, values)`, so the chart reads
    no label.
- ux-reviewer, text: F-01 as code-review F-08; F-02 the partial refusal says "the full gate
  command (without --changed)"; F-03 `data row <n>`, with the record shown relative to the
  root; F-04 the notebook says "at most 20 names".
- ux-reviewer, notebook: F-01 the x label is `change, oldest first`.
- prompt-auditor: F-01 as code-review F-08; F-02 the trial names "the package manager", not
  `uvx`; F-03 step 6 leaves a tool's choice to step 2's `/stack`.

Process:
- Minor: I wrote this report's Gates, Reviews, Findings, watched-paths and cost sections
  myself, not through the `drafter` (accept.md). The triage was in my context; saving every
  report for a drafter would have cost more than writing it.
- Minor: a full gate run overlapped the mutation run's worktree inside `.claude/worktrees/`.
  The decisions check read an archived file copied there and failed once. I reran it after
  removing the worktree, and it passed. Next time, run the gate after the mutation run's
  cleanup.
- QA's observation, that the Impact list did not name every changed file, is fixed in
  `proposal.md`.
- The watchdog ran from G1's "apply" through every unattended stretch, and no notice failed.
- Reinstalls: none.

## Maker edits to watched paths

Changed (`git diff --stat HEAD`):

```
 pyproject.toml                                 | 1 +
 tests/shared/unit/test_structure_map_shared.py | 3 +++
 tests/support/map_key_checks.py                | 4 +++-
 tests/tooling/unit/test_notebooks.py           | 4 ++--
```

- `pyproject.toml`: radon in the dev group.
- `test_structure_map_shared.py`: the two new map keys.
- `map_key_checks.py`: `pyproject.toml` in `ALWAYS_NAMEABLE`, with its reason (the dispute
  above).
- `test_notebooks.py`: 17 charts.

New: `scripts/team/code_metrics.py` and, under `scripts/team/team_lib/`, `code_metrics.py`,
`metrics_analysis.py`, `metrics_backfill.py`, `metrics_compare.py`, `metrics_coverage.py`,
`metrics_record.py` and `metrics_tools.py`.

## Decisions for you

- **ADR-44, the code metrics tools.** It is the record of this change's choices: radon for size
  and complexity, the gate's own coverage data for coverage, and the refusals that keep the
  trend honest. It is `proposed`. I recommend accepting it, because the trial confirmed radon
  within 1% of a hand count, and both review rounds left it consistent with the code.
- **RK-52, an unmaintained radon breaking on a newer Python.** This risk entry is new: if radon
  stopped working, the trend would lose its method. It is rated medium likelihood, low impact,
  and ADR-44 names the fallback (lizard plus pygount). I recommend accepting it, because the
  review trigger, a radon failure on a Python the gate runs, is the right moment to switch.

"accept" accepts both.

## Team cost

Agents: $18.48 over 32 runs. The Lead's part of the session: $17.53. Total: $36.02.

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 4,387,459 | 3.29 | 1.65 |
| devops-engineer | claude-sonnet-5-5 | medium | 6 | 11,224,174 | 3.20 | 0.53 |
| drafter | claude-sonnet-5-5 | medium | 1 | 1,825,453 | 0.93 | 0.93 |
| general-purpose | claude-sonnet-5-5 | medium | 2 | 2,601,819 | 0.93 | 0.47 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 1,153,555 | 1.15 | 0.57 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 425,765 | 0.02 | 0.02 |
| solution-architect | claude-opus-5-5 | medium | 2 | 2,595,890 | 1.96 | 0.98 |
| stack-evaluator | claude-opus-5-5 | high | 1 | 1,423,082 | 1.16 | 1.16 |
| test-engineer | claude-sonnet-5-5 | low | 11 | 10,796,323 | 4.19 | 0.38 |
| ux-reviewer | claude-opus-5-5 | medium | 4 | 1,149,415 | 1.65 | 0.41 |

The Lead's session: $17.75 in all. Its first call carried 47,045 tokens of context.

Change KPIs, as the `report` task printed them:

- Turnaround: 78 min from G1, estimate 25-50: **not met**. Cause: a VERIFY with 31 reviewer
  findings in round 1 (7 major) and 20 in round 2. That meant two test-then-fix loops, plus a split of the
  measuring module that the round-1 fixes forced.
- Cost per change: $36.02 (agents $18.48, Lead $17.53), estimate $9-26: **not met**. Same
  cause, and the Lead's context grew long over the two rounds of triage.
- Escaped defects: counted at retros, once found.
- QA pack time: 64 s, the median of 1 qa-end pass: met (≤ 150 s).
- QA engineer time: 0.8 min, the longest of 1 run: met (≤ 20 min).
- Lead's share of cost in other changes: 49%: **not met** (≤ 40%). Cause: the Lead triaged
  and briefed 51 reviewer findings and 9 maker reports itself and wrote this report itself (see Process above).
- Time-box overruns: 0%, 0 of 32 runs: met (≤ 10%).

Work records: every run serves B-186. All 32 runs carried a record.

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-186 | code-reviewer | 2 | 3.29 | - | 20 (3 major, 17 minor) | 0 |
| B-186 | devops-engineer | 6 | 3.20 | 2.1, 2.3, 3.2 | 5 (2 major, 3 minor) | 26 |
| B-186 | drafter | 1 | 0.93 | - | - | 3 |
| B-186 | general-purpose | 2 | 0.93 | - | - | 0 |
| B-186 | prompt-auditor | 2 | 1.15 | - | 7 (2 major, 5 minor) | 0 |
| B-186 | qa-engineer | 1 | 0.02 | - | - | 1 |
| B-186 | solution-architect | 2 | 1.96 | - | 7 (1 major, 6 minor) | 0 |
| B-186 | stack-evaluator | 1 | 1.16 | - | - | 0 |
| B-186 | test-engineer | 11 | 4.19 | 2.2, 3.1, 4.2 | 4 (4 minor) | 44 |
| B-186 | ux-reviewer | 4 | 1.65 | - | 17 (1 major, 16 minor) | 0 |

Estimate against actuals (`effort-estimation`):

| Measure | Estimate | Actual | Within range? |
|---|---|---|---|
| Size | large | large: 10 new modules, 7 new test files, 4 skills, 1 ADR, 1 notebook section | yes |
| Cost | $9-26 | $36.02 | no, 39% above the top |
| Time | 25-50 min | 78 min | no, 56% above the top |

For the next estimate of this kind: a change that adopts a tool and touches the team core, the
notebook and the lifecycle skills draws five reviewers. Expect two VERIFY rounds and estimate
toward $25-40 and 60-90 min.

## Tier changes

None.

Reply "accept", or say what to change.
