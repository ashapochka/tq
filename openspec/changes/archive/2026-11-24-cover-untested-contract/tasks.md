# Tasks

## 1. task-capture (Gherkin first, then prove it can fail)

- [x] 1.1 Add the three scenarios to `tests/features/task_capture.feature` with the exact spec names ("Confirmation shows the year when it is not the current year", "Due time keeps its meaning when the time zone changes", "Data location on a Windows mount refused"), update the confirmation requirement comment to "due time", and add the step `the local time zone changes to UTC+01:00` (and a step for the data location under `/mnt/c`) in `tests/support/`. Run `uv run pytest tests/features/task_capture.feature -q` and confirm it passes; run `uv run python scripts/check_traceability.py --change cover-untested-contract` and confirm it passes.
- [x] 1.2 Mutation-check each new scenario: (a) make `format_due` always omit the year; (b) store the due time as local wall-clock time instead of UTC (or convert it with the zone at add time only); (c) make `data_directory` accept `/mnt`. Confirm the matching scenario fails for each and no other scenario in the file fails for the wrong reason; restore each.

## 2. due-preview

- [x] 2.1 Add "Preview shows the year when it is not the current year" to `tests/features/due_preview.feature`. Run `uv run pytest tests/features/due_preview.feature -q` and the traceability check, and confirm both pass.
- [x] 2.2 Mutation-check: make `format_due` always omit the year and confirm both year scenarios (confirmation and preview) fail, then restore. Run `uv run pytest tests/features -q` in TZ=UTC and TZ=America/New_York.

## 3. Integration

- [x] 3.1 Run `openspec validate --all --strict` while `tighten-spec-contract` is also active; both must pass, and the `RENAMED` plus `MODIFIED` delta must be accepted (else apply the fallback in design.md).
- [x] 3.2 On a clean copy run the full gate: `uv sync`, `ruff check --no-cache`, `ruff format --check --no-cache`, `mypy`, `pytest --cov`, the traceability script, `openspec validate --all --strict`. Report exact counts.

## Workflow follow-up

- Commit when asked, then archive (sync the deltas; expect 4 new scenarios and one renamed requirement) and commit.
- Later, separate: split `task-capture` into capture and a due-expression capability.
