# Project profile

The facts the agent team needs about this project, in one place (ADR-17). The agents and
skills are generic and read this file for them. It holds facts only: it grants no tool,
no tier and no authorization. When the project changes, this file changes with it. Where
things live is not here: the map `STRUCTURE.md` holds it, with the keys the agents read
(ADR-37). A test (`tests/shared/unit/test_structure_map_shared.py`) checks that this file
has exactly the sections below, that every script in Scripts exists, and that every path
it names is an entry in the map. Detailed conventions stay in `CLAUDE.md` and
`.claude/rules/`.

## Product

- name: `tq`
- command: `tq`
- description: a minimalist command-line task tracker (Python, standard library only at run time, SQLite in write-ahead-log mode, managed with uv, run mainly under WSL)
- reviewer: the user reviews the code and is not a low-level specialist; prefer plain, readable code over clever code
- repository: public on GitHub; anything pushed can be read by anyone and cannot be taken back

## Running safely

- The user's real data is `~/.local/share/tq/tq.db`. Never run the product against it unless the user asks: every command opens the file, and the first run after an upgrade changes its schema. No hook guards it (turned off by the user, L-47): every command that runs the product names an absolute data home in front of it. The product uses the real data for an empty or relative value.
- The test database is `~/.local/share/tq-test/tq/tq.db`, kept between sessions: `XDG_DATA_HOME=$HOME/.local/share/tq-test tq ...`.
- For a clean experiment, use a throwaway data directory: `XDG_DATA_HOME=$(mktemp -d) tq ...`.
- The QA engineer runs the product only through the QA runner (Scripts), which gives every scenario its own throwaway data directory; a hook enforces it.
- The real data home also holds `google-calendar.json` once the user connects to Google Calendar (ADR-49). Agents never run `tq calendar connect` or `disconnect` (nor `sync`, when it exists) unless the user asks (the gate's tests and the QA runner, which run them on their own throwaway data homes with a fake client and no real sign-in, are not such a run), and never connect the test data home. Agents never read, print or copy `google-calendar.json` (nor a `.tmp` copy a crash leaves beside it) or a downloaded `client_secret*.json`, with any tool, unless the user asks: the deny rules in the project settings stop Read and Edit and the Bash commands that name them, but not a command that does not, so this rule is the protection (ADR-49 rule 9).

## Gates

- `uv sync`
- `uv run ruff check --no-cache`
- `uv run ruff format --check --no-cache`
- `uv run mypy` (strict, on the source and the scripts)
- `uv run python scripts/secret_scan.py` (gitleaks over the files a commit could carry; ADR-46)
- `uv run pytest --cov --numprocesses=auto --dist=loadfile` (parallel workers, ADR-36; fails under 100% branch coverage of the source and the scripts, subprocess runs included)
- `uv run python scripts/check_traceability.py`
- `openspec validate --all --strict`

The QA engineer is black-box: it must not read the source or the tests (map: source, tests), ADR-12.
The maker agents' write lanes (tests for the test engineer; the source for the software
engineer; the scripts except the guard scripts, and the build files, for the devops engineer; the draft files, for the drafter) are set by the guard scripts, not by this file (ADR-19, ADR-31).

## Scripts

- QA runner: `uv run python scripts/qa_run.py` (`--all`, `--pack [REV]` (every scenario but the slow set, which runs when the changes since REV select it; ADR-28), `--slow`, `--since REV`, `--ids QA-001,…`, `--explore FILE`, `--list`, `--check-defects`, `--log-heading TRIGGER` (appends the next run-log heading), `--check-log`)
- spec-review candidates: `uv run python scripts/spec_review_candidates.py` (`--change NAME` for one change, `--root DIR` for another tree such as a calibration fixture, `--mark` after a full review)
- architecture candidates: `uv run python scripts/architecture_candidates.py` (`--since REV`, `--no-git`, `--mark`; prints `TRIGGER` lines when a change is structural)
- traceability check: `uv run python scripts/check_traceability.py`
- secret scan: `uv run python scripts/secret_scan.py` (the gate, with `scripts/secret_scan_files.py`, which lists the files, copies the tree and clones the mirror: gitleaks over the files a commit could carry, after a check of the binary's sha256; `--history` scans every commit, run once at the first security review; `--root PATH`; RK-53, ADR-46). Run gitleaks only through this script, never `uv run gitleaks`: the wheel's own command skips the hash check and can download a binary
- agent costs and work: `uv run python scripts/team/agent_costs.py` (`harvest`, which also copies the defect log into the defects record and reads this profile's Scripts labels to classify the Lead's calls, ADR-39; `report` and `work` with `--change NAME`, `--since YYYY-MM-DD`; `report --run ID`; `work --item B-nn`; `kpis --change NAME --run SESSION [--g1 TIME] [--g2 TIME]`, one change's KPI lines against the KPI record, the Lead's cost being the change's own part of the session as `measures --session SESSION` splits it (the session alone, so calls before its first named change belong to none; the whole session when its transcript is gone; its `Lead:` line counts the change's phase rows that held an unpriced response, counted as $0, and, when the session holds no row of the change, says so and suggests checking the name or giving the right session with `--run`), G1 and G2 as ISO times with a zone, G1 by default the change's first test-engineer run and G2 by default now; `measures [--since YYYY-MM-DD] [--session ID]`, one Markdown table of the Lead sessions' waits, silent stretches, stale timers, calls and read share, then a table of the Lead's calls and cost per phase of each change, the phases marked by the G1 and G2 notices and the kinds of its calls; `roles [--window N]`, the agent KPIs per role for the newest window or N windows back, against the KPI record's agent table; `trajectory RUN_ID` or `trajectory --session ID --from TIME --to TIME`, with `--out FILE`, one run or a stretch of a Lead session condensed to one line per tool call and a summary; `sample --since YYYY-MM-DD`, per role that ran in 4 or more changes since the date up to 5 runs to condense (costliest, longest, overruns, median) and the Lead's 3 costliest phase stretches; `bias`, per window of 10 changes of the estimates record the changes whose cost and time fell below, inside and above their estimate's range, the median ratio of the actual to the range's middle, and the correction factors the retro multiplies into the estimates record's `Correction` line, which `effort-estimation` applies (`team-retro` step 2))
- suite times: `uv run python scripts/suite_times.py` (`tests`, one serial run of the test suite, or `qa`, every QA scenario alone; `--out FILE`; writes `records/team/test-times.csv` or `records/team/qa-times.csv`; `tests` then prints the seconds by layer and the kernel tests' sum; at retros)
- notebook runner: `uv run python scripts/team/run_notebooks.py` (`[NAME ...]`, every notebook in `notebooks/` by default; `--records DIR`, a folder holding every record, such as a test snapshot; default: the run records' folder and the carried records' folder (ADR-38); `--out DIR`, default in place; ADR-33)
- code metrics: `uv run python scripts/team/code_metrics.py` (`record [--change NAME] [--no-coverage]`, one dated row per area in the code metrics record (map: code metrics record) from radon and the gate's coverage data, then the comparison with the previous run, at every CLOSE; `backfill`, one row per archived change from git history, without coverage; ADR-44)
- gate command: `uv run python scripts/run_gates.py` (`--logs DIR`; `--changed`, pytest runs only the test sets the changed files select and a `Test sets:` line says which; a plain run is the full gate; makers run it with `--changed` and no other option, or plain once to check a failure that is coverage only (their agent files, step 3); ADR-36)
- lane fingerprint: `uv run python scripts/lane_fingerprint.py` (`save`, `check` or `restore`, then `test`, `code` or `ops`, then a folder; `save ops` also writes `checks.sums` and `environment.sums`, and `check ops` and `restore ops` list changed `.venv` start-up files on lines of their own; ADR-31)
- review diff: `uv run python scripts/review_diff.py` (`full BASE OUT SNAPSHOT`; `since SNAPSHOT OUT`; either with `--with-changes` to keep `openspec/changes` in the diff, and with `-- PATH...` to limit it; a changed notebook is written as its cells' text with each output on one line, and left out when that text is unchanged, B-127)
- workflow tasks: `uv run python scripts/flow.py` (`red TEST-FP-DIR MAKER-FP-DIR [--lane code|ops] [--passing ID]... [ID...]`, at least one id or `--passing` id, the fingerprint folders of the run just checked and of the next maker's run, the ids as folder, file or node ids relative to the project, or `@FILE` for a file with one argument a line (an id, or `--passing=ID`), so an id with spaces or quotes needs no shell quoting; a module that fails at import counts as red for the ids inside it, and is given by its path (a node id inside it stops pytest's whole run: the task then says so); `green MAKER-FP-DIR [--lane code|ops] [--save-test TEST-FP-DIR]`, which runs the gate command with `--changed`; `verify BASE OUT-DIR`, which runs the full gate command first, stops when it fails, then writes `OUT-DIR/review.diff` and its snapshot `OUT-DIR/review.snap`; `fixes SNAPSHOT OUT [--since REV]`; `qa-start DIR [--all | --since REV | --change NAME] [--trigger TEXT]`, which writes the QA run log's heading (the trigger: TEXT, else NAME, else `adhoc`); `qa-end DIR [--since REV]`, which also checks that log (`fixes` and `qa-end` run the QA pack since REV, default `HEAD`); `report CHANGE BASE [--session ID] [--g1 TIME]`; each with `--logs DIR` before the task; ADR-23)
- notifier: `uv run python scripts/team/notify.py` (`send --title TITLE (--text TEXT | --file PATH)`, a notice to the phone and the desktop that also stops the watchdog and pauses the check; `watch`, the watchdog, run as a background command; `stop`; `hook`, run by the `Notification` hook; `init`, the empty secret file; ADR-27, ADR-29)
- core copy: `uv run python scripts/team/copy_core.py` (`TARGET`, an existing folder of another project; `--force` replaces the paths that exist there and lists each; ADR-41)
- QA guard (a hook, not run by hand): `scripts/claude_guard.py` (its qa-bash mode allows the QA runner, read-only git and one read-only search)
- phase guard (hooks, not run by hand): `scripts/guard_phase.py` (with `scripts/guard_phase_record.py`, `scripts/guard_phase_steps.py`, `scripts/guard_phase_words.py` and `scripts/guard_phase_report.py`; the modes `prompt`, `record`, `reset` and `check`, wired in `.claude/settings.json`; it holds a lifecycle phase's steps until its phase file is read in the session, and BUILD's makers, G2 and CLOSE until their gates pass (CLOSE on the user's "accept", or in a run the user picked by answering the `Start` notice's choice with a reply made only of two or more different numbers, apart by commas, white space or "and", on the report's last line `Accepted by the Lead under L-73.`); it refuses the archive while `acceptance.md` lists an open security blocker, and after a waiver it takes only the user's own accept; the user lifts it for the session with a prompt that starts with `phase-guard off`, and one that starts with `phase-guard on` sets it again (the words elsewhere in a prompt do nothing); ADR-42)

## Build and environment

- package manager: `uv`; dependencies are declared in `pyproject.toml` and locked in `uv.lock`
- runtime dependencies: none, the standard library only (ADR-01; a fitness test in `tests/shared/unit/test_architecture_rules.py`)
- dev dependencies: the `dev` group, changed with `uv add --dev NAME` and `uv remove --dev NAME`
- module size limit: 200 lines for each module of the source (map: source) and each script (map: scripts), set as `MAX_MODULE_LINES` in `tests/shared/unit/test_architecture.py` and checked there by `test_modules_stay_within_the_size_limit` and `test_scripts_stay_within_the_size_limit`; the gate fails above it, so split a module by job before it grows past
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

- areas (the names of ADR-36 decision 6; the area rule is in `.claude/rules/testing.md`; `tests/shared/unit/test_test_layout.py` checks the layout): `tests/product/`, `tests/tooling/`, `tests/records/`, `tests/team/` (the team core's tests, which travel with the core; ADR-39), `tests/shared/`, each with its layer folders below
- the team core's test helpers and fixtures: `tests/team/team_support/` (imported as `team_support`) and `tests/team/fixtures/`
- unit: `tests/<area>/unit/`, plain pytest
- behavior: `tests/product/features/`, Gherkin through pytest-bdd, in-process with an injected clock; every spec scenario has a Gherkin scenario of the same name
- end-to-end: `tests/product/e2e/`, the installed command run as a subprocess
- shared steps and helpers: `tests/support/`
