# Repository map

Where everything in this repository lives, what it holds, and which file is the source
of truth for it. Every tracked top-level entry, and every entry one level down in the
container folders, is described here; `tests/shared/unit/test_structure_map_shared.py` fails when one
is missing or when a path below does not exist. Deeper detail lives where this map
points: the package tree in `README.md`, the paths the agent team reads in
`docs/team/profile.md`.

## Kinds of record

The Lead is the main Claude Code session that runs the change lifecycle; the other
roles are agents listed in `docs/team/roster.md`.

| Record | Source of truth | Written by |
|---|---|---|
| What `tq` does (behavior) | `openspec/specs/<capability>/spec.md` | the Lead, through changes |
| Work in progress | `openspec/changes/<name>/` (proposal, design, tasks, delta specs, acceptance report) | the Lead |
| Finished changes | `openspec/changes/archive/<date>-<name>/` (with an acceptance report since the lifecycle, ADR-15) | the Lead, at archive |
| Architecture decisions | `docs/architecture/decisions/NN-*.md`, indexed in `docs/architecture/README.md` | the Lead, from the architect's drafts |
| Quality scenarios | `docs/architecture/drivers.md` (`QS-nn`, ADR-21) | the Lead, in the change that needs one |
| Risks that outlive a change | `docs/architecture/risks.md` (`RK-nn`, ADR-21) | the Lead, at PROPOSE and from accepted architecture reviews and audits |
| Work to do later | `BACKLOG.md` | the Lead (open items have a trigger) |
| The order of work: which change comes next | `PLAN.md` | the Lead (at every CLOSE and grooming, L-32) |
| Defects | `qa/DEFECTS.md` | the QA engineer; the Lead adds `deferred: B-nn` or `fixing: <change>` to every outstanding defect at triage (B-36), and `escaped` to every new one (B-117) |
| QA scenarios | `qa/scenarios/*.md` | the QA engineer |
| QA runs | `qa/LOG.md` | the QA engineer |
| Agent runs and their cost | `docs/team/agent-runs.csv` | `scripts/agent_costs.py harvest` |
| What each agent run did, per backlog item | `docs/team/work-records.csv` (from each run's work record and its tool calls) | `scripts/agent_costs.py harvest` |
| How long each agent run and each Lead gate, QA and check command took | `docs/team/agent-times.csv`, `docs/team/lead-calls.csv` (from the session transcripts) | `scripts/agent_costs.py harvest` |
| Which change each defect got past, for the KPIs | `docs/team/defects.csv` (from `qa/DEFECTS.md`) | `scripts/agent_costs.py harvest` |
| The team's KPIs, their targets and each role's time box | `docs/team/kpis.md` (B-117) | the Lead (targets and boxes at retros) |
| How long each test and each QA scenario takes, run alone | `docs/team/test-times.csv`, `docs/team/qa-times.csv` | `scripts/suite_times.py`, at retros |
| The team's analytics: charts of the records above | `notebooks/team-analytics.ipynb`, committed with its outputs (ADR-33) | `scripts/run_notebooks.py`, at retros |
| Retros and tier changes | `docs/team/retro-log.md`, with `docs/team/.retro` | the Lead |
| Who does what, tiers | `docs/team/roster.md` | the Lead (retro rules) |
| What the team learned, and why | `docs/team/lessons.md` | the Lead (retro, CLOSE; ADR-20) |
| Estimated and actual size, cost and time per change | `docs/team/estimates.md` | the Lead (estimate at PROPOSE, row at CLOSE) |
| Project facts for the agents | `docs/team/profile.md` | the Lead |
| Conventions | `CLAUDE.md`, `.claude/rules/*.md` | the user and the Lead |
| The user's real tasks | `~/.local/share/tq/tq.db`, outside the repository; never touched by tests or agents | `tq` |

## Product

- `src/`: the Python source.
- `src/tq/`: the `tq` package, layered `cli` → `service` → `domain` / `storage` (ADR-04); its tree is in `README.md`. `src/tq/config.toml` is the one place for the version, the names and the tuning values (ADR-22).
- `pyproject.toml`: the package (its version taken from `src/tq/config.toml`), its dev tools, and the gate settings (ruff, strict mypy on `src/` and `scripts/`, pytest, 100% branch coverage, ADR-18).
- `uv.lock`: the locked dependency versions (managed by `uv`, never edited by hand).
- `README.md`: the user docs: install, commands, examples, the package tree.

## Behavior and changes (OpenSpec)

- `openspec/`: the specs and changes, managed with the `openspec` command.
- `openspec/config.yaml`: the OpenSpec schema, the project context, and per-artifact rules.
- `openspec/specs/`: one folder per capability, each with `openspec/specs/<capability>/spec.md`, the contract for `tq`'s behavior. Every scenario has a Gherkin scenario of the same name.
- `openspec/changes/`: changes in progress, one folder each, and `openspec/changes/archive/` with every finished change; those archived since the lifecycle (ADR-15) also hold their acceptance report.
- `openspec/.spec-review`: the archives covered by the last whole-spec review (the /spec-review command).
- `openspec/spec-review-accepted.md`: the spec-review findings the user declined, which the spec reviewer does not report again. Checked by `tests/records/unit/test_spec_review_records.py`.

## Documentation and decisions

- `STRUCTURE.md`: this map of the repository.
- `docs/`: project documentation that is not user docs: `docs/architecture/` (below),
  `docs/reviews/` (below) and `docs/team/` (see Team).
- `docs/reviews/`: saved review reports: `docs/reviews/spec-review/` holds one file per spec-review report with the decisions taken on it, and `docs/reviews/spec-review/calibration-key.md`, the planted defects the calibration checks for (the /spec-review command). Checked by `tests/records/unit/test_spec_review_records.py`. `docs/reviews/test-suite/` holds one report per review of the test suite (its measurements, findings, ranked proposals and the decisions taken on them), with its appendix `<date>-cuts.md` (each proposed cut's remaining test and mutations; the change review-test-suite).
- `docs/architecture/`: architecture records: `docs/architecture/decisions/` (one ADR per file), `docs/architecture/README.md` (the decision index), `docs/architecture/drivers.md` (quality drivers and scenarios), `docs/architecture/risks.md` (the risk register), `docs/architecture/health-log.md` (audit results), and `docs/architecture/.audited` (the archives covered by the last audit).

## Planning

- `BACKLOG.md`: everything deferred, one item per ID with a kind and a trigger; Done items name the change that closed them and its commits. Checked by `tests/shared/unit/test_backlog_shared.py`.
- `PLAN.md`: the working plan: the backlog's open items grouped into planned changes, in the order the team works on them (four waves: features, the light lane for small tooling fixes, spec gaps and defects, testing improvements), with each change's status; the Lead takes the next change from here and updates it at every CLOSE and grooming (L-32). Checked by `tests/records/unit/test_plan.py`.

## Quality

- `tests/`: the automated tests, in four areas and three layers (ADR-05, ADR-18, ADR-26).
- `tests/product/`: the tests of the `tq` package, in all three layers.
- `tests/tooling/`: the unit tests of the scripts.
- `tests/records/`: the doc tests that keep the team files, the backlog, the plan and this map honest.
- `tests/shared/`: tests that read, import or run more than one area's files, or the whole repository (ADR-36 decision 6); they run with every test set: the architecture and coverage-gate fitness tests, the layout of the test folders and the area rule themselves, the secrets scan, and the `_shared` halves of tests that check a script against the real records.
- `tests/product/unit/`: unit tests of the `tq` package.
- `tests/tooling/unit/`: unit tests of the scripts: the guards, the workflow tasks, the QA runner, the team tools.
- `tests/tooling/unit/notify/`: the team notifier's tests, against a local fake server and a fake PowerShell (ADR-27, ADR-29).
- `tests/product/features/`: behavior tests, one Gherkin feature per capability, run in-process through pytest-bdd with an injected clock.
- `tests/product/e2e/`: end-to-end tests that run the installed `tq` as a subprocess.
- `tests/support/`: shared steps, helpers and builders.
- `tests/fixtures/`: sample spec trees for the spec-review candidate tests and the spec-review calibration (`/spec-review calibrate`); the seeded tree's planted defects are listed in `docs/reviews/spec-review/calibration-key.md`, which a test checks against the fixture (every quoted phrase of the key is in it).
- `tests/conftest.py`: registers the shared steps and pins `TZ` and `XDG_DATA_HOME`.
- `qa/`: the QA engineer's black-box records.
- `qa/README.md`: the QA formats: scenarios, defects, the run log.
- `qa/scenarios/`: the QA scenario pack, run by `scripts/qa_run.py`.
- `qa/DEFECTS.md`: the defect log.
- `qa/LOG.md`: one entry per QA run.
- `qa/charters.md`: the exploratory charters and corner-case classes.
- `qa/areas.json`: which source paths and capabilities select which scenarios.
- `qa/scratch/`: the QA engineer's scratch space (only `qa/scratch/.gitkeep` is tracked).

## Team (agents and process)

- `.claude/`: the Claude Code project setup.
- `.claude/agents/`: the agent definitions: code reviewer, spec reviewer, solution architect, stack evaluator, QA engineer, test engineer, software engineer, devops engineer, drafter, UX reviewer, prompt auditor (the reusable core, ADR-17). The four makers write in their own lanes: the test engineer `tests/`, the software engineer `src/tq/`, the devops engineer `scripts/` except the guard scripts plus `pyproject.toml` and `uv.lock`, the drafter `openspec/changes/` except the archive, and the backlog, plan, estimates and retro-log files (ADR-19, ADR-31, ADR-34).
- `.claude/skills/`: shared procedures, one folder with a SKILL.md file each; `.claude/skills/change-lifecycle/` is the team's process (ADR-15, ADR-19).
- `.claude/commands/`: slash commands that start agents: /architect, /deliver, /qa, /spec-review and /stack.
- `.claude/rules/`: conventions that load when matching files are touched.
- `.claude/settings.json`: project settings: the notifier's two hooks (`Notification` sends a notice, `PostToolUse` marks activity for the watchdog) and the rule that denies the agents reading or editing the notifier's secret file (ADR-29). The real-data hook is gone (L-47).
- `docs/team/`: the team's records: `docs/team/profile.md` (project facts), `docs/team/roster.md` (roles, RASI, tiers, guardrails), `docs/team/agent-runs.csv` (the cost ledger), `docs/team/work-records.csv` (the work records), `docs/team/prices.json` (list prices), `docs/team/retro-log.md` and `docs/team/.retro` (retros and the archives they covered), `docs/team/lessons.md` (what the team learned, ADR-20), `docs/team/estimates.md` (estimated and actual size, cost and time per change), `docs/team/agent-times.csv` and `docs/team/lead-calls.csv` (the time records), `docs/team/test-times.csv` and `docs/team/qa-times.csv` (the suite times), `docs/team/retro/` (each retro's own material, such as R-07's charts).
- `notebooks/`: the team's analytics as an executable Jupyter notebook, `notebooks/team-analytics.ipynb` (KPIs and outliers, costs, work, estimates, team time, suite time), committed with its outputs and refreshed at each retro; `notebooks/README.md` says how to open and refresh it (ADR-33). The Lead's; outside every maker's lane.
- `CLAUDE.md`: the project instructions every session reads: gates, workflow, safety, lessons.

## Tooling

- `scripts/`: project tools, held to the same gates as the product. The guard scripts are the Lead's; the rest, the check scripts among them, are the devops engineer's lane (ADR-31).
- `scripts/qa_run.py`: the QA runner; every scenario gets a throwaway data directory.
- `scripts/qa_lib/`: the QA runner's library, with the builders of old database versions
  (`scripts/qa_lib/old_database.py`) that the upgrade tests use too, and the fake clock
  (`scripts/qa_lib/clock_shim.py`) that the runner copies into its own install of `tq`
  (ADR-28).
- `scripts/review_diff.py`: writes a change's diff for the reviewers, and later only the diff since that review; with `--with-changes`, also the change folders (the Lead's review of a drafter run, ADR-34).
- `scripts/review_notebook.py`: a notebook's text for the review diff: its cells' sources, each output as one line and each image as a size, never the image itself (B-127).
- `scripts/agent_costs.py`: harvests agent runs into the cost ledger, the work records and the time records, copies the defect log into the defects record, and reports costs, work per backlog item and one change's KPIs.
- `scripts/agent_args.py`: the date and time arguments of `scripts/agent_costs.py`.
- `scripts/agent_kpis.py`: the `kpis` action of `scripts/agent_costs.py`, and the defect log read for the harvest.
- `scripts/team_lib/`: the team tools' library, standard library only (ADR-33): transcripts (and the transcripts harvest does not read, for its warnings), prices, ledger, work records with their grammar and report cells, the harvest, the time records, the records folder, the estimates record, the notebook's chart data (analysis, time analysis), the KPIs (the KPI record's reader, the measures, the outliers and one change's lines; `scripts/team_lib/kpis.py` is the module callers import), the Lead's transcript measures (`scripts/team_lib/lead_measures.py` for the `measures` report, and `scripts/team_lib/lead_work.py` for one transcript line and the background work), and the shared CSV file helper.
- `scripts/suite_times.py`: times one serial run of the test suite and every QA scenario alone, into the suite-time records (at retros).
- `scripts/run_notebooks.py`: runs the notebooks with nbclient, fails on a cell error or a stderr output, and writes them with their run metadata cleaned (ADR-33).
- `scripts/team_charts.py`: the notebook's bar charts; the one module that imports matplotlib (ADR-33).
- `scripts/architecture_candidates.py`: what the architect should look at, and the structural trigger for a review.
- `scripts/arch_lib/`: its library.
- `scripts/spec_review_candidates.py`: what the spec reviewer should look at.
- `scripts/check_traceability.py`: the gate that every spec scenario has a Gherkin scenario.
- `scripts/claude_guard.py`: the agents' hook guard: the QA lanes, and the entry for the maker lanes.
- `scripts/guard_makers.py`: the hook guard's maker lanes: writes, gates and Bash per lane (ADR-19, ADR-31).
- `scripts/guard_ops.py`: the devops engineer's own commands: sync, lock, dev dependencies, the reinstall and `ps` (ADR-31).
- `scripts/guard_draft.py`: the drafter's lane and commands, the draft-write and draft-bash modes (ADR-34).
- `scripts/guard_shell.py`: the shell rules the guards share (shell operators, read-only git).
- `scripts/guard_moves.py`: which moves and deletes a maker may run in its own lane (ADR-19).
- `scripts/run_gates.py`: the gate command: every gate in one run, one summary line each (ADR-19); with `--changed`, pytest runs only the test sets the changed files select (ADR-36).
- `scripts/gate_sets.py`: the test-set selector: which areas a changed path selects, and the pytest command for them (ADR-36).
- `scripts/lane_fingerprint.py`: saves, checks and restores everything outside a maker's lane (ADR-19).
- `scripts/lane_ops.py`: the ops lane's extras: the check-inputs sums the Lead verifies with `sha256sum -c`, and the environment line (ADR-31).
- `scripts/guard_search.py`: the one read-only search command a maker or the QA agent may run (ADR-19, L-41).
- `scripts/flow.py`: the workflow tasks: the lifecycle's scripted steps as named sequences, one call each (ADR-23).
- `scripts/flow_steps.py`: running a task's steps in order, judging each result, and the one-line-per-step report.
- `scripts/flow_red.py`: the red step: reads pytest's summary and expects each red test to fail (ADR-19).
- `scripts/flow_qa.py`: the workflow tasks that run the QA pack: `fixes`, `qa-start` and `qa-end` (ADR-23, ADR-28).
- `scripts/notify.py`: the team's notifier: a notice to the phone (Telegram) and the desktop (a toast) when the team waits for the user, the hook's notices, and the healthchecks.io watchdog that pings while the team works (ADR-27, ADR-29). Its secrets live outside the repository, in `~/.config/agent-team/notifier.toml`.
- `scripts/notify_lib/`: its library (settings and the secret file's checks, web requests, Telegram, the toast, the heartbeat, the watchdog).

## Configuration

- `.gitignore`: what git ignores.

Not tracked and not described: .venv (the uv environment), the caches (.mypy_cache, .pytest_cache,
.ruff_cache, `__pycache__`), .coverage, .codegraph (a local code-index tool's folder, ignored
in `.gitignore`), and .git.
