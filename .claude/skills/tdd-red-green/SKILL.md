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
- Do not narrow, drop or defer specified behavior to make a task fit; raise it (L-12).
- A test is hermetic: it pins every input from its environment that the code reads, such
  as the time zone, the data and configuration folders and the clock, so it passes on any
  machine; the project's testing rules name them (L-10).
- A test goes through the code's public interface (a module's public functions, a
  command's `main`) and never replaces the code's own internals: it patches or fakes only
  what lies outside the unit under test (the clock, the environment, a subprocess, the
  network, a file location). Where the code looks up such an outside input through a
  function of its own, patching that lookup is allowed; patching a function that computes
  the result checks the patch, not the code.
- No lint or type-check suppression without a written reason (L-11).
- An assertion must be able to fail: no `or True`, no expectation computed from the
  constant under test, no patch of a name the code does not look up.
- A test that passes before the code exists is acceptable only as a boundary guard,
  such as "exactly the limit is accepted", or as a test that closes a coverage gap or
  fixes a weak test, shown red by a mutation of the line it covers; say so in the report.
- Check a doubtful test with a mutation (`mutation-spot-check`).
- Report test results with exact counts; skipped or deselected tests are not passes.

## Who does which step

With maker agents, the steps are split by lane: the test engineer does steps 1 to 3 and
reports each test with its expected failure; the Lead confirms red; the maker of the
code's lane (the software engineer for the source, the devops engineer for scripts and
build files) does steps 4 to 6. After each maker run the Lead checks that the other lanes
are untouched, and after the code's maker it reruns the gates. For code in neither
maker's lane, the test engineer still does steps 1 to 3 and the Lead does 4 to 6.
Without maker agents, one agent does all six.
