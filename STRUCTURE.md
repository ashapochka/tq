# Repository map

Where everything in this repository lives, what it holds, and which file is the source
of truth for it. This map is the one place that says where things live, and it carries
the keys the agents read (ADR-37); the other facts about the project are in
`docs/team/profile.md`. Every tracked top-level entry, and every entry one level down in
the container folders, is described here; `tests/shared/unit/test_structure_map_shared.py`
fails when one is missing or when a path below does not exist. Deeper detail lives where
this map points: the package tree in `README.md`.

An entry's keys follow its path, in parentheses: the word key for one, keys for several.
A key is a name from the table below. An entry indented two spaces names a path deeper
than the map describes, and may have no description. Each path has one entry.

## Keys

| Key | Count | What it is |
|---|---|---|
| source | one | the product's code |
| scripts | one | every script, the team's and the product's |
| build files | many | the devops engineer's lane besides the scripts |
| draft files | many | the drafter's lane (ADR-34): changes in progress, backlog, work plan, estimates record and retro log (its five entries); archived changes are left out |
| guard scripts | many | outside every maker's lane; each entry says its guard role |
| check scripts | many | in the devops engineer's lane; each also carries watched at G2 |
| user-visible text | many | what the UX reviewer checks; the notebooks' rendered outputs count through the `notebooks/` entry (L-60) |
| tests | one | every test |
| architecture tests | one | the fitness tests of the architecture |
| user docs and package tree | one | the user's documentation and the package tree |
| project instructions | one | the project's always-loaded instructions |
| conventions | one | the detailed conventions, loaded by the files they match |
| testing conventions | one | how tests are written |
| spec-authoring rules | one | how specs are written |
| decision format | one | how decisions are written |
| specs | one | the behavior contract |
| spec-review accepted list | one | findings the user declined |
| spec-review reports and calibration key | one | the spec-review reports and the calibration key |
| security reviews | one | the security architect's review records and the decisions taken on them (B-172) |
| changes in progress | one | the OpenSpec changes being worked |
| archived changes | one | the archived changes, outside the drafter's lane |
| backlog | one | the deferred work |
| work plan | one | the order of the changes |
| decisions | one | one file per architecture decision |
| decision index | one | the table of decisions |
| quality drivers | one | the quality attribute scenarios |
| architecture health log | one | the log of architecture reviews |
| risk register | one | the register of risks |
| QA folder | one | the QA engineer's folder |
| QA scenarios | one | the QA scenarios |
| defect log | one | the QA defects |
| QA run log | one | the QA runs |
| QA format | one | the format of the QA files |
| QA charters and corner-case classes | one | the charters and the classes of corner case |
| QA areas | one | the scenario tags (areas) |
| QA scratch space | one | the QA engineer's scratch space |
| team folder | one | the team's folder, where the scripts read the carried records (ADR-38) |
| estimates record | one | the estimates and their actuals |
| retro log | one | the retros' log |
| KPI record | one | the KPIs, their targets and each role's time box (B-117) |
| defects record | one | the defects harvested from the defect log, for the KPIs |
| cost ledger | one | the agent runs and their cost, harvested |
| work records | one | what each agent run did, per backlog item, harvested |
| time records | many | harvested agent and Lead-call times |
| suite times | many | the suites' times, measured at retros |
| run records | one | the folder of the run records, which the scripts read from here; a copy starts it empty (ADR-38) |
| retros covered | one | the archives the retros covered |
| code metrics record | one | the code metrics: one dated row per area per run (ADR-44) |
| metric areas | many | the folders the code metrics measure, one row each (ADR-44) |
| retro material | one | each retro's own material, such as R-07's charts |
| team core | many | the files and folders a copy of the core carries (ADR-38) |
| domain skills | one | a project's domain skills, adapter, read by the core agents that cite the key (ADR-40) |
| team scripts | one | the folder of the team core's scripts, the second flat import root (ADR-39) |
| lessons record | one | what the team learned, and why (ADR-20) |
| OpenSpec configuration | one | the OpenSpec schema, project context and per-artifact rules |
| team docs test | one | the test that keeps the roster equal to the agent files and checks the team records' formats |
| notebooks | one | the Lead's notebooks, outside every maker's lane (ADR-33) |
| notebook test fixtures | many | the fixtures of the notebooks' tests |
| kernel tests | many | the notebook tests; their rows in the test times record are the notebooks' cost to the gate (ADR-33); one entry per file |
| watched at G2 | many | the paths whose maker edits the G2 report lists (B-37) |

## Kinds of record

The Lead is the main Claude Code session that runs the change lifecycle; the other
roles are agents listed in `docs/team/roster.md`.

| Record | Source of truth | Written by |
|---|---|---|
| What `tq` does (behavior) | `openspec/specs/<capability>/spec.md` | the Lead, through changes |
| Work in progress | `openspec/changes/<name>/` (proposal, design, tasks, delta specs, acceptance report) | the Lead |
| Finished changes | `openspec/changes/archive/<date>-<name>/` (with an acceptance report since the lifecycle, ADR-15) | the Lead, at archive |
| Architecture decisions | `docs/architecture/decisions/NN-*.md`, indexed in `docs/architecture/README.md` | the Lead, from the architect's drafts |
| Security reviews | `docs/reviews/security/<date>-<scope>.md` | the Lead, from the security architect's report |
| Quality scenarios | `docs/architecture/drivers.md` (`QS-nn`, ADR-21) | the Lead, in the change that needs one |
| Risks that outlive a change | `docs/architecture/risks.md` (`RK-nn`, ADR-21) | the Lead, at PROPOSE and from accepted architecture reviews and audits |
| Work to do later | `BACKLOG.md` | the Lead (open items have a trigger) |
| The order of work: which change comes next | `PLAN.md` | the Lead (at every CLOSE and grooming, L-32) |
| Defects | `qa/DEFECTS.md` | the QA engineer; the Lead adds `deferred: B-nn` or `fixing: <change>` to every outstanding defect at triage (B-36), and `escaped` to every new one (B-117) |
| QA scenarios | `qa/scenarios/*.md` | the QA engineer |
| QA runs | `qa/LOG.md` | the QA engineer (each entry); `scripts/flow.py qa-start` writes each heading, and the Lead deletes one left without an entry (B-160) |
| Agent runs and their cost | `records/team/agent-runs.csv` | `scripts/team/agent_costs.py harvest` |
| What each agent run did, per backlog item | `records/team/work-records.csv` (from each run's work record and its tool calls) | `scripts/team/agent_costs.py harvest` |
| How long each agent run and each Lead gate, QA and check command took | `records/team/agent-times.csv`, `records/team/lead-calls.csv` (from the session transcripts) | `scripts/team/agent_costs.py harvest` |
| Which change each defect got past, for the KPIs | `records/team/defects.csv` (from `qa/DEFECTS.md`) | `scripts/team/agent_costs.py harvest` |
| The team's KPIs, their targets and each role's time box | `docs/team/kpis.md` (B-117) | the Lead (targets and boxes at retros) |
| The size, complexity and coverage counts of the code, per area | `records/team/code-metrics.csv` | `scripts/team/code_metrics.py`, at every CLOSE (ADR-44) |
| How long each test and each QA scenario takes, run alone | `records/team/test-times.csv`, `records/team/qa-times.csv` | `scripts/suite_times.py`, at retros |
| The team's analytics: charts of the records above | `notebooks/team-analytics.ipynb`, committed with its outputs (ADR-33) | `scripts/team/run_notebooks.py`, at retros |
| Retros and tier changes | `records/team/retro-log.md`, with `records/team/.retro` | the Lead |
| Who does what, tiers | `docs/team/roster.md` | the Lead (retro rules) |
| What the team learned, and why | `docs/team/lessons.md` | the Lead (retro, CLOSE; ADR-20) |
| Estimated and actual size, cost and time per change | `docs/team/estimates.md` | the Lead (estimate at PROPOSE, row at CLOSE) |
| Project facts for the agents | `docs/team/profile.md` | the Lead |
| Conventions | `CLAUDE.md`, `.claude/rules/*.md` | the user and the Lead |
| The user's real tasks | `~/.local/share/tq/tq.db`, outside the repository; never touched by tests or agents | `tq` |

## Product

- `src/` (key: metric areas): the Python source.
- `src/tq/` (key: source): the `tq` package, layered `cli` → `service` → `domain` / `storage` (ADR-04); its tree is in `README.md`. `src/tq/config.toml` is the one place for the version, the names and the tuning values (ADR-22).
  - `src/tq/cli/` (key: user-visible text)
  - `src/tq/render/` (key: user-visible text)
  - `src/tq/domain/errors.py` (key: user-visible text)
  - `src/tq/domain/due/` (key: user-visible text)
  - `src/tq/storage/failures.py` (key: user-visible text)
- `pyproject.toml` (keys: build files, watched at G2): the package (its version taken from `src/tq/config.toml`), its dev tools, and the gate settings (ruff, strict mypy on `src/` and `scripts/`, pytest, 100% branch coverage, ADR-18).
- `uv.lock` (key: build files): the locked dependency versions (managed by `uv`, never edited by hand).
- `.python-version`: the Python `uv` builds the environment with, the gate's Python; it equals the floor in `pyproject.toml` (ADR-22).
- `README.md` (keys: user-visible text, user docs and package tree): the user docs: install, commands, examples, the package tree.

## Behavior and changes (OpenSpec)

- `openspec/`: the specs and changes, managed with the `openspec` command.
- `openspec/config.yaml` (key: OpenSpec configuration): the OpenSpec schema, the project context, and per-artifact rules.
- `openspec/specs/` (key: specs): one folder per capability, each with `openspec/specs/<capability>/spec.md`, the contract for `tq`'s behavior. Every scenario has a Gherkin scenario of the same name.
- `openspec/changes/` (keys: draft files, changes in progress): changes in progress, one folder each; the finished ones are in the archive below.
  - `openspec/changes/archive/` (key: archived changes): every finished change; those archived since the lifecycle (ADR-15) also hold their acceptance report.
- `openspec/.spec-review`: the archives covered by the last whole-spec review (the /spec-review command).
- `openspec/spec-review-accepted.md` (key: spec-review accepted list): the spec-review findings the user declined, which the spec reviewer does not report again. Checked by `tests/records/unit/test_spec_review_records.py`.

## Documentation and decisions

- `STRUCTURE.md`: this map of the repository.
- `docs/`: project documentation that is not user docs: `docs/architecture/` (below),
  `docs/reviews/` (below) and `docs/team/` (see Team).
- `docs/reviews/`: saved review reports.
  - `docs/reviews/spec-review/` (key: spec-review reports and calibration key): one file per spec-review report with the decisions taken on it, and `docs/reviews/spec-review/calibration-key.md`, the planted defects the calibration checks for (the /spec-review command). Checked by `tests/records/unit/test_spec_review_records.py`.
  - `docs/reviews/test-suite/`: one report per review of the test suite (its measurements, findings, ranked proposals and the decisions taken on them), with its appendix `<date>-cuts.md` (each proposed cut's remaining test and mutations; the change review-test-suite).
  - `docs/reviews/security/` (key: security reviews): one file per security review (`<date>-<scope>.md`: the security architect's report and the decisions taken on each finding). Checked by `tests/records/unit/test_security_reviews.py` and `tests/shared/unit/test_security_reviews_shared.py`.
- `docs/architecture/`: architecture records.
  - `docs/architecture/decisions/` (key: decisions): one ADR per file.
  - `docs/architecture/README.md` (key: decision index): the decision index.
  - `docs/architecture/drivers.md` (key: quality drivers): quality drivers and scenarios.
  - `docs/architecture/risks.md` (key: risk register): the risk register.
  - `docs/architecture/health-log.md` (key: architecture health log): audit results.
  - `docs/architecture/.audited`: the archives covered by the last audit.

## Planning

- `BACKLOG.md` (keys: draft files, backlog): everything deferred, one item per ID with a kind and a trigger; Done items name the change that closed them and its commits. Checked by `tests/shared/unit/test_backlog_shared.py`.
- `PLAN.md` (keys: draft files, work plan): the working plan: the backlog's open items grouped into planned changes, in the order the team works on them (four waves: features, the light lane for small tooling fixes, spec gaps and defects, testing improvements), with each change's status; the Lead takes the next change from here and updates it at every CLOSE and grooming (L-32). Checked by `tests/records/unit/test_plan.py`.

## Quality

- `tests/` (keys: tests, metric areas): the automated tests, in five areas and three layers (ADR-05, ADR-18, ADR-36, ADR-39).
- `tests/product/`: the tests of the `tq` package, in all three layers.
- `tests/tooling/`: the unit tests of the project's own scripts.
- `tests/team/` (key: team core): the unit tests of the team core's scripts, which travel with the core (ADR-39): `tests/team/unit/` the tests, `tests/team/team_support/` the helpers only they use (imported as `team_support`), `tests/team/fixtures/` the fixtures only they read.
  - `tests/team/unit/test_run_notebooks.py` (key: kernel tests)
  - `tests/team/unit/test_run_notebooks_dead_kernel.py` (key: kernel tests)
  - `tests/team/unit/test_run_notebooks_kernel.py` (key: kernel tests)
  - `tests/team/unit/test_run_notebooks_options.py` (key: kernel tests)
  - `tests/team/unit/test_run_notebooks_passing.py` (key: kernel tests)
  - `tests/team/unit/test_run_notebooks_stderr.py` (key: kernel tests)
  - `tests/team/unit/test_run_notebooks_timeout.py` (key: kernel tests)
  - `tests/team/unit/test_repo_map.py` (key: watched at G2): the map reader's samples (ADR-37).
  - `tests/team/team_support/`: the helpers only the core's tests use; its fake PowerShell is a deliberate copy of the product's (`.claude/rules/testing.md`).
  - `tests/team/fixtures/`: the fixtures only the core's tests read.
  - `tests/team/fixtures/team-records/` (key: notebook test fixtures)
  - `tests/team/fixtures/notebooks/` (key: notebook test fixtures)
- `tests/records/`: the doc tests that keep the team files, the backlog, the plan and this map honest.
  - `tests/records/unit/test_team_docs.py` (keys: watched at G2, team docs test)
  - `tests/records/unit/test_team_profile.py` (key: watched at G2)
  - `tests/records/unit/test_arch_docs.py` (key: watched at G2)
  - `tests/records/unit/test_backlog.py` (key: watched at G2)
  - `tests/records/unit/test_plan.py` (key: watched at G2)
  - `tests/records/unit/test_spec_review_records.py` (key: watched at G2)
  - `tests/records/unit/test_qa_records.py` (key: watched at G2)
  - `tests/records/unit/test_security_reviews.py` (key: watched at G2): the security review records' form.
- `tests/shared/`: tests that read, import or run more than one area's files, or the whole repository (ADR-36 decision 6); they run with every test set: the architecture and coverage-gate fitness tests, the layout of the test folders and the area rule themselves, the secrets scan, and the `_shared` halves of tests that check a script against the real records.
  - `tests/shared/unit/test_architecture.py` (keys: architecture tests, watched at G2)
  - `tests/shared/unit/test_test_layout.py` (key: watched at G2)
  - `tests/shared/unit/test_architecture_rules.py` (key: watched at G2)
  - `tests/shared/unit/test_coverage_gate.py` (key: watched at G2)
  - `tests/shared/unit/test_test_areas.py` (key: watched at G2)
  - `tests/shared/unit/test_maker_lanes_shared.py` (key: watched at G2)
  - `tests/shared/unit/test_maker_commands_shared.py` (key: watched at G2)
  - `tests/shared/unit/test_traceability_shared.py` (key: watched at G2)
  - `tests/shared/unit/test_security_reviews_shared.py` (key: watched at G2): every blocker of a focused security review has its line in the change's acceptance report.
  - `tests/shared/unit/test_arch_docs_shared.py` (key: watched at G2)
  - `tests/shared/unit/test_backlog_shared.py` (key: watched at G2)
  - `tests/shared/unit/test_qa_files_shared.py` (key: watched at G2)
  - `tests/shared/unit/test_run_gates_shared.py` (key: watched at G2)
  - `tests/shared/unit/test_flow_shared.py` (key: watched at G2)
  - `tests/shared/unit/test_fake_clock_shared.py` (key: watched at G2)
  - `tests/shared/unit/test_guard_phase_shared.py` (key: watched at G2): ADR-42's fitness tests that read the lifecycle skill and the project settings.
  - `tests/shared/unit/test_structure_map_shared.py` (key: watched at G2): the checks of this map and of the profile (ADR-37).
  - `tests/shared/unit/test_team_docs_shared.py` (key: watched at G2): the lessons record's check, read through the map's `project instructions` key.
- `tests/product/unit/`: unit tests of the `tq` package.
  - `tests/product/unit/test_clock_reads.py` (key: watched at G2)
- `tests/tooling/unit/`: unit tests of the project's scripts: the guards, the workflow tasks, the QA runner, the suite times.
  - `tests/tooling/unit/test_maker_lanes.py` (key: watched at G2)
  - `tests/tooling/unit/test_guard_makers.py` (key: watched at G2)
  - `tests/tooling/unit/test_guard_draft.py` (key: watched at G2)
  - `tests/tooling/unit/test_guard_phase.py` (key: watched at G2)
  - `tests/tooling/unit/test_claude_guard.py` (key: watched at G2)
  - `tests/tooling/unit/test_traceability.py` (key: watched at G2)
  - `tests/tooling/unit/test_secret_scan.py` (key: watched at G2)
  - `tests/shared/unit/test_gitleaks_pin_shared.py` (key: watched at G2): the gitleaks wheel's pin matches the scanned release (ADR-46).
  - `tests/tooling/unit/test_qa_files.py` (key: watched at G2)
  - `tests/tooling/unit/test_run_gates.py` (key: watched at G2)
  - `tests/tooling/unit/test_lane_fingerprint.py` (key: watched at G2)
  - `tests/tooling/unit/test_review_diff.py` (key: watched at G2)
  - `tests/tooling/unit/test_flow.py` (key: watched at G2)
  - `tests/tooling/unit/test_flow_red.py` (key: watched at G2)
  - `tests/tooling/unit/test_guard_search.py` (key: watched at G2)
  - `tests/tooling/unit/test_maker_commands.py` (key: watched at G2)
  - `tests/tooling/unit/qa/test_fake_clock.py` (key: watched at G2)
  - `tests/tooling/unit/test_gate_sets.py` (key: watched at G2)
  - `tests/tooling/unit/test_notebooks.py` (keys: kernel tests, watched at G2)
  - `tests/tooling/unit/team/test_structure_keys.py` (key: watched at G2): the samples of the map's key and citation checks (ADR-37).
- `tests/product/features/`: behavior tests, one Gherkin feature per capability, run in-process through pytest-bdd with an injected clock.
- `tests/product/e2e/`: end-to-end tests that run the installed `tq` as a subprocess.
- `tests/support/`: shared steps, helpers and builders.
  - `tests/support/clock_reads.py` (key: watched at G2)
  - `tests/support/maker_checks.py` (key: watched at G2)
  - `tests/support/command_tables.py` (key: watched at G2)
  - `tests/support/backlog_checks.py` (key: watched at G2)
  - `tests/support/qa_checks.py` (key: watched at G2)
  - `tests/support/adr_checks.py` (key: watched at G2)
  - `tests/support/profile_checks.py` (key: watched at G2)
  - `tests/support/structure_checks.py` (key: watched at G2): the map's entry checks.
  - `tests/support/map_key_checks.py` (key: watched at G2): the map's key and citation checks, which import the map reader (ADR-37).
  - `tests/support/lessons_checks.py` (key: watched at G2): the lessons record's checks.
- `tests/fixtures/`: sample spec trees for the spec-review candidate tests and the spec-review calibration (`/spec-review calibrate`); the seeded tree's planted defects are listed in `docs/reviews/spec-review/calibration-key.md`, which a test checks against the fixture (every quoted phrase of the key is in it).
- `tests/conftest.py`: registers the shared steps and pins `TZ` and `XDG_DATA_HOME`.
- `qa/` (key: QA folder): the QA engineer's black-box records.
- `qa/README.md` (key: QA format): the QA formats: scenarios, defects, the run log.
- `qa/scenarios/` (key: QA scenarios): the QA scenario pack, run by `scripts/qa_run.py`.
- `qa/DEFECTS.md` (key: defect log): the defect log.
- `qa/LOG.md` (key: QA run log): one entry per QA run.
- `qa/charters.md` (key: QA charters and corner-case classes): the exploratory charters and corner-case classes.
- `qa/areas.json` (key: QA areas): which source paths and capabilities select which scenarios.
- `qa/scratch/` (key: QA scratch space): the QA engineer's scratch space (only `qa/scratch/.gitkeep` is tracked).

## Team (agents and process)

- `.claude/`: the Claude Code project setup.
- `.claude/agents/` (key: team core): the agent definitions: code reviewer, spec reviewer, solution architect, stack evaluator, QA engineer, test engineer, software engineer, devops engineer, drafter, UX reviewer, prompt auditor, subject matter expert, performance reviewer, security architect (the reusable core, ADR-17). The four makers write in their own lanes: the test engineer the tests, the software engineer the source, the devops engineer the scripts except the guard scripts, and the build files, the drafter the draft files (ADR-19, ADR-31, ADR-34). The hooks of the makers and the QA engineer call the guard scripts, which are adapter (ADR-41).
- `.claude/skills/` (key: team core): shared procedures, one folder each with a SKILL.md file, and any licence and notice files its sources need (`.claude/skills/skill-authoring/`); `.claude/skills/change-lifecycle/` is the team's process (ADR-15, ADR-19): a core SKILL.md that fits what a compaction keeps, and one file per phase beside it (agents, propose, build, verify, accept, close and groom), named in the core's Phase files table.
- `.claude/commands/`: slash commands that start agents: /architect, /consult, /deliver, /qa, /spec-review and /stack.
- `.claude/domain-skills/` (key: domain skills): this project's domain skills, the subject matter expert's sourced knowledge of the product's domain, one folder each with a SKILL.md file, and `README.md` with their form; the project's adapter, not the team core, so a copy of the core starts the folder with its README only (ADR-40).
- `.claude/rules/` (key: conventions): conventions that load when matching files are touched.
  - `.claude/rules/testing.md` (key: testing conventions)
  - `.claude/rules/openspec.md` (key: spec-authoring rules)
  - `.claude/rules/adr.md` (key: decision format)
- `.claude/settings.json`: project settings: the notifier's two hooks (`Notification` sends a notice, `PostToolUse` marks activity for the watchdog), the phase guard's four hooks (`UserPromptSubmit`, `PostToolUse`, `SessionStart`, `PreToolUse`; ADR-42) and the rule that denies the agents reading or editing the notifier's secret file (ADR-29). The real-data hook is gone (L-47).
- `docs/team/` (key: team folder): the team's profile, formats and the records a copy of the core carries with their entries (ADR-38); the run records are in `records/team/`.
  - `docs/team/profile.md`: project facts.
  - `docs/team/roster.md` (key: team core): roles, RASI, tiers, guardrails.
  - `docs/team/prices.json` (key: team core): list prices.
  - `docs/team/lessons.md` (keys: team core, lessons record): what the team learned (ADR-20).
  - `docs/team/estimates.md` (keys: team core, draft files, estimates record): estimated and actual size, cost and time per change.
  - `docs/team/kpis.md` (keys: team core, KPI record): the KPIs, their targets and each role's time box (B-117).
- `notebooks/` (keys: user-visible text, notebooks): the team's analytics as an executable Jupyter notebook, `notebooks/team-analytics.ipynb` (KPIs and outliers, costs, work, estimates, team time, suite time), committed with its outputs and refreshed at each retro; `notebooks/README.md` says how to open and refresh it (ADR-33). The Lead's; outside every maker's lane.
- `CLAUDE.md` (key: project instructions): the project instructions every session reads: gates, workflow, safety, lessons.

## Run records

- `records/`: records the team's runs write; a copy of the team core starts them empty (ADR-38).
- `records/team/` (key: run records): the team's run records, written by harvests, retros and timing runs.
  - `records/team/agent-runs.csv` (key: cost ledger): the cost ledger.
  - `records/team/work-records.csv` (key: work records): the work records.
  - `records/team/agent-times.csv` (key: time records): the agent run times (a time record).
  - `records/team/lead-calls.csv` (key: time records): the Lead's gate, QA and check command times (a time record).
  - `records/team/defects.csv` (key: defects record): the defects harvested from the defect log, for the KPIs.
  - `records/team/test-times.csv` (key: suite times): how long each test takes, run alone (a suite time).
  - `records/team/qa-times.csv` (key: suite times): how long each QA scenario takes, run alone (a suite time).
  - `records/team/retro-log.md` (keys: draft files, retro log): the retros' log.
  - `records/team/.retro` (key: retros covered): the archives the retros covered.
  - `records/team/code-metrics.csv` (key: code metrics record): the code metrics, one dated row per area at every CLOSE and one per archived change before it, from radon and the gate's coverage data (ADR-44).
  - `records/team/retro/` (key: retro material): each retro's own material, such as R-07's charts, and from the first performance review each retro's performance review record (performance-review.md in its R-nn folder) (`team-retro`, step 6; checked by `tests/records/unit/test_performance_review_records.py`).

## Tooling

- `scripts/` (keys: scripts, metric areas): project tools, held to the same gates as the product. The guard scripts are the Lead's; the rest, the check scripts among them, are the devops engineer's lane (ADR-31).
- `scripts/qa_run.py` (key: watched at G2): the QA runner; every scenario gets a throwaway data directory.
- `scripts/qa_lib/` (key: watched at G2): the QA runner's library, with the builders of old database versions
  (`scripts/qa_lib/old_database.py`) that the upgrade tests use too, and the fake clock
  (`scripts/qa_lib/clock_shim.py`) that the runner copies into its own install of `tq`
  (ADR-28), and the QA run log's heading writer and check (`scripts/qa_lib/run_log.py`, B-160).
- `scripts/review_diff.py` (key: watched at G2): writes a change's diff for the reviewers, and later only the diff since that review; with `--with-changes`, also the change folders (the Lead's review of a drafter run, ADR-34).
- `scripts/core_path.py` (keys: check scripts, watched at G2): puts the team core's scripts folder on the Python import path for the project's scripts that import it (ADR-39 rule 3); a check input, since `scripts/flow.py` imports it at module level.
- `scripts/team/` (keys: team core, team scripts): the team core's scripts, a second flat import root that imports nothing of the project's own scripts (ADR-39); run as `uv run python scripts/team/<name>.py`.
  - `scripts/team/review_notebook.py` (key: watched at G2): a notebook's text for the review diff: its cells' sources, each output as one line and each image as a size, never the image itself (B-127).
  - `scripts/team/agent_costs.py` (key: watched at G2): harvests agent runs into the cost ledger, the work records and the time records, copies the defect log into the defects record, and reports costs, work per backlog item, one change's KPIs, the estimate bias, the per-role KPIs and the performance review's trajectories and sample.
  - `scripts/team/agent_args.py` (key: watched at G2): the date and time arguments of `scripts/team/agent_costs.py`, and the default record paths of its hidden options.
  - `scripts/team/agent_kpis.py` (key: watched at G2): the `kpis`, `measures`, `bias` and `roles` actions of `scripts/team/agent_costs.py`, and the defect log read for the harvest.
  - `scripts/team/agent_trace.py` (key: watched at G2): the `trajectory` and `sample` actions of `scripts/team/agent_costs.py` (the performance review's condensed transcripts and its picked runs).
  - `scripts/team/agent_report.py` (key: watched at G2): the `report` and `work` output of `scripts/team/agent_costs.py`.
  - `scripts/team/team_lib/` (key: watched at G2): the team tools' library, standard library only (ADR-33): transcripts (and the transcripts harvest does not read, for its warnings), prices, ledger, work records with their grammar and report cells, the harvest, the time records, the records folder, the estimates record, the estimate bias (`scripts/team/team_lib/estimate_bias.py`), the notebook's chart data (analysis, time analysis), the KPIs (the KPI record's reader, the measures, the outliers and one change's lines; `scripts/team/team_lib/kpis.py` is the module callers import; the per-role KPIs, `scripts/team/team_lib/role_kpis.py`, with the Reviews tables' counts, `scripts/team/team_lib/review_counts.py`), the performance review's condenser (`scripts/team/team_lib/trajectory.py`) and sample (`scripts/team/team_lib/sampler.py`, with the Lead's phase stretches in `scripts/team/team_lib/stretches.py`), the Lead's transcript measures (`scripts/team/team_lib/lead_measures.py` for the `measures` report, `scripts/team/team_lib/lead_phases.py` for its table of the Lead's calls and cost per phase, and `scripts/team/team_lib/lead_work.py` for one transcript line and the background work), and the shared CSV file helper.
  - `scripts/team/team_lib/__init__.py` (keys: check scripts, watched at G2): the package's marker; a check input, since importing the map reader runs it.
  - `scripts/team/team_lib/repo_map.py` (keys: check scripts, watched at G2): the reader of this map's keys (ADR-37); a check input, since it gives the G2 report its watched paths.
  - `scripts/team/code_metrics.py` (key: watched at G2): the code metrics command: one dated row per area at every CLOSE from radon and the gate's coverage data, and the backfill from git history (ADR-44); its library is `scripts/team/team_lib/metrics_tools.py` (running the tools and their refusals), `scripts/team/team_lib/code_metrics.py` (radon's figures), `scripts/team/team_lib/metrics_coverage.py` (the coverage counts and the refusals of stale or partial data), `scripts/team/team_lib/metrics_record.py` (the record's row), `scripts/team/team_lib/metrics_compare.py` (the printed comparison), `scripts/team/team_lib/metrics_backfill.py` and `scripts/team/team_lib/metrics_analysis.py` (the notebook's chart data).
  - `scripts/team/run_notebooks.py` (key: watched at G2): runs the notebooks with nbclient, fails on a cell error or a stderr output, and writes them with their run metadata cleaned (ADR-33).
  - `scripts/team/team_charts.py`: the notebook's bar charts; the one module that imports matplotlib (ADR-33).
  - `scripts/team/copy_core.py` (key: watched at G2): the core copy command: copies the `team core` files git tracks into another project, writes its profile and map skeletons, starts its run records and domain skills folder, and marks the carried estimates with a `copy boundary` row (ADR-41).
  - `scripts/team/team_lib/core_copy.py` (key: watched at G2): the copy's file choice and plan, with the existing-paths refusal (ADR-41).
  - `scripts/team/team_lib/core_target.py` (key: watched at G2): the copy's checks of the target and its writing (ADR-41).
  - `scripts/team/team_lib/skeletons.py` (key: watched at G2): the profile and map skeletons and the empty run records of a copy (ADR-41).
  - `scripts/team/notify.py`: the team's notifier: a notice to the phone (Telegram) and the desktop (a toast) when the team waits for the user, the hook's notices, and the healthchecks.io watchdog that pings while the team works (ADR-27, ADR-29). Its secrets live outside the repository, in `~/.config/agent-team/notifier.toml`.
  - `scripts/team/notify_lib/`: its library (settings and the secret file's checks, web requests, Telegram, the toast, the heartbeat, the watchdog).
- `scripts/suite_times.py`: times one serial run of the test suite and every QA scenario alone, into the suite-time records (at retros).
- `scripts/architecture_candidates.py` (key: watched at G2): what the architect should look at, and the structural trigger for a review.
- `scripts/arch_lib/` (key: watched at G2): its library.
- `scripts/spec_review_candidates.py` (key: watched at G2): what the spec reviewer should look at.
- `scripts/check_traceability.py` (keys: check scripts, watched at G2): the gate that every spec scenario has a Gherkin scenario, but for one a started change removes (ADR-45).
- `scripts/secret_scan.py` (keys: check scripts, watched at G2): the secret scan gate: gitleaks, from a wheel whose hash `uv.lock` pins, run over the files a commit could carry after a check of the binary's sha256; `--history` scans every commit, once at the first security review (ADR-46, RK-53).
- `scripts/secret_scan_files.py` (keys: check scripts, watched at G2): the secret scan's file work: the git listing of the files a commit could carry, the copy of that tree into a temporary folder (the ignore file of gitleaks at the top level is copied under another name, so it is scanned but not loaded) and the bare mirror clone for the history scan; a git failure ends the scan in exit 2 (ADR-46).
- `scripts/claude_guard.py` (key: guard scripts): the agents' hook guard: the QA lanes, and the entry for the maker lanes. Guard role: the router of the hook guard's modes (QA, maker, draft); all of them use the shell rules in `scripts/guard_shell.py`.
- `scripts/guard_makers.py` (key: guard scripts): the hook guard's maker lanes: writes, gates and Bash per lane (ADR-19, ADR-31). Guard role: the maker guard, with `scripts/guard_moves.py`, `scripts/guard_search.py` and, for the ops-bash mode, `scripts/guard_ops.py`.
- `scripts/guard_ops.py` (key: guard scripts): the devops engineer's own commands: sync, lock, dev dependencies, the reinstall and `ps` (ADR-31). Guard role: the maker guard's ops-bash mode.
- `scripts/guard_draft.py` (key: guard scripts): the drafter's lane and commands, the draft-write and draft-bash modes (ADR-34). Guard role: the draft guard, with `scripts/guard_search.py` and `scripts/guard_shell.py` for the bash mode.
- `scripts/guard_phase.py` (key: guard scripts): the phase guard, run by the project settings' hooks for the Lead's session: it holds a lifecycle step until its phase file is read in the session, and BUILD's makers, G2 and CLOSE until the user's "apply", a passing verify task and the user's "accept" (in a run the user picked, the Lead's acceptance under L-73); only the user lifts it (L-69, ADR-42). Guard role: the phase guard's entry and its check and reset modes.
- `scripts/guard_phase_record.py` (key: guard scripts): the phase guard's state, outside the repository, and its record mode (ADR-42). Guard role: part of the phase guard.
- `scripts/guard_phase_steps.py` (key: guard scripts): the phase guard's step table and command matching (ADR-42). Guard role: part of the phase guard.
- `scripts/guard_phase_words.py` (key: guard scripts): the phase guard's prompt mode, the user's own words: whether a prompt says "accept" or "apply" (anywhere, but not in a question nor after a negation; ADR-42 rule 4, B-159), and whether it answers the start choice with several numbers, a picked run (L-73, B-188). Guard role: part of the phase guard.
- `scripts/guard_phase_report.py` (key: guard scripts): the phase guard's reading of a change's acceptance report: the user's or the Lead's acceptance, and an open security blocker that holds CLOSE (ADR-42, B-172). Guard role: part of the phase guard.
- `scripts/guard_shell.py` (key: guard scripts): the shell rules the guards share (shell operators, read-only git). Guard role: the rules every guard uses; the draft guard's bash mode also uses it.
- `scripts/guard_moves.py` (key: guard scripts): which moves and deletes a maker may run in its own lane (ADR-19). Guard role: part of the maker guard.
- `scripts/run_gates.py` (keys: check scripts, watched at G2): the gate command: every gate in one run, one summary line each (ADR-19); with `--changed`, pytest runs only the test sets the changed files select (ADR-36).
- `scripts/gate_sets.py` (keys: check scripts, watched at G2): the test-set selector: which areas a changed path selects, and the pytest command for them (ADR-36).
- `scripts/lane_fingerprint.py` (keys: check scripts, watched at G2): saves, checks and restores everything outside a maker's lane (ADR-19).
- `scripts/lane_ops.py` (keys: check scripts, watched at G2): the ops lane's extras: the check-inputs sums the Lead verifies with `sha256sum -c`, and the environment line (ADR-31).
- `scripts/guard_search.py` (key: guard scripts): the one read-only search command a maker or the QA agent may run (ADR-19, L-41). Guard role: part of the maker guard, the QA guard's qa-bash mode and the draft guard's bash mode.
- `scripts/flow.py` (keys: check scripts, watched at G2): the workflow tasks: the lifecycle's scripted steps as named sequences, one call each (ADR-23).
- `scripts/flow_steps.py` (keys: check scripts, watched at G2): running a task's steps in order, judging each result, and the one-line-per-step report.
- `scripts/flow_red.py` (keys: check scripts, watched at G2): the red task: its steps, the lane-fingerprint step it shares with green, its id check, and the red step, which reads pytest's summary and expects each red test to fail (ADR-19).
- `scripts/flow_qa.py` (keys: check scripts, watched at G2): the workflow tasks that run the QA pack: `fixes`, `qa-start` and `qa-end` (ADR-23, ADR-28).

## Configuration

- `.gitignore`: what git ignores.
- `LICENSE`: the MIT license text.

Not tracked and not described: .venv (the uv environment), the caches (.mypy_cache, .pytest_cache,
.ruff_cache, `__pycache__`), .coverage, .codegraph (a local code-index tool's folder, ignored
in `.gitignore`), and .git.
