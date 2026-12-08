---
name: mutation-spot-check
description: How to prove a test can fail - propose a small deliberate bug and the test expected to catch it, then run it safely. Use when reviewing a change's tests (reviewers propose mutations), and when the Lead runs a mutation: one a reviewer proposed, or one that checks whether a test can fail (a doubtful test, or a test the red check accepts as passing).
---

# Mutation spot-check

A test that cannot fail protects nothing. A mutation is a small deliberate bug; if the
named test still passes, the test is weak.

## Proposing one (reviewers)

Give exactly: `path:line | the change | the test expected to fail`. Good mutations
change one thing a test claims to check:

- flip a comparison or a boundary (`>` to `>=`, 1000 to 1001);
- drop a branch, a filter or an error translation;
- swap the order of a check and the read it guards;
- return early or return a constant;
- change a constant the test's expectation was derived from.

Say what you predict (caught, or survives) and why.

## Running one (the Lead, or the mutation run it starts)

In a worktree, first make it equal to the main tree's working state, and check that each
named test passes there without a mutation (`change-lifecycle`, VERIFY, Mutations).

1. Save a copy of the file, then apply the change to it.
2. Delete compiled bytecode in every code folder of the project: source, tests and
   scripts (for Python, every `__pycache__`). A restore within the same second can otherwise reuse stale bytecode
   and give a false result.
3. Run only the named test, or the narrowest set that contains it.
4. Restore the file from the copy, and delete the bytecode again.
5. Confirm the file equals the saved copy; in a worktree, git still shows the change under
   review as changed, since it is uncommitted.

Script the loop when there are several mutations, so the restore always runs.

## Reading the result

- **Caught** (the named test fails for the reason given): the test is sound.
- **Survives**: a `test-weakness` finding is confirmed. Fix the test, not the mutation.
- **Caught by another test only**: acceptable, but note it.
- A mutation meant to show something is *not* a bug (a slow reader, a reordering that
  does not matter) should survive. Say that up front.
