# Proposal

## Why

- **B-96.** The `/mnt` scenarios point the data location at
  `/mnt/c/tq-test-data-must-never-be-created`, a folder on the Windows drive that a user can
  create. Twice (settle-database-failures, and slim-test-layers on 2026-11-30) a mutation of
  the `/mnt` refusal let the scenarios create `C:\tq-test-data-must-never-be-created\tq\tq.db`.
  A path directly under `/mnt` that is not a drive cannot be created by a user (`/mnt`
  belongs to root), so a broken refusal still fails the tests and writes nothing. The QA
  runner already does this (`/mnt/tq-qa-<name>`). The scenarios' GIVEN lines say
  "under `/mnt/c`" while their requirement says "under `/mnt`"; the lines follow the
  requirement.
- **B-77.** Test helpers are written several times: the CLI runner fixture six times, `git()`
  in several files with different environments (one of them not shut off from the
  developer's own git configuration, QS-05, AR-F05), the QA runner's `scenario()` and
  `run_one()` two or three times, the hook payloads `bash()`, `write()` and `PROJECT` twice;
  `os.system("chmod -R …")` in one QA test.
- **B-48.** The layer tests list forbidden imports, so a `storage` or `service` import of
  `tq.render` passes every test. ADR-04 states the allowed edges.
- **B-100.** One gate run in slim-test-layers timed out waiting 20 s for `tq watch` to end
  after Ctrl-C; it did not reproduce in 30 runs.

## What Changes

- **The `/mnt` scenarios use a location no user can create** (`/mnt/tq-test-no-such-drive/data`),
  and their GIVEN lines say "under `/mnt`", as the requirement does. Behavior is unchanged.
- **Shared test support** in `tests/support/`: one CLI runner fixture, one hermetic `git`
  helper with a fitness test that every test writing to a git repository goes through it,
  the QA runner fakes, the hook payloads; `.claude/rules/testing.md` names them.
- **The layer tests check the allowed edges** of ADR-04, first shown to catch a sample
  `storage` import of `tq.render`.
- **B-100 is investigated** by a stress run under load. Corrected during apply: it
  reproduced (198 of 200 runs) and the cause is the test, not `tq`: a test process started
  with SIGINT ignored passes that on to `tq watch`, which then cannot be stopped with
  Ctrl-C. The test now starts `tq watch` with the default disposition.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `failure-reporting`: the six `/mnt` scenarios' GIVEN lines say "under `/mnt`" instead of
  "under `/mnt/c`", and the requirement says "a data location that is `/mnt` or inside it"
  instead of "under `/mnt`" (corrected during apply, spec review F-01): the boundary the
  product already uses (`src/tq/storage/paths.py`; `/mnt` itself is covered by
  `tests/unit/storage/test_paths.py`). No behavior changes.

## Impact

- Backlog: B-77, B-48, B-96, B-100
- Tests (test engineer): `tests/features/failure_reporting.feature`,
  `tests/support/steps_common.py`, `tests/support/steps_failures.py`; new
  `tests/support/cli_runner.py`, `tests/support/git_repo.py`, `tests/support/qa_fakes.py`,
  `tests/support/hook_payloads.py`; `tests/conftest.py`; the six `tests/unit/test_cli*.py`
  files; `tests/unit/test_lane_fingerprint.py`, `tests/unit/test_review_diff.py`,
  `tests/unit/test_flow.py` and the other files that write to a git repository;
  `tests/unit/qa/test_runner.py`, `tests/unit/qa/test_run_directives.py`,
  `tests/unit/qa/test_sandbox.py`; `tests/unit/test_guard_makers.py`,
  `tests/unit/test_claude_guard.py`; `tests/unit/test_architecture.py`; `tests/e2e/test_watch_e2e.py` (B-100, corrected during
  apply).
- Spec (Lead): the delta of `failure-reporting`.
- Rules and records (Lead): `.claude/rules/testing.md`, `BACKLOG.md`, `PLAN.md`.
- Not changed: the product, the scripts, the gate.
- Decisions: none new; the layer tests enforce ADR-04 as written.

## Assumptions

- `/mnt` belongs to root on every WSL machine this project runs on (checked: `drwxr-xr-x
  root root /mnt`), so `/mnt/tq-test-no-such-drive` cannot be created by the tests.
- The ~200 lines of checker logic in `tests/unit/test_qa_files.py` stay there: like
  `test_backlog.py` and `test_coverage_gate.py`, the records' format checkers live in their
  test file and are tested on samples. B-77's mention of it is closed with that reason.
