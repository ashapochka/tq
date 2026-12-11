# Design

## Interview

The run's first interview, 2026-12-11, for the run accept-dotted-year-dates,
accept-rtk-prefix and time-resumed-runs. The user's answers:

- Spending cap: none.
- Push each change as it closes: yes.
- The general refusal's list of accepted forms names the dotted form. The user chose this
  over leaving the list unchanged; it was the expert's pick, so a user who types a trailing
  dot sees that dropping the dot works.
- accept-rtk-prefix (that change's own question, recorded here because this interview asked
  it): one leading `rtk` and `rtk bypass` are accepted by all three guards (the maker guard,
  the QA check and the drafter's guard); other `rtk` subcommands such as `recall` stay refused.

## Expert consult

The subject-matter-expert, 2026-12-11. Exact parity with `/` and `-` is recommended: dots are
a third separator with the same rules. GNU date and python-dateutil read dots as day-first, so
accepting `2027.01.31` must not loosen the refusal of `31.01.2027` or `03.04.2026`. `2027.01`
reads as a decimal or a version and stays refused, as `2027-01` is. Mixed separators
(`2027.01-31`) are documented by no product and stay refused. One-digit parts (`2027.1.31`)
stay refused, as `2027/3/5` is today; accepting one-digit parts for all three separators is a
possible backlog idea, not this change. The expert guessed that the spaced form might get the
four-digit-year refusal; that was wrong: the Lead probed it, and `tq when 2027. 01. 31.` gets
the general refusal today.

## Spec checks

The spec review (`docs/reviews/spec-review/2026-12-11-accept-dotted-year-dates.md`) found five
coverage and wording gaps, all fixed in the delta: the spaced scenario has no trailing dot
(F-01), mixed separators have a scenario (F-02), the date-only dotted form has one (F-03), a
space after a dot is no extra whitespace to ignore (F-04), and "dotted date" stays the main
spec's refused day-first form (F-05). The expert's spec check (2026-12-11) kept the decision
and proposed two backlog ideas: the Hungarian form with a trailing dot and spaces, and
one-digit month and day in year-first dates; the Why no longer says "many European users",
since most of Europe writes dots day-first.

## D1. Parity

The dot joins `-` and `/` as a year-first separator with the same rules: a four-digit year, a
two-digit month and day, one separator throughout, and every time form accepted after
`2027/01/31` (after a space or a `T`, a one-digit hour, am/pm).

- Refused as today, with the general list: `2027.01.31.`, `2027. 01. 31.`, `2027.1.31`,
  `2027.01-31`, `2027.01`.
- Refused as today, with the four-digit-year refusal: `31.01.2027`, `03.04.2026`, `27.01.31`.
- Off the calendar (`2027.02.30`) gets the calendar refusal, as the dashed form does.

## D2. The accepted-forms text

`ACCEPTED_FORMS_HELP` in `src/tq/domain/due/__init__.py` is shown in every general refusal, in
the calendar refusal and in the help. Its first item changes from
`YYYY-MM-DD HH:MM (for example 2026-11-25 09:00), ...` to
`YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM (for example 2026-11-25 09:00), ...`, the rest unchanged.
The full new text:

```
YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM (for example 2026-11-25 09:00), a day or date with an optional time (tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m, +2h, +1d, +1h30m, in 2 hours, or HH:MM
```

## D3. Code

- `src/tq/domain/due/dates.py`: `_YEAR_FIRST` accepts `.` beside `-` and `/`; its
  back-reference keeps one separator throughout. The first paragraph of the module docstring,
  which lists the year-first forms, names the dotted one.
- `src/tq/domain/due/normalize.py`: `_DATE_TIME_JOINER` accepts `.`, so `2027.03.05T14:00`
  splits; its comment that lists the year-first forms names the dotted one.
- `src/tq/domain/due/__init__.py`: `ACCEPTED_FORMS_HELP` as D2.
- No signature changes and no new public function.

## D4. Test strategy and layers

- **Behavior (Gherkin):** `tests/product/features/due_expressions.feature`, steps in
  `tests/product/features/test_due_expressions.py` and `tests/support/`. The scenarios of the
  delta, with names equal to the spec's. The Gherkin scenario "Year-first date with dots is in
  no accepted form" is deleted with its spec scenario.
- **Unit:**
  - `tests/product/unit/domain/due/test_dates.py`: the dotted date is accepted; `2027.1.31`,
    `2027.01-31`, `2027/01.31`, `2027.01` and `2027.01.31.` read as no date; `31.01.2027` still
    raises the four-digit-year refusal; `2027.02.30` raises `ValueError`.
  - `tests/product/unit/domain/due/test_normalize.py`: the `T` after a dotted date becomes a
    space.
  - `tests/product/unit/domain/due/test_parse_due.py`: whole text `2027.03.05 14:00`,
    `2027.03.05T14:00`, `2027.03.05 9:30` and `2027.03.05 5pm` accepted; the general refusal
    text carries the new list, checked through the constant where tests already do.
- **End-to-end:** none; the change adds nothing the installed process does (real input, clock,
  environment, processes).
- Lint tools and coverage: unchanged (ruff with `--no-cache`, mypy strict, pytest with 100%
  branch coverage of `src/` and `scripts/`). No new abstraction.
- Package tree and layers: no file is added and no layer rule changes.
- The public signatures the tests call are `parse_date_part(words: list[str], today: date)`,
  `normalize(text: str) -> str`, `parse_due(text: str, now: datetime, settings: Settings) ->
  datetime` and `cli.main(argv, stdin, now, settings) -> int`.

## D5. Traceability while a change removes a requirement

Found at BUILD: the traceability gate (`scripts/check_traceability.py`) checks every main
spec and every started change's delta, so the main spec's scenario "Year-first date with dots
is in no accepted form" lacks its Gherkin twin from the moment the tests follow the delta
until the archive applies it. Earlier REMOVED requirements kept every scenario name, so
the gap never showed. A decision made for the user under the run's authorization (L-73),
reversible and inside the change: the script learns the removal.

- A main-spec scenario is not checked when its requirement (the `### Requirement: <name>`
  heading it sits under) is listed under `## REMOVED Requirements` in a checked live
  change's delta for the same capability (`openspec/changes/<change>/specs/<capability>/spec.md`
  against `openspec/specs/<capability>/spec.md`). A checked change is one that has started (a
  ticked task), or every live change with `--all`.
- `--change NAME` is unchanged: it checks that change's delta only. The output and exit
  statuses are unchanged.
- Signature unchanged: `find_missing(root: Path, only_change: str | None = None, check_all:
  bool = False) -> list[str]`; any helper is private.
- Tests (`tests/tooling/unit/test_traceability.py`, on a tree built under `tmp_path`): a
  scenario under a requirement a started change removes is not reported; the same with a
  change that has not started is reported; a scenario under another requirement of the same
  spec is still reported; a removal in another capability's delta hides nothing; with
  `--all` an unstarted change's removal counts.

## Estimate

Small (2 task groups; about 8 files; 2 scenarios added, 2 replaced, 1 requirement renamed; no
new public function; reviewers: code, UX, QA; no decision draft; no high risk). $4-9, 20-35 min
from G1 to G2: the backlog's $3-7, 15-30 min, raised for the accepted-forms text, which ripples
into about 6 QA scenario lines and the help. Comparables: explain-numeric-date-refusal. Kind:
other.

Corrected during apply: 3 task groups and about 16 files, with D5's traceability fix, ADR-45
and its rule line; the estimate stays as made at PROPOSE and G2 compares the actuals with it.

## Risks

None above low. The list change is shown in every general refusal and in `tq add --help`; a QA
scenario that quotes the old text fails until it is updated (low/low, this change; task 2.2).

## ADR candidates

ADR-45 (proposed, `docs/architecture/decisions/45-traceability-during-removal.md`): D5
outlives the change, as the code review found (F-01). It refines ADR-18 rule 1, which still
holds otherwise.
