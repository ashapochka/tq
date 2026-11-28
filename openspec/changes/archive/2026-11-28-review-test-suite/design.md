# Design

## Context

B-67 asks for a review of the test suite and of the test engineer's work, aimed at testing
time, test count and the test engineer's cost, without losing quality or coverage. The suite
at PROPOSE (2026-11-28): 3,210 unit tests in 82 files (20,818 lines), 194 behavior scenarios
in 17 feature files, 92 end-to-end tests in 7 files (1,156 lines), and 1,949 lines of shared
support. The largest unit files by test count are tooling tests: `test_guard_makers.py`
(475), `test_claude_guard.py` (213), `qa/test_transcript.py` (104),
`test_architecture_rules.py` (102), `test_agent_costs.py` (98). The test engineer's runs
since 2026-11-26: 43 on sonnet / medium ($24.15, $0.56 a run) and 6 on sonnet / low ($1.43,
$0.24 a run). The Lead was 68% of the team's cost at retro R-04, so a cut that saves Lead
calls (red checks, test disputes, gate reruns) counts as much as one that saves agent runs.

This change measures and reviews only. The cuts are a later change.

## Interview

- **Scope (2026-11-28):** "All tests": the product tests and the team-tooling tests.
- **Method:** "Measure, then review": the Lead measures by script first, then up to three
  code-reviewer runs over the hot areas and one architect audit, both given the figures.
- **Output:** "Report + backlog items": a saved report; each proposal the user accepts at G2
  becomes a backlog item with an estimate, placed in the work plan.
- **Test engineer:** "Records + transcripts": the Lead's analysis of the ledger and work
  records, plus a reviewer over transcripts.
- **Transcripts:** "Digests, opus reads 6": a scratchpad script shrinks each sampled run to
  a digest, and one opus / medium reviewer reads six.
- **Priority:** "Agent cost first": proposals rank by the dollars saved per change, then the
  gate seconds saved, then the tests removed.

## Decisions

### D1 Scope and the invariants every proposal keeps

Scope: everything under `tests/` (unit, behavior, end-to-end, support, fixtures), the
coverage gate's configuration in `pyproject.toml`, and the test engineer's agent file and
skills as they shape its runs.

A proposal is valid only if it keeps:

1. 100% branch coverage of `src/` and `scripts/`, subprocess runs included;
2. a Gherkin scenario for every spec scenario (`scripts/check_traceability.py`);
3. the three layers of `.claude/rules/testing.md` (unit, behavior, end-to-end), each test at
   the layer the rules name;
4. the check the cut test made: a proposal that removes or merges a test names the test that
   still makes that check, and a mutation (`mutation-spot-check`) that the remaining test
   catches;
5. the pinned `TZ` and `XDG_DATA_HOME` of the fixtures, and the watched paths (profile).

A proposal that would change a rule, an agent file, a skill or an ADR says so; it is a
backlog item like the others, never applied here.

### D2 Measurements (Lead)

Scratchpad scripts, not committed; their tables go into the report. Every pytest run here
writes its coverage data to the scratchpad (`COVERAGE_FILE`), never to the repository.

- **M1 size:** per layer and per area, the tests, files and lines. Areas: the product's
  `cli`, `domain` (with `due`), `service`, `storage`, `render`; the tooling's guards
  (`test_guard_*`, `test_claude_guard`, `test_maker_lanes`), workflow and gates (`test_flow*`,
  `test_run_gates`, `test_lane_fingerprint`, `test_review_diff`, `test_coverage_gate`), team
  records (`test_team_*`, `test_backlog`, `test_plan`, `test_work_records`, `test_agent_costs`,
  `test_structure_map`, `test_readme_tree`, `test_configuration_copies`), QA (`qa/`,
  `test_qa_files`), architecture and spec review (`test_arch*`, `test_architecture*`,
  `test_spec_review_*`, `test_traceability`); behavior and end-to-end as two more.
- **M2 time:** `pytest --durations=0` with the gate's options: time per area, the 20 slowest
  tests, the collection and start-up time, and the end-to-end share.
- **M3 overlap:** one run with coverage contexts per test (`--cov-context=test`); for each
  test, the branches (arcs) it covers. Per area: the tests that cover an arc no other test
  covers, and the tests whose arcs other tests in the same file all cover ("subset
  candidates"). These are candidates only: a test that adds no arc may still assert
  something no other test asserts (D1, point 4).
- **M4 parametrization:** the 20 test functions with the most cases, and their share of the
  count.
- **M5 gate use:** per change since 2026-11-26, the maker runs (from `docs/team/agent-runs.csv`)
  and the Lead's `red`, `green` and `fixes` tasks (from the acceptance reports), so that a
  second saved on the gate becomes seconds saved per change.
  *Corrected during apply:* the `red`, `green` and `fixes` tasks exist only since
  add-workflow-script, too few changes to count; the maker runs per change stand in for
  them (each software-engineer run runs the full gate).

### D3 Code review of the hot areas

Up to three `code-reviewer` runs (opus / high, its default; time box 10 min each, run in
parallel), one per area ranked highest by M2 time and M3 subset candidates together, the
Lead's choice recorded in the report. Each run gets:

- an all-added diff of its area's files: `uv run python scripts/review_diff.py full
  4b825dc642cb6eb9a060e54bf8d69288fbee4904 <out> <snapshot> -- <paths>` (the empty tree as
  base, so every line is new);
- its area's rows of M1 to M4, and the invariants of D1;
- the brief: find duplicated or overlapping tests (within the area and with the other
  layers), tests that cannot fail, over-parametrization, slow or repeated setup, and helpers
  written twice; for each finding, the proposed cut and its saving (tests, seconds, and
  whether it changes what the test engineer writes), and the mutation that proves the
  remaining test still catches what the cut one did;
- `Relevant:` the area's test files and the source or scripts they test; `Not relevant:`
  `openspec/changes/`, `docs/team/`, `qa/`.
- `Backlog items this run serves: B-67`.

Description `[review-test-suite] code-reviewer <area>`.

### D4 Architecture audit of the test suite

One `solution-architect` run, mode `audit`, scope "the test suite", at opus / medium (its
default; the fable raise is not used, since the audit is not of the application), time box
10 min. It gets M1 to M5, the invariants of D1, and the questions: do the three layers each
test what `.claude/rules/testing.md` assigns them, or overlap; is the support code
(`tests/support/`, `conftest.py` files, fixtures) shaped so that a new test is cheap to
write; should the tooling tests run apart from the product tests (for example only when
`scripts/` or the team files change) without weakening the coverage gate; what the coverage
gate's subprocess measurement costs. `Relevant:` `tests/`, `.claude/rules/testing.md`,
`pyproject.toml`, `docs/architecture/decisions/`; `Not relevant:` `openspec/changes/`, `qa/`,
`docs/team/`. Description `[review-test-suite] architect`.

It writes no health-log entry and the candidates are not marked: the audit is of the tests.

### D5 The test engineer's work

1. **Records (Lead).** From `docs/team/agent-runs.csv` and `docs/team/work-records.csv`, per
   test-engineer run: change, model and effort, messages, tokens, cost, tests written, and
   per task group; from the acceptance reports: red loops, test disputes, reruns and
   overruns. Compared: sonnet / medium against the sonnet / low trial.
2. **Digests (Lead).** A scratchpad script reads six transcripts that still exist
   (`~/.claude/projects/<this repository>/`): the three costliest sonnet / medium runs, one
   at the median, and two sonnet / low runs. For each it writes a digest: the brief's
   length, each tool call in order (tool, target path or command, result size), the files
   read more than once, the tokens per call, and the final report's first lines. Digests
   stay in the scratchpad.
3. **Review (one run).** A `general-purpose` agent on opus / medium, description
   `[review-test-suite] transcript-reviewer`, time box 20 min, reads the six digests, the
   records table of step 1, the test engineer's agent file
   (`.claude/agents/test-engineer.md`) and its skills (`tdd-red-green`, `findings-format`,
   `work-record`), `.claude/rules/testing.md` and the lifecycle's BUILD section. It looks for
   wasted steps (re-reads, searches that find nothing, reruns of the whole suite, reading
   files the brief named as not relevant), brief or skill text that causes them, and what
   the Lead's checks after its runs cost. It reports in `findings-format` and ends with a
   work record (`.claude/skills/work-record/SKILL.md`), `Backlog items this run serves:
   B-67`.

### D6 The report

`docs/reviews/test-suite/2026-11-28.md`, with:

1. **Measurements:** the M1 to M5 tables.
2. **Findings:** every finding from D3, D4 and D5 in `findings-format`, with its source and
   the Lead's class (findings policy). Here an in-scope finding is a proposal, not a fix:
   this change changes no test.
3. **Proposals:** ranked by agent cost saved per change, then gate seconds, then tests
   removed. Each: what changes, the saving (dollars per change, seconds per gate run, tests),
   the D1 invariants it keeps, its risk, the mutations that prove it, the findings it
   answers, and the planned change it fits (a new one, or tidy-structure-and-tests, which
   rewrites the layer tests).
4. **Decisions:** filled at G2: each proposal accepted (with its backlog ID) or declined.

`STRUCTURE.md` gets the folder's line under `docs/reviews/`.

*Corrected during apply* (the code review's F-01): the reviewers' per-cut lists (the test
that keeps each check and the mutations) go into a committed appendix,
`docs/reviews/test-suite/2026-11-28-cuts.md`, since the scratchpad is not kept and the
later change needs them for D1 point 4.

### D7 At G2 and CLOSE

The G2 report lists the proposals under "Decisions for you", each with a recommendation.
"accept" with the user's choices: each accepted proposal becomes a backlog item (kind
`tooling`, origin this review, a trigger naming its planned change, an estimate), grouped
into planned changes in `PLAN.md` (new rows in wave 2, or joining tidy-structure-and-tests,
its estimate revised); each declined one is recorded in the report's Decisions. B-67 closes
with the change's commit.

### D8 Test strategy and gates

*Amended at G2* (the user's "accept" of decision 3): two test cases close the review's two
major gaps, A-F09 and C-F05, in one test-engineer run (task group 4). They pass on today's
code by design, so each is proven red by the mutation the appendix names. No code or spec
changes.

At PROPOSE: no code, test or spec changes, and no maker runs. The gate command runs unchanged; the
records tests (`test_backlog.py`, `test_plan.py`, `test_structure_map.py`) check the edited
records. VERIFY: the code reviewer on the change's diff (records and report only), the
architecture candidates script (no TRIGGER expected: no source changes), and a QA
confirmation run. No UX review (no user-visible text paths) and no prompt audit (no agent,
skill, command or team-record file edited; `PLAN.md` and `BACKLOG.md` are plan records).

## Estimate

- Task groups 3, all the Lead's; maker runs 0; agent runs: up to 3 code reviewers, 1
  architect, 1 transcript reviewer, then the code reviewer on the change's diff and QA.
- Files about 9 (8 at PROPOSE; the appendix was added during apply): the report and its
  appendix, `STRUCTURE.md`, `BACKLOG.md`, `PLAN.md`, and the change's
  proposal, design, tasks and acceptance report.
- Scenarios: none. New public functions: none. Decision draft: none. No guard or gate
  script.
- Size: **medium** (3 task groups and more than 5 files rule out small).
- Comparables: the review-only changes choose-workflow-engine ($7.99, 14 min),
  use-sqlite-error-codes ($7.12, 14 min) and improve-review-tooling ($15.32, 18 min). This
  change adds about five review runs over whole areas rather than diffs (about $1-2.50 each,
  the code reviewer's $1.07 average raised for larger inputs) and the Lead's measurement
  work. Fewer than three true review-only comparables, so widened by half.
- **Estimate: medium, $12-24, 30-60 min from G1 to G2** (the plan row's $10-20, 20-45 min
  raised for the transcript digests and the measurement runs).

## Risks

- **This change: an overlap candidate read as a redundant test.** A test that covers no arc
  of its own may still assert what no other test asserts; cutting it would lose a check
  without failing any gate. Likelihood medium, impact medium. Mitigation: D1 point 4: every
  cut names the test that keeps its check and a mutation that test catches; the later
  change runs those mutations before deleting anything.
- **This change: a sample too small for the test engineer's habits.** Six of 49 runs may
  miss a pattern. Likelihood medium, impact low (the records cover all 49 runs; the digests
  only explain them). Mitigation: the report states the sample and which findings rest on
  it alone.
- **This change: review cost above the estimate.** Whole-area inputs are larger than a
  change's diff. Likelihood medium, impact low. Mitigation: at most three code-reviewer
  runs, each over one area, and the time boxes.

None outlives the change, so the risk register is unchanged.
