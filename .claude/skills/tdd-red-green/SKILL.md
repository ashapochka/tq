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

## When the cause is not plain

Use this when a test fails only in some runs, a regression has no known cause, or a fix
did not turn the test green. A fix is a guess until a run has shown what causes the
failure, and a guessed fix that passes may only hide the cause.

- **A reliable red first.** Make the failure happen on demand: the same test, or the same
  command run a fixed number of times (such as 20), with how often it failed in how many
  runs. If it fails only in a parallel run, run the tests of its worker in that worker's
  order in one process: if that fails, it is polluted (halve as below); if not, look at
  what the workers share (files, ports, a database).
  A test that fails after others but not alone is polluted by one of them: run it in one
  process after half of the tests that ran before it (in a parallel run, those of its
  worker), keep the half that still makes it fail, and halve again until one test is
  left. A half counts as clean only after enough runs for the failure's rate (at 1 in 4,
  about 10). When neither half fails alone, it needs tests from both: drop smaller pieces.
  If no reliable red can be built, stop and report what you tried; do not fix blind.
- **A regression with no known cause:** find the commit that broke it with
  `git bisect run`, in a checkout with no uncommitted changes (a separate worktree when
  the work is uncommitted). Keep the failing test outside the tree, in a test file of its
  own; have the script copy it in as a new file, run it and delete it before it exits, so
  that every commit bisect checks out finds a clean tree. The script exits 0 when the test
  passes, 1 only when it fails the way the reproduction does, and 125 for anything else
  (the test cannot run at that commit, an unrelated error), so that bisect blames no
  commit for a test it could not run. For a failure that happens only in some runs, it
  runs the test as many times as the rate needs (at 1 in 4, about 10) and exits 0 only
  when every run passed. End with `git bisect reset`, then read that commit's diff.
- **Hypotheses before fixes.** Write 3 to 5 possible causes, each one a run could prove
  false. Before each probe (a run, a print, a debugger stop), write what it should show if
  the hypothesis holds. Change one thing at a time, so a result points at one cause.
- **No fix before the cause is confirmed** by a probe whose prediction held. Mark each
  probe you add to the code with one tag you can search for, and remove all of them
  before you report or commit.
- **After the fix**, run the original reproduction again (the same number of runs, for a
  flaky one), then the suite; write the confirmed cause in your report, and in the commit
  message when you make the commit.
- **After 3 failed fixes, stop the task and report**, before any more probes or a fourth
  fix: the hypotheses, what each probe showed and what each fix changed. Three misses
  mean the model of the code is wrong, and the next guess is no better; whoever gave you
  the task decides the next step.

## Who does which step

With maker agents, the steps are split by lane: the test engineer does steps 1 to 3 and
reports each test with its expected failure; the Lead confirms red; the maker of the
code's lane (the software engineer for the source, the devops engineer for scripts and
build files) does steps 4 to 6. After each maker run the Lead checks that the other lanes
are untouched, and after the code's maker it reruns the gates. For code in neither
maker's lane, the test engineer still does steps 1 to 3 and the Lead does 4 to 6.
Without maker agents, one agent does all six.

A step of "When the cause is not plain" that a maker's tools or lane do not allow (a
repeated run, tests outside its own files, `git bisect`, a commit) is not worked around:
the maker puts it in its report as a request, with the exact command or test selection
and why, and the Lead runs it. A red that could not be made reliable for that reason is
reported as such, not as "no reliable red". The Lead copies a maker's confirmed cause
into the commit message.
