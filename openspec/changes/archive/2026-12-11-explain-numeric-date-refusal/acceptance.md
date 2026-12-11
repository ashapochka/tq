# Acceptance: explain-numeric-date-refusal

## Outcome

A numeric date that does not start with a four-digit year (`25/11`, `3/4`, `03.04.2026`,
`11-25`, `26-11-25`) is still refused, but the error no longer says it "could be day-month or
month-day", which was untrue for `25/11`. It states tq's rule and gives an example you can
copy as it stands: the next 31 January, written both ways, so it is always ahead. A
year-first date written with dots (`2027.01.31`) is now stated to be in no accepted form. The
README says the same, without a dated example that would age.

## Demo

Run on 2026-12-11 11:07 EET, the change's `tq` on a throwaway data directory:

```
$ tq add review --due 25/11 10:00
tq: '25/11' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31.
[exit 1]
$ tq add review --due 3/4
tq: '3/4' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31.
[exit 1]
$ tq add review --due 03.04.2026
tq: '03.04.2026' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31.
[exit 1]
$ tq add review --due 26-11-25
tq: '26-11-25' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31.
[exit 1]
$ tq add review --due 25/11/2026
tq: '25/11/2026' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31.
[exit 1]
$ tq add review --due 2027.01.31
tq: Unrecognized due time '2027.01.31'. Use YYYY-MM-DD HH:MM (for example 2026-11-25 09:00), a day or date with an optional time (tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m, +2h, +1d, +1h30m, in 2 hours, or HH:MM.
[exit 1]
$ tq add review --due 2027-01-31
added #1  review  (due Sun 31 Jan 2027 09:00)
[exit 0]
$ tq add review --due jan 31
added #2  review  (due Sun 31 Jan 2027 09:00)
[exit 0]
$ tq list
#1  -  Sun 31 Jan 2027 09:00  review
#2  -  Sun 31 Jan 2027 09:00  review
[exit 0]
```

## Gates

The `fixes` task's full gate after the last fix (all 7 passed):

- `uv sync`: ok
- `uv run ruff check --no-cache`: all checks passed
- `uv run ruff format --check --no-cache`: 1141 files already formatted
- `uv run mypy`: no issues in 179 source files
- `uv run pytest --cov --numprocesses=auto --dist=loadfile`: 6529 passed in 84.66 s, coverage 100.00%
- `uv run python scripts/check_traceability.py`: OK
- `openspec validate --all --strict`: 16 passed, 0 failed

QA: the scripted pass after the fixes, 236 scenarios: 236 passed, 0 known, 0 failed; defect
check 0 open, 0 blocking. QA's own run (R-72) came before the second-round fix (a docstring
and a test name): 209 selected, 206 passed, 3 failed (the old text, updated by the run), then
5 by ID, 5 passed.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer | opus / medium | 2 | 2 | 0 | 0 | 0 |
| subject-matter-expert (spec) | opus / medium | 2 | 1 | 1 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 6 | 5 | 0 | 0 | 1 |
| ux-reviewer (2 runs) | opus / medium | 2 | 2 | 0 | 0 | 0 |
| subject-matter-expert (demo) | opus / medium | 3 | 0 | 2 | 1 (decided for you) | 0 |
| qa-engineer | haiku / high | 0 defects, 2 observations | 0 | 0 | 0 | 2 |
| mutation run | sonnet / medium | 2 mutations: 2 caught | - | - | - | - |

## Findings

- spec-reviewer F-01 overlap-or-contradiction, minor: the exact refusal line against "lists the accepted forms"; auto-fixed (the requirement says its line comes instead of the list).
- spec-reviewer F-02 ambiguous-wording, minor: "Each SHALL get the error"; auto-fixed (the single line on standard error; `<date>` without a time).
- expert (spec) F-01 missing-case, minor: `2027.01.31` obeys the rule's wording but is refused by another requirement; auto-fixed (a sentence and the scenario "Year-first date with dots is in no accepted form").
- expert (spec) F-02 idea: a numeric date order setting; backlog B-197.
- code-reviewer F-01 readability, minor: the private pattern `_AMBIGUOUS`; auto-fixed (`_NUMERIC_WITHOUT_YEAR_FIRST`).
- code-reviewer F-02 readability, minor: unit test names and a section comment saying "ambiguous" or "unknown order"; auto-fixed.
- code-reviewer F-03 docs-sync, minor: the README package tree said "ambiguity check"; auto-fixed.
- code-reviewer F-04 simplification, minor: a `match=` repeating a stricter assertion; auto-fixed.
- code-reviewer F-05 contract-drift, minor, low confidence: `3/4/5` gets the general refusal; dismissed: a trailing group of 1 or 3 digits is no numeric date form the README or the spec names, so the general refusal with the accepted forms is right for it.
- code-reviewer rerun F-01 readability, minor: the `parse_due` docstring and a service test name kept the old reason; fixed before G2 (second round, no third review; a docstring and a rename, no mutation needed).
- ux-reviewer F-01 consistency, minor: the draft `'25/11': a numeric date needs a four-digit year first` had a second colon after `tq:` and a "first" that reads two ways; auto-fixed (`'25/11' is refused: a numeric date must start with a four-digit year.`), the requirement renamed to match.
- ux-reviewer F-02 message-clarity, minor: the README bullet; auto-fixed as proposed.
- expert (demo) F-01 surprise, minor: a user who follows the rule with dots meets the long general refusal; a spec change, so an escalation, decided for you (below).
- expert (demo) F-02 idea: accept year-first dates with dots; backlog B-198.
- expert (demo) F-03 idea: show the one possible reading of `25/11`; folded into B-197 (a per-case message, weighed with the order setting).
- qa-engineer observations: the `2027.01.31` refusal has no QA scenario, and the example's boundary is pinned only on 24 Nov and 31 Jan; dismissed: the Gherkin scenario pins the first and the unit table pins the 30/31 January boundary, so a QA scenario would add no layer the user meets differently.
- Process, minor: the first QA pass was stopped after its scripted pass (its heading deleted) because the UX wording changed the text the QA scenarios would pin; QA ran once, on the final text.
- Process, minor: the Lead wrote this report's Gates, Reviews, Findings and Team cost sections itself instead of a `drafter` run.
- Watchdog: ran for every unattended stretch; no notice failed.
- Reinstalls: none.

## Maker edits to watched paths

None.

## Decisions for you

None.

## Decisions made for you

- A year-first date with dots (`2027.01.31`) after the new refusal (the demo check's F-01: a user who follows "must start with a four-digit year" with dots gets the general list of accepted forms, which does not name the separator). I took the recommendation to keep the behavior as specified: the refusal itself names `YYYY-MM-DD`, the case is now stated in the spec, and accepting dots is B-198, a small feature, not a fix. Reversible and inside the run.

## Team cost

Agent cost, change explain-numeric-date-refusal (USD, API list-price equivalent):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 725,474 | 0.94 | 0.47 |
| drafter | claude-sonnet-5-5 | medium | 1 | 267,482 | 0.22 | 0.22 |
| general-purpose | claude-sonnet-5-5 | medium | 1 | 130,696 | 0.12 | 0.12 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 864,896 | 0.03 | 0.03 |
| software-engineer | claude-sonnet-5-5 | medium | 3 | 567,573 | 0.29 | 0.10 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 100,629 | 0.27 | 0.27 |
| subject-matter-expert | claude-opus-5-5 | medium | 3 | 1,062,888 | 1.20 | 0.40 |
| test-engineer | claude-sonnet-5-5 | low | 3 | 828,063 | 0.43 | 0.14 |
| ux-reviewer | claude-opus-5-5 | medium | 2 | 281,702 | 0.50 | 0.25 |

Total 4.00 over 17 runs. Lead session 916d917a: $7.51 in all, first call 47,155 tokens of
context; this change's part $6.78.

Change KPIs:

- Turnaround: 25 min from G1, estimate 20-40: met
- Cost per change: $10.78 (agents $4.00, Lead $6.78), estimate $7-13: met
- Escaped defects: counted at retros, once found
- QA pack time: 145 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 1.7 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost in other changes: 63%: not met (≤ 40%). Cause: this change carries the run's start, the probes and the interview for all five picked changes, and two fix rounds the Lead triaged and briefed in its own context.
- Time-box overruns: 0%, 0 of 17 runs: met (≤ 10%)

Work per backlog item: every run served B-196 (code-reviewer 2 runs, 6 findings; drafter 1,
tasks 1.1-2.2, 4 files; mutation run 1; qa-engineer 1, task 2.2, 5 files; software-engineer 3,
4 files; spec-reviewer 1, 2 findings; subject-matter-expert 3, 5 findings; test-engineer 3, 7
files; ux-reviewer 2, 2 findings). Every run ended with a work record.

Estimate against actuals: size medium (as estimated); cost $10.78 inside $7-13; time 25 min
inside 20-40.

## Tier changes

None.

Accepted by the Lead under L-73.
