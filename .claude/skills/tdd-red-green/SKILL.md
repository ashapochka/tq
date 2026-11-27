---
name: tdd-red-green
description: The test-first loop - write the test, see it fail for the right reason, write the smallest code that passes, then tidy under green. Use for every behavior change and defect fix.
---

# Red, green, tidy

1. **Pick the next behavior** from the task list: one scenario or one unit rule.
2. **Write the test first**, at the layer the project's testing rules name for it
   (profile: Test layers). A defect fix starts with a test that reproduces the defect.
3. **Run it and read the failure.** It must fail for the reason the behavior is missing:
   an import error for a module that does not exist yet, a wrong value, a missing
   message. A failure for another reason (a typo, a broken fixture) is not red; fix the
   test first.
4. **Write the smallest code that makes it pass.** No feature the test does not need.
5. **Run the test, then the whole suite and the gates** (profile: Gates).
6. **Tidy under green**: names, duplication, docstrings, size limits. Rerun.

## Rules

- Never edit a scenario or a feature file to make a test pass. If the contract looks
  wrong, stop and raise it.
- An assertion must be able to fail: no `or True`, no expectation computed from the
  constant under test, no patch of a name the code does not look up.
- A test that passes before the code exists is acceptable only as a boundary guard,
  such as "exactly the limit is accepted"; say so in the report.
- Check a doubtful test with a mutation (`mutation-spot-check`).
- Report test results with exact counts; skipped or deselected tests are not passes.
