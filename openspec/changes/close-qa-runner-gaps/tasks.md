# Tasks

Backlog items for every task group: B-20. The test engineer writes the tests, the
software engineer the scripts. The Lead writes the docs and records and runs the mutation
checks. One test-engineer run (A) serves groups 1, 2, 3 and 5; a second (B) serves group 4
once group 3 is green. Groups 2 and 3 share one software-engineer run.

## 1. Move the `/mnt` refusal to failure-reporting

- [x] 1.1 Tests (test engineer, run A), as design.md D1 says: move "Data location on a
  Windows mount refused" to `tests/features/failure_reporting.feature` with its new THEN,
  add "Listing from a Windows mount refused", "Data location linked to a Windows mount
  refused" and "Empty title reported although the data location is on a Windows mount",
  add their steps to `tests/support/steps_failures.py`, and add the `tq list` end-to-end test to
  `tests/e2e/test_failures_e2e.py`. These pass on the current code (a coverage gap
  closed). Run: `uv run pytest tests/features/test_failure_reporting.py tests/features/test_task_capture.py tests/e2e/test_failures_e2e.py`.
- [x] 1.2 Run the mutations M1, M2, M2b and M2c of design.md D7, restoring each, and name
  the tests that fail (Lead).

## 2. Move the old-database builders out of the tests

- [x] 2.1 Tests (test engineer, run A), as design.md D2 says: the eight importers import
  `qa_lib.old_database`; `tests/support/old_database.py` is deleted. Red: `No module named
  'qa_lib.old_database'`. Run: `uv run pytest tests/unit/storage tests/e2e/test_priority_e2e.py tests/e2e/test_done_rm_e2e.py`.
- [x] 2.2 Code (software engineer, with group 3), as design.md D2 says:
  `scripts/qa_lib/old_database.py`, and `sandbox.py` imports it without touching
  `sys.path`. Makes 2.1 pass. Run: `uv run python scripts/run_gates.py`.
- [x] 2.3 Remove `mypy_path = "tests"` and its comment from `pyproject.toml` (Lead). Run:
  `uv run mypy`.

## 3. The scenario format and the runner's modes

- [x] 3.1 Tests (test engineer, run A), as design.md D3 and D5 say, in
  `tests/unit/qa/test_transcript.py` and `tests/unit/qa/test_qa_run_cli.py`: the new
  `@db` kinds parse; `@lock`, `@keep-wal`, `@signal` and `@data-under-mnt` fill their
  fields and refuse bad values; the position rule of `@env` (before the first command, after
  a command, a later line replacing an earlier one); `unescape_stdin` and its refusal; `!`
  and `! <BLANK>`; the two parse refusals with their messages; `--list`'s lines and
  count; `--explore` on a file without a scenario. Run: `uv run pytest tests/unit/qa`.
- [x] 3.2 Code (software engineer, with group 2), as design.md D3 and D5 say:
  `scripts/qa_lib/transcript.py` and `scripts/qa_run.py`, with their docstrings. The
  runner keeps working with the old meanings (no running of the new directives yet). Makes
  3.1 pass. Run: `uv run python scripts/run_gates.py`.

## 4. Running the new directives

- [x] 4.1 Tests (test engineer, run B, after group 3 is green), as design.md D4 says, in
  `tests/unit/qa/test_runner.py` (a new `tests/unit/qa/test_sandbox.py` if that file grows
  too long): `prepare` for `empty`, `newer` and `directory`; `data_home` and
  `created_under_mnt`; `build_env` per command, a time zone that changes partway through a
  scenario; `held_write_lock` blocks a writer for its time and the next command waits for
  it; `kept_write_ahead_log` leaves a written row in `tq.db-wal` and a later open still
  sees it; both refuse a missing database without creating it; `@signal` ends a sleeping
  fake `tq` and its exit status is 128 plus the signal's number; `exit_status`; the same in
  exploration, with its extra lines. Run: `uv run pytest tests/unit/qa`.
- [x] 4.2 Code (software engineer), as design.md D4 says: `scripts/qa_lib/sandbox.py`,
  `scripts/qa_lib/runner.py`, `scripts/qa_lib/explore.py`. Makes 4.1 pass. Run:
  `uv run python scripts/run_gates.py`.
- [x] 4.3 Run the mutations M3 and M4 of design.md D7, restoring each (Lead).

## 5. Records and docs

- [x] 5.1 Tests (test engineer, run A), as design.md D6 says, in
  `tests/unit/test_qa_files.py`: no `commits` exemption; every tracked file is covered by
  `qa/areas.json`; every spec capability has an entry. Red: the six defects without
  `commits`, `PLAN.md`, `openspec/spec-review-accepted.md`, `failure-reporting`,
  `program-help`. Run: `uv run pytest tests/unit/test_qa_files.py`.
- [x] 5.2 Records (Lead), as design.md D6 says: the `commits:` lines in `qa/DEFECTS.md`
  and the entries in `qa/areas.json`. Makes 5.1 pass.
- [x] 5.3 Docs (Lead), as design.md D8 says: `qa/README.md`, ADR-10,
  `.claude/rules/storage.md`, `README.md`, `STRUCTURE.md`. Run:
  `uv run python scripts/run_gates.py`.

## 6. Verify

- [x] 6.1 Code review, UX review (`README.md`), prompt audit (`.claude/rules/storage.md`),
  the architecture review if the candidates script prints a TRIGGER, and `/qa`. Ask QA
  for: a scenario for D-09 with `@lock` (and to mark D-09 verified), scenarios for
  `@db empty`, `newer`, `directory`, `@keep-wal`, `@data-under-mnt` with `add` and
  `list`, a time-zone change partway through a scenario, an interrupted `add`, and
  QA-082's second command with its own `@stdout-closed`. Triage the findings (Lead).
- [x] 6.2 Write `acceptance.md` and stop at G2 (Lead).
