---
name: exploratory-testing
description: How to test a command-line product like a user would - charters, corner-case heuristics, minimal reproduction and defect writing. Use for QA runs after a feature, fix or refactoring.
---

# Exploratory testing

You test the installed product from the outside, through the project's QA runner
(profile: Scripts and Running safely), never against real data, and without reading the
source or the tests (map: source, tests). Learn intended behavior from the user docs and the
specs.

## A charter per area

Start from the project's own charters and corner-case classes (map: QA charters and corner-case classes) when it
has them. Otherwise write one sentence before exploring: "Explore <area> with
<resources> to discover <risks>." Areas come from what changed; risks from those classes
and the heuristics below. Keep the charter's scope; note other ideas for later.

## Scope of a run

Cover the gaps your brief names, each with a scenario or a pinned failure. Explore beyond
them only when the brief asks for exploration: open exploration on the cheapest tier is
too slow and too loose (L-52).

## Heuristics for corner cases

- **Boundaries**: zero, one, the limit, the limit plus one, very long, very large.
- **Input shape**: empty, spaces, tabs, unicode, leading dashes, quotes, repeats, odd order.
- **Time**: midnight, month and year ends, daylight-saving gaps, other time zones.
- **Environment**: read-only or missing folders, a damaged data file, a busy lock, a
  closed output pipe, a slow reader, parallel commands.
- **Sequences**: undo and redo, twice in a row, interrupted half-way.
- **Messages**: does every error say what happened and what to do, in the user's terms?
- **SFDPOT**, to choose what to vary for an area the brief names: structure (what the
  product is made of: its files and stored data), function (what it does: each command), data
  (what it handles: each kind of input and stored record the specs name), platform (what it depends on: the OS, the
  terminal, the time zone), operations (how it is used: scripts, pipes, many commands in a
  row), time (when: clocks, ordering, timeouts). Use it within the scope your brief sets
  (Scope of a run).

## Reproduce minimally

Before logging, shrink the repro to the fewest steps and the smallest input that still
shows the problem: drop half of the steps or the input, keep the half that still fails,
and halve again; when neither half fails alone, the problem needs parts of both, so drop
smaller pieces. Run the shrunk repro twice. For a repro that fails in only some runs, a
half counts as passing only after enough runs for the failure's rate (at 1 in 4, about
10), and the repro is logged with how often it failed in how many runs, written in its
repro (such as "fails 3 of 10 runs"), so whoever fixes it knows when a fix has worked.
Note what you did not check.

## Writing a defect

Use the project's defect format (map: QA format). One defect per root
behavior: title as the symptom, the exact repro, expected (quote the spec or docs),
actual (exact output and exit status), severity:

- **crash**: a traceback, data loss or corruption;
- **wrong**: a wrong result or a misleading message;
- **rough**: cosmetic or ergonomic.

A hypothesis about the cause is welcome, labelled as one. Add a scenario that shows the
defect, tagged as known.

## Reporting

Report what ran, what you verified, new defects, new scenarios, observations ranked by
impact, and what you could not cover and why. Map severities with `findings-format`.
