# Spec review: explain-numeric-date-refusal, 2026-12-11

- run: `[explain-numeric-date-refusal] spec review`, spec-reviewer, opus / medium
- specs: `openspec/changes/explain-numeric-date-refusal/specs/due-expressions/spec.md`, `openspec/specs/due-expressions/spec.md`
- candidates: negative-only-outcome 1, implementation-term 1, terminology 1, sizes 1, archives-since-last-review 1

## Report

I reviewed the delta spec of `explain-numeric-date-refusal` and checked it against the `due-expressions` main spec. I read the delta in full, plus the main spec's Purpose and requirement headings. I read four main-spec requirements in full because they overlap with the delta: the one being replaced ("Reject ambiguous numeric dates"), "Additional numeric date and separator forms", "A date or time outside the calendar or the clock lists the accepted forms" and "A due expression in no accepted form is refused".

Overall the delta is sound and I found two minor wording findings, no blockers or majors. The rename and the MODIFIED block keep all four existing scenario names. The new error text is pinned exactly in two scenarios, and both set the local date the example depends on. The 31 January boundary, where the example rolls over to the next year, has its own scenario. Every scenario has a positive outcome. The Purpose still fits. The candidate script reported nothing, and I agree.

### F-01 overlap-or-contradiction | minor | confidence medium
- where: openspec/changes/explain-numeric-date-refusal/specs/due-expressions/spec.md:9 and openspec/specs/due-expressions/spec.md:383
- evidence: delta: "Each SHALL get the error `tq: '<date>': a numeric date needs a four-digit year first. Write YYYY-MM-DD or a month name, for example <example> or jan 31.`". Main spec: "The system SHALL reject a due expression that matches none of the accepted forms, with an error that lists the accepted forms and exit status 1".
- why: An input like `3/4` matches none of the accepted forms, so the general requirement says its error lists the accepted forms. The delta now fixes stderr to exactly one other line ("standard error is the line `tq: '3/4': ...`", line 41), which has no such list. The old scenario only checked how the error starts ("prints an error that starts `tq: '25/11' could be ...`"), so the two requirements could both hold. Pinning the exact line turns that loose overlap into a real contradiction. Nothing in either requirement says which one wins. The other specific refusal in this spec, the outside-the-calendar one, avoids this because it also lists the accepted forms.
- proposal: Say which requirement takes precedence, without changing behavior. For example, add to the delta requirement: "instead of the list of accepted forms that 'A due expression in no accepted form is refused' gives". Or narrow the general requirement to "a due expression that matches none of the accepted forms and that no more specific refusal in this spec covers". The second option changes a main-spec requirement outside this delta, so it would need its own MODIFIED block.

### F-02 ambiguous-wording | minor | confidence medium
- where: openspec/changes/explain-numeric-date-refusal/specs/due-expressions/spec.md:9
- evidence: "Each SHALL get the error `tq: '<date>': ...`"
- why: "Each" has no clear antecedent; the previous sentence lists example dates, not the refusals. "Get the error" does not say what can be observed. Two scenarios assert "standard error is the line ..." (exactly one line, on stderr), but the requirement names neither the stream nor that the line is the only output. A test written from the requirement alone could not decide whether extra lines, such as a list of accepted forms, are allowed (see F-01). It also leaves `<date>` slightly open. The scenarios show it as the date token only (`'25/11'` for `--due 25/11 10:00`), not the whole due expression, while the neighbouring requirement uses `'<value>'` for the whole expression (`'2026-02-30 10:00'`).
- proposal: Reword to: "The system SHALL print to standard error the single line `tq: '<date>': a numeric date needs a four-digit year first. Write YYYY-MM-DD or a month name, for example <example> or jan 31.`, where `<date>` is the numeric date as typed, without any time of day, and `<example>` is the next 31 January after today's local date, as YYYY-MM-DD."

## Known and accepted
The accepted list has no entries ("No entry yet."), so I skipped nothing.

Widened to:
- openspec/specs/due-expressions/spec.md:189-206 ("Additional numeric date and separator forms"): its heading suggested the same term (numeric date). No overlap found.
- openspec/specs/due-expressions/spec.md:283-305 ("Reject ambiguous numeric dates"): the requirement the delta renames and replaces, read to check the scenarios kept and the old error wording.
- openspec/specs/due-expressions/spec.md:340-389 (the outside-the-calendar refusal and the no-accepted-form refusal): headings suggested an overlap in how refusals and their errors work. This led to F-01.

## Work record
- backlog: B-196
- tasks: none
- findings: F-01 minor, F-02 minor

## Decisions

- F-01: accepted, fixed in explain-numeric-date-refusal (the requirement says its line comes instead of the list of accepted forms)
- F-02: accepted, fixed in explain-numeric-date-refusal (reworded: the single line on standard error; `<date>` is the date as typed, without a time)
