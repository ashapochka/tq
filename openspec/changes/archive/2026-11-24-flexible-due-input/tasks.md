# Tasks

Prerequisite: `add-task-command` is applied and archived, so `openspec/specs/task-capture/spec.md`, the package tree and all quality gates exist. Archiving this change needs that spec to exist.

## 1. Executable contract (written before any implementation)

- [x] 1.1 Update `tests/features/task_capture.feature`: rewrite the steps of the scenario "Free-text due time" in place, keeping its name, so that its WHEN line is `tq add write report --due blah blah` exactly as in this change's MODIFIED delta (this is the one deliberate contract change: `tomorrow at 9` used to be rejected and is now valid). Verify the traceability check passes and no other earlier scenario was edited (`git diff` shows only that scenario's steps).
- [x] 1.2 Write `tests/features/task_capture_flexible_due.feature` with one scenario per ADDED scenario in `specs/task-capture/spec.md` (32 scenarios) and `tests/features/due_preview.feature` with the 2 scenarios in `specs/due-preview/spec.md`, using the exact names. Verify the scenario counts with `grep -c`, and that the traceability check passes.
- [x] 1.3 Add the step definitions (in-process `cli.main(argv, stdin, now)` with an injected `now`, including GIVEN steps that set the local date and time). Verify `uv run pytest -m behavior` shows the 34 new scenarios and the rewritten "Free-text due time" failing for the expected reason, and all earlier scenarios still passing; record the counts.

## 2. Domain: package split with no behavior change

- [x] 2.1 Convert `domain/due.py` into the package `domain/due/` (`__init__.py`, `normalize.py`, `offsets.py`, `dates.py`, `times.py`, `resolve.py`), moving the existing parsing code into the matching modules, each with a module docstring stating its job. Verify the existing `tests/unit/domain/test_due.py` and all behavior scenarios that passed before still pass unchanged, the architecture test passes, and ruff and mypy pass.

## 3. Domain: new forms, each test-first

- [x] 3.1 Offsets: write parametrized tests in `tests/unit/domain/due/test_offsets.py` for `+1h30m`, `+1w`, `in 2 hours`, `in 1 day`, `in 90 minutes`, singular and plural, and rejections (`+0m`, `in 0 hours`, `+h`). Verify they fail, then implement `offsets.py` until they pass, with docstrings. Verify 100% branch coverage for the module and ruff and mypy pass.
- [x] 3.2 Times: write parametrized tests in `tests/unit/domain/due/test_times.py` for `9am`, `5:30pm`, `12am`, `12pm`, `noon`, `midnight`, `9:30`, `17:30`, a bare `9` rejected, and impossible values (`25:00`, `13pm`). Verify they fail, then implement `times.py` until they pass. Verify 100% branch coverage and ruff and mypy pass.
- [x] 3.3 Dates: write parametrized tests in `tests/unit/domain/due/test_dates.py` for `today`, `tomorrow`, every weekday in full and three-letter form, month names in both orders with and without year, `YYYY-MM-DD`, `YYYY/MM/DD`, and `AmbiguousDueError` for `3/4`, `03.04.2026` and `11-25` with a message that suggests `YYYY-MM-DD` or a month name. Verify they fail, then implement `dates.py` (including the three small frozen dataclasses) until they pass. Verify 100% branch coverage and ruff and mypy pass.
- [x] 3.4 Resolution: write tests in `tests/unit/domain/due/test_resolve.py` for the rules in design.md: weekday same day before and after the time, month and day rolling to next year, fixed dates in the past rejected, `today` with the default time passed rejected with the "give a time" message, default time 09:00, year-end and month-end boundaries. Verify they fail, then implement `resolve.py`. Verify 100% branch coverage and ruff and mypy pass.
- [x] 3.5 Assemble `parse_due` in `domain/due/__init__.py` (normalize, offsets first, then date part and time part, leftover words an error) and `longest_valid_prefix`. Add the seeded random-string test (2,000 strings, fixed seed) asserting only a moment or `DueTimeError` is ever produced, and tests for the "forgiving input shape" cases (case, spaces, `at`, `@`). Verify `uv run pytest tests/unit/domain` passes, the first-version tests still pass, `domain/due/` has 100% branch coverage, and ruff, mypy and the architecture test pass.

## 4. Service and CLI

- [x] 4.1 Write unit tests in `tests/unit/test_service.py` and `tests/unit/test_cli.py`: `--due` with several words, `--due` before the title with `--`, `--due` before the title without `--` (error mentions `--`, nothing written), `--due` followed by another option such as `-p`, the confirmation format (`Fri 27 Nov 17:00`, year shown only when it differs from the current year), `tq when` printing the interpretation and writing nothing, and `tq when` printing the same error as `add`. Verify the new tests fail for the expected reason.
- [x] 4.2 Implement the multi-word `--due`, the `--` handling, the shared due-formatting function and the `when` subcommand in `cli.py`, and `TaskService.preview_due`. Verify `uv run pytest -m unit` passes and `uv run pytest -m behavior` reports all 34 new scenarios and all earlier scenarios passing, and that the architecture test still passes. If `argparse` mishandles `--` on a supported Python version, split `argv` at `--` before parsing and note it in design.md.
- [x] 4.3 Update the README: the table of accepted due forms with an example each, the ambiguity rule, the 09:00 default, the title-first rule and the `--` separator, and the `tq when` command. Verify each README example runs as written (`tq when` for the due examples).

## 5. End-to-end and integration checks

- [x] 5.1 Add end-to-end tests with the installed `tq`: several new forms built relative to the real clock, `tq when`, the `--` separator, and an ambiguous date error (exit status and stderr), each in a temporary `XDG_DATA_HOME`. Verify `uv run pytest -m e2e` passes.
- [x] 5.2 Re-measure startup of `tq add` through the installed command with the larger `domain/due/` package and compare it with the number recorded by `add-task-command`. Verify the increase is small and no heavy module is imported; record both numbers in design.md.
- [x] 5.3 Run the full gate list from the README (`uv sync`, ruff check, ruff format --check, mypy, pytest with coverage, traceability check) and `openspec validate flexible-due-input --strict`. Verify everything passes and note the test counts per layer.

## Workflow follow-up

- Archive the change after review (after `add-task-command` is archived, since the delta modifies its spec).
- Verify the archived result in `openspec/specs/task-capture/spec.md` and `openspec/specs/due-preview/spec.md`.
