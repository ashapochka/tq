# Design

## Context

Builds on `add-task-command` (layers, package tree, dependency rules, test layers and quality gates as defined there). In that change `domain/due.py` holds one pure function, `parse_due(text, now)`, with three strict forms. See proposal.md for motivation. The domain stays pure: standard library only, no I/O, `now` passed in.

## Goals / Non-Goals

**Goals:**
- Many natural ways to write a due time, with predictable results and no guessing on ambiguous input.
- Wrong readings are visible at once (richer confirmation, `tq when` preview).
- No new dependency; startup time unchanged in practice.

**Non-Goals:**
- Free-form natural language, other human languages, recurring schedules, a configurable default time, time zones other than local.

## Decisions

### A small hand-written grammar, not a library
Chosen over `dateparser` and similar: those are slow to import, large, and resolve ambiguity by guessing. A fixed grammar is small enough to read in one sitting and gives the same answer every time. Ambiguous numeric dates (`3/4`, `03.04.2026`, `11-25`) are refused instead of guessed.

```
  raw words
     |
     v
  normalize: lowercase, collapse spaces, drop "at", split "@"
     |
     +--> whole input is an offset?  (+1h30m, in 2 hours) --> now + offset
     |
     v
  take a date part from the front (day word / weekday / month name / numeric)
  take a time part from what is left (9am / 17:30 / noon / midnight)
  anything left over  --> error
     |
     v
  resolve against now: pick the earliest date >= today whose result is after now
     |
     v
  UTC moment
```

### Package layout: `domain/due.py` becomes `domain/due/`
The single module would pass the ~200-line guideline, and the parts have different reasons to change. Public API is unchanged: `from tq.domain.due import parse_due`.

```
domain/due/
  __init__.py     parse_due(text, now): the only public function; the steps above
  normalize.py    text cleanup and tokenizing
  offsets.py      +30m, +1h30m, +1w, in 2 hours
  dates.py        date part: today/tomorrow, weekday, month name, YYYY-MM-DD, YYYY/MM/DD; ambiguity errors
  times.py        time part: 17:30, 9:30, 9am, 5:30pm, noon, midnight
  resolve.py      combine date part and time part against now (next future occurrence)
```

Each module is a handful of small pure functions called in a fixed order by `parse_due`. There is no registry, plugin list or base class: new forms are added by editing the one function that owns that kind of token. The date part is one of three small frozen dataclasses because each resolves differently: `FixedDate` (exact date), `WeekdayDate` (next such weekday) and `YearlessDate` (month and day, next year if already past). That is the only abstraction added, and it exists because there are three concrete resolution rules.

### Resolution rules
- Time part without a date: next occurrence (today if still future, else tomorrow), as in the first version.
- Fixed date with or without time: must end up in the future, otherwise error (as in the first version). A date with no time uses 09:00, kept in one constant, `DEFAULT_DUE_TIME`.
- Weekday: earliest date from today onward whose result is in the future. So `mon 5pm` on Monday at 18:00 means next Monday.
- Month and day without year: this year, or next year if the result would not be in the future.
- `today` is a fixed date, so `today` with the default time already passed is an error that tells the user to give a time.
- Errors: `DueTimeError` for everything, with the subclass `AmbiguousDueError` for ambiguous numeric dates, so the message can suggest `YYYY-MM-DD` or a month name. The "unrecognized" message lists the accepted forms with an example of each.

### Several words after `--due`, and the `--` separator
The CLI defines `--due` with one or more words, so `tq add call dentist --due tomorrow 9am` needs no quotes; the words are joined with single spaces and passed to `TaskService.add_task` as `due_text`. If the title words come after the due words, they would be swallowed, so `--` ends the option: `tq add --due tomorrow 9am -- call dentist`. When the joined text is *unrecognized* but a leading part of it does parse, `check_due_text` says so and mentions `--` and putting the title first. The pure helper is `longest_valid_prefix(words, now)` in the domain, and the hint is attached only to the new `UnrecognizedDueError` (not to "in the past" or "not a real date" errors, where a valid prefix would make the hint misleading, for example `today 8am` at 09:30). When no title words were given at all, `add` checks the due text *before* prompting for a title, so the mistake is reported instead of an unrelated "title is required". Considered and rejected: taking only words that "look like" date vocabulary (a title word such as `sat` or `may` would be eaten silently).

### `tq when`
A second subcommand, `tq when <words>`, calls `service.check_due_text(text, now)`, a plain function that needs no store (so `when` never opens the database), and prints the moment in the same `Fri 27 Nov 17:00` format. `TaskService.add_task` calls the same function, so the two share all parsing and error handling and cannot disagree. (The earlier plan was a `TaskService.preview_due` method; a method that needs no store was an awkward fit, so it became a function.)

### Confirmation format
The due part of the confirmation changes to weekday, day, month and time (`Fri 27 Nov 17:00`, with the year shown only when it is not the current year). One formatting function in `cli.py` serves both `add` and `when`.

### Test strategy
- **Behavior:** one Gherkin scenario per spec scenario, in `tests/features/` (`task_capture_flexible_due.feature`, `due_preview.feature`), same names as the spec. The traceability check applies unchanged. The scenarios that start with a GIVEN time use the injected `now`.
- **Unit:** breadth lives here. Each module in `domain/due/` has `pytest.mark.parametrize` tables (many spellings per form, case and whitespace variants, rejected inputs), a table of resolution rules (including month-end, year-end, a weekday on the same day before and after the time, and `12am`/`12pm`), and a seeded random-string test (2,000 strings from a fixed `random.Random(seed)`, mixed from date and time vocabulary and noise) asserting that `parse_due` returns a moment or raises `DueTimeError` and never anything else. Coverage target for `domain/due/*` stays 100% branch.
- **End-to-end:** the installed `tq` with several of the new forms built relative to the real clock (for example `+1h30m`, `in 2 hours`, a weekday for the next day, `tq when`), the `--` separator, and an ambiguous date error with its exit status and stderr. Real-clock tests avoid forms whose result depends on the minute of the day.
- Lint, typing, docstring, architecture and coverage gates from `add-task-command` apply unchanged. The architecture test must pass with `domain/due/` as a package (standard library only).

### Measured startup after this change
Measured on 2026-11-24 under WSL, through the command installed with `uv tool install` (not `uv run`), Python 3.13, 60 runs each, milliseconds as median / best / 90th percentile. The machine was noisier than for the first measurement (the bare-Python baseline came out 30% slower), so compare the *overhead over baseline*, not the raw numbers:

| What | first version (add-task-command) | this change |
|---|---|---|
| `python -c pass` (baseline) | 7.6 / 7.3 / 9.0 | 9.9 / 8.4 / 11.7 |
| `tq --help` | 28.0 / 26.6 / 29.4 | 43.3 / 35.9 / 51.6 |
| `tq add x --due +1h` | 27.6 / 26.4 / 29.6 | 40.0 / 34.8 / 44.1 |
| `tq add x --due tomorrow 9am` | n/a | 37.5 / 34.3 / 40.0 |
| `tq when fri 5pm` | n/a | 36.2 / 34.0 / 40.5 |
| overhead of `tq add` over baseline (median) | about 20 ms | about 28 ms |

Importing `tq` now costs about 21 ms (it was 14 ms): the larger `domain/due/` package, `calendar` (for month lengths) and the new dataclasses and enum add a few milliseconds each. `python -X importtime` still shows no module outside the standard library (the one third-party name, `sitecustomize`, belongs to this machine's Python installation) and nothing heavy: no `asyncio`, `json`, `logging`, `zoneinfo` or similar. About 28 ms of overhead is still acceptable for the later prompt hook; if it ever is not, the cheapest savings are replacing `argparse` on the hook's path (about 5 ms) and importing `calendar` lazily.

## Risks / Trade-offs

- [A forgiving parser reads an input differently from what the user meant] → The confirmation and `tq when` show weekday and date; ambiguous numeric forms are refused; no silent fallbacks to a different date.
- [`--due` with several words and `--` depends on `argparse` behavior, which has changed across Python versions] → `cli` splits `argv` at the first `--` itself before `argparse` sees it, so the behavior does not depend on the version; tests cover the title/due orderings.
- [A title word shaped like a date word (for example "may" or "sat") after `--due`] → Only the words after `--due` are read as the due value, so the title is safe if it comes first; the prefix hint in the error helps when it does not.
- [Daylight-saving gaps and overlaps] → Same known edge as the first version; the stored UTC value is unambiguous.
- [The date-only default of 09:00 is arbitrary] → Shown in the confirmation; a setting can come in a later change.
- [This change makes input that used to be an error valid] → Intended and listed as a breaking behavior in the proposal; the one affected scenario, "Free-text due time", is rewritten in place in the delta (same name, a still-invalid example), because OpenSpec does not allow a MODIFIED requirement to drop or rename a scenario.
