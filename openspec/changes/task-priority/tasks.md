# Tasks

Prerequisite: `add-task-command` is applied and archived, so `openspec/specs/task-capture/spec.md`, the package tree and all quality gates exist.

## 1. Executable contract (written before any implementation)

- [ ] 1.1 Write `tests/features/task_priority.feature` with one Gherkin scenario per `#### Scenario:` in `specs/task-priority/spec.md` (14 scenarios), using the exact names. Verify `grep -c "Scenario:" tests/features/task_priority.feature` prints 14 and the traceability check passes.
- [ ] 1.2 Add the step definitions, driving `cli.main(argv, stdin, now)` in-process, and a fixture that can build a version 1 database for the upgrade scenarios. Verify `uv run pytest -m behavior -k priority` reports the 14 scenarios failing for the expected reason (missing option or code), and record the count.

## 2. Domain: priority values

- [ ] 2.1 Write `tests/unit/domain/test_priority.py`, table-driven: every name, letter and number in lower, upper and mixed case maps to the right `Priority`; `urgent`, `4`, `0`, `-1`, empty string and whitespace are rejected with `InvalidPriorityError` whose message lists the accepted values. Verify the tests fail because the module does not exist.
- [ ] 2.2 Implement `domain/priority.py` (`Priority` enum and `parse_priority`) and `InvalidPriorityError` in `domain/errors.py`, add `priority` to `Task`, with Google-style docstrings. Verify `uv run pytest tests/unit/domain` passes, `priority.py` has 100% branch coverage, and ruff and mypy pass.

## 3. Storage: column and migration

- [ ] 3.1 Write `tests/unit/storage/test_task_store_migration.py`: a hand-built version 1 database with two tasks opens successfully, gains the column with both old tasks at priority 2 and ends at `user_version = 2`; a migration made to fail partway leaves version 1 and the data unchanged, and the next open completes it; a database with a higher `user_version` is refused with a `TqError`. Also extend `test_task_store.py`: `add()` stores and returns the priority, defaults to medium, and the `CHECK` rejects 0 and 4 when inserted directly. Verify the tests fail for the expected reason.
- [ ] 3.2 Implement the numbered-step migration and the `priority` column in `storage/task_store.py`, and the new `add()` parameter, with docstrings stating the version rules. Verify `uv run pytest tests/unit/storage` passes, `task_store.py` keeps at least 95% branch coverage, and ruff and mypy pass.

## 4. Service and CLI

- [ ] 4.1 Update the unit tests in `tests/unit/test_service.py` and `tests/unit/test_cli.py`: priority passed through, an invalid priority raising `InvalidPriorityError` and leaving the database unchanged, `-p` before and after title words, `-p` combined with `--due`, `-p` with no value, and the confirmation line with `[high]`, `[low]` and no tag for medium. Verify the new tests fail for the expected reason.
- [ ] 4.2 Implement the `priority_text` parameter in `TaskService.add_task` and the `-p/--priority` option and confirmation tag in `cli.py`. Verify `uv run pytest -m unit` passes, `uv run pytest -m behavior` now reports all `task_priority` scenarios and all earlier scenarios passing, and the architecture test still passes.
- [ ] 4.3 Document the option in the README: accepted values, default, why `!` and `#` markers are not supported, and the schema version note. Verify each README example runs as written.

## 5. End-to-end and integration checks

- [ ] 5.1 Add end-to-end tests with the installed `tq`: add with each priority form, an invalid priority exit status and stderr, and a database created by the previous version's code (version 1) upgraded on the first add with the earlier tasks intact. Verify `uv run pytest -m e2e` passes.
- [ ] 5.2 Run the full gate list from the README (`uv sync`, ruff check, ruff format --check, mypy, pytest with coverage, traceability check) and `openspec validate task-priority --strict`. Verify everything passes and note the test counts per layer.

## Workflow follow-up

- Archive the change after review.
- Verify the archived result in `openspec/specs/task-priority/spec.md`.
