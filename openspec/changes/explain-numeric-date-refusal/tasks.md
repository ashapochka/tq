# Tasks

Backlog items: every group serves B-196.

The test engineer writes the failing tests first; the software engineer makes them green. Every
`Run:` line uses `-q --tb=line -rf`.

## 1. The refusal message

- [x] 1.1 Tests (test engineer): rewrite the Gherkin scenario "Day above twelve in a numeric
  date refused" (GIVEN the local date is Tuesday 24 November 2026; the whole standard-error
  line) and add "Two-digit year first refused" and "Refusal example moves to the next year on
  31 January", each under the requirement's comment line; add "Year-first date with dots is
  in no accepted form" under the comment line of "A due expression in no accepted form is
  refused"; update the unit message test and
  `test_ambiguous_numeric_dates_are_refused_with_a_suggestion`, and add the example-year
  boundary tests (30 Jan same year, 31 Jan next year, 24 Nov next year). All fail on the
  current code for the right reason, the old text, except "Year-first date with dots is in
  no accepted form", a boundary guard that passes today (the red check names it with
  `--passing`).
  - Tests: `tests/product/features/due_expressions.feature`,
    `tests/product/unit/domain/due/test_dates.py`,
    `tests/product/unit/domain/due/test_parse_due.py`.
  - Reuse: `tests/product/features/test_due_expressions.py` and the step helpers it uses
    (the steps of "Month-first dashed date" and of the scenarios with a given local date, found
    by their text); `tests/support/cli_runner.py`.
  - Design: D1, D3.
  - Signatures: `parse_date_part(words: list[str], today: date)` in
    `src/tq/domain/due/dates.py`; `cli.main(argv, stdin, now, settings) -> int`.
  - Run: `uv run pytest tests/product/features/test_due_expressions.py tests/product/unit/domain/due/test_dates.py tests/product/unit/domain/due/test_parse_due.py -q --tb=line -rf`.
- [x] 1.2 Code (software engineer): `parse_date_part` raises `AmbiguousDueError` with the text
  of D1, with a private helper for the example date; update the module docstring line and the
  docstring of `AmbiguousDueError`; the tests of 1.1 turn green.
  - Design: D1, D2.
  - Code: `src/tq/domain/due/dates.py`, `src/tq/domain/errors.py`.
  - Run: the command of 1.1.

## 2. Docs and QA (Lead)

- [x] 2.1 `README.md` lines 114-116: keep "refused, not guessed" and the list; replace "Write
  `2026-04-03` or `apr 3`." with a line that names `YYYY-MM-DD` and `jan 31` and no dated
  example, since a fixed date in the README would age as the old one did.
- [x] 2.2 Brief the QA engineer to update the QA scenarios that hold the old text:
  `qa/scenarios/20-errors.md` (QA-024 and the others there) and
  `qa/scenarios/76-clarify-spec-wording.md` (QA-240), at the change's QA pass.
