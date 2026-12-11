# Design

## Interview

The interview of 2026-12-11 for the run of four changes chosen that day: accept-one-digit-date-parts,
classify-wrapped-calls, apply-retro-12-proposals and add-security-architect. The user's answers:

1. Spending cap: none (1a).
2. Push each change as it closes (2a).
3. Mixed digit widths are accepted: `2027-01-5` is 5 Jan 2027 (3a).
4. The one-digit form is named in the forms list too, not only the README (4b); its wording
   (10a): `YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional (for example 2026-11-25
   09:00 or 2027.1.31 9:00), ...`; the four-digit-year refusal stays as it is.
5. add-security-architect's standards: OWASP ASVS, the OWASP Top 10, CWE Top 25, the OWASP Top
   10 for LLM applications, NIST SSDF and LINDDUN (5b).
6. Cadence: a full review at every retro, plus a focused review before any change that adds
   network access, a secret or a new dependency, for example B-166 or B-142 at their PROPOSE
   (6a).
7. Exercises: read-only threat models and red-team reading of the agents, hooks and skills,
   plus product probes on a throwaway database in the scratchpad; never the real database, no
   network attacks, no pushes (7a).
8. Authority (8b, detail 11a): a blocker from its review of a change holds that change's G2
   until fixed or the user waives it, also in a picked run (the Lead may not accept it under
   L-73; the run stops and asks); the phase guard refuses the archive while `acceptance.md`
   lists an open security blocker; a blocker from a retro review becomes a backlog item placed
   first in the plan.
9. Tier and scanner (9b, detail 12a): opus / medium; a secret scanner joins the gates in this
   change, chosen by `/stack` between gitleaks and detect-secrets (installable with uv); the
   gate scans tracked files every run; the first review scans the whole git history once.

Assumptions taken from the expert without asking: three-digit parts and mixed separators stay
refused; out-of-range one-digit dates get the "not a real date and time" error; ISO ordinal
and week dates and the two-part `2027-1` stay refused.

## Expert consult

The subject-matter expert, 2026-12-11. RFC 3339 and ISO 8601 require two digits, and no
standard has a one-digit calendar date. Taskwarrior's default `Y-M-D` is two digits, while its
`m` and `d` letters take one or two (so mixed widths with them). GNU date documents leading
zeros; todo.txt is strict `YYYY-MM-DD`. CLDR short patterns: zh and zh-Hant `y/M/d`, ko
`yy. M. d.` (B-207's form), mn `y.MM.dd` (padded), ja `y/MM/dd`.

Recommendation: one or two digits with one separator throughout (taken); mixed widths accepted
(taken); three-digit parts and mixed separators refused (taken); the forms list kept on the
canonical form with the README naming the one-digit one (the user chose otherwise, 4b);
out-of-range one-digit values to the not-real error (taken). Pitfalls: ordinal `2027-031`, week
`2027-W05-1` and two-part `2027-01` stay refused; the Korean form is not served.

## Spec checks

The spec review (`docs/reviews/spec-review/2026-12-11-accept-one-digit-date-parts.md`) and
the expert's spec check, 2026-12-11, triaged by the findings policy:

- Spec review F-01 (major) and expert F-03 (minor), the same point: "leading zeros optional"
  after `HH:MM` reads as covering the minute, which stays two digits. A wording change would
  undo the user's chosen text (10a), so the text stays and a scenario fixes the scope: "Time
  with a one-digit minute is in no accepted form" (`2027-03-05 9:5`, refused as today). Listed
  under "Decisions made for you" at G2, with the narrower wording ("leading zeros optional in
  the month, day and hour") as the alternative.
- Spec review F-02 (minor): `2027-1-0` added to "One-digit date outside the calendar refused
  with the accepted forms" (day 0).
- Expert F-01 (minor): new scenario "Year-first date with one-digit parts and a time after a
  space" (`2027/1/31 09:00`, `2027.1.31 9:00`), the CLDR zh shape.
- Expert F-02 (minor): new scenario "Year-first date with only a year and a month is in no
  accepted form" (`2027-1`, refused as today).

## D1. The reader

- `_YEAR_FIRST` in `src/tq/domain/due/dates.py` takes `\d{1,2}` for the month and the day. The
  year stays `\d{4}` and the separator back-reference stays.
- `_DATE_TIME_JOINER` in `src/tq/domain/due/normalize.py` likewise, so `2027-3-5T9:30` is
  joined.
- A one-digit month or day out of the calendar reaches the date constructor, whose `ValueError`
  `parse_due` already turns into the not-real error; nothing new is needed for that.
- `_NUMERIC_WITHOUT_YEAR_FIRST` is unchanged: a four-digit first part never matches it.
- A three-digit part fails `_YEAR_FIRST`, so the text stays unrecognized.

## D2. The accepted-forms text

`ACCEPTED_FORMS_HELP` in `src/tq/domain/due/__init__.py` reads exactly:

```
YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional (for example 2026-11-25 09:00 or 2027.1.31 9:00), a day or date with an optional time (tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m, +2h, +1d, +1h30m, in 2 hours, or HH:MM
```

It shows in `tq add --help` (and the other commands' `--due` help), in the "Unrecognized due
time" error and in the "not a real date and time" error. The four-digit-year refusal's text is
unchanged. The `dates.py` module docstring that lists the year-first forms says the month and
day take one or two digits.

## D3. Test strategy and layers

- **Behavior (Gherkin):** the nine new scenarios in `tests/product/features/due_expressions.feature`,
  each under its requirement's comment line, steps reused from
  `tests/product/features/test_due_expressions.py`.
- **Unit:**
  - `tests/product/unit/domain/due/test_dates.py`: one-digit month and day with each separator;
    mixed widths; a three-digit part read as no date; out-of-range one-digit parts raising
    `ValueError`.
  - `tests/product/unit/domain/due/test_normalize.py`: the `T` joined after one-digit parts.
  - `tests/product/unit/domain/due/test_parse_due.py`: the start of `ACCEPTED_FORMS_HELP` up to
    the examples; one-digit parts read (dot, mixed widths, with a time, joined by `T`);
    `2027-2-30` and `2027-1-0` give the not-real error; `2027-1`, three-digit parts and a
    one-digit minute stay unrecognized (corrected during apply, code review F-02).
- **End-to-end:** none new; the forms text reaches the installed command through the QA pass.
- Lint tools and coverage: ruff with `--no-cache`, mypy strict, 100% branch coverage of `src/`
  and `scripts/`. Package tree unchanged; no new abstraction.
- Tests that pass today and must keep passing (the red check names them with `--passing`): the
  three-digit-part refusal, the year-and-month refusal (`2027-1`), the one-digit-minute refusal
  and the existing mixed-separator refusal.

## Estimate

Small: three source lines (two patterns and the forms text), six Gherkin scenarios (nine built), about eight
unit tests, the README lines and six QA scenario lines; no new module. Comparable:
accept-dotted-year-dates (same code, same shape; $15.45, 30 min, two review rounds), whose
actual raised this row's estimate at the grooming of 2026-12-11 from $4-9. Estimate: **$5-12,
20-35 min** from G1 to G2 (the plan's row, already corrected by x0.66 and x0.50).

## Risks

None above low. This change: low/low, a wider pattern could read a text that should stay
refused; the refusal scenarios (three-digit part, mixed separators, trailing dot, spaces after
the dots) and the untouched four-digit-year refusal guard it. Nothing outlives the change, so
the risk register gains no entry.

## ADR candidates

None: the change widens one input form under ADR-09's parser; no decision outlives it.
