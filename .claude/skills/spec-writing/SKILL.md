---
name: spec-writing
description: How to write a requirement and its scenarios so each becomes one test that can fail for the right reason. Use when proposing a change's delta specs and when reviewing them.
---

# Writing specs that can fail

Specs are the contract: every scenario becomes a test, written before the code (how
scenarios map to tests is in the profile's Test layers). A weak scenario becomes a weak test. Read the project's
spec-authoring rules (map: spec-authoring rules) first; this skill does not restate them.

## A requirement

- One behavior the user can observe, stated with SHALL: what is seen, not how it is built.
- No storage engine, class, function, library or file layout. If the code can change
  without the user noticing, it is not spec content.
- Words a test can decide. Not "quickly", "appropriate" or "as expected".
- One name per concept across all specs; reuse the existing terms.

## A scenario

- GIVEN a concrete state, WHEN one action, THEN observable outcomes.
- At least one **positive** outcome. A THEN that only says something is absent or
  unchanged passes before the feature exists; add what is printed, stored or returned.
- Cover the failure and the boundary a real user can hit: the limit, the limit plus one,
  empty, the first and the last.
- If the THEN depends on the environment (a pipe, a time zone, a size), the GIVEN must
  set that environment so the outcome is true on a real machine, not only in a test.
- Names are unique across the whole project: they are the traceability key.

## A modified requirement

It replaces the whole block and must keep every existing scenario under the same name;
add new scenarios beside them.

## Checklist before review

- Every requirement has a scenario that fails before the code exists.
- No two requirements define the same behavior; check the neighbouring specs.
- Each capability does one job; split one that does several.
- The Purpose still describes what the spec contains.

## Reviewing specs

When your brief gives a list of findings the user declined, do not report a finding with
the same spec, requirement (or whole spec) and category as one of its entries. List each
entry you skipped in one line under a `Known and accepted` heading after the findings
(L-36).
