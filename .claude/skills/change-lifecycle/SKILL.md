---
name: change-lifecycle
description: The agent team's procedure for moving a change from intent to acceptance with two user gates (G1 approve the proposal, G2 accept the result), the findings policy, the acceptance report, cost harvesting, and the rituals between changes (the work plan, the backlog grooming, the retro). Use when proposing, applying (/deliver), accepting or closing an OpenSpec change, when the user answers "accept" to an acceptance report, and when a ritual is due or the user asks for a grooming.
---

# Change lifecycle

The Lead (the main session) runs every change through these phases. The user is asked in
the PROPOSE interview (step 2, L-26), at two gates, G1 and G2, to approve the plan at a
grooming (section 7), and for escalations.
At any other time, do not ask: decide by this procedure and report. Roles, tiers and the standing authorizations are in
`docs/team/roster.md`; the reasons are in the decision log (map: decisions).

The project profile, `docs/team/profile.md`, names the product, its gates and scripts; the map,
`STRUCTURE.md`, says where things live; read both at the start of every change.

```
INTAKE/PROPOSE --> [G1 approve] --> BUILD --> VERIFY --> [G2 accept] --> CLOSE --> (rituals when due)
```

## Rituals

Recurring work that belongs to no single change (L-33). After every CLOSE, check which
are due and run them before the next INTAKE, in this table's order.

| Ritual | When it is due | Procedure |
|---|---|---|
| Keep the work plan | At every INTAKE (take the `next` change, set it `in progress`), at every CLOSE, and at the end of every grooming | INTAKE step 1; CLOSE step 5; section 7, step 6; the plan's "How the plan is kept" (map: work plan) |
| Retro | When 8 or more archived changes are not listed in the retros-covered record (map: retros covered) (the user's choice, 2026-11-29; it was 4) | Section 6 (LEARN): the `team-retro` skill |
| Whole-spec review | When `/spec-review`'s "archives since the last review" reaches 8, or before modifying a large spec | The spec-review command |
| Groom the backlog | Right after every retro; when the plan has no `planned` change left; when 3 or more items wait under the plan's "Not yet placed"; or when the user asks | Section 7 (GROOM) |

**Fast lane:** a defect fix under an existing spec (no scenario changes) skips PROPOSE
and G1: the
test engineer writes a test that reproduces the defect, the maker of the fix's lane fixes
it (the BUILD loop below), then VERIFY and G2.

**Light lane:** a small tooling fix (scripts, hooks, the team's tools; no product behavior and
no spec) placed in the plan's light-lane wave skips PROPOSE, G1, QA and the cost harvest:
the test engineer writes the failing test, the fix is made in its lane (the devops
engineer for scripts and build files, the software engineer for the source, or the Lead
for the guard scripts) with BUILD steps 1, 3 and 4 for a maker's run (for the devops
engineer, `--lane ops` and the `checks.sums` check of step 3), the gate command passes with
no options (the full gate, ADR-36; step 3's `--changed` run does not count), one
`code-reviewer` run reviews the diff, its findings are fixed by the findings policy, and the
Lead commits it, moves its backlog item to Done with the commit and marks the plan row
done; when that row was the last of its wave not done, the Lead also tidies the plan and
the backlog as CLOSE step 5's last sentence says (L-67). It needs no acceptance report; the commit message lists the fix, the gates, the
review's findings and each reinstall of the product command with its reason (ADR-31
rule 7), or "Reinstalls: none" (the user's choice, 2026-11-29, L-46).

## Starting a change

- Start each change in a fresh Lead session: in a long one, every call re-reads what earlier
  changes left in the context (lessons record, L-01). G2's `report --run` prints the
  session's first-call context; above about 50,000 tokens, look at what the session loads
  before any work and report it at G2. Do not change settings, hooks or permissions unless
  the user asks (L-02).
- Edit files with the file tools, not shell heredocs: a guard may ask the user about a
  command it cannot read, and every question makes the team wait (L-20).
- A project that has not adopted the team yet, or one that re-copies its core, starts with
  `team-adoption`, not with a change.
- Write or edit a skill, an agent or a command file with `skill-authoring`; a new or
  rewritten one is tested evals first, as that skill says, and its `evals.md` sits in the
  change's folder.
- When the user corrects how the team works, at a gate or anywhere, record it in the
  lessons record (`docs/team/lessons.md`) in the same turn, or, while a run guards the
  file (a maker run; a QA pass between `qa-start` and `qa-end`), right after that run's
  check (its fingerprint check, or `qa-end`), since an edit would void it; CLOSE catches
  any left (ADR-20). Write its rule into the skill that loads when that work starts, or
  give the entry its `outside skills` reason (ADR-30). A skill edited before VERIFY's
  prompt audit is in that audit's paths; one edited later (at G2's answer, at CLOSE, at a
  grooming or the retro) has its diff checked by the `prompt-auditor` before the commit,
  and what it finds is fixed (ADR-30 rule 4).
- An acceptance is the request to commit and push (L-57, L-64): when the user accepts what
  they were asked to decide (G2's "accept", a grooming plan, a review's decisions), commit
  it in the same turn, then push the branch to its remote (`git push`; a repository with
  no remote skips the push); G1's "apply" starts the build and commits and pushes nothing.
- A backlog or plan edit the user asks for is the request to commit and push it (L-65): when
  you add or change a backlog item or the work plan (map: backlog, work plan) at the user's
  request, a postponed point included (not a grooming's edits: its step 6 commits them on
  "approve"), run the tests the map names as checking them (their `Checked by` tests), then
  commit the backlog and the work plan alone in the same turn and push as above. While a
  run guards them (a maker run; a QA pass between `qa-start` and `qa-end`), make the edit
  and its commit right after that run's check (its fingerprint check, or `qa-end`), since
  an edit would void it. Any other push waits for its own request.
- Notices (ADR-29, L-58): tell the user when the team needs them, and watch the work they
  leave to it. Before you stop for the user (the PROPOSE interview's first question, the
  G1 brief, the G2 report, a grooming's plan brief, an escalation, a request to start the
  next change in a new session), send a notice with the notifier (profile: Scripts): a
  title `<what>: <change-name>`, such as `G2: <change-name>` (outside a change,
  `<what>: adhoc`, such as `Grooming: adhoc`), and a brief of at most 5 lines, what you
  need and your recommendation. Sending also stops the watchdog. When a request of the
  user's starts work that runs without them (a go-ahead: G1's "apply", G2's "accept", a
  grooming's "approve", an answer to an escalation; "start next" or its like; a fix to
  make; any task that starts an agent, a gate run or a QA pass, or that you expect to take
  more than about 5 minutes), start the watchdog (profile: Scripts) as a background
  command before the first step, and end that work with a notice whether it finished,
  waits at a gate or is blocked. A project whose profile gives `channel: none` under
  Notices skips the watchdog and the notices, and G2 says so. A notifier that is not set
  up, or a notice that fails, is reported in one line and the work goes on; list each
  failed notice in G2 under Findings as a minor process finding, and add there one line:
  the watchdog ran for every unattended stretch, or which stretches it missed (each missed
  one a minor process finding).

## Starting agents

- Name every run `[<change-name>] <role>` in the Agent tool's description; `[adhoc] <role>`
  outside a change. The cost ledger attributes runs by this prefix.
- Use the agent's default model and effort (its frontmatter, equal to the roster). Raise per
  spawn only as the roster's "Raised by the Lead" column says, effort before model.
- Give an agent the inputs its command or this skill names, never your opinion of the work: a reviewer
  handed a conclusion tends to confirm it. A decision draft's brief also gives a reading
  list (the files the question names, the decisions it extends, the quality drivers and
  the risk register) and says to read further only where those cite (L-08).
- Name in each brief the areas that matter to the run and those that do not, as
  `Relevant: …` and `Not relevant: …` lines with folders from the map (`STRUCTURE.md`); for a
  test-writing agent, name the feature file and step module of each capability it
  touches (L-31).
- An agent defined or edited during this session may not be loaded yet: a new one may be
  missing from the agent types you can start, and an edited one may still run its old
  text (L-37). For such an agent whose frontmatter has no hooks, start a general-purpose
  stand-in on the agent's tier, told to read and follow the agent's file and each skill
  on its `skills:` line (`.claude/skills/<name>/SKILL.md`), to use only the tools its
  `tools:` line lists (where a listed search tool is missing, read-only shell commands
  that do the same search: `ls`, `grep`, `find`, `sed -n`), and to keep to its write lane;
  say so in G2. An agent with hooks (a maker, the QA engineer) has no stand-in. An edited
  one runs by its name as loaded, and G2 says that its edit takes effect from the next
  session. A new one that cannot be started yet: when the change needs its run, stop at
  that phase and tell the user that the change resumes in a new session.
- Delegate the reading, measuring and drafting; you judge (L-61). Each of your calls re-reads
  your whole context on your tier (roster: Tiers), about ten times a sonnet agent's call at
  R-08's figures. Hand to the `drafter` (sonnet / medium; its lane is the draft
  files (map: draft files), ADR-34): any gathering of figures from the records, reports or transcripts, any
  reading across more than about three files to answer a question, and the first draft of
  a record whose content you name (a change's proposal, delta specs, design and tasks, a
  retro-log entry, an acceptance report's sections, backlog and plan entries). Its brief
  names what to return (a table, the figures) for a gathering or a reading, never your
  expected answer; for a draft, it gives the content you decided and the file to write;
  for a delta spec, the list of requirement and scenario names. The `drafter` writes its
  drafts in place, in its lane, and writes `TODO(lead): <question>` where the brief leaves
  a gap. Before each drafter run take a snapshot of the whole working tree (profile:
  Scripts, review diff: `full HEAD <scratch>/pre.diff <scratch>/before.snap
  --with-changes`); do not edit the draft lane while it runs; after it, read the diff
  since the snapshot (`since <scratch>/before.snap <scratch>/after.diff --with-changes`),
  change folders included, and edit from there. For a delta spec, check that its
  requirement and scenario names equal the brief's list. A draft for a file outside its
  lane (lessons, skills, ADRs, the roster) comes in its final report as text. You keep
  the judgments: triage, tiers, lessons, estimates, what the user is asked, and every
  edit outside the lane, made from its report after you read it. Run the commands that
  write records (a harvest, the retro's suite times and notebook runner) yourself, before
  its run; the ritual that ran them commits them (CLOSE step 6, or `team-retro` step 6).
- Work in parallel with the agents and never idle while they or a long run (a gate, a QA
  pass) work (L-54): start independent runs together, and in a wait, read freely but change
  no file the running work guards: during a maker run, any file outside its lane (BUILD
  step 1, from its save to its check); during a QA pass, any file outside the QA folder (map: QA folder), untracked
  ones included (`/qa`, from `qa-start` to `qa-end`; a cost report's harvest writes the
  ledger, so it waits too); during a gate run, any project file (the gates read them). A `drafter` run never
  overlaps a maker run (makers run the gates inside their runs), a gate run or workflow
  step, or a QA pass; it may overlap a read-only checker run whose brief reads none of the
  files the drafter writes.
  Scratchpad drafts are always free: write the next step's briefs, and start a general-purpose agent on sonnet / medium that writes only to the session
  scratchpad (a work record as `work-record` describes); the `drafter` cannot do this, since it
  never overlaps these runs and cannot run the product, to explore the next planned change (its specs,
  code and probes on a throwaway data directory made inside the scratchpad,
  as the profile's Running safely section says, with the temporary folder inside the
  scratchpad) and research backlog items for the next
  grooming (scope, estimate, dependencies between items and where each change's boundary
  lies); you sketch the plan and decisions from what they return. Use a
  draft when that step comes. A draft for a step in a later session (the next change starts
  in a fresh one) does not survive in the session scratchpad: carry its scope, estimate
  and dependencies into the work plan's row for that change or item at CLOSE step 5.
- Time-box every run (L-40). Start each agent in the background (the Agent tool's
  background option) and, in the same message, a timer: a background shell command
  `sleep <seconds>`, whose end wakes you while the agent still runs; stop the timer as soon
  as its run reports (L-55). While agents, a gate run or a QA pass work, tell the user
  their status about every 3 minutes (what runs, for how long, what comes next): beside the
  time boxes keep one status timer (`sleep 180` in the background) for all the work in
  flight, start the next one after each status line, and stop it when the last run ends
  (L-56). The time box is
  about twice the role's usual run, as the KPI record's time-box table lists it per role
  (map: KPI record), a role it does not list taking its `other` row; the figures were set at
  retros R-04 to R-06, and a later retro changes them in that table. When
  the timer ends and the run has not reported, find the reason before waiting longer: a
  command it left running (`ps -ef` for the product command (profile: Product), a gate's
  tool (profile: Gates), or a `sleep` that is not one of your timers, which are the
  background shell tasks your own tool results name, and how long each has run), a
  permission question waiting for the user, or a test that waits out a real timeout. Fix
  what you can: stop the hung process, tell the user about a waiting question, or stop the
  run (TaskStop) and start it again with a brief that avoids the cause (for a maker: check
  the stopped run's fingerprint first, restore if it changed (BUILD step 4), and save a new
  one before the rerun). When the cause of an overrun or of a gate that fails for no code
  reason is not plain after this look, call the `devops-engineer` in with the mode `on
  call`, the change name (or `adhoc`), the symptom, what runs and since when, and what you
  found; say whether it may run a sync (and so the gate command, which starts with one),
  and whether it may reinstall the product command: allow that only on a tree that passed
  the gates, or for an install diagnosis (ADR-31 rule 7). Save the ops lane's fingerprint
  in a new scratchpad folder before the run, once no other maker run is in flight (stop
  it first, check its fingerprint and restore if it changed, BUILD step 4). After it, run
  `sha256sum -c --strict --quiet <folder>/checks.sums`, read `git diff -- <file>` for each
  file it lists, then run the fingerprint command's `check ops <folder>` (not `green`: the
  gates may be what hung): match each changed start-up file with a sync the run reported
  (ADR-31 rule 6); a changed fingerprint voids the run (BUILD step 4). Then start a new timer. Do not read the
  run's transcript file to find out. List every overrun with its cause in G2 under Findings, as a minor process
  finding.
- Tell every agent which backlog items its run serves (`Backlog items this run serves: B-nn`,
  IDs only, separated by commas, with no trailing full stop).
  Take them from the proposal's Impact "Backlog" line: the items the change completes, not
  those it only relates to. For a maker, use the task group's items when the task list
  assigns items per group. In the fast lane, use the item the defect is deferred to, if
  any; outside a change, `none`. The agent copies them into the work record that ends its
  report (`work-record`); harvest collects the records. An agent outside the roster (for
  example such a stand-in) does not load the skill: tell it to end
  with a work record as `.claude/skills/work-record/SKILL.md` describes.

## 1. INTAKE and PROPOSE

1. Restate the intent in one sentence. Unless the user names other work, the change is the
   one the work plan (map: work plan) marks `next`; set it `in progress`. Check the backlog (map: backlog) for items whose trigger matches,
   the accepted ADRs it could contradict, and the lessons record.
   Read in full only the files the change will edit. For a wider question (where a name
   is used, how a module works), delegate the reading (Starting agents, L-61) and keep the
   agent's conclusion, not the files: what you read stays in your context for every later call (L-18).
2. **Consult the expert, then interview the user.** A product change is one that changes
   what the product does: a feature or a defect fix; a refactoring or a tooling change skips
   the expert. A fast-lane fix is a product change too, but it skips PROPOSE, so it meets the
   expert only at VERIFY's Demo. For a product change, start the `subject-matter-expert` in mode
   `consult` with the intent and each backlog item's ID, title and why, whether or not an
   interview follows, and read its answer before you decide whether to interview: how other
   products solve it and its pitfalls shape the questions and the proposal, and may show
   that a question is needed. Offer its recommendation to the user as an option with its
   reason; it decides nothing.
   Interview the user when the intent, the scope or a trade-off really needs
   clarifying: what the user wants is not in the code, the docs or the lessons record, and
   a wrong guess would change the proposal. Ask in short rounds (the question tool, two to
   four questions a round, each with your recommendation first), and let each round's
   answers shape the next, until the proposal can be written without guessing (L-26). Do
   not ask what the repository, an accepted decision or a sensible default already
   answers. Record the answers in the design ("Interview"); everything else is an
   assumption recorded in the proposal.
   When the user leaves several changes to an unattended run, ask every one of those
   changes' questions in this first interview, since no later answer will come (L-53).
   Before that interview, probe the product on a throwaway data directory (profile:
   Running safely) for each question its behavior can answer, and ask only what it does
   not answer (L-62).
3. Write the proposal, delta specs, design and tasks (the `openspec-propose` workflow),
   writing scenarios as `spec-writing` describes. The `drafter` drafts them (Starting
   agents, L-61) from your decisions: the intent, the interview answers, each requirement
   and scenario name with what it checks, the design decisions, and the task groups. Create the change folder with its
   `.openspec.yaml` before its run, and have its brief point it to this step's rules for the
   design and the tasks (the rest of this step). Read
   the diff since your snapshot and fix it; the estimate, the risks and the G1 brief stay
   yours. The design gives every new public
   function its signature and every new output, error and help text its exact wording,
   labels and order (L-16). Group tasks by who makes them green (software engineer,
   devops engineer or Lead; a group's `Code:` lies in one maker's lane: split a group that
   needs two); merge small groups with the same implementer whose tests need none of each
   other's code. Number the groups 1, 2, 3 and the tasks 1.1, 1.2: plain numbers joined
   by dots, which the work records read (L-25). Each task group lists, as lines the BUILD briefs copy: `Tests:` its test
   files; `Reuse:` the helper and step modules and fixtures its tests reuse; `Design:` its
   design sections; `Signatures:` each public name its tests call, with its signature;
   `Run:` the test command for those files, with `-q --tb=line -rf`; and, for the software engineer or the devops
   engineer, `Code:` the files it changes. A test-engineer run holds about 8 test
   files at most, whether one group or merged ones: split a larger group, and split a
   mechanical migration (the same edit across many files) into one run per test layer
   (L-44). One test-engineer run may serve several groups.
4. Estimate the change with `effort-estimation` and rate its risks with
   `risk-assessment`: put both in the design (`## Estimate`, `## Risks`), write the
   estimate into the change's row of the work plan (L-39), and add each risk that
   outlives the change to the risk register (map: risk register).
5. Run `/spec-review <change-name>` if there are delta specs; for a product change
   (step 2), start the `subject-matter-expert` in mode `spec` with the delta specs' paths beside it. Triage
   both reports by the findings policy and fix what is in scope; a new feature the expert
   proposes goes to the backlog.
6. If the change makes a decision that outlives it, run `/architect decide <question>`.
7. End with the **G1 brief**, and stop:

```
## G1: <change-name>
What changes for you: <2-4 plain sentences about behavior, no code>
Scenarios: <one line each>
Open questions: <each with "I recommend ... because ...">
Decision records: <each ADR this change drafts, with its title, or "None">
Size: small | medium | large      Estimate: $<low>-<high>, <low>-<high> min from G1 to G2
Risks: <RK-nn or "this change">, <likelihood>/<impact>, <one line> each; or "None above low"
Escalated findings so far: <none | list>
Reply "apply" to approve, or say what to change.
```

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

## 3. VERIFY

Run these, in parallel where they do not depend on each other:

- **Code review.** Run the `verify` task (profile: Scripts, workflow tasks) with `<base>`
  and a folder in the session scratchpad (the task creates it): in one call it runs the full
  gate command (the backstop for the narrowed runs of BUILD, ADR-36) and, when it passes,
  writes the full diff and its snapshot there with the review-diff command and runs the
  architecture candidates script. A gate that fails here goes to the maker of its lane
  (BUILD step 5), then run the `verify` task again; start no reviewer and no QA pass until
  it passes.
  `<base>` is the commit before the change's first commit, or `HEAD` if it has none. Start
  the `code-reviewer` agent with the change name, base, diff path, the paths of the change's
  proposal, delta specs and tasks, the design's path marked "sections by citation only",
  and whether an architecture review runs (the `verify` task listed a `TRIGGER` or not)
  (B-90). Every reviewer reads diff-first (`diff-first-reading`,
  L-14).
- **Architecture.** If the `verify` task listed a TRIGGER, run `/architect review
  <change-name>`.
- **Demo.** For a product change (section 1, step 2): once the `verify` task passes,
  record the demo that G2's Demo section shows, on a throwaway data directory (profile:
  Running safely), as a transcript in the session scratchpad: each command with its output
  and exit status, and the date and time it ran. Start the `subject-matter-expert` in mode
  `demo` with the transcript's path. Its findings are triaged with the others; a new
  feature it proposes is classed backlog. When a later fix changes what the transcript
  shows, record it again before G2; the expert reruns only when its own finding changed
  code.
- **QA.** `/qa <change-name>`.
- **UX.** When the diff touches the user-visible text paths (map: user-visible text), start the
  `ux-reviewer` with the change name, the diff file written for the code review, and the
  paths of the change's proposal, delta specs and tasks.
  When the change adds or changes what a notebook shows (a cell of a notebook in the
  notebooks path (map: notebooks), a chart helper, or a function whose output a cell
  shows), start a second `ux-reviewer` run on the notebook as a reader sees it rendered,
  as the notebooks' README opens it: run the notebook runner (profile: Scripts) with
  `--out` a scratchpad folder, and give the reviewer that file's path, the sections to
  judge and the limits the notebook decision sets for its cells (the notebooks' README
  names it), and ask for the exact presentation, consistent with the other sections
  (L-60). Text printed raw where the reader expects a table or a
  chart is a finding.
- **Prompt audit.** When the change edits agent, skill or command files, or the team
  records agents read as instructions (roster, profile, lessons record), or the project
  instructions, conventions and workflow configuration (map: project instructions, conventions):
  start the `prompt-auditor` with the change name, the diff of those files (written with
  the review-diff command's `full`, those paths after `--`, and a snapshot file of its own
  in the scratchpad), their paths, the path of the change's design, the path of the
  change's `evals.md` when it has one, and the tests that check the formats those files
  describe.
- **Calibration.** When the change edits the spec reviewer's agent file, a skill it names,
  or the spec-review command, run `/spec-review calibrate` after the prompt audit's fixes
  are made (L-35). When the agent file was edited during this session, its two runs are
  stand-ins (Starting agents). Hold the prompt audit's rerun until the calibration has a
  Result, so that a fix after a failed calibration joins that rerun (its diff since the
  snapshot) before the second calibration. A later fix to the spec reviewer's files or the
  calibration key recalibrates only when it changes what the spec reviewer is told or
  reads; that run counts as the second calibration.
- **Mutations.** Run each mutation the code reviewer proposed, as `mutation-spot-check`
  describes. A surviving mutation is a `test-weakness` finding confirmed.

Then triage every finding from every agent by the **findings policy**, fix the auto-fix
ones, rerun the gates (the `fixes` task below does, when a fix changed code), and rerun only the reviewer whose finding changed code, once. Every
rerun reviewer, the prompt audit included, gets the review-diff command's diff since the
snapshot (the prompt audit: `since` that snapshot, with the same paths) and the list of
findings fixed, not the whole diff again (L-15), and is told to read no other diff file
(B-90). As you triage QA's report, give each new
open defect one field: `fixing: <change-name>` when this change fixes it, or while it waits
for the user under "Decisions for you"; `deferred: B-nn` when it is classed backlog, naming
a new backlog item that mentions the defect's ID. A dismissed defect becomes `wontfix` with
a `reason`. The defect log's check refuses an open defect with neither field, and an open
crash defect with only `fixing` still blocks archive. Give every new defect its `escaped`
field too, as the QA format says (map: QA format): the archived change whose G2 it got past,
or `none`; the KPIs count the escapes from it. The code reviewer's
rerun is told again whether an architecture review runs. When a fix changed code, run the `fixes`
task with the code review's snapshot and `--since <base>`: in one call it runs the gates, the
QA runner's pack (every scenario outside the slow set, and the slow set when the change selects
it; ADR-28) and its defect check, and writes the diff since that snapshot for the
code reviewer's rerun (the prompt audit's rerun still gets the review-diff command's `since` with
its own snapshot and paths). A failing QA pass shows `FAIL` but does not stop the task, so the
defect check and the diff still come. Report the QA results in G2: QA's run came before
the fixes (L-34). A second round of
new findings is triaged the same way, but only its minor findings are fixed before G2 (L-38),
with no third review: prove each test fix by the mutation its finding proposes, or one you
write. Its blocker and major findings are not fixed; they go under "Decisions for you" as
they are.

### Findings format

Every reviewer reports in `findings-format`. The Lead records each finding in
`acceptance.md` with its source agent and the class below.

### Findings policy (the class is the Lead's call)

| Class | When | Action |
|---|---|---|
| auto-fix | Mechanical, reversible, inside the change's scope: a weak test, an unhandled error the spec already covers, a rule violation, readability | Fix it by lane: a test or behavior fix goes to the test engineer, then the maker of the code's lane; a pure code fix to the maker of its lane (the software engineer for the source, the devops engineer for scripts and build files); docs, configuration other than the build files, and the guard scripts you fix yourself. Rerun the gates, list it in G2 |
| backlog | Real but outside the scope: another module or a later stage (a minor nice-to-have is fixed: see below) | Add a backlog item with a trigger and an estimate (`effort-estimation`), list its ID in G2 |
| escalate | Needs a scenario or spec changed, contradicts an ADR or the user's stated intent, is irreversible or outward-facing, or the agents disagree on something that matters. Always: deferring a crash defect, and dismissing a finding rated blocker or major | Do not act; put it under "Decisions for you" with a recommendation |

Dismissed findings (wrong on inspection, rated minor) are listed in G2 with a one-line reason.

**Minor findings are fixed before G2, in every round (L-38).** Treat a minor finding as
auto-fix, even when it is a nice-to-have, unless it is dismissed (wrong on inspection). It
goes to the backlog only when its fix belongs to another module or a later change. It goes
to the user only when the escalate row applies to it, when there is a serious doubt whether
or how to fix it, or when it turns out to be major or worse. G2 lists what was fixed and
asks only about the minor findings sent to the user this way.

## 4. G2: the acceptance report

Write `acceptance.md` in the change's folder (map: changes in progress); it is archived with
the change and feeds the retro. Show it, and stop. Save to the session scratchpad the gate command's
log, the `report` task's output, the reviewers' reports and your triage list. The
`drafter` drafts from them the sections Gates, Reviews, Findings, Maker edits to watched paths and Team cost (its brief gives the design's estimate
ranges and your cause for each KPI not met); you write Outcome, Demo, Decisions for you and Tier changes, and
check the rest against the saved outputs:

```
# Acceptance: <change-name>

## Outcome
<what the user can now do, plain words>

## Demo
<a short transcript, run against a throwaway data directory, never the real one; for a
product change, VERIFY's Demo transcript, recorded again after any fix that changed it>

## Gates
<the gate command's lines, with exact counts>

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
<for the solution architect, put the mode and the number of runs in the Agent cell, such as
`solution-architect review (2 runs)`>

## Findings
<the findings format, one line each; dismissed ones with a reason; then one line on the
watchdog and the failed notices (Starting a change, Notices); then each reinstall of the
product command a devops run made, with its reason (ADR-31 rule 7), or "Reinstalls: none">

## Maker edits to watched paths
<the `report` task's two watched-paths steps (map: watched at G2): changed files
(`git diff --stat <base>`) and new ones (listed as new), or "None".
The lanes make every edit there a maker's: list each, so a loosened gate test or a changed
lifecycle tool is seen>

## Decisions for you
<each with "I recommend ... because ...", or "None". Every `proposed` ADR of this change is
listed here: "accept" accepts it. Every register entry a review or audit of this change
proposed is listed here as its RK draft, and every proposed change to an existing entry
(status, rating, mitigation) as a one-line diff: "accept" applies them>

## Team cost
<the `report` task (profile: Scripts, workflow tasks) with the change name, `<base>` and
`--g1 <the G1 time>` (left out in the fast lane, which has no G1, or when the time was lost
with an earlier session: the KPIs then take the change's first test-engineer run as G1) runs, in one call, the agent costs script's `harvest`, `report --change
<change-name>`, `report --run` for this session (the Lead: a session total, not a per-change
figure; the newest session transcript unless `--session` names one), `kpis` for the change and
`work --change <change-name>`: show its tables, then its `change KPIs` lines as printed (the
targets are in the KPI record (map: KPI record)); a KPI not met gets one line with its cause>
<from `work --change`: each agent's runs, tasks, findings and files per backlog item;
if its footer counts runs without a record, name each run (agent, missing or malformed) under
Findings as a minor process finding; a run you started without the work-record instruction is
your finding, not the agent's>
<then the estimate against the actuals, as `effort-estimation` says: size, cost and time, each
inside or outside its range; a fast-lane fix has no estimate and says so>

## Tier changes
<any made since the last report, with the rule that allowed it, or "None">

Reply "accept", or say what to change.
```

## 5. CLOSE (on "accept")

"Accept" counts only as the answer to an acceptance report that was shown. Then, without
a further request:

1. Set every `proposed` ADR of this change to `accepted` (file and index), write each
   accepted register entry to the risk register (map: risk register) and apply each accepted
   change to an existing one, as the architect command says, and commit the change.
2. Archive it (the archive guidance in the OpenSpec configuration (map: OpenSpec configuration)
   applies). Every item the
   change closes gets a `commits` line with the full 40-character hash of the commit from
   step 1, preceded by any earlier commit of this change's work (made on the user's
   request before CLOSE): each backlog item moved to Done, each defect it fixed, each
   register entry it closed (map: backlog, defect log, risk register) (L-30). A fixed defect QA has not verified also
   gets `deferred: B-nn`, naming a new backlog item that mentions the defect, triggered by the next QA run. One `drafter` run does this step's backlog part and steps 3 and 5 together;
   start it only after you have archived (this step), harvested (step 3) and decided step
   5's placements and revised estimates. It writes the `commits` lines in the backlog
   from the hash you give it; the defect log's and the risk register's `commits` lines
   stay with you (outside its lane).
3. Harvest with the agent costs script (profile: Scripts), and have the `drafter` append
   the change's row to the estimates record (map: estimates record).
4. Record in the lessons record every workflow correction the user gave during this change
   that is not there yet (ADR-20), with its rule placed as Starting a change says (ADR-30).
   Audit each skill this edits as Starting a change says (ADR-30 rule 4).
5. Have the `drafter` update the work plan (map: work plan) (L-32) from the placements and
   revised estimates you decide: mark this change done with its commit,
   mark the following one `next`, and place every backlog item the change added in the
   row it belongs to, or under "Not yet placed"; a row that gains an item gets its
   estimate revised (L-39); carry in what this session's waits found about later rows
   (Starting agents, L-54). The same run keeps both files readable at a glance (L-48,
   L-67): when this change's row was the last of its wave not done, it moves the wave's
   rows to the plan's Done table and deletes the wave's section; it trims "Changes to
   this plan" to the latest day's entries (git keeps the older ones); and it keeps the
   backlog's open items in the plan's order, the planned ones wave by wave and row by
   row, then the parked ones, then those not yet placed.
6. Commit the archive, the ledger, the work records, the estimates record, the lessons
   record with any skill step 4 edited, the work plan and the `commits` lines of step 2 (backlog, defect log, risk
   register) together.

Then push, as Starting a change says (L-64). Report the CLOSE to the user, and end that
report with a KPI update (L-68): run the notebook runner (profile: Scripts) with `--out` a
scratchpad folder, and give the KPI section's newest-window line, each KPI not met with
one line of cause, and any KPI whose newest window is on the other side of its target
from the window before it in the same table. Then check which rituals are due (Rituals)
and run them.

## 6. LEARN: the retro

Due when 8 or more archived changes are not listed in the retros-covered record
(map: retros covered). Run it as `.claude/skills/team-retro/SKILL.md` says; it ends with a
grooming (section 7).

## 7. GROOM: the backlog grooming

Keeps the backlog short and the work plan true (L-33). The order of work is the user's
(roster: "Intent, priority, scope"), so a grooming ends with a plan brief the user
answers. Read the records named below, not the code.

1. Read the backlog's open items, the work plan, the open and deferred defects of the
   defect log, the open entries of the risk register and the estimates record (map: backlog, work plan, defect log, risk register, estimates record).
2. **Drop** only an item whose trigger can no longer fire, or never fired over many archives
   while a gate already catches what it feared: `closed: dropped: <reason>; no work in
   this repository`. An item that later work already settled closes with the commits
   that did it (L-30). An item that is real but low in priority is never dropped: it is
   parked, with when it comes back (L-49).
3. **Merge** items that one change would do together into the broadest of them: carry each
   merged item's title and why into it (`merged from B-nn (<title>): ...`) and close the
   merged one as `closed: dropped: merged into B-nn at grooming; no work in this
   repository`.
4. **Group** the remaining items into planned changes, each one OpenSpec change no larger
   than the largest in the estimates record (map: estimates record), unless the user asks to fold a
   wave's dependent changes into one (L-50, trial), and name each change; a change name never
   ends in `-r` and a number, the suffix of a second spec-review report of a day (`/spec-review`,
   step 4). Set
   each item's trigger to name its change (`the change <name> (wave <n> of the grooming
   plan of <date>)`), keeping an earlier condition as `..., whichever comes first`.
   An item that waits on something outside the plan is parked, with when it comes back.
   Estimate every open item and every planned change (`effort-estimation`, L-39): set or
   revise each item's `estimate` line.
5. **Order** the changes in waves. Put the product's changes before the harness's, and keep
   harness work within a budget; prefer deleting a harness part to adding one (L-46). When
   the plan places items for product changes (section 1, step 2), start the
   `subject-matter-expert` in mode `consult` with each item's ID, title and why, as the
   backlog states them, before the brief: carry what
   it finds about an item's value or scope into the item's estimate or the brief's
   Questions. Stop with the plan brief:

```
## Grooming: <date>
Dropped: <B-nn: one-line reason> each, or "None"
Merged: <B-nn, B-nn into B-nn> each, or "None"
Plan: <wave n: change (items): size, $low-high, low-high min> one line each, in order; then
      a total of the planned changes' ranges; then "Parked: <B-nn: until ...>"
Questions: <each with "I recommend ... because ...", or "None">
Reply "approve", or say what to change.
```

6. On "approve": rewrite the work plan (the open waves, rows with their status and
   estimate, every finished wave's rows in the Done table, Parked, an empty
   "Not yet placed", "Last updated", and a "Changes to this plan" line with each reason
   the user gave), point every defect deferred to a merged item at the item that absorbed
   it, put the backlog's open items in the new plan's order (as CLOSE step 5 says), run
   the gate command (profile: Scripts) and read its own exit status, never one
   hidden behind a pipe, then commit the backlog, the work plan and the defect log
   together, and push as Starting a change says (L-64). Keep the plan readable in a minute: a short summary first, the open work in
   order, and only the latest day's entries under "Changes to this plan" (L-48, L-67).
