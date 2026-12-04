# Acceptance: move-tests-into-areas

## Outcome

Every test now lies at `tests/<area>/<layer>/`: `product` (the `tq` package, with its unit,
behavior and end-to-end layers), `tooling` (the scripts), `records` (the team's and the
project's documents) and `shared` (tests that read more than one area or the whole
repository). A layout test keeps it so. The suite runs as before: every gate run is full, no
test was lost (5145 before, 5153 after with 8 new checks), coverage stays at 100%. Every live
path that named a test (pyproject, traceability, the profile, `STRUCTURE.md`, `README.md`, the
rules, agents, commands, a skill, the lessons record's live pointers, the ADRs' fitness-test
pointers, the open backlog items) points at the new place. The notebook runner's tests make 14
notebook runs instead of 16 (B-123) and read the runner's summary from its standard output only,
so a stray line on standard error can no longer fail them (B-126). split-test-sets can now pick
a set by folder.

## Demo

No product behaviour changed, so no data directory is used. The new tree and each area's size:

```
$ find tests -maxdepth 2 -type d   (caches, fixtures and support left out)
tests/product   tests/product/unit   tests/product/features   tests/product/e2e
tests/tooling   tests/tooling/unit
tests/records   tests/records/unit
tests/shared    tests/shared/unit
$ uv run pytest --collect-only -q tests/<area>
product: 1971 tests collected
tooling: 2472 tests collected
records: 341 tests collected
shared: 369 tests collected        (sum 5153, the whole suite)
```

## Gates

```
ok    uv sync                 0.0s  Checked 66 packages in 0.60ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.2s  836 files already formatted
ok    mypy                    0.6s  Success: no issues found in 147 source files
ok    pytest --cov           46.5s  5153 passed in 45.22s | TOTAL 6601 0 1666 0 100%
ok    traceability            0.2s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.7s  Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed. Logs: /tmp/claude-1000/s/458037554824/scratchpad/split/gates3
```

Collected tests: 5145 before the change, 5153 after (+5 layout tests, +1 traceability test, +2 layer-marker tests).

Measures:
- Gate pytest, median of 3, alternating with the parent: parent 42.77 s (46.83, 42.77, 40.40), change 39.81 s (39.20, 39.81, 46.34): -3.0 s.
- Kernel tests, serial, median of 3: parent 20.01 s (20.01, 25.68, 19.76; a first single run 16.00), change 18.91 s (17.37, 21.89, 18.91; first 18.69): -1.1 s.
- Notebook runs 16 to 14; runner calls in the reworked files 6 to 4.
- The timings were taken after BUILD (5150 tests), before VERIFY's fixes added 3 tests; the
  noise between runs (up to 6 s) is larger than either gain, so both read as "no slower".

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 8 (8 minor) | 8 | 0 | 0 | 0 |
| solution-architect review (2 runs) | opus / medium | 3 (1 major, 2 minor) + 2 seen in passing | 2 (F-02; F-03 in part, its ADR-26 amendment drafted for the user) + seen: conftest, OLD_LAYERS | 1 (B-135, seen) | 1 (F-01) | 0 |
| prompt-auditor (2 runs) | opus / high | 2 (2 minor) + 3 seen | 1 (F-02) + 3 seen | 0 | 1 (F-01, joined to architect F-01) | 0 |
| ux-reviewer | opus / medium | 1 (1 minor) | 1 | 0 | 0 | 0 |
| devops-engineer (BUILD) | sonnet / medium | 1 (1 minor, test-dispute on the traceability glob) | superseded by architect F-02's fix | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 (R-47, smoke 3 of 3; pack 211 of 211 at qa-end and at fixes) | - | - | - | - |
| Lead | - | 1 (gate flake) | 0 | 1 (B-136) | 0 | 0 |

## Findings

Round 1:
- ux-reviewer F-01 | minor | auto-fix: README "more than one area" was circular. Fixed (Lead): "more than one of these, or the whole repository".
- prompt-auditor F-01 | minor | escalate (same question as architect F-01): testing.md area rule, "exercises" against "reads (shared)", is ambiguous. See Decisions for you.
- prompt-auditor F-02 | minor | auto-fix: "(ADR-26 decision 3)" cited a decision that says "not adopted now". Fixed (Lead): "with the area names of ADR-26 decision 3" in testing.md and the profile.
- prompt-auditor, seen in passing | minor | auto-fix: design D3 said the lessons keep old paths. Fixed (Lead): design D3 corrected.
- prompt-auditor, seen in passing | minor | auto-fix: the layout test was not watched at G2. Fixed (Lead): added to the profile's watched list.
- prompt-auditor and architect, seen in passing | minor | auto-fix: design Signatures `old_layer_folders`. Fixed (Lead): design.
- architect F-01 | major | escalate (contradicts ADR-26's wording; the area rule is split-test-sets' decision): tooling tests that read real records are "shared" by ADR-26 decision 3. See Decisions for you, with the RK-35 draft.
- architect F-02 and code-reviewer F-04 | minor | auto-fix: the traceability glob read fixtures and support files. Fixed: test engineer (sample tree and fixtures test), then devops (narrow glob, docstring).
- architect F-03 | minor | auto-fix and decision: the layout rules are in no ADR; the test cited design D2. Fixed: test docstring (test engineer); the ADR-26 amendment line is drafted, see Decisions for you.
- architect, seen in passing | minor | backlog (another module): `architecture_candidates` gives a false TRIGGER on pytest config. B-135.
- code-reviewer F-01 | minor | auto-fix: design and proposal did not describe the lessons, ADR, roster and qa edits; 15 files were not renames. Fixed (Lead): design D1, D3, proposal Impact.
- code-reviewer F-02 | minor | auto-fix: BACKLOG rules and open items named old paths. Fixed (Lead): BACKLOG lines 21, 23, 38, 48.
- code-reviewer F-03 and architect, seen in passing | minor | auto-fix: conftest matched "unit" on the absolute path. Fixed (test engineer).
- code-reviewer F-05 | minor | auto-fix: the interpreter test lost its diagnostic. Fixed (test engineer); its 3 mutations run by the Lead before (all caught).
- code-reviewer F-06 | minor | auto-fix: FolderRun, OLD_LAYERS and the rel alias. Fixed (test engineer).
- devops F-01 (BUILD) | minor | auto-fix: the traceability tests' sample tree was in the old folder. Superseded by the architect F-02 fix.

Round 2 (reruns after fixes):
- code-reviewer rerun F-07 | minor | auto-fix: design D1 and D3 and the proposal still described the old conftest rule and the wide glob. Fixed (Lead): design D1, D3, proposal.
- code-reviewer rerun F-08 | minor | auto-fix: no test read the layer markers or the nested-unit UTC rule. Fixed (test engineer run J): `tests/tooling/unit/team/test_layer_marker.py` and `tests/product/features/test_layer_marker_behavior.py`; Lead mutations N1 (marker = None): both fail; N2 (parts[1] to parts[-2]): the nested test fails.
- code-reviewer rerun, seen in passing | minor | auto-fix: B-135's title was awkward. Fixed (Lead): retitled.
- prompt-auditor rerun | none: F-02 resolved.
- solution-architect rerun | none: F-02 and F-03 (part) resolved; F-01 open for the user.
- Lead, final gate run | minor | backlog (another change's test): `test_review_diff::test_a_changed_text_notebook_without_a_final_newline_is_counted` failed once (racy git, same-size edit); it passed alone and in 2 full runs. B-136.

Mutations (Lead): M1 stderr after the summary passes (D6 holds); M1b summary to stderr: 8 fail; M2 reverse order: caught; M3 relative records: caught; M4 extension kept: 2 caught; M5 equivalent (dismissed, the filter leaves one line); M5b font-cache filter skipped: 3 caught.

Process findings (minor, the Lead's):
- The five move runs and the devops run of group 2 were briefed `Backlog items this run serves: none` instead of the proposal's B-123, B-126 (8 runs counted under "no item").
- The PROPOSE gathering drafter run is under the prefix [split-test-sets], so it is not in this change's cost.
- Mutation M5 was equivalent (replaced by M5b).

Watchdog: it ran for every unattended stretch (PROPOSE gathering, PROPOSE drafting, BUILD, VERIFY); no notice failed.

Notices: no notice failed.

Reinstalls: none.

Overruns: none (0 of 21 runs).

## Maker edits to watched paths

Changed (28 files changed, 12675 insertions(+), 8 deletions(-)):
- `pyproject.toml` (8 lines): the pytest marker texts and `bdd_features_base_dir`.
- `scripts/check_traceability.py` (4 lines): the glob reads `tests/product/features` only.
- `scripts/arch_lib/checks.py` (2 lines): docstring.
- `scripts/team_lib/kpi_outliers.py` (2 lines): docstring.
- 23 watched test files show as whole-file insertions because they moved (renames). Their edits are the path fixes design D3 lists, plus: `test_traceability.py`'s sample tree and new test, `test_flow.py`'s watched path, `test_coverage_gate.py`'s narrowing words, `test_team_profile.py`'s required paths. `test_review_diff.py` is unchanged.

New:
- `tests/shared/unit/test_test_layout.py`

## Decisions for you

1. **Which area a test that runs a script against the real records belongs to**
   (solution-architect F-01, major; prompt-auditor F-01, minor). About a dozen `tooling` tests
   run script code against the real `BACKLOG.md`, `qa/DEFECTS.md`, `docs/team/` files or the
   profile (for example `test_qa_files.py`, `test_kpi_records.py`, `test_flow.py`'s watched-path
   test). ADR-26 decision 3 calls a test that reads two areas `shared`; this change filed them by
   what they exercise. Nothing breaks while every run is full; it matters once split-test-sets
   picks sets by folder, since a records-only change would not run them before VERIFY.
   I recommend deciding the rule in split-test-sets' PROPOSE, where the selector is designed, and
   leaning to the architect's option (a): move the few `test_the_real_*` checks into
   `records` or `shared`, so a test's set stays visible from its path (the reason ADR-26 gave
   against marker-based sets). The other option (b) keeps the folders and maps record paths to
   the tooling set too. "accept" defers it to split-test-sets with this recommendation.
2. **RK-35 into the risk register** (solution-architect's draft; "accept" writes it):
   `## RK-35 A test's area folder does not match the files it reads`; open; likelihood medium,
   impact medium; since 2026-12-04, move-tests-into-areas; statement: if a test reads files of
   an area other than the folder it lies in, a change that touches only those files does not
   select its set, and a broken record passes the makers' runs and `green` and first fails at
   VERIFY, costing a redo of a task group (QS-09); mitigation: reduce: decide the area rule in
   split-test-sets' ADR-26 amendment, with VERIFY's full gate as the backstop; owner: solution
   architect; review: at split-test-sets' PROPOSE, and when a VERIFY gate fails in a test whose
   set the changed files did not select; links: ADR-26, QS-09, B-98.
3. **A dated amendment line in ADR-26** (solution-architect F-03; "accept" writes it at CLOSE):
   "2026-12-04, move-tests-into-areas: tests lie at `tests/<area>/<layer>/`; the areas are
   those of decision 3, with `features` and `e2e` only under `product`; `conftest.py` only at
   `tests/conftest.py` and `tests/product/e2e/conftest.py`; a test whose layer folder is `unit`
   runs with `TZ=UTC`; `tests/shared/unit/test_test_layout.py` checks the layout. The area rule
   for a test that reads two areas is decided in split-test-sets (RK-35)." I recommend it: the
   layout outlives this change, and the fitness test and the testing rule should cite a
   decision, not an archived design.
4. **For your information:** four items now wait unplaced (B-133, B-134, B-135, B-136), so a
   grooming is due after CLOSE (its plan comes to you for approval).

## Team cost

```
Agent cost, change move-tests-into-areas (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 2,060,158 | 1.81 | 0.91 |
| devops-engineer | claude-sonnet-5-5 | medium | 2 | 394,266 | 0.23 | 0.12 |
| drafter | claude-sonnet-5-5 | medium | 1 | 771,388 | 0.50 | 0.50 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 1,014,520 | 1.02 | 0.51 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 184,714 | 0.01 | 0.01 |
| solution-architect | claude-opus-5-5 | medium | 2 | 1,979,601 | 1.70 | 0.85 |
| test-engineer | claude-sonnet-5-5 | low | 10 | 1,848,273 | 1.27 | 0.13 |
| ux-reviewer | claude-opus-5-5 | medium | 1 | 98,656 | 0.16 | 0.16 |

Total 6.71 over 21 runs
```

Lead session:

```
Agent cost, run 90bade60-bb21-42ec-938d-9658454413f8 (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 30,788,358 | 10.80 | 10.80 |

Total 10.80 over 1 runs
First call: 45,707 tokens of context.
```

The change's KPIs (the `report` task's `change KPIs` step):

```
KPIs of move-tests-into-areas (targets: docs/team/kpis.md)
- Turnaround: 38 min from G1, estimate 60-120: met
- Cost per change: $17.51 (agents $6.71, Lead session $10.80), estimate $22-40: met
- Escaped defects: counted at retros, once found
- QA pack time: 106 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.5 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 62%: not met (≤ 50%)
- Time-box overruns: 0%, 0 of 21 runs: met (≤ 10%)
```

Lead's share of cost 62%: not met. Cause: the Lead made the doc and record path edits itself
(about 45 live lines and 17 ADRs, by a rename-map script plus hand edits of the layer texts),
checked 15 maker runs one by one (fingerprints, red and green, six mutations per fix round),
and triaged five reviewers over two rounds, all in one session whose context grew to about
31 M tokens read. The doc edits could have gone to the drafter's lane only in part (rules,
agents and ADRs are outside it).

The work table:

```
Agent work, change move-tests-into-areas (USD, API list-price equivalent)

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-123 | code-reviewer | 2 | 1.81 | - | 8 (8 minor) | 0 |
| B-123 | devops-engineer | 1 | 0.06 | - | - | 1 |
| B-123 | drafter | 1 | 0.50 | 1.1, 1.2, 1.3, 1.4, 1.5, 2.1, 3.1, 3.2, 4.1, 4.2 | - | 5 |
| B-123 | prompt-auditor | 2 | 1.02 | - | 2 (2 minor) | 0 |
| B-123 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-123 | solution-architect | 2 | 1.70 | - | 3 (1 major, 2 minor) | 0 |
| B-123 | test-engineer | 3 | 0.40 | 4.1 | - | 11 |
| B-123 | ux-reviewer | 1 | 0.16 | - | 1 (1 minor) | 0 |
| B-126 | code-reviewer | 2 | 1.81 | - | 8 (8 minor) | 0 |
| B-126 | devops-engineer | 1 | 0.06 | - | - | 1 |
| B-126 | drafter | 1 | 0.50 | 1.1, 1.2, 1.3, 1.4, 1.5, 2.1, 3.1, 3.2, 4.1, 4.2 | - | 5 |
| B-126 | prompt-auditor | 2 | 1.02 | - | 2 (2 minor) | 0 |
| B-126 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-126 | solution-architect | 2 | 1.70 | - | 3 (1 major, 2 minor) | 0 |
| B-126 | test-engineer | 3 | 0.40 | 4.1 | - | 11 |
| B-126 | ux-reviewer | 1 | 0.16 | - | 1 (1 minor) | 0 |
| no item | devops-engineer | 1 | 0.17 | 2.1 | 1 (1 minor) | 5 |
| no item | test-engineer | 7 | 0.87 | 1.1, 1.2, 1.3, 1.4, 1.5, 1.6 | - | 44 |

Total 6.71 over 21 runs
```

Estimate against the actuals:
- **Size:** large, as estimated (4 groups, 242 paths in the diff).
- **Cost:** $17.51 against $22-40: under, below the range.
- **Time:** 38 minutes from G1 to G2, below the 60-120 range.
- The PROPOSE gathering drafter run is under `[split-test-sets]`, so it is not in this cost.

## Tier changes

None.

Reply "accept", or say what to change.
