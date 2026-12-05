# Project profile

The facts the agent team needs about this project, in one place (ADR-17). The agents and
skills are generic and read this file for them. It holds facts only: it grants no tool,
no tier and no authorization. When the project changes, this file changes with it; a
test (`tests/shared/unit/test_team_profile_shared.py`) checks that every path in Paths and every
script in Scripts exists. Detailed conventions stay in `CLAUDE.md` and
`.claude/rules/`; the map of the whole repository is `STRUCTURE.md`.

## Product

- name: `tq`
- command: `tq`
- description: a minimalist command-line task tracker (Python, standard library only at run time, SQLite in write-ahead-log mode, managed with uv, run mainly under WSL)
- reviewer: the user reviews the code and is not a low-level specialist; prefer plain, readable code over clever code

## Running safely

- The user's real data is `~/.local/share/tq/tq.db`. Never run the product against it unless the user asks: every command opens the file, and the first run after an upgrade changes its schema. No hook guards it (turned off by the user, L-47): every command that runs the product names an absolute data home in front of it. The product uses the real data for an empty or relative value.
- The test database is `~/.local/share/tq-test/tq/tq.db`, kept between sessions: `XDG_DATA_HOME=$HOME/.local/share/tq-test tq ...`.
- For a clean experiment, use a throwaway data directory: `XDG_DATA_HOME=$(mktemp -d) tq ...`.
- The QA engineer runs the product only through the QA runner (Scripts), which gives every scenario its own throwaway data directory; a hook enforces it.

## Gates

- `uv sync`
- `uv run ruff check --no-cache`
- `uv run ruff format --check --no-cache`
- `uv run mypy` (strict, on the source and the scripts)
- `uv run pytest --cov --numprocesses=auto --dist=loadfile` (parallel workers, ADR-36; fails under 100% branch coverage of the source and the scripts, subprocess runs included)
- `uv run python scripts/check_traceability.py`
- `openspec validate --all --strict`

## Paths

- source: `src/tq/`
- scripts: `scripts/`
- build files (the devops engineer's lane besides the scripts): `pyproject.toml`, `uv.lock`
- draft files (the drafter's lane, ADR-34): changes in progress, backlog, work plan, estimates record and retro log, as the entries of that name below say; archived changes left out
- guard scripts (outside every maker's lane): `scripts/claude_guard.py`, `scripts/guard_makers.py`, `scripts/guard_moves.py`, `scripts/guard_search.py`, `scripts/guard_shell.py`, `scripts/guard_ops.py`, `scripts/guard_draft.py`
- check scripts (in the devops engineer's lane, watched at G2): `scripts/check_traceability.py`, `scripts/run_gates.py`, `scripts/lane_fingerprint.py`, `scripts/flow.py`, `scripts/flow_steps.py`, `scripts/flow_red.py`, `scripts/flow_qa.py`, `scripts/lane_ops.py`, `scripts/gate_sets.py`
- guard roles: the maker guard is `scripts/guard_makers.py` with `scripts/guard_moves.py`, `scripts/guard_search.py` and, for the ops-bash mode, `scripts/guard_ops.py`; the QA guard's qa-bash mode also uses `scripts/guard_search.py`; the draft guard is `scripts/guard_draft.py` (the draft-write and draft-bash modes, with `scripts/guard_search.py` and `scripts/guard_shell.py` for the bash mode), routed by `scripts/claude_guard.py`; all use the shell rules in `scripts/guard_shell.py`
- user-visible text (what the UX reviewer checks): `src/tq/cli/`, `src/tq/render/`, `src/tq/domain/errors.py`, `src/tq/domain/due/`, `src/tq/storage/failures.py`, `README.md`, and the notebooks' rendered outputs (`notebooks/`; L-60)
- tests: `tests/`
- architecture tests: `tests/shared/unit/test_architecture.py`
- user docs and package tree: `README.md`
- project instructions: `CLAUDE.md`
- conventions: `.claude/rules/`
- testing conventions: `.claude/rules/testing.md`
- spec-authoring rules: `.claude/rules/openspec.md`
- decision format: `.claude/rules/adr.md`
- specs: `openspec/specs/`
- spec-review accepted list (findings the user declined): `openspec/spec-review-accepted.md`
- spec-review reports and calibration key: `docs/reviews/spec-review/`
- changes in progress: `openspec/changes/`
- archived changes: `openspec/changes/archive/`
- backlog: `BACKLOG.md`
- work plan: `PLAN.md`
- decisions: `docs/architecture/decisions/`
- decision index: `docs/architecture/README.md`
- quality drivers: `docs/architecture/drivers.md`
- architecture health log: `docs/architecture/health-log.md`
- risk register: `docs/architecture/risks.md`
- QA folder: `qa/`
- QA scenarios: `qa/scenarios/`
- defect log: `qa/DEFECTS.md`
- QA run log: `qa/LOG.md`
- QA format: `qa/README.md`
- QA charters and corner-case classes: `qa/charters.md`
- QA areas (scenario tags): `qa/areas.json`
- QA scratch space: `qa/scratch/`
- team folder: `docs/team/`
- estimates record: `docs/team/estimates.md`
- retro log: `docs/team/retro-log.md`
- KPI record (the KPIs, their targets and each role's time box; B-117): `docs/team/kpis.md`
- defects record (harvested from the defect log, for the KPIs): `docs/team/defects.csv`
- time records (harvested): `docs/team/agent-times.csv`, `docs/team/lead-calls.csv`
- suite times (measured at retros): `docs/team/test-times.csv`, `docs/team/qa-times.csv`
- notebooks (the Lead's, outside every maker's lane; ADR-33): `notebooks/`
- the notebook's test fixtures: `tests/fixtures/team-records/`, `tests/fixtures/notebooks/`
- kernel tests (their rows in the test times record are the notebooks' cost to the gate; ADR-33): `tests/tooling/unit/test_notebooks.py` and the files test_run_notebooks*.py in `tests/tooling/unit/team/`
- watched at G2 (maker edits listed, B-37): `tests/shared/unit/test_architecture.py`, `tests/shared/unit/test_test_layout.py`, `tests/shared/unit/test_architecture_rules.py`, `tests/shared/unit/test_coverage_gate.py`, `tests/tooling/unit/test_maker_lanes.py`, `tests/tooling/unit/test_guard_makers.py`, `tests/tooling/unit/test_guard_draft.py`, `tests/tooling/unit/test_claude_guard.py`, `tests/records/unit/test_team_docs.py`, `tests/records/unit/test_team_profile.py`, `tests/tooling/unit/test_traceability.py`, `tests/records/unit/test_arch_docs.py`, `tests/records/unit/test_backlog.py`, `tests/records/unit/test_plan.py`, `tests/records/unit/test_spec_review_records.py`, `tests/tooling/unit/test_qa_files.py`, `tests/tooling/unit/test_run_gates.py`, `tests/tooling/unit/test_lane_fingerprint.py`, `tests/tooling/unit/test_review_diff.py`, `tests/tooling/unit/test_flow.py`, `tests/tooling/unit/test_flow_red.py`, `tests/tooling/unit/test_guard_search.py`, `tests/tooling/unit/test_maker_commands.py`, `tests/tooling/unit/qa/test_fake_clock.py`, `tests/product/unit/test_clock_reads.py`, `tests/records/unit/test_qa_records.py`, `tests/support/clock_reads.py`, `tests/tooling/unit/test_gate_sets.py`, `tests/shared/unit/test_test_areas.py`, `tests/shared/unit/test_maker_lanes_shared.py`, `tests/shared/unit/test_maker_commands_shared.py`, `tests/shared/unit/test_team_profile_shared.py`, `tests/shared/unit/test_traceability_shared.py`, `tests/shared/unit/test_arch_docs_shared.py`, `tests/shared/unit/test_backlog_shared.py`, `tests/shared/unit/test_qa_files_shared.py`, `tests/shared/unit/test_run_gates_shared.py`, `tests/shared/unit/test_flow_shared.py`, `tests/shared/unit/test_fake_clock_shared.py`, `tests/support/maker_checks.py`, `tests/support/command_tables.py`, `tests/support/backlog_checks.py`, `tests/support/qa_checks.py`, `tests/support/adr_checks.py`, `tests/support/profile_checks.py`, `scripts/architecture_candidates.py`, `scripts/arch_lib/`, `scripts/spec_review_candidates.py`, `scripts/qa_run.py`, `scripts/qa_lib/`, `scripts/agent_costs.py`, `scripts/agent_args.py`, `scripts/agent_kpis.py`, `scripts/team_lib/`, `scripts/review_diff.py`, `scripts/review_notebook.py`, `scripts/check_traceability.py`, `scripts/run_gates.py`, `scripts/gate_sets.py`, `scripts/lane_fingerprint.py`, `scripts/flow.py`, `scripts/flow_steps.py`, `scripts/flow_red.py`, `scripts/flow_qa.py`, `scripts/lane_ops.py`, `scripts/run_notebooks.py`, `tests/tooling/unit/test_notebooks.py`, `pyproject.toml`

The QA engineer is black-box: it must not read the source or the tests above (ADR-12).
The maker agents' write lanes (tests for the test engineer; the source for the software
engineer; the scripts except the guard scripts, and the build files, for the devops engineer; the draft files, for the drafter) are set by the guard scripts, not by this file (ADR-19, ADR-31).

## Scripts

- QA runner: `uv run python scripts/qa_run.py` (`--all`, `--pack [REV]` (every scenario but the slow set, which runs when the changes since REV select it; ADR-28), `--slow`, `--since REV`, `--ids QA-001,…`, `--explore FILE`, `--list`, `--check-defects`)
- spec-review candidates: `uv run python scripts/spec_review_candidates.py` (`--change NAME` for one change, `--root DIR` for another tree such as a calibration fixture, `--mark` after a full review)
- architecture candidates: `uv run python scripts/architecture_candidates.py` (`--since REV`, `--no-git`, `--mark`; prints `TRIGGER` lines when a change is structural)
- traceability check: `uv run python scripts/check_traceability.py`
- agent costs and work: `uv run python scripts/agent_costs.py` (`harvest`, which also copies the defect log into the defects record; `report` and `work` with `--change NAME`, `--since YYYY-MM-DD`; `report --run ID`; `work --item B-nn`; `kpis --change NAME --run SESSION [--g1 TIME] [--g2 TIME]`, one change's KPI lines against the KPI record, G1 and G2 as ISO times with a zone, G1 by default the change's first test-engineer run and G2 by default now; `measures [--since YYYY-MM-DD] [--session ID]`, one Markdown table of the Lead sessions' waits, silent stretches, stale timers, calls and read share)
- suite times: `uv run python scripts/suite_times.py` (`tests`, one serial run of the test suite, or `qa`, every QA scenario alone; `--out FILE`; writes `docs/team/test-times.csv` or `docs/team/qa-times.csv`; at retros)
- notebook runner: `uv run python scripts/run_notebooks.py` (`[NAME ...]`, every notebook in `notebooks/` by default; `--records DIR`, default `docs/team`; `--out DIR`, default in place; ADR-33)
- gate command: `uv run python scripts/run_gates.py` (`--logs DIR`; `--changed`, pytest runs only the test sets the changed files select and a `Test sets:` line says which; a plain run is the full gate; makers run it with `--changed` and no other option, or plain once to check a failure that is coverage only (their agent files, step 3); ADR-36)
- lane fingerprint: `uv run python scripts/lane_fingerprint.py` (`save`, `check` or `restore`, then `test`, `code` or `ops`, then a folder; `save ops` also writes `checks.sums` and `environment.sums`, and `check ops` and `restore ops` list changed `.venv` start-up files on lines of their own; ADR-31)
- review diff: `uv run python scripts/review_diff.py` (`full BASE OUT SNAPSHOT`; `since SNAPSHOT OUT`; either with `--with-changes` to keep `openspec/changes` in the diff, and with `-- PATH...` to limit it; a changed notebook is written as its cells' text with each output on one line, and left out when that text is unchanged, B-127)
- workflow tasks: `uv run python scripts/flow.py` (`red TEST-FP-DIR MAKER-FP-DIR [--lane code|ops] [--passing ID]... ID...`, the fingerprint folders of the run just checked and of the next maker's run, the ids as folder, file or node ids relative to the project, or `@FILE` for a file with one argument a line (an id, or `--passing=ID`), so an id with spaces or quotes needs no shell quoting; a module that fails at import counts as red for the ids inside it, and is given by its path (a node id inside it stops pytest's whole run: the task then says so); `green MAKER-FP-DIR [--lane code|ops] [--save-test TEST-FP-DIR]`, which runs the gate command with `--changed`; `verify BASE OUT-DIR`, which runs the full gate command first, stops when it fails, then writes `OUT-DIR/review.diff` and its snapshot `OUT-DIR/review.snap`; `fixes SNAPSHOT OUT [--since REV]`; `qa-start DIR [--all | --since REV | --change NAME]`; `qa-end DIR [--since REV]` (`fixes` and `qa-end` run the QA pack since REV, default `HEAD`); `report CHANGE BASE [--session ID] [--g1 TIME]`; each with `--logs DIR` before the task; ADR-23)
- notifier: `uv run python scripts/notify.py` (`send --title TITLE (--text TEXT | --file PATH)`, a notice to the phone and the desktop that also stops the watchdog and pauses the check; `watch`, the watchdog, run as a background command; `stop`; `hook`, run by the `Notification` hook; `init`, the empty secret file; ADR-27, ADR-29)
- QA guard (a hook, not run by hand): `scripts/claude_guard.py` (its qa-bash mode allows the QA runner, read-only git and one read-only search)

## Build and environment

- package manager: `uv`; dependencies are declared in `pyproject.toml` and locked in `uv.lock`
- runtime dependencies: none, the standard library only (ADR-01; a fitness test in `tests/shared/unit/test_architecture_rules.py`)
- dev dependencies: the `dev` group, changed with `uv add --dev NAME` and `uv remove --dev NAME`
- sync: `uv sync`, the first gate
- install the product command from a checkout: `uv tool install --reinstall .` (it replaces the user's own `tq`; only on the brief's allowance, ADR-31)
- platform: WSL (Linux under Windows)
- processes to look for when a run hangs: `tq`, `pytest`, `ruff`, `mypy`, `openspec`, `sleep`

## Notices

- channel: a Telegram bot (phone and Telegram Desktop) and a Windows toast (ADR-27)
- heartbeat: a healthchecks.io check, pinged by the watchdog only while the team works unattended (ADR-29)
- secret file: `$XDG_CONFIG_HOME/agent-team/notifier.toml` (`~/.config/agent-team/notifier.toml` by default), mode 0600, outside the repository; the agents never read or print it; the project settings deny the Read and Edit tools on the default path (a user who sets `XDG_CONFIG_HOME` adds the rule for that path by hand)
- state folder: `$XDG_STATE_HOME/agent-team/` (`~/.local/state/agent-team/` by default): the watchdog's pid file, the activity marker the `PostToolUse` hook touches, and the time of the last notice
- hooks: `.claude/settings.json` (`Notification` and `PostToolUse`)

## Test layers

- areas (the names of ADR-36 decision 6; the area rule is in `.claude/rules/testing.md`; `tests/shared/unit/test_test_layout.py` checks the layout): `tests/product/`, `tests/tooling/`, `tests/records/`, `tests/shared/`, each with its layer folders below
- unit: `tests/<area>/unit/`, plain pytest
- behavior: `tests/product/features/`, Gherkin through pytest-bdd, in-process with an injected clock; every spec scenario has a Gherkin scenario of the same name
- end-to-end: `tests/product/e2e/`, the installed command run as a subprocess
- shared steps and helpers: `tests/support/`
