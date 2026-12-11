# Proposal

## Why

tq refuses every numeric date that does not start with a four-digit year, but its error says
the date "could be day-month or month-day". That is untrue for `25/11`: 25 is no month. The
code review of clarify-spec-wording (2026-12-10, F-05) found it: that change made the README
say such dates are refused even where only one order makes sense, and the requirement's name
still calls them ambiguous.
The error should state tq's rule, and give an example that no refused input can be read as and
that tq would accept on the day it prints (B-196).

## What Changes

- **due-expressions:** the requirement "Reject ambiguous numeric dates" is renamed "Refuse
  numeric dates that do not start with a four-digit year". Every refused numeric date gets one
  error, `tq: '<date>' is refused: a numeric date must start with a four-digit year. Write
  YYYY-MM-DD or a month name, for example <example> or jan 31.`, where `<example>` is the next 31 January after
  today's local date. The old text "could be day-month or month-day" goes.
- Scenarios: "Day above twelve in a numeric date refused" now checks the whole line;
  "Two-digit year first refused" (`26-11-25`) and "Refusal example moves to the next year on
  31 January" are new. The other three scenarios of the requirement are unchanged.
- "A due expression in no accepted form is refused" says that a year-first date written with
  dots, such as `2027.01.31`, is in no accepted form, with the new scenario "Year-first date
  with dots is in no accepted form": a user who follows the rule with dots meets a stated
  refusal, not a contradiction (the expert's spec check, F-01). Behavior is unchanged.
- Code: the refusal in `parse_date_part` raises `AmbiguousDueError` with the new text. The
  class keeps its name.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `due-expressions`: the requirement above, renamed and reworded, with two new scenarios;
  "A due expression in no accepted form is refused", with one sentence and one scenario added.

## Impact

- Code: `src/tq/domain/due/dates.py` (the message and a private helper for the example date),
  `src/tq/domain/errors.py` (a docstring).
- Specs and tests: the delta spec; Gherkin in `tests/product/features/due_expressions.feature`
  (one rewritten scenario, two new), unit tests in `tests/product/unit/domain/due/test_dates.py`
  and `test_parse_due.py`.
- Docs: the README's line on numeric dates (the Lead); the QA scenarios
  `qa/scenarios/20-errors.md` and `qa/scenarios/76-clarify-spec-wording.md` hold the old text
  and are updated at the QA pass. Decisions: no new ADR.
- Backlog: `Backlog: B-196`.
- Risks: see the design ("Risks").
