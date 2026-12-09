# Design

## Context

B-165 asks for a review of the test suite for parametrization and data-driven tests, to cut
the test code to maintain. The suite at PROPOSE (2026-12-09): 203 test files, about 49,600
lines under `tests/`, 3,247 `def test_` functions, 524 `pytest.mark.parametrize` uses, 15
feature files with no Scenario Outline (corrected during apply: the one match was a fixture string in `tests/tooling/unit/test_traceability.py`). Per area, files / test functions: product 84 / 827,
tooling 36 / 1,060, records 9 / 251, team 39 / 770, shared 35 / 339. The comparable
review-test-suite (2026-11-28) already measured the suite and cut overlap; this review looks
only at parametrization and data-driven tests.

## Interview

Answers of the user, 2026-12-09:

- **Gherkin:** "Include, keep 1:1 names". The review covers feature files and step modules
  too, but proposes only merges that keep a named Gherkin scenario for every spec scenario
  (shared parametrized steps; an Examples table only where no spec scenario's name is
  lost), since `scripts/check_traceability.py` maps each spec scenario to a Gherkin scenario
  of the same name.
- **Output:** "Report plus one pilot". A report with ranked proposals, plus the test engineer
  rewrites one pilot file, `tests/records/unit/test_spec_review_records.py`, with before and
  after counts.
- **Ranking:** "Test case count too". Proposals rank by lines of test code saved, then by
  test cases cut; a proposal may drop cases (rows or tests) that check nothing another case
  does not, each cut proven by a mutation.

## Decisions

### D1 Scope and the invariants every proposal keeps

Scope: everything under `tests/`.

A proposal and the pilot are valid only if they keep:

1. 100% branch coverage of `src/` and `scripts/`, subprocess runs included;
2. a Gherkin scenario named as each spec scenario (`scripts/check_traceability.py`);
3. the three layers and the area rule of `.claude/rules/testing.md` and ADR-36;
4. every check a cut case made: a proposal that drops a case names the case that still
   makes that check and a mutation (`mutation-spot-check`) that the remaining case catches;
5. readable failures: each parametrized case carries an `id` (`pytest.param(..., id=...)` or
   `ids=`) that says what it checks, so a failing case's test ID reads like the old test's
   name. *Corrected during apply* (CR-C-F07 of the report, and the code review's F-02): a row
   of one short string or number whose automatic id already reads as its check needs no
   explicit id; every other row (lists, tuples, lambdas, datetimes, empty or blank strings,
   several values) carries one. The narrowing is a decision for the user at G2, with P-7.

A proposal that would change a rule, a skill or an ADR says so; it is a backlog item, never
applied here.

### D2 Measurements

One `general-purpose` run on sonnet / medium, description
`[review-test-parametrization] measurer`, time box 20 min, writing only to a scratchpad
folder the Lead names. It returns four tables:

- **P1 size** per area and layer: files, lines, test functions, collected test cases
  (`pytest --collect-only -q`), parametrize uses, and the share of cases that come from
  parametrization.
- **P2 clusters:** per file, groups of sibling test functions whose bodies have the same
  shape once literals (strings, numbers, names of sample data) are replaced by placeholders
  (an AST comparison). Per cluster: its tests, its lines, and the lines one parametrized
  test would take (estimate: the longest body plus one row per test). The top 30 clusters
  by lines saved, and per area the total.
- **P3 Gherkin:** per feature file, scenarios whose step lists have the same shape apart
  from quoted values or numbers; step functions in `tests/support/` and the step modules
  that differ only in a literal.
- **P4 case overlap within clusters:** one run with coverage contexts per test
  (`--cov-context=test`, `COVERAGE_FILE` in the scratchpad, never in the repository) for the
  files of the top clusters. Per cluster, the cases whose covered arcs another case of the
  cluster covers too. These are candidates only: such a case may still assert something no
  other case asserts (D1, point 4).

Any pytest run there uses the scratchpad for its coverage data and a throwaway
`XDG_DATA_HOME` made inside the scratchpad.

### D3 Code review

Up to three `code-reviewer` runs (default tier, time box 10 min each, in parallel), one per
area the Lead ranks highest by P2 lines saved; one of them always includes the pilot file.
Each run gets:

- an all-added diff of its files: `uv run python scripts/review_diff.py full
  4b825dc642cb6eb9a060e54bf8d69288fbee4904 <out> <snapshot> -- <paths>`;
- its area's rows of P1 to P4 and the invariants of D1;
- the brief: for each cluster, whether one parametrized or data-driven test should replace
  it (with the row table it would hold and its ids); the cases that could be dropped (each
  with the remaining case and the mutation that proves it); clusters that should stay apart
  for readability, and why; helpers or fixtures that would make the data rows shorter.
- `Relevant:` the area's test files and the code they test; `Not relevant:`
  `openspec/changes/`, `docs/team/`, `qa/`.
- `Backlog items this run serves: B-165`.

Description `[review-test-parametrization] code-reviewer <area>`.

### D4 Architecture audit

One `solution-architect` run, mode `audit`, scope "parametrization in the test suite",
default tier, time box 10 min. It gets P1 to P3, the invariants of D1 and the questions:

- where does parametrization fit each layer and area;
- how far can the Gherkin layer go under the 1:1 naming rule (shared parametrized steps,
  Scenario Outlines for one spec scenario);
- are the support helpers and fixtures shaped for data rows (sample builders, a
  `break_field`-like helper);
- should `.claude/rules/testing.md` gain a rule (when to parametrize, when not, ids), with
  its proposed text.

`Relevant:` `tests/`, `.claude/rules/testing.md`, `pyproject.toml`, `docs/architecture/`;
`Not relevant:` `openspec/changes/`, `qa/`, `docs/team/`. Description
`[review-test-parametrization] architect`. It writes no health-log entry and the candidates
are not marked.

### D5 Best practices

One `stack-evaluator` run, default tier, time box 20 min. It gathers sourced evidence on:

- data-driven tests in pytest: `parametrize`, `pytest.param` with ids and marks, stacked
  parametrize, `indirect`, data tables in modules or files;
- pytest-bdd: Scenario Outline and Examples, parsers for parametrized steps;
- the known trade-offs: readability, failure messages, over-parametrization, test logic in
  tables.

It weighs them against the project's drivers: the stdlib-only runtime does not bind tests;
the user reviews the code and wants plain, readable tests. It returns a summary with its
options table and a recommendation, not an ADR, unless it finds a decision that outlives the
change; then it returns a proposed ADR that the Lead takes to `/architect decide`.

### D6 The pilot

The test engineer rewrites `tests/records/unit/test_spec_review_records.py` as the code
reviewer's run on it proposes, after D3: clusters become parametrized tests with ids per D1
(5). It drops only the cases that run proposes with a mutation, and the Lead's mutation run
confirms each before the drop stands.

The behavior of the code under test does not change, so every rewritten test passes on
today's code: this is a refactoring of tests, not a red-green loop.

Checks:

- the file's tests pass, and the full gate passes (coverage 100%);
- before and after for the file: lines, test functions, collected cases, and its run time;
- the D1 (4) mutations run on the sonnet general-purpose mutation runner (as VERIFY runs
  mutations), each caught by the remaining case.

These figures go in the report's Pilot section.

### D7 The report

`docs/reviews/test-suite/2026-12-09.md`, with:

1. **Measurements:** the P1 to P4 tables.
2. **Best practices:** the D5 summary, with its sources.
3. **Findings:** every finding from D3 and D4 in `findings-format`, with its source and the
   Lead's class. *Corrected during apply* (the code review's F-03): one compact bullet per
   finding (ID, severity, where, what, the Lead's class); the reviewers' full text with its
   evidence lines stays in the appendix's rows and mutations. A finding is a proposal here, not a fix, except for the pilot.
4. **Pilot:** the D6 figures.
5. **Proposals:** ranked by lines saved, then cases cut. Each: what changes, the saving
   (lines, test functions, cases), the D1 invariants it keeps, its risk, its mutations, the
   findings it answers, and the planned change it fits (one change per area or layer,
   estimated with `effort-estimation`).
6. **Decisions:** filled at G2: each proposal accepted (with its backlog ID) or declined.

The appendix `docs/reviews/test-suite/2026-12-09-cuts.md` lists each proposed cluster's row
table and each case cut with its remaining case and mutation, since the scratchpad is not
kept and the later change needs them for D1 point 4.

### D8 At G2 and CLOSE

The G2 report lists the proposals under "Decisions for you", each with a recommendation; a
proposed testing rule is a decision too. On "accept", each accepted proposal becomes a
backlog item (kind `tooling`, origin this review, a trigger naming its planned change, an
estimate), placed in `PLAN.md`; each declined one is recorded in the report's Decisions.
B-165 closes with the change's commit.

### D9 Test strategy and gates

No spec, source or script changes; the only test change is the pilot (D6). The records tests
check `BACKLOG.md`, `PLAN.md` and `STRUCTURE.md`.

VERIFY: the code reviewer on the change's diff (the pilot and the records), the
architecture candidates script (no TRIGGER expected), the D6 mutations, and a QA
confirmation run (the product is unchanged). No UX review and no prompt audit (no
user-visible text, no agent, skill, command or team-record file edited).

## Estimate

- Task groups 4 (Lead measures and reviews, test engineer pilot, Lead report); maker runs 1
  (test engineer); agent runs: 1 measurer, up to 3 code reviewers, 1 architect, 1 stack
  evaluator, 1 test engineer, 1 mutation runner, then VERIFY's code reviewer and QA.
- Files about 8: the report and appendix, the pilot file, `BACKLOG.md`, `PLAN.md`, and the
  change's proposal, design, tasks and acceptance report.
- Scenarios: none. New public functions: none. Decision draft: none expected.
- Size: **medium**.
- Comparables: review-test-suite ($22.03, 35 min) and research-team-skills ($9.98, 18 min);
  the backlog's $7-17 and 10-20 min for the review alone, plus the pilot about $2-4 and
  10 min.
- **Estimate: medium, $9-21, 20-30 min from G1 to G2**, after the estimates record's
  Correction line (x0.66 cost, x0.50 time), already applied in B-165's figures.

## Risks

- **This change: a dropped case loses a check.** Likelihood low, impact medium. Mitigation:
  D1 (4): a mutation per cut, confirmed by the mutation runner. Owner: the Lead.
- **This change: the pilot reads worse than the tests it replaces** (long row tables).
  Likelihood low, impact low. Mitigation: D1 (5) ids, and the code reviewer may keep a
  cluster apart.

None above low and none outlives the change, so the risk register is unchanged.
