# Tasks

## 1. Review the contract before any test

- [x] 1.1 Run `/spec-review add-done-and-rm` (the project rule for a new delta). Report the findings; fix wording problems in the delta specs in this change, and record anything declined in `BACKLOG.md` with a trigger. Verify `openspec validate add-done-and-rm --strict` still passes.

## 2. Gherkin first (all of it fails until the code exists)

- [x] 2.1 Add `tests/features/task_completion.feature` and `tests/features/task_removal.feature` with one Gherkin scenario per spec scenario, same names, plus `tests/features/test_task_completion.py` and `test_task_removal.py` loaders. Add the set-up step "the user has run" (followed by a command in backticks) and the steps these scenarios need in `tests/support/`. Run `uv run pytest tests/features -q` and confirm the new scenarios fail because `done`, `rm` and `restore` do not exist (an unknown-command error), not because of a missing step.
- [x] 2.2 Update `tests/features/task_list.feature` for the modified and added `task-list` scenarios, renaming the "List takes no arguments" comment. Run it and confirm the new scenarios fail for the right reason and the existing ones still pass. Run `uv run python scripts/check_traceability.py --change add-done-and-rm` and confirm it passes.
- [x] 2.3 Add `build_version_2_database` to `tests/support/old_database.py` (a database exactly as version 2 made it, with the earlier tasks) for the upgrade scenarios. Verify with a unit test that it has `user_version` 2 and no `completed_utc` column.

## 3. Domain (unit tests first)

- [x] 3.1 Write unit tests for the `Task` state predicates, `sort_by_completion`, `sort_by_removal`, `parse_task_ids` (`3`, `#3`, several, bad text, empty) and the two new errors; see them fail; implement in `domain/task.py`, `domain/ordering.py`, `domain/errors.py` and the new `domain/task_ids.py`. Run `uv run pytest tests/unit/domain -q`.

## 4. Storage (unit tests first)

- [x] 4.1 Write store tests: the v2 to v3 migration keeps tasks active and keeps their data; an interrupted migration leaves the database usable (using the existing crash helper); `complete`, `remove` and `restore` change what they should; each is idempotent; a call with an unknown ID, or `complete` with a task in the bin, changes nothing; each is one transaction. See them fail; implement the migration (tuples of statements in `_MIGRATIONS`, `SCHEMA_VERSION` 3) and the three operations plus `Outcome`. If `task_store.py` would pass 200 lines, move the epoch helpers to `storage/epoch.py` first. Run `uv run pytest tests/unit/storage -q`.
- [x] 4.2 Mutation-check: make `complete` skip the in-bin check, make `remove` update before it checks IDs, and drop a migration statement. Confirm a named test fails for each; restore.

## 5. Service, render, CLI

- [x] 5.1 Write unit tests for `TaskService.complete_tasks`, `remove_tasks`, `restore_tasks` and `list_tasks(view)`, for the new `render` lines and the three views, and for the CLI parsers (`done`, `rm`, `restore`, `list --done --bin`); see them fail; implement. Keep every module at most 200 lines. Run `uv run pytest tests/unit -q`.
- [x] 5.2 Run the whole behavior suite: `uv run pytest tests/features -q` must pass, with the pre-existing scenarios unchanged.
- [x] 5.3 Mutation-check the Gherkin: make `rm` delete the row instead of setting `removed_utc`, make `restore` also clear `completed_utc`, make the default list include done tasks, and make `done` ignore `#`. Confirm the matching scenarios fail for each; restore.

## 6. End-to-end, docs and the real database

- [x] 6.1 Add `tests/e2e/test_done_rm_e2e.py`: the installed `tq` through add, done, rm, restore and the three views in a temporary data directory. Run `uv run pytest -m e2e -q`.
- [x] 6.2 Update the README usage (`done`, `rm`, `restore`, `list --done`, `list --bin`, the `#3` quoting note, "rm moves to a bin; nothing is erased") and the architecture tree. Verify `uv run pytest tests/unit/test_readme_tree.py -q`.
- [x] 6.3 With the user's go-ahead, copy the real `tq.db` (and WAL files) to a backup before the first run of the new `tq` on it; then check the upgrade on a copy first (`XDG_DATA_HOME=<tmp> uv run tq list`), and report. Never run `tq add`, `rm` or `done` on the real database without being asked.

## 7. Integration

- [x] 7.1 On a clean copy run the full gate: `uv sync`, `ruff check --no-cache`, `ruff format --check --no-cache`, `mypy`, `pytest --cov`, the traceability script, `openspec validate --all --strict`. Report exact counts.

## Workflow follow-up

- At archive, edit the `## Purpose` of the main `task-list` spec directly (a delta cannot change it): it should say the list shows active tasks, most urgent first, with due times in the user's zone and overdue tasks marked, and that completed and removed tasks can be reviewed, without any risk of changing the data (review finding 8).
- Commit when asked, then archive with a spec sync (two new capabilities, one modified, one renamed requirement). At archive: move B-06 to Done with `closed: change add-done-and-rm` and add any new debt.
- Later: B-15 `purge`, B-16 reopen, B-07 notifications (now unblocked).
