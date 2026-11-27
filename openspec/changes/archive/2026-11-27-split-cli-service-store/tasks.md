# Tasks

Backlog items for every task group: B-23, B-17. The test engineer writes the tests, the
software engineer the source; the Lead writes the README and `qa/areas.json`, and runs the
mutation checks.

## 1. Split `cli`, `service` and `storage` by job

- [x] 1.1 Edit the README "Architecture" tree to the layout in design.md (Lead). Run
  `uv run pytest tests/unit/test_readme_tree.py` and see it fail for the right reason: the
  new files are listed but missing, and `service.py` exists but is not listed.
- [x] 1.2 Tests follow the moved names (test engineer): in `tests/unit/test_service.py` the
  import line points at `tq.service.tasks`, `tq.service.due_text` and `tq.service.opening`;
  in `tests/unit/storage/test_task_store_lifecycle.py` the state changes are called as
  `store.changes.complete/remove/restore`; in `tests/unit/test_architecture_rules.py` the
  two service tests read every module under `src/tq/service/`, and
  `untranslated_store_methods` also checks `TaskChanges` (with a sample in its own unit
  test). No assertion changes. See them fail (no such modules or attribute). Run:
  `uv run pytest tests/unit/test_service.py tests/unit/storage/test_task_store_lifecycle.py tests/unit/test_architecture_rules.py`.
- [x] 1.3 Move the code as design.md says (software engineer): exit codes to
  `cli/exits.py`; handlers to `cli/capture.py`, `cli/listing.py` and `cli/changes.py`;
  `service.py` into `service/__init__.py`, `tasks.py`, `due_text.py` and `opening.py`
  (with `git mv service.py service/tasks.py` so history follows; corrected during apply:
  the maker hook refuses `git mv` and `rm`, so the software engineer wrote the new files
  and the user removed `service.py` with `git rm`; git still records the rename, as 132 of
  the 136 lines are unchanged); `TaskChanges` into
  `storage/task_changes.py` and `TaskStore.changes`. Docstrings move with the code. Makes
  1.1 and 1.2 pass, with the behavior and end-to-end suites unedited. Run:
  `uv run pytest --cov` and `uv run mypy`.
- [x] 1.4 Update `qa/areas.json` (`src/tq/service.py` becomes `src/tq/service/**`) (Lead).
  Run: `uv run pytest tests/unit/test_qa_files.py`.
- [x] 1.5 Run the four mutation checks of design.md, restoring each, and name the test that
  fails for each (Lead).
- [x] 1.6 Confirm the module sizes against design.md, that the test count equals the count
  before the change (plus the new sample test in 1.2), and every gate in `CLAUDE.md`.
  (Corrected during review: 1648 before, 1650 after group 1, 1657 after the review fixes,
  which added the seven gap-closing tests listed in design.md.)

## 2. Verify

- [x] 2.1 Code review on the diff (`code-reviewer`), triage, and the proposed mutations.
- [x] 2.2 `/architect review split-cli-service-store`, which stops by itself when nothing
  structural changed, and its report if it ran.
- [x] 2.3 `/qa split-cli-service-store`: scripted pass and an exact report.
- [x] 2.4 Move B-23 and B-17 to Done in `BACKLOG.md`; write `acceptance.md`.
- [x] 2.5 At archive (Lead): append `split-cli-service-store` to ADR-04's origin and add a
  Consequences bullet: `service` became a package with one module per job; `cli/__init__.py`
  only dispatches; layer markers re-export nothing (fitness test); the state changes are
  `TaskChanges`, reached only as `store.changes`.
