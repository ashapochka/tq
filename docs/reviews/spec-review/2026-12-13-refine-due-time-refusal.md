# Spec review: refine-due-time-refusal, 2026-12-13

- run: `[refine-due-time-refusal] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/refine-due-time-refusal/specs/due-expressions/spec.md`, `openspec/changes/refine-due-time-refusal/specs/task-capture/spec.md`, `openspec/specs/due-expressions/spec.md`, `openspec/specs/task-capture/spec.md`
- candidates: negative-only-outcome 1, implementation-term 1, terminology 1, sizes 2, archives-since-last-review 1

## Report

I reviewed the two delta specs of `refine-due-time-refusal`. The due-expressions delta has 1 modified requirement with 8 scenarios. The task-capture delta has 1 modified and 1 added requirement, with 8 scenarios between them. I checked them against the Purpose and requirement headings of both main specs, and read the two main-spec requirements the change modifies in full. Verdict: the contract is mostly testable. Every scenario has a positive outcome, because an outcome of the form "ends with `Only '...' reads as a due time.`" both shows what is printed and rules out the advice. The script found no negative-only outcomes and no implementation terms, and I agree with both. There are two problems:
- The new requirement gives "title word" a narrow technical meaning, but the name already means something else across task-capture and program-help.
- No scenario exercises its exception list (`am`, `pm`, `a`, `p`, `z`, `utc`, any letter case).

The "due time: 20" count from the script is the established term and needs no finding. The one "due date" is F-04.

### F-01 terminology-drift | major | confidence high
- where: openspec/changes/refine-due-time-refusal/specs/task-capture/spec.md:36 (and :4)
- evidence: "only when the words after the longest such run hold a title word: a word with a letter and no digit, other than `am`, `pm`, `a`, `p`, `z` or `utc` in any letter case"
- why: "title word" already names a different concept: any word of the title given on the command line. Examples are openspec/specs/task-capture/spec.md:130 "SHALL read a word that starts with a dash followed by a digit, and is not part of a due expression, as a title word", :229 "the title words given on the command line", :35 "run with no title words", and program-help:36 "where they are title words (task-capture)". The modified requirement in the same delta still uses the old meaning: "with or without title words before `--due`" (line 4). By the new definition a word such as `-5` or `3` is not a title word, but by line 130 it is. Someone writing a test from "Title advice only after a title word" cannot tell which meaning a sentence uses. In `tq add --due tomorrow 3 copies`, `3` is a title word in the old sense and not one in the new sense.
- proposal: Give the new concept its own name, for example "a word-like title word" or "a plain word" ("a word with a letter and no digit, other than ..."). Use that name in the new requirement's heading and text, and keep "title word" for the words of the title.

### F-02 coverage-gap | major | confidence medium
- where: openspec/changes/refine-due-time-refusal/specs/task-capture/spec.md:36
- evidence: "other than `am`, `pm`, `a`, `p`, `z` or `utc` in any letter case"
- why: The three scenarios use only words that hold a digit ("9:5", "9:5pm") or an ordinary word ("copies"). No scenario has a word from the exception list standing alone after the readable run, and none uses a different letter case. A user can easily hit this, because the 12-hour form accepts a time and `pm` written apart (due-expressions, "12-hour and named times of day": "`5 pm` or `5:30 pm`"). For example, `tq add demo --due 2027-03-05 9:5 pm` leaves `9:5 pm` after the run `2027-03-05`. An implementation that ignores the exception list and gives the advice here passes every scenario in the delta.
- proposal: Add a scenario such as "A broken time with a separate PM gets no title advice": WHEN the user runs `tq add demo --due 2027-03-05 9:5 PM`, THEN no task is created, AND the command prints an error listing the accepted forms that ends with `Only '2027-03-05' reads as a due time.`, AND the command exits with status 1.

### F-03 ambiguous-wording | minor | confidence medium
- where: openspec/changes/refine-due-time-refusal/specs/task-capture/spec.md:36
- evidence: "a word with a letter and no digit"
- why: The requirement does not say what counts as a letter: only ASCII a-z, or any Unicode letter. A user can write a non-ASCII title, for example `tq add --due tomorrow 9am купить хлеб`. Whether the advice appears then depends on that choice, and no test can decide which behavior is right.
- proposal: Say which letters count, for example "a letter of any alphabet". If non-ASCII titles are likely, add a scenario with one.

### F-04 terminology-drift | minor | confidence medium
- where: openspec/changes/refine-due-time-refusal/specs/task-capture/spec.md:38
- evidence: "#### Scenario: A broken time after a due date gets no title advice"
- why: "due date" appears nowhere in the main specs. They say "the date part of a due time" (due-expressions, "Named days as dates", "Month-name dates") or just "date". Scenario names are the traceability key, so this new term would become permanent.
- proposal: Rename the scenario before its Gherkin is written, for example "A broken time after a date gets no title advice".

Known and accepted
- (the accepted list has no entry yet; nothing skipped)

Widened to:
- openspec/changes/refine-due-time-refusal/proposal.md: to check which scenario the due-expressions delta changes, and what the advice sentence covers for `when`.
- openspec/specs (Grep "due date|title word", 40-line limit): to check whether "title word" and "due date" are existing terms.

## Work record
- backlog: B-210, B-211
- tasks: none
- findings: F-01 major, F-02 major, F-03 minor, F-04 minor

## Decisions

- F-01: accepted, fixed in refine-due-time-refusal (the new concept is named "plain word"; the requirement is "Title advice only when a plain word is left")
- F-02: accepted, fixed in refine-due-time-refusal (scenario "A broken time with a separate PM gets no title advice" replaces the `9:5pm` one, whose word holds a digit)
- F-03: accepted, fixed in refine-due-time-refusal ("a letter of any alphabet"; a unit test with `купить`)
- F-04: accepted, fixed in refine-due-time-refusal (renamed "A broken time after a date gets no title advice")
