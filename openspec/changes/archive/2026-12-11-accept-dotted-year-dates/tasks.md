# Tasks

Backlog items: every group serves B-198.

The test engineer writes the failing tests first; the software engineer makes them green. Every
`Run:` line uses `-q --tb=line -rf`.

## 1. The dotted form

- [x] 1.1 Tests (test engineer): add the Gherkin scenarios of the delta, each under its
  requirement's comment line: "Dot separated year-first date", "Dot separated year-first date
  joined to its time by T", "Dot separated year-first date without a time", "Year-first date
  with a trailing dot is in no accepted form", "Year-first date with spaces after its dots is
  in no accepted form" and "Year-first date with mixed separators is in no accepted form";
  move "Free-text due time" under the new requirement's comment line; delete "Year-first date
  with dots is in no accepted form". Add the unit tests of design D4. The new and changed
  tests fail on the current code for the right reason, except the boundary guards that pass
  today: "Year-first date with spaces after its dots is in no accepted form", "Year-first date
  with mixed separators is in no accepted form", the unit tests that read a refused form as
  no date or keep the four-digit-year refusal, and "Free-text due time" if touched (the red
  check names them with `--passing`).
  - Tests: `tests/product/features/due_expressions.feature`,
    `tests/product/unit/domain/due/test_dates.py`,
    `tests/product/unit/domain/due/test_normalize.py`,
    `tests/product/unit/domain/due/test_parse_due.py`.
  - Reuse: `tests/product/features/test_due_expressions.py` and the step helpers it uses (the
    steps of "Slash separated year-first date", "T separator between date and time" and of the
    refusal scenarios, found by their text); `tests/support/cli_runner.py`.
  - Design: D1, D2, D4.
  - Signatures: `parse_date_part(words: list[str], today: date)` in
    `src/tq/domain/due/dates.py`; `normalize(text: str) -> str` in
    `src/tq/domain/due/normalize.py`; `parse_due(text: str, now: datetime, settings: Settings)
    -> datetime` in `src/tq/domain/due/__init__.py`; `cli.main(argv, stdin, now, settings) ->
    int`.
  - Run: `uv run pytest tests/product/features/test_due_expressions.py tests/product/unit/domain/due/test_dates.py tests/product/unit/domain/due/test_normalize.py tests/product/unit/domain/due/test_parse_due.py -q --tb=line -rf`.
- [x] 1.2 Code (software engineer): design D3: `_YEAR_FIRST` in `dates.py` and
  `_DATE_TIME_JOINER` in `normalize.py` accept `.`; `ACCEPTED_FORMS_HELP` reads as in D2; the
  docstring and comment that list the year-first forms name the dotted one. The tests of 1.1
  turn green.
  - Design: D1, D2, D3.
  - Code: `src/tq/domain/due/dates.py`, `src/tq/domain/due/normalize.py`,
    `src/tq/domain/due/__init__.py`.
  - Run: the command of 1.1.

## 2. Docs and QA (Lead)

- [x] 2.1 `README.md`: the form table's year-first row reads `2026-11-25`, `2026/11/25`,
  `2026.11.25`; the refusal bullets gain one line saying that a trailing dot, spaces after
  the dots or mixed separators (`2026.11.25.`, `2026. 11. 25`, `2026.11-25`) are refused.
  Done 2026-12-11, before BUILD. Corrected during apply (UX F-02): mixed separators added,
  the spaced example without its trailing dot.
- [x] 2.2 Brief the QA engineer, at the change's QA pass, to update the QA scenarios that quote
  the old accepted-forms text (`YYYY-MM-DD HH:MM (for example`): `qa/scenarios/20-errors.md`
  (QA-024 lines 16, 22 and 37; QA-025 line 62), `qa/scenarios/10-sessions.md` (QA-018 lines 177
  and 180) and `qa/scenarios/75-regroup-spec-requirements.md` (QA-237 line 36); and to add
  scenarios for `2027.03.05 14:00` accepted and `2027.01.31.` refused.

## 3. Traceability while a change removes a requirement (test engineer, devops engineer)

Added at BUILD (design D5).

- [x] 3.1 Tests (test engineer): the tests of design D5 in the traceability unit tests. They
  fail on the current script, except the ones that report a scenario as today (a change not
  started, another requirement, another capability), boundary guards named with `--passing`.
  - Tests: `tests/tooling/unit/test_traceability.py`.
  - Reuse: the tree-building helpers and fixtures already in that file.
  - Design: D5.
  - Signatures: `find_missing(root: Path, only_change: str | None = None, check_all: bool =
    False) -> list[str]` and `main(argv: list[str] | None = None) -> int` in
    `scripts/check_traceability.py`.
  - Run: `uv run pytest tests/tooling/unit/test_traceability.py -q --tb=line -rf`.
- [x] 3.2 Code (devops engineer): `scripts/check_traceability.py` skips a main-spec scenario
  whose requirement a checked live change removes (D5); its module docstring says so. The
  tests of 3.1 turn green, and so does the real repository's traceability check.
  - Design: D5.
  - Code: `scripts/check_traceability.py`.
  - Run: the command of 3.1, then `uv run python scripts/check_traceability.py`.
