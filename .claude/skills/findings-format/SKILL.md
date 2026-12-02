---
name: findings-format
description: The one shape every reviewer uses to report findings, with the severities and classes the change lifecycle triages by. Use when writing or reading a review, QA or architecture report.
---

# Findings format

Every reviewing agent reports findings in this shape, so the Lead can triage them
without converting anything. Report only what you can support with a quote; an empty
report is a valid result, a padded one is not.

Start with one paragraph: the scope you reviewed and your overall verdict. Then one
block per finding, most severe first:

```
### F-nn <category> | <blocker|major|minor> | confidence <high|medium|low>
- where: path:line
- evidence: "<exact quote you could find with a search>"
- why: <what goes wrong, with the input or state that triggers it>
- proposal: <the fix, concrete enough to apply; "none" only at low confidence>
- mutation: <path:line | change | test expected to fail>   (test weaknesses only)
```

`category` is one of your own rubric's names. A cause you cannot confirm is a
hypothesis; label it as one.

## Severity

- **blocker**: wrong results, data loss, a crash or a traceback in a normal case.
- **major**: wrong in an edge case; a contract scenario that a test does not really
  check; a rule or decision broken.
- **minor**: readability, simplification, wording.

A QA defect keeps its own log entry; in the report its severity maps as
**crash → blocker**, **wrong → major**, **rough → minor**. An open crash still blocks
archive.

## Class (the Lead's call, not the reviewer's)

The Lead records each finding in the acceptance report with one class:

- **auto-fix**: mechanical, reversible, inside the change's scope. Fixed, then reported.
- **backlog**: real but outside the scope. Becomes a backlog item with a trigger.
- **escalate**: needs a scenario or spec changed, contradicts a decision or the user's
  intent, is irreversible or outward-facing, or reviewers disagree on something that
  matters. Always: deferring a crash, and dismissing a blocker or major finding.

A dismissed finding (wrong on inspection, rated minor) is listed with a one-line reason.

## Rule findings by scope

A finding about a rule of the code inside one module (names, comments, tests, error
wording) belongs to the code review; one about structure across modules (layers, module
size, where things live, decisions) belongs to the architecture review. When your brief
says no architecture review runs for the change, the code review reports both (L-23).

## Out of your lane

If you notice something another reviewer owns, add it in one line each under a "Seen in
passing" heading after the findings, naming the owner, and do not develop it. The work
record (`work-record`) still comes after it and ends the report.
