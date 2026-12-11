# Design

## Interview

The run's first interview, 2026-12-11, for the run explain-numeric-date-refusal,
place-show-and-watch-scenarios, add-root-cause-method, offload-light-lane-verify and
raise-python-floor. The user's answers:

- Spending cap: none.
- Push each change as it closes: yes.
- B-196's example: the next 31 January, computed. The user chose it over an example made of a
  month name only, and over a fixed `2027-01-31`, which ages from February 2027.
- B-195's scenario states today's behavior (that change's own question; recorded here because
  the first interview asked it).

## Expert consult

The subject-matter-expert, 2026-12-11. The CLI tools checked (GNU date, git, Taskwarrior,
Todoist, dateparser) guess or refuse without stating why. One message that states the rule, the
same for every refused case, beats a message per case: per-case messages draw attention to
"why refuse if you can tell?". It also beats echoing a reading of the date, which is a guess in
all but name (a backlog idea, not this change). Give both a format token and an example, and
avoid the word "ambiguous".

## D1. The message

One text for every refused numeric date. The CLI adds `tq: `:

```
tq: '<date>' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example <YYYY>-01-31 or jan 31.
```

- The UX reviewer settled this wording at VERIFY (its F-01): the quoted value is the subject,
  as in the sibling due-time errors, so no second colon follows `tq:`; and "must start with"
  has one reading, where the draft's "needs a four-digit year first" could be read as "add a
  year somewhere" (`25/11/2026`, refused again).

- `<date>` is the word as typed, quoted as today (`quoted()`).
- `<YYYY>` is the year of the next 31 January strictly after today's local date: today's year
  when today is before 31 January, else the next year. On 24 Nov 2026 it prints `2027-01-31`;
  on 30 Jan 2027 `2027-01-31`; on 31 Jan 2027 `2028-01-31`.
- Why strictly after: on 31 January after 09:00 a same-day `2027-01-31` would be refused as
  past (the default time), so the example would fail when copied. Strictly after keeps it
  always accepted.
- Why 31 January: its day is above 12, so it reads one way only (the expert's advice, as in
  GOV.UK's date input), and it is not built from the user's digits (the old `apr 3` read as a
  guess at `3/4`).
- Why "four-digit": `26-11-25` starts with what a user may think is a year.

## D2. Code

- `src/tq/domain/due/dates.py`: `parse_date_part(words: list[str], today: date)` (signature
  unchanged) raises `AmbiguousDueError` with the text of D1. A private helper
  `_next_31_january(today: date) -> date` computes the example date. The module docstring line
  about refused dates is updated and stays true.
- `AmbiguousDueError` keeps its class name: renaming it ripples through many callers for no
  gain to the user. Its docstring in `src/tq/domain/errors.py` becomes "A numeric date that
  does not start with a four-digit year, such as ``25/11``."

## D3. Test strategy and layers

- **Behavior (Gherkin):** `tests/product/features/due_expressions.feature` under the requirement's
  comment line, steps in `tests/product/features/test_due_expressions.py` and
  `tests/support/`. "Day above twelve in a numeric date refused" is rewritten, "Two-digit year
  first refused" and "Refusal example moves to the next year on 31 January" are added; names
  equal the spec's. The three unchanged scenarios stay. "Year-first date with dots is in no
  accepted form" joins "A due expression in no accepted form is refused": a boundary guard
  that passes on today's code (its error starts `tq: Unrecognized due time '2027.01.31'.`).
- **Unit:** `tests/product/unit/domain/due/test_dates.py` (the message test, and the example
  year boundary: 30 Jan gives the same year, 31 Jan the next year, 24 Nov the next year) and
  `tests/product/unit/domain/due/test_parse_due.py`
  (`test_ambiguous_numeric_dates_are_refused_with_a_suggestion`).
- **End-to-end:** none. The message is covered in-process, and `.claude/rules/testing.md`
  keeps an end-to-end test for what the installed process adds (real input, clock,
  environment, processes); this change adds none of those.
- Lint tools and coverage: unchanged (ruff with `--no-cache`, mypy strict, pytest with 100%
  branch coverage of `src/` and `scripts/`). The helper has two uses (the message, the unit
  tests of the boundary) through `parse_date_part`; no new abstraction beyond it.
- Package tree and layers: no file is added and no layer rule changes.
- The only public signature the tests call is `parse_date_part(words: list[str], today: date)`
  and `cli.main(argv, stdin, now, settings) -> int`.

## Estimate

Medium (2 task groups; 7 files; 1 scenario rewritten and 2 added; no new public function;
reviewers: code, UX, QA; no decision draft; no high risk). $7-13, 20-40 min from G1 to G2.
Comparables: close-spec-review-findings-4 (medium, $9.56, 18 min), regroup-spec-requirements
($10.69, 19 min) and clarify-spec-wording ($9.50, 19 min); the backlog's $3-7, 15-30 min
counted the message alone, before the two new scenarios and the computed example. Kind:
other.

## Risks

None above low. The computed example year is the one moving part: a wrong boundary (31
January itself) would print an example the user cannot copy; the boundary unit tests and the
31 January scenario pin it (low/low, this change).

## ADR candidates

None: no decision outlives this change.
