# Tasks

## 1. task-priority (Gherkin first, then prove it can fail)

- [x] 1.1 Update `tests/features/task_priority.feature` to the new scenario text for "Medium priority not shown" and "Upgrade interrupted", and add or adapt the steps in `tests/support/steps_priority.py` (confirmation shows ID and title; contains none of the three tags; interrupted `tq add` on the old database, then a later `tq add buy milk`, then `tq list` lines). Remove the old "does not contain a priority tag" step if nothing else uses it. Run `uv run pytest tests/features/task_priority.feature -q` and confirm it passes.
- [x] 1.2 Mutation-check: (a) make the confirmation print nothing; (b) make it print `[medium]`; (c) make the interrupted upgrade leave the database unusable (for example run the version bump before the column is added in `_ensure_schema`). Confirm "Medium priority not shown" fails for (a) and (b) and "Upgrade interrupted" fails for (c); restore each.

## 2. task-list

- [x] 2.1 Update `tests/features/task_list.feature` to the new text of the affected scenarios: the `the local date is Tuesday 24 November 2026` line where the spec adds it, and the positive `the command prints the line ...` outcomes for "Future due time not marked" and "Task without a due time never overdue". Reuse existing steps; add none unless a step is missing. Run `uv run pytest tests/features/task_list.feature -q` and confirm it passes.
- [x] 2.2 Mutation-check: make `list` print nothing, and separately make it mark every task overdue. Confirm both "Future due time not marked" and "Task without a due time never overdue" fail in each case; restore. Run `uv run pytest tests/features -q` in TZ=UTC and TZ=America/New_York.

## 3. task-capture

- [x] 3.1 The offset requirement changes wording only. Confirm `tests/features/task_capture.feature` "Zero offset" still matches the spec text and passes; no edit is expected. Run `uv run pytest tests/features/task_capture.feature -q`.

## 4. Integration

- [x] 4.1 Run `uv run python scripts/check_traceability.py --change tighten-spec-contract` and `openspec validate --all --strict`; both must pass. Run `uv run python scripts/spec_review_candidates.py --change tighten-spec-contract` and confirm no negative-only outcome is reported for the changed scenarios.
- [x] 4.2 On a clean copy run the full gate: `uv sync`, `ruff check --no-cache`, `ruff format --check --no-cache`, `mypy`, `pytest --cov`, the traceability script, `openspec validate --all --strict`. Report exact counts.

## Workflow follow-up

- Commit when asked, then archive (sync the three deltas) and commit.
