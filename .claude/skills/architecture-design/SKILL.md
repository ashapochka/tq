---
name: architecture-design
description: How to design from drivers, in the manner of attribute-driven design (ADD) - choose the drivers an iteration serves, the element to refine, the design concepts, their instantiation and the decision to record. Use when drafting an architecture decision.
---

# Architecture design

Attribute-driven design in one iteration per decision: the drivers come first, and every
design concept answers to one.

## Inputs

- The question, and what forces it now.
- The drivers by id (map: quality drivers): quality scenarios (`QS-nn`), constraints and
  concerns the question touches.
- The accepted decisions the question touches.

## One iteration

1. **Goal.** Name the drivers this iteration serves, by id, most important first. A
   driver the question touches but the iteration does not serve is named as left out.
2. **Element.** Name the element to refine: the whole system, a layer, a module, a
   boundary, or a team procedure.
3. **Design concepts.** List the candidates: patterns, tactics, existing technology, or
   a rule. Keeping the current design is always a candidate when one exists. Tie each
   candidate to the driver it serves; a candidate that serves none is dropped.
4. **Instantiate.** For the leading candidate, give the responsibilities and interfaces
   of the elements it creates or changes, and what moves where.
5. **Analyse.** Judge each candidate against the goal's drivers as
   `architecture-evaluation` says: its sensitivity and trade-off points, its risks and
   non-risks.
6. **Record.** Write the decision as `architecture-decisions` says. The candidates become
   the options table; the analysis becomes the reasons and the consequences.

## Keep it small

One iteration per decision. A question that needs several iterations is split: draft the
first decision and name the next questions it leaves open.

## What not to do

- No design concept without a driver, and no driver invented to justify a concept.
- No history invented: list only candidates the code, the drivers or the question
  support.
