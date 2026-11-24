# Tasks

Prerequisite: none pending. The `task-capture`, `task-priority` and `due-preview` specs are in `openspec/specs/`, and all quality gates exist.

## 1. Executable contract (written before any implementation)

- [x] 1.1 Write `tests/features/task_list.feature` with one Gherkin scenario per `#### Scenario:` in `specs/task-list/spec.md` (18 scenarios), using the exact names, and bind it in `tests/features/test_task_list.py`. Verify `grep -c "Scenario:" tests/features/task_list.feature` prints 18 and the traceability check passes.
- [x] 1.2 Add the step definitions in `tests/support/steps_list.py` (register it in `tests/conftest.py`): `Given the user has added `...`` (runs the real `tq add` and checks it succeeded), the clock moving forward, and checks for an exact output line, the order of titles, aligned titles with no trailing space, text absent from the output, identical output on two runs, and an unchanged stored task. The "Extra argument rejected" scenario must check for a usage error, not only a non-zero status. Verify `uv run pytest --generate-missing --feature tests/features` reports no missing step, and `uv run pytest -m behavior -k task_list` reports the 18 scenarios failing because the `list` command does not exist; record the count, and list any scenario that passes before implementation.

## 2. Move the text formatting out of `cli.py` (no behavior change)

- [x] 2.1 Add a rule to `tests/unit/test_architecture.py` that `render` imports only the standard library and `tq.domain`, never `argparse`, `sys`, `sqlite3`, `tq.storage`, `tq.service` or `tq.cli`, and never calls `print` or `input`. Write `tests/unit/test_render.py` for `format_due` and `format_confirmation` (the cases the CLI unit tests already pin: weekday, day, month, year only when it differs from the current year, priority tag only when not medium, due part only when set, time zone). Verify the new tests fail because `render` does not exist.
- [x] 2.2 Create `src/tq/render.py` (module docstring stating it is the pure presentation helper) by moving `_format_due` and `_confirmation` out of `cli.py` as public `format_due` and `format_confirmation`, and make `cli.py` use them. Verify every existing test still passes unchanged (`uv run pytest`), the 67 earlier behavior scenarios are still green, `cli.py` is shorter than before, and ruff, mypy and the architecture test pass.

## 3. Domain: overdue and ordering

- [x] 3.1 Write tests in `tests/unit/domain/test_task.py` for `Task.is_overdue(now)` (no due time is never overdue; due one second ahead is not; due exactly now is; due one second ago is; a far-past and a far-future due time; times in another time zone) and `tests/unit/domain/test_ordering.py` for `sort_by_urgency` (priority outranks due time; soonest due first within a priority; no due time last within a priority; equal priority and due ordered by ID; an empty list; one task; the input list is not modified; a mixed list of ten). Verify the tests fail because the code does not exist.
- [x] 3.2 Implement `Task.is_overdue` in `domain/task.py` and `sort_by_urgency` in a new `domain/ordering.py`, with Google-style docstrings stating the rules. Verify `uv run pytest tests/unit/domain` passes, `ordering.py` and `task.py` have 100% branch coverage, and ruff, mypy and the architecture test pass.

## 4. Storage: reading the tasks

- [x] 4.1 Write tests in `tests/unit/storage/test_task_store.py` for `TaskStore.all_tasks()`: an empty database gives an empty list; tasks come back in ID order; every field round-trips (title, due, no due, created, each priority); a task added through `add()` equals the one read back; times are timezone-aware UTC; a task in a database upgraded from version 1 reads as medium priority; reading does not change the database file's contents; a closed store raises `sqlite3.ProgrammingError`. Add a multi-process test where one process lists repeatedly while another adds, and both always succeed. Verify the tests fail because the method does not exist.
- [x] 4.2 Implement `TaskStore.all_tasks()` in `storage/task_store.py`. Verify `uv run pytest tests/unit/storage` passes, `task_store.py` keeps 100% branch coverage, and ruff and mypy pass.

## 5. Rendering the table and the service call

- [x] 5.1 Write tests in `tests/unit/test_render.py` for `format_task_table(tasks, now)`: the exact lines from the spec's examples; `-` for medium priority and for no due time; the overdue marker only when due is now or earlier; widths set by the widest id, priority and due cell; the title never padded and no line ending in a space; the year only when not the current year; long and odd titles kept whole; ten or more tasks (ids `#9` and `#10`); an empty list gives `No tasks.`. Verify the tests fail because the function does not exist.
- [x] 5.2 Implement `format_task_table` in `render.py` (docstring stating the column rules). Verify `uv run pytest tests/unit/test_render.py` passes, `render.py` has 100% branch coverage, and ruff, mypy and the architecture test pass.
- [x] 5.3 Write tests in `tests/unit/test_service.py` for `TaskService.list_tasks()` (empty; sorted by urgency, with tasks added in the opposite order; every field intact), then implement it in `service.py`. Verify the tests fail first, then pass, with 100% coverage of `service.py` and ruff and mypy clean.

## 6. The `list` command

- [x] 6.1 Write tests in `tests/unit/test_cli.py` for `list`: `No tasks.` with exit 0 and nothing on stderr; one line per task in urgency order; the exact line for each shape from the spec; an extra argument gives exit 2, a usage message and no list; `tq --help` mentions `list`; `tq list --help` exits 0; listing twice leaves the database file's contents unchanged. Verify the tests fail because the command does not exist.
- [x] 6.2 Implement the `list` command in `cli.py` (a parser with no arguments, `TaskService.list_tasks`, `render.format_task_table`, print) and its line in the top-level help. Verify `uv run pytest -m unit` passes, `uv run pytest -m behavior` reports all 85 scenarios (67 earlier and 18 new) passing, and the architecture test still passes.
- [x] 6.3 Update the README: a `tq list` example and a short "Listing" paragraph (the order, the columns, `-` for medium and no due time, `(overdue)`, `No tasks.`), and add `render.py` and `domain/ordering.py` to the architecture tree and rules. Verify each README example runs as written against the installed command in a temporary data directory, and that the tree matches `find src -name "*.py"`.

## 7. End-to-end and final checks

- [x] 7.1 Add end-to-end tests with the installed `tq` in a temporary data directory, with times built from the real clock: `No tasks.` on a new database; tasks added through real commands (mixed priorities, due times, none) listed in the right order; the same output on two runs; a past due time shown as `(overdue)` (the test writes that task directly through `TaskStore.add`, which accepts any due time, instead of waiting for a real due time to pass; a comment in the test says so); the usage error for an extra argument; `list` running while other processes add. Verify `uv run pytest -m e2e` passes three times in a row.
- [x] 7.2 Run the full gate list from the README on a clean copy (`uv sync`, `ruff check --no-cache`, `ruff format --check`, `mypy`, `pytest --cov`, traceability check) and `openspec validate add-task-list --strict`. Verify everything passes, coverage is 100%, and note the test counts per layer.

## Workflow follow-up

- Archive the change after review.
- Verify the archived result in `openspec/specs/task-list/spec.md`.
