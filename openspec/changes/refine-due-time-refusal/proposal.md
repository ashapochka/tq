# Proposal

## Why

B-210 and B-211. The due-time refusal says "leading zeros optional" after `HH:MM`, which reads
as covering the minute, though `9:5` stays refused (B-210). And `add` ends the refusal of a
broken date or time, such as `"2027-03-05 9:5"`, with "put the title first" advice, though no
title word was swallowed: the words left after the readable part are the broken part itself
(B-211).

## What Changes

- **due-expressions:** "A due expression in no accepted form is refused with the forms listed"
  says leading zeros are optional in the month, the day and the hour and that the minute takes
  two digits. The forms text reads `YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros
  optional in the month, day and hour, not in the minute (for example 2026-11-25 09:00 or
  2027.1.31 9:00)`, the rest of the list unchanged. Scenario "The accepted forms say
  leading zeros are optional" quotes the new text.
- **task-capture:** "Due expression spanning several words" points to a new requirement,
  "Title advice only when a plain word is left": `add` ends a partly read refusal
  with the "put the title first, or write `--` after the due time" sentence only when the
  words after the longest readable run hold a plain word (a word with a letter of any alphabet and no digit,
  other than `am`, `pm`, `a`, `p`, `z` or `utc` in any letter case, with or without dots). Five
  scenarios are new: "A broken time after a date gets no title advice", "A broken time with a
  separate PM gets no title advice", "A broken time with a dotted p.m. gets no title advice", "A broken time after at gets no title advice" and "A title word after a number
  keeps the title advice".
- Code: the forms text; a plain-word test; the partly-read error carries the words after the
  understood ones; `add` gives the advice only when they hold a plain word.

## Assumption

When the advice is left out, the sentence `Only '<run>' reads as a due time.` stays: it is part
of the service's error, which `when` shows too, and it tells the user which part did read. Only
the advice sentence `If the rest is your title, put the title first, or write -- after the due
time.` is left out.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `due-expressions`: one requirement modified, "A due expression in no accepted form is refused
  with the forms listed" (1 scenario changed).
- `task-capture`: one requirement modified, "Due expression spanning several words" (it points
  to the new one), and one added, "Title advice only when a plain word is left" (5 scenarios).

## Impact

- Code: `src/tq/domain/due/__init__.py` (the forms text), `src/tq/domain/due/plain_words.py`
  (new), `src/tq/domain/errors.py`, `src/tq/service/due_text.py`, `src/tq/cli/capture.py`.
- Specs and tests: the two delta specs; Gherkin in `tests/product/features/due_expressions.feature`
  and `tests/product/features/task_capture.feature`; unit tests in
  `tests/product/unit/domain/due/test_parse_due.py`, `test_plain_words.py` (new),
  `tests/product/unit/domain/test_errors_due.py`, `tests/product/unit/test_service.py` and
  `tests/product/unit/test_cli_hints.py`.
- Docs: `README.md` package tree (the Lead); QA scenarios that quote the old forms text
  (updated at the QA pass, task 2.2).
- Users see: a narrower forms text in every due refusal and in `add --help` and `when --help`;
  no title advice after a broken date or time.
- Backlog: `Backlog: B-210, B-211` (the change completes both).
- Risks: see the design ("Risks").
