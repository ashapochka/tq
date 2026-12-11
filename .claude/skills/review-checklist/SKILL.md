---
name: review-checklist
description: What to check when reviewing a code diff - correctness, error paths, drift from the contract, weak tests, readability, rules and security. Use when reviewing a change before acceptance.
---

# Code review checklist

Read what your agent definition names as the contract and the rules (for the Lead: the
change's proposal, tasks and delta specs (map: changes in progress), and the conventions (map: conventions)), then the
diff in full, then further only as `diff-first-reading` says. Form your own view; nobody's opinion of the code is an input.

## Correctness

- For each changed function: which inputs and states does it get? Try the empty, the
  single, the limit, the limit plus one, the very large, and repeats.
- Does the order of operations matter (check before read, write before print)?
- Is anything shared between calls that should not be?

## Error paths

- Every failure the code can meet: is it handled, reported once, in the user's terms?
- Is a lower layer's exception type leaking upward?
- Does a failure leave state half-changed?
- Does a catch-all turn a real bug into a vague message?

## Contract

- Does the code do anything no scenario says? Is any scenario's behavior missing?
- Is each scenario true on a real machine, or only under the test's set-up?

## Tests

- Can each new assertion fail? Propose a mutation where in doubt (`mutation-spot-check`).
- Does an assertion on a message or a reason tell its case apart from the cases next to it?
  A check that finds only a word every case shares passes for the wrong reason as well;
  pin the part that differs.
- Does a test patch a name the code does not actually look up?
- Is an expectation derived from the very constant under test?
- Are boundaries and failure cases covered at the right layer?

## Readability

The human reviewer is described in the profile (Product, reviewer). Flag clever code, unclear
names, comments that say what instead of why, and functions doing two jobs.

## Rules and security

- Quote any project rule the diff breaks that no test checks.
- A lint or type-check suppression without a written reason (L-11).
- Untrusted input reaching paths, shell, SQL or the terminal unchecked.

## Docs

- Did the change update what it should (`docs-sync`)?

Report with `findings-format`.
