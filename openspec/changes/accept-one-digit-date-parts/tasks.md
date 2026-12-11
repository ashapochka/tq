# Tasks

Backlog items: every group serves B-208.

The test engineer writes the failing tests first; the software engineer makes them green. Every
`Run:` line uses `-q --tb=line -rf`.

## 1. One-digit date parts

- [x] 1.1 Tests (test engineer): add the nine new Gherkin scenarios of the delta, each under its
  requirement's comment line, and the unit tests of design D3. The new tests fail on the
  current code for the right reason, except those that pass today: "Year-first date with a
  three-digit part is in no accepted form", "Year-first date with only a year and a month is
  in no accepted form", "Time with a one-digit minute is in no accepted form" and the unit
  tests that read a refused form as no date (the red check names them with `--passing`).
  - Tests: `tests/product/features/due_expressions.feature`,
    `tests/product/unit/domain/due/test_dates.py`,
    `tests/product/unit/domain/due/test_normalize.py`,
    `tests/product/unit/domain/due/test_parse_due.py`.
  - Reuse: `tests/product/features/test_due_expressions.py` and the step helpers it uses;
    `tests/support/cli_runner.py`.
  - Design: D1, D2, D3.
  - Signatures: `parse_date_part(words: list[str], today: date)` in
    `src/tq/domain/due/dates.py`; `normalize(text: str) -> str` in
    `src/tq/domain/due/normalize.py`; `parse_due(text: str, now: datetime, settings: Settings)
    -> datetime` in `src/tq/domain/due/__init__.py`; `cli.main(argv, stdin, now, settings) ->
    int`.
  - Run: `uv run pytest tests/product/features/test_due_expressions.py tests/product/unit/domain/due/test_dates.py tests/product/unit/domain/due/test_normalize.py tests/product/unit/domain/due/test_parse_due.py -q --tb=line -rf`.
- [x] 1.2 Code (software engineer): design D1 and D2 in the three source files; the tests of 1.1
  turn green.
  - Design: D1, D2.
  - Code: `src/tq/domain/due/dates.py`, `src/tq/domain/due/normalize.py`,
    `src/tq/domain/due/__init__.py`.
  - Run: the command of 1.1.

## 2. Docs and QA (Lead)

- [x] 2.1 `README.md`: the form table's year-first row adds `2027.1.31` and says leading zeros
  are optional; the refusal bullet for year-first forms adds a month or day of three digits
  (`2026-011-25`). Done 2026-12-11, at PROPOSE.
- [x] 2.2 Brief the QA engineer, at the change's QA pass, to update the QA scenarios that quote
  the old forms text (`YYYY.MM.DD HH:MM (for example`): `qa/scenarios/20-errors.md` (lines 16,
  22, 37, 62), `qa/scenarios/10-sessions.md` (lines 177, 180),
  `qa/scenarios/79-accept-dotted-year-dates.md` (line 21) and
  `qa/scenarios/75-regroup-spec-requirements.md` (lines 36-37, the help text); and to add
  scenarios for `2027.1.31` accepted, `2027-2-30` refused as not real and `2027-001-31` refused
  as unrecognized.
