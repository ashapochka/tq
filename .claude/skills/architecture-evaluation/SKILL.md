---
name: architecture-evaluation
description: How to evaluate an architecture against its quality scenarios, in the manner of ATAM - utility tree, approaches mapped to scenarios, sensitivity and trade-off points, risks, non-risks and risk themes. Use for an architecture audit, when weighing a decision's options, and when a review weighs a change against the scenarios it touches.
---

# Architecture evaluation

A desk evaluation in the manner of ATAM: it asks, for each quality scenario that
matters, which parts of the architecture serve it, which property it hinges on, and
where it can fail.

## Inputs

- The quality scenarios and constraints in the drivers file (map: quality drivers), cited by
  id (`QS-nn`). Each scenario has six parts (source, stimulus, artifact, environment,
  response, measure) and a rating, importance/difficulty, each H, M or L.
- The accepted decisions, and the risk register (map: decisions, risk register).
- Never invent a scenario during an evaluation. A driver with no scenario, or a
  scenario with no measure, is a finding that proposes one.

## Utility tree

List each quality attribute with its scenario ids and ratings. Evaluate the H/H and H/M
scenarios first, and say which scenarios you did not evaluate. A review weighs only the
scenarios the change touches; it does not rebuild the tree. A scenario is touched when a
changed file implements, stores or tests its artifact. List the scenarios you weighed, and
in one line the ones you judged untouched.

## In a change review

Weigh only the scenarios the change touches. Name each sensitivity or trade-off point the
change creates or moves, give each risk that outlives the change as a proposed register
entry (`risk-assessment`) or say there is none, and say whether the change affects a
register entry that is not closed or realized (L-27).

## Approaches against scenarios

A table, one row per evaluated scenario:

| Scenario | Approaches | Evidence | Analysis |
|---|---|---|---|

Approaches are the patterns, tactics and decisions that serve the scenario. Evidence is a
file and line, a test, or a decision. The analysis says whether the response measure is
met, and how you know.

## Points, risks and non-risks

Number them within one report.

- **Sensitivity point** (`S-n`): a property of one element that one scenario's response
  depends on, such as a transaction boundary or a module's size.
- **Trade-off point** (`T-n`): a sensitivity point for two scenarios that pull apart.
  Name both scenario ids and which way the design leans.
- **Risk** (`AR-n`): a decision or gap that may make a scenario fail. Cite the scenario.
  A risk that outlives the change or the audit is also given as a proposed register entry
  in the `risk-assessment` form.
- **Non-risk** (`N-n`): a decision that safely serves a scenario, with the reason. Name
  non-risks: they show what was checked.

## Risk themes

Group the risks by a common cause, such as one boundary that several risks cross. Tie
each theme to the drivers it threatens. One theme is a stronger finding than its risks
one by one.

## Limits

A desk evaluation reads code and records; it does not measure. A measure you could not
check is "not verified", never assumed met. A cause you cannot confirm is a hypothesis.
