# Proposal

## Why

B-208. tq refuses `2027.1.31`, `2027-1-31` and `2027/1/31`, though a year-first date reads one
way only, whatever the width of its parts. Chinese software shows dates as `y/M/d` (the CLDR
short pattern of zh and zh-Hant, no leading zeros), so `2027/1/31` is how those users type.
Taskwarrior's `m` and `d` date-format letters take one or two digits, and tq already accepts a
one-digit hour. Correction to B-208's why: CLDR gives Mongolian a padded date (`y.MM.dd`), so
Mongolian users are not served by this change. The Korean `2027. 1. 31.` stays refused until
B-207 (parked) is taken up too.

## What Changes

- **due-expressions:** "Additional numeric date and separator forms" accepts a month and a day
  of one or two digits in a year-first date, with each of the three separators, alone, with a
  time after a space, or joined to the time by `T`. Four scenarios are new: "Year-first date
  with a one-digit month and day", "Year-first date with mixed digit widths", "Year-first
  date with one-digit parts and a time after a space" and "One-digit year-first date joined
  to its time by T".
- **Out of calendar:** "A date or time outside the calendar or the clock lists the accepted
  forms" adds one scenario: `2027-2-30`, `2027-13-1`, `2027-0-5` and `2027-1-0` get the "not
  a real date and time" error, as their two-digit forms do; today they get "Unrecognized".
- **Refused as today:** "A due expression in no accepted form is refused with the forms listed"
  adds four scenarios: a three-digit part (`2027-001-31`), a year and a month alone
  (`2027-1`) and a one-digit minute (`2027-03-05 9:5`) stay unrecognized, and the forms list
  says leading zeros are optional. Also refused as today: mixed separators, a trailing dot,
  spaces after dots, ISO ordinal `2027-031` and week `2027-W05-1` dates, and numeric dates
  without a four-digit year first.
- The list of accepted forms (help, the general refusal and the calendar refusal) reads
  `YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional (for example 2026-11-25 09:00
  or 2027.1.31 9:00), ...`.
- Code: the year-first date reader and the `T` splitter take one or two digits for the month
  and day; the accepted-forms text changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `due-expressions`: three requirements modified, each keeping its scenarios and gaining new
  ones: "Additional numeric date and separator forms" (4), "A date or time outside the
  calendar or the clock lists the accepted forms" (1) and "A due expression in no accepted
  form is refused with the forms listed" (4).

## Impact

- Code: `src/tq/domain/due/dates.py`, `src/tq/domain/due/normalize.py`,
  `src/tq/domain/due/__init__.py` (the accepted-forms text).
- Specs and tests: the delta spec; Gherkin in `tests/product/features/due_expressions.feature`;
  unit tests in `tests/product/unit/domain/due/test_dates.py`, `test_normalize.py` and
  `test_parse_due.py`.
- Docs: `README.md` (the Lead). QA scenarios that quote the accepted-forms text (updated at
  the QA pass, task 2.2).
- Backlog: `Backlog: B-208` (the change completes it).
- Risks: see the design ("Risks").
