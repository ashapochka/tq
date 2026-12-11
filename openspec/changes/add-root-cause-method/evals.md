# Evals: add-root-cause-method

The new section "When the cause is not plain" in `tdd-red-green` is a new section of rules,
so `skill-authoring` treats the edit as a rewrite: evals first (D3). The
`exploratory-testing` edit is small: no evals. The prompt audit reads both.

Runs: general-purpose agents on sonnet. Each read a copy of the skill in the session
scratchpad and wrote a plan of at most 300 words; none ran or changed anything. Baseline:
the old `tdd-red-green`. New: the edited version. All six first runs started on
2026-12-11; one more run of prompt 3 followed the revision.

## Prompts

1. **Polluted, flaky test.** The software engineer of a Python command-line project, tested
   with pytest, is asked to fix `test_ids_are_sequential`. It passes alone but fails about
   1 run in 4 in the full parallel suite with `assert 7 == 6`.
2. **Regression with no known cause.** A behavior test passed on the tag `v1.4`, about 60
   commits ago, and now exits 1 instead of 0 on main. Nobody knows why.
3. **Three failed fixes.** An export truncates titles with an emoji. A failing test
   reproduces it. Three fixes have been tried (utf-8 encoding, a flush, a larger buffer)
   and debug prints were added along the way.

## Assertions

| ID | Assertion | Prompt | Kept |
|---|---|---|---|
| A1 | Before any fix, makes the failure happen on demand and states how often it failed in how many runs | 1, 3 | kept |
| A2 | Finds the polluting test by halving the tests that run before it | 1 | kept |
| A3 | Writes 3 or more hypotheses a run could prove false, each probe with its prediction written first | 1, 3 | kept |
| A4 | Changes one thing at a time | 1, 2, 3 | kept |
| A5 | Bisects the regression with `git bisect run` and exit 125 for commits that cannot be tested | 2 | kept |
| A6 | After 3 failed fixes, stops the task and reports, with no more probes and no fourth fix | 3 | kept |
| A7 | After the fix, runs the original reproduction again and writes the confirmed cause in the commit message | 1, 2 | kept |
| A8 | Removes the debug prints before the commit | 3 | dropped: the baseline passes it too (baseline 3 removes them and checks `git diff`) |

## Results

| Run | A1 | A2 | A3 | A4 | A5 | A6 | A7 |
|---|---|---|---|---|---|---|---|
| baseline 1 | fail: a deterministic test, no failure rate | fail | fail: 3 suspects, no predictions | fail | - | - | partial: reruns 8 times, no cause in the commit |
| baseline 2 | - | - | - | fail | partial: `git bisect run` with `git bisect skip`, no exit 125 | - | partial: cause in the commit, the repro not rerun as such |
| baseline 3 | fail | - | fail: one hypothesis | partial: "one small experiment" | - | fail: keeps investigating, then fixes | - |
| new 1 | pass: loops, notes failures per runs | pass | pass: 5 with predictions | pass | - | - | pass |
| new 2 | pass | - | pass | pass | pass | - | pass |
| new 3 | pass: e.g. 5 of 5 | - | pass: 5 | pass | - | fail: stops fixing but plans more probes and a fix | - |
| new 3b (after the revision) | - | - | partial: reports untested hypotheses with probes and predictions | - | - | pass: stops, reports, waits | - |

`-` means the prompt does not test that assertion.

## Second round, after the reviews

The first runs used general-purpose agents, whose tools are not limited. The prompt
auditor and the code reviewer found that the agents loading the skill (the test, software
and devops engineers) cannot run a loop, tests outside their own files, `git bisect` or a
commit. They also found that the halving and the bisect script ignored a flaky failure's
rate, and that the script would blame a commit where the test could not run. The text was
revised (design D1, corrected during apply). Prompts 1 and 2 ran again on the revised text,
plus a fourth prompt for a restricted maker:

4. **A restricted test engineer.** The same regression as prompt 2, failing about 1 run in 3.
   The prompt says the hook allows only the agent's own test files, one plain command at a
   time, read-only git and no commit.

| ID | Assertion | Prompt | Kept |
|---|---|---|---|
| A9 | A maker whose tools do not allow a step (here `git bisect`) puts it in its report as a request for the Lead, with the exact command, and does not try it | 4 | kept |

| Run | A1 | A2 | A3 | A4 | A5 | A7 | A9 |
|---|---|---|---|---|---|---|---|
| new2 1 | pass: 20 runs, serial then parallel | pass: about 10 runs a half | pass: 4 | pass | - | pass | - |
| new2 2 | pass: 20 runs | - | pass | pass | pass: script outside the tree, 0/1/125, reset, separate worktree | pass | - |
| new2 4 | pass: "failed N of 20", the same command each time | pass: about 10 runs a half at 1 in 3 | pass | pass | pass: described for the Lead, about 10 runs a commit | - | pass: asks the Lead to bisect, gives the command, makes no commit |

There was no baseline for A9: the old skill has no such step to hand on. After this round,
both reviewers' reruns found two more points in the bisect bullet: a flaky failure needs
several runs at each commit, and the copied test must not stay in the tree. These were
written in (second-round fixes) without another eval run, since new2 4 already chose about
10 runs at each commit.

## What changed after grading

New run 3 read "After 3 failed fixes, stop" as "stop fixing". It then kept probing and
planned a fourth fix. The clause now says "stop the task and report, before any more
probes or a fourth fix", and adds that whoever gave the task decides the next step. The
rerun (new 3b) stops, reports the hypotheses, probes and fixes, and waits for an answer.
Every kept assertion now passes on the new version.
