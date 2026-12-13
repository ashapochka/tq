# Tasks

Backlog items: group 1 serves B-210 and B-211; group 2 serves B-210 and B-211.

Every `Run:` line uses `-q --tb=line -rf`.

## 1. Forms text and title advice

- [x] 1.1 Forms text (B-210): the new wording of `ACCEPTED_FORMS_HELP`; the changed scenario
  "The accepted forms say leading zeros are optional" and the forms-constant unit test turn
  green.
  - Tests: `tests/product/features/due_expressions.feature`,
    `tests/product/unit/domain/due/test_parse_due.py`.
  - Reuse: the step module `tests/product/features/test_due_expressions.py`; `tests/support/`.
  - Design: D1, D5.
  - Signatures: `ACCEPTED_FORMS_HELP: str` in `src/tq/domain/due/__init__.py`.
  - Code: `src/tq/domain/due/__init__.py`.
  - Run: `uv run pytest tests/product/features/test_due_expressions.py tests/product/unit/domain/due/test_parse_due.py -q --tb=line -rf`
- [x] 1.2 `has_plain_word` (B-211): the pure plain-word test; the unit tests of
  `test_plain_words.py` turn green.
  - Tests: `tests/product/unit/domain/due/test_plain_words.py` (new).
  - Reuse: `tests/support/`.
  - Design: D2, D5.
  - Signatures: `has_plain_word(words: Sequence[str]) -> bool`; `TIME_LETTER_WORDS:
    frozenset[str]`.
  - Code: `src/tq/domain/due/plain_words.py`.
  - Run: `uv run pytest tests/product/unit/domain/due/test_plain_words.py -q --tb=line -rf`.
- [x] 1.3 The error's rest and `check_due_text` (B-211): `PartlyRecognizedDueError` carries
  `rest`; `check_due_text` passes it; the unit tests of `test_errors_due.py` and the
  `check_due_text` tests of `test_service.py` turn green.
  - Tests: `tests/product/unit/domain/test_errors_due.py`, `tests/product/unit/test_service.py`.
  - Reuse: `tests/support/`.
  - Design: D3, D5.
  - Signatures: `PartlyRecognizedDueError(message: str, understood: str, rest: str)`;
    `check_due_text(due_text: str, now: datetime, settings: Settings) -> datetime`.
  - Code: `src/tq/domain/errors.py`, `src/tq/service/due_text.py`.
  - Run: `uv run pytest tests/product/unit/domain/test_errors_due.py tests/product/unit/test_service.py -q --tb=line -rf`.
- [x] 1.4 `add`'s advice (B-211): `add_command` appends the title advice only when the rest holds
  a plain word; the five new scenarios of `task_capture.feature` and the unit tests of
  `test_cli_hints.py` turn green.
  - Tests: `tests/product/features/task_capture.feature`,
    `tests/product/unit/test_cli_hints.py`.
  - Reuse: the step module `tests/product/features/test_task_capture.py`; `tests/support/`.
  - Design: D4, D5.
  - Signatures: `has_plain_word(words: Sequence[str]) -> bool`;
    `PartlyRecognizedDueError(message: str, understood: str, rest: str)`;
    `check_due_text(due_text: str, now: datetime, settings: Settings) -> datetime`.
  - Code: `src/tq/cli/capture.py`.
  - Run: `uv run pytest tests/product/features/test_task_capture.py tests/product/unit/test_cli_hints.py -q --tb=line -rf`

## 2. Docs and QA (Lead)

- [x] 2.1 `README.md`: the package tree gains the line for `src/tq/domain/due/plain_words.py`.
- [x] 2.2 Brief the QA engineer, at VERIFY, to update the QA scenarios that quote the old forms
  text: `qa/scenarios/10-sessions.md`, `qa/scenarios/20-errors.md`,
  `qa/scenarios/75-regroup-spec-requirements.md`, `qa/scenarios/79-accept-dotted-year-dates.md` and
  `qa/scenarios/80-accept-one-digit-date-parts.md`; and to add one scenario for the advice left
  out (`"2027-03-05 9:5pm"`, `2027-03-05 9:5 PM`) and kept (`tomorrow 3 copies`).
- [x] 2.3 Add the backlog item for the expert's idea F-02 (no title advice at all after a due
  value given as one quoted argument).
