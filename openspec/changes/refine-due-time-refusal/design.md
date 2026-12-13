# Design

## Interview

The interview of 2026-12-13. The user's answers:

1. (1a) The title advice is given only when the words after the longest readable run hold a
   title word: a word with a letter and no digit, other than `am`, `pm`, `a`, `p`, `z` or
   `utc` in any letter case. Examples: `tomorrow 9am call dentist` gives advice (`call`);
   `tomorrow 3 copies` gives advice (`copies`); `"2027-03-05 9:5"`, `"2027-03-05 9:5pm"` and
   `"2027-03-05 9.05"` give none; `fri 5pm 2027` gives none (harmless: the forms are still
   listed). The subject-matter expert's consult (F-01) showed the grooming's literal rule
   (answer 3a: digits, `:` or `.`) would still give the wrong advice for `9:5pm`, `T9:5Z` and
   `+01:00`.
2. (2a) The forms text becomes `YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in
   the month, day and hour; the minute takes two digits (for example 2026-11-25 09:00 or
   2027.1.31 9:00)`, the rest of the forms list unchanged. `9:5` stays refused (grooming answer
   2a).
3. (3a) The expert's idea F-02 (no title advice at all after a due value given as one quoted
   argument) goes to the backlog, not this change.

The escalation of 2026-12-13, during VERIFY (UX review F-01 and F-02), answered "1a, 2a":

4. (1a) A time-letter word counts with or without dots: `a.m.`, `P.M.` and `u.t.c.` are no
   plain words, so `tq add call --due tomorrow 5:30 p.m.` gives no title advice (following
   that advice would have made a task due at 05:30).
5. (2a) The forms text drops the semicolon: `…, leading zeros optional in the month, day and
   hour, not in the minute (for example 2026-11-25 09:00 or 2027.1.31 9:00), …`. It replaces
   answer 2's wording.

Assumption taken without asking: when the advice is left out, `Only '<run>' reads as a due
time.` stays (see the proposal).

## D1. The forms text

`ACCEPTED_FORMS_HELP` in `src/tq/domain/due/__init__.py` takes the wording of interview answer
5 (which replaced answer 2), so the text reads exactly:

```
YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in the month, day and hour, not in the minute (for example 2026-11-25 09:00 or 2027.1.31 9:00), a day or date with an optional time (tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m, +2h, +1d, +1h30m, in 2 hours, or HH:MM
```

`add --help` and `when --help` show it through the same constant, as do the "Unrecognized due
time" and "not a real date and time" errors.

The tail of the list is the text `ACCEPTED_FORMS_HELP` holds today, unchanged.

## D2. The plain-word test

The interview's "title word" is named a *plain word* in the specs and the code (spec review
F-01): "title word" already means any word of the title in task-capture and program-help.

A new module `src/tq/domain/due/plain_words.py`, pure domain logic:

- `TIME_LETTER_WORDS = frozenset({"am", "pm", "a", "p", "z", "utc"})`.
- `has_plain_word(words: Sequence[str]) -> bool`: true when some word is a plain word. A word is
  a plain word when it holds a letter of any alphabet (`str.isalpha` on a character, which is
  Unicode: `купить` counts; spec review F-03), holds no digit (`str.isdigit` on a character)
  and its `casefold()`, with every `.` removed, is not in `TIME_LETTER_WORDS` (answer 4).
- The docstring carries the examples of interview answer 1.
- Leftover due words that tq does not accept, such as `next week` or `eod` in `fri next week`,
  count as plain words and keep the advice, on purpose (expert, spec mode, F-02): no list of
  other trackers' date words can be complete, and the error still lists the accepted forms
  before the advice. tq's own filler word `at` needs no entry: the readable run takes it in
  (`tomorrow at 9:5` reads `tomorrow at`), so the leftover is `9:5` (expert F-01, checked on
  a throwaway database).

## D3. The error carries the rest

`PartlyRecognizedDueError.__init__(self, message: str, understood: str, rest: str)` in
`src/tq/domain/errors.py` gains the attribute `rest`: the words after the understood ones, as
typed, joined by single spaces. `check_due_text(due_text: str, now: datetime, settings:
Settings) -> datetime` in `src/tq/service/due_text.py` passes `" ".join(words[understood:])`.
The message is unchanged, so `when` is unchanged.

## D4. `add` gives the advice only when a plain word is left

`add_command` in `src/tq/cli/capture.py` appends a space and `TITLE_FIRST_HINT` to the error's
text only when `has_plain_word(error.rest.split())`; otherwise it re-raises the error as it is,
since `PartlyRecognizedDueError` is already a `TqError` (code review F-03, corrected during
VERIFY). The advice text stays exactly
`If the rest is your title, put the title first, or write -- after the due time.`

## D5. Test strategy and layers

- **Behavior (Gherkin):** the six scenarios: one changed in
  `tests/product/features/due_expressions.feature` ("The accepted forms say leading zeros are
  optional") and five new in `tests/product/features/task_capture.feature`, steps reused from
  the step modules of the two features.
- **Unit:**
  - `tests/product/unit/domain/due/test_plain_words.py` (new): `has_plain_word` for each
    interview example, each word of `TIME_LETTER_WORDS` in upper case, a word in another
    alphabet (`купить`), and an empty list.
  - `tests/product/unit/domain/test_errors_due.py`: the error's `rest`.
  - `tests/product/unit/test_service.py`: `check_due_text` passes the rest.
  - `tests/product/unit/test_cli_hints.py`: `add`'s advice left out and kept.
  - `tests/product/unit/domain/due/test_parse_due.py` (around line 166): the forms constant.
- **End-to-end:** none new; the CLI text is covered in-process and the existing end-to-end
  tests do not quote the forms text.
- Lint tools and coverage: ruff with `--no-cache`, mypy strict, 100% branch coverage of `src/`
  and `scripts/`.
- Package tree: one new module, `src/tq/domain/due/plain_words.py`; the README's package tree
  gains its line.
- New abstraction: one function with one caller (`add`). It is a separate module because
  `domain/due/__init__.py` holds the parser's entry points and the test is a rule of its own;
  no second use is claimed.
- Docs: the README already says "A minute always takes two digits" (line 122); no README text
  change beyond the package tree. QA scenarios that quote the old forms text
  (`qa/scenarios/10-sessions.md`, `20-errors.md`, `75-regroup-spec-requirements.md`, `79-accept-dotted-year-dates.md`,
  `80-accept-one-digit-date-parts.md`) are updated by the QA engineer at VERIFY, with a new QA
  scenario for the advice left out and kept.

## Estimate

Small; $6-14; 25-50 min from G1 to G2 (the grooming's estimate of 2026-12-13, kept: 2
requirements modified and 1 added, 1 scenario changed, 4 added, 4 source files changed and 1
added; the spec review's two added scenarios cost little).

## Risks

None above low; the forms text is quoted by five QA scenario files, which fail the QA pack
until updated (handled at VERIFY). `domain/errors.py` goes from 178 to 180 of its 200 lines
(RK-19, architect F-01): no split, since the change adds one attribute; the next change that
adds an error class splits it by job (the input and due errors apart from the task errors).

## ADR candidates

None: the change narrows a message and a hint inside the existing layers (ADR-04); it makes
no decision that outlives it.

## PROPOSE findings

- Spec review (`docs/reviews/spec-review/2026-12-13-refine-due-time-refusal.md`): F-01 major,
  F-02 major, F-03 minor, F-04 minor, all fixed in the delta.
- Subject-matter expert, spec mode: F-01 major (`at` would count as a title word): wrong on
  inspection, since the readable run takes in `at`; fixed all the same by the scenario "A
  broken time after at gets no title advice", which pins it. F-02 minor (other trackers' date
  words keep the advice): fixed by the note in D2. F-03 minor (name the word that did not
  read): a new feature, backlog B-218.
- Subject-matter expert, consult mode: F-01 major (the literal rule misses `9:5pm`): settled
  by interview answer 1a. F-02 minor: backlog B-217 (answer 3a). F-03 minor: the forms text
  of answer 2a.

## Spec layout

The plain-word rule is its own ADDED requirement in task-capture, "Title advice only when a
plain word is left", holding the five new scenarios; the MODIFIED "Due expression spanning several
words" points to it. One requirement in one block would pass OpenSpec's 500-character limit
on a requirement's text, which `openspec validate --strict` refuses.
