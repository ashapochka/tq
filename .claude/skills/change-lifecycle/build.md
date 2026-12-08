# Change lifecycle: BUILD

Part of the `change-lifecycle` skill; read it at G1's "apply" or `/deliver`, and for a fast-lane or light-lane fix.
Its `SKILL.md` holds the flow, Rituals, Starting a change and the findings policy,
which hold here too.

Contents:

- Before the first group: the design is ready
- Steps 1 to 6, per task group: guard, red, green, a voided run, what a maker reports, loops
- After the last group: the whole diff and docs-sync

## 2. BUILD (`/deliver <change-name>` or "apply")

Three maker agents build, each in its own write lane, enforced by hooks (ADR-19,
ADR-31): the `test-engineer` writes only tests, the `software-engineer` only the source,
the `devops-engineer` only the scripts except the guard scripts and the build files
(map: tests, source, scripts, guard scripts, build files). You write no maker's lane; a mutation you apply and restore
(`mutation-spot-check`) is a check, not a write. You keep what no maker may write (docs,
configuration and settings, agent and skill files, the guard scripts) and build those
yourself with `tdd-red-green`; the test engineer still writes their tests. Do not stop to ask; stop only for an escalation.
At G1's "apply", note the time in UTC (`date -u +%Y-%m-%dT%H:%MZ`): G2's `report` task takes
it as `--g1`.
Do not narrow, drop or defer specified behavior to make a task fit; raise it (L-12).

**Before the first group, check that the design is ready** (L-16): for every task and
scenario in the groups, the design names the public functions with their signatures,
the exact output, error and help text, and the files. If it does not, fix the design
first; it is your lane.

Per task group, in order:

1. **Guard everything the next maker must not touch**: every file outside its own lane,
   including configuration, docs, the guard scripts (map: guard scripts) and, for the test
   and code lanes, the environment's start-up files. Use the lane fingerprint command
   (profile: Scripts) to save everything outside the maker's lane (it takes the lane's
   name: `test`, `code` or `ops`), with a new
   scratchpad folder for each maker run. After the run,
   its check lists the files the run changed, added or removed outside its lane. A maker may move and delete files in its own lane; its own lane is not guarded.
2. **Red.** Start the `test-engineer` with the change name, the task group (or the merged
   groups of one test-engineer run; then green, guarding and the loop count go per group),
   the paths of the proposal, delta specs, tasks and design, and the task group's
   `Tests:`, `Reuse:`, `Design:`, `Signatures:` and `Run:` lines (PROPOSE step 3; L-44).
   It returns test ids with the failure
   each expects. Then run the workflow tasks' `red` task (profile: Scripts; L-42): in one
   call it checks the run's fingerprint, runs those ids expecting each to fail, and saves
   the next maker's lane (step 1; `--lane ops` when the devops engineer makes the group
   green). Compare each failure line it prints with
   the stated reason: a test that passes, or fails for another reason, goes back with the
   output. Two kinds pass on the current code by design, named with `--passing`: a
   boundary guard, and a test that closes a coverage gap or fixes a weak test. For the
   second kind, red means it fails under a mutation of the line it covers, which you run
   (`mutation-spot-check`). Do not go on until every test is red for the right reason or
   accepted as one of these. When the red run stops the task before its save (its
   fingerprint check passed), save with the fingerprint command once the tests are settled;
   a failed fingerprint check is step 4.
3. **Green.** With the other lanes guarded (step 1), start the group's maker (the
   `software-engineer` for the source, the `devops-engineer` for scripts and build files)
   with the change name, the task group, the red test ids with their failures, the paths
   of the proposal, delta specs, design and tasks, and the task group's `Code:`, `Design:`
   and `Signatures:` lines; for the devops engineer, also the mode `build` and whether it
   may reinstall the product command: allow it only on a tree that passed the gates, or
   for an install diagnosis (ADR-31 rule 7). When it returns, for the ops lane
   first run `sha256sum -c --strict --quiet <fingerprint folder>/checks.sums` yourself and read
   `git diff -- <file>` for every file it lists before you trust what follows (ADR-31 rule
   5). Then run the `green` task (`--lane ops` for the devops engineer): it checks
   the fingerprint (for the ops lane it also lists changed environment start-up files: match
   each with a sync or dependency change the run reported, and restore or escalate the
   rest, ADR-31 rule 6), then runs the gate command with `--changed` (profile: Scripts),
   which runs every gate (profile: Gates), pytest only on the test sets the working tree's
   changes select, and prints one line each with exact counts (L-17; ADR-36); a coverage
   failure there that a plain gate run does not reproduce is not the maker's to chase
   (ADR-36, Consequences): run the plain gate command before briefing a fix. If the plain run passes, the
   group passes; when you gave `green` a `--save-test` folder, save the test lane yourself
   into that folder with the fingerprint command (`save test <folder>`), since the task
   stops before its save when a gate fails. With `--save-test` and every gate passing, the
   task saves the test lane for the next group's test engineer itself.
   With merged groups, a green run passes when its group's red tests pass and every gate
   passes except the other merged groups' red tests; the last group's `green` run must pass
   every gate with no exception (the full gate still runs at VERIFY).
4. **A changed fingerprint voids the run.** Run the fingerprint command's restore: it
   deletes what the run added outside its lane, brings back
   the snapshot and checks again. Then rerun the maker. Do not restore with
   `git checkout` or `git clean`: earlier task groups' work is uncommitted until CLOSE
   and would be lost.
5. **What a maker reports back.** You edit neither the test nor the code.
   - A `test-dispute`, or a red test the group's maker found not failing as stated,
     goes back to the test engineer when the test departs from its scenario (then step 2
     again), to the user when the scenario itself looks wrong, and back to the group's
     maker with your reason when the test matches its scenario.
   - A `spec-doubt` is triaged by the findings policy. While it is escalated, that
     scenario has no test and its task stays unticked.
   - Lines the group's maker reports as needing a test go to the test engineer (step
     2), then back to that maker. An edit it proposes outside its lane (a guard,
     settings or docs) is yours to make or to triage.
   - A rerun or follow-up goes to a fresh maker run with the brief and what went wrong.
     Resume a finished run only when it took fewer than about 20 tool calls: a resumed
     run re-reads its whole context on every call (L-44).
6. **Loops.** A gate loop is one maker run ending in your check (step 2 or 3). After two
   red loops on one task group, rerun that maker one step up, as far as the roster's
   "Raised by the Lead" column allows. Still red: escalate. Start a maker one step up
   from the first run when the task group is evidently complex and the roster allows it.

After the last group: review the whole diff once with `review-checklist`, and do the
docs and configuration the change needs (`docs-sync`). Read each maker report's
`Widened` line: name what a brief should have named in the next brief (L-44). Tick each task as its group
passes.

