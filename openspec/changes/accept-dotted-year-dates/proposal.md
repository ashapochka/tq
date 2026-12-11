# Proposal

## Why

tq refuses `2027.01.31` with the general "Unrecognized due time" list, though a date that
starts with a four-digit year reads one way only and `2027/01/31` is already accepted. Since
explain-numeric-date-refusal, `03.04.2026` is refused with "a numeric date must start with a
four-digit year". A user who follows that advice with dots, as Chinese and Mongolian users
write year-first dates, gets the general list, which does not say the separator was the problem (B-198).
At the grooming of 2026-12-11 the user chose to accept the dotted year-first form, and that a
trailing dot (`2027.01.31.`) and the spaced form (`2027. 01. 31.`) stay refused. The
Hungarian (`2027. 01. 31.`) and Korean (`2027. 1. 31.`) native forms are left to B-207 and
B-208.

## What Changes

- **due-expressions:** the requirement "Additional numeric date and separator forms" also
  accepts `YYYY.MM.DD`, with the same separator between its parts and every time form that
  follows `YYYY/MM/DD`, including a date joined to its time by `T`. Three scenarios are new:
  "Dot separated year-first date", "Dot separated year-first date joined to its time by T"
  and "Dot separated year-first date without a time".
- The requirement "A due expression in no accepted form is refused" is replaced by "A due
  expression in no accepted form is refused with the forms listed". Its old sentence and
  scenario name `2027.01.31` as in no accepted form, which this change reverses. The new
  requirement lists the dotted form among the accepted forms and says that a trailing dot
  (`2027.01.31.`), spaces after the dots (`2027. 01. 31`) and mixed separators (`2027.03-05`)
  are in no accepted form, a space after such a dot being no extra whitespace to ignore. It
  keeps "Free-text due time" and adds three scenarios for those refusals. The scenario "Year-first date with dots is in no accepted
  form" is removed.
- The list of accepted forms in every general refusal, in the calendar refusal and in the help
  reads `YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM (for example 2026-11-25 09:00), ...`.
- Still refused as today: `2027.1.31`, `2027.01-31`, `2027.01` (general list); `31.01.2027`,
  `03.04.2026`, `27.01.31` (four-digit-year refusal). `2027.02.30` gets the calendar refusal.
- Code: the year-first date reader and the `T` splitter accept the dot; the accepted-forms
  text changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `due-expressions`: "Additional numeric date and separator forms" modified with three
  scenarios; "A due expression in no accepted form is refused" removed and replaced by "A due
  expression in no accepted form is refused with the forms listed", with three new scenarios.

## Impact

- Code: `src/tq/domain/due/dates.py`, `src/tq/domain/due/normalize.py`,
  `src/tq/domain/due/__init__.py` (the accepted-forms text).
- Specs and tests: the delta spec; Gherkin in `tests/product/features/due_expressions.feature`;
  unit tests in `tests/product/unit/domain/due/test_dates.py`, `test_normalize.py` and
  `test_parse_due.py`.
- Tooling (added at BUILD, design D5): `scripts/check_traceability.py` and
  `tests/tooling/unit/test_traceability.py`, so the gate passes while this change removes a
  scenario.
- Docs: `README.md` (the form table and the refusal bullets, the Lead). QA scenarios that
  quote the accepted-forms text: `qa/scenarios/20-errors.md` (QA-024, QA-025),
  `qa/scenarios/10-sessions.md` (QA-018) and `qa/scenarios/75-regroup-spec-requirements.md`
  (QA-237), updated at the QA pass; new scenarios QA-246 and QA-247 in
  `qa/scenarios/79-accept-dotted-year-dates.md`. Decisions: ADR-45 (proposed), with
  `.claude/rules/testing.md` and `STRUCTURE.md` citing it.
- Backlog: `Backlog: B-198`.
- Risks: see the design ("Risks").
