# Change lifecycle: INTAKE and PROPOSE

Part of the `change-lifecycle` skill; read it at INTAKE, and at a start that names no
change (Choosing what to start).
Its `SKILL.md` holds the flow, Rituals, Starting a change and the findings policy,
which hold here too.

Contents:

- Choosing what to start: the list, the answer, and a run of several picks
- Steps 1 to 7: intent, expert and interview, the drafts, estimate and risks, the spec
  review and the focused security review, a decision, the G1 brief

## Choosing what to start

When the user names the work (`start <change-name>`, `start B-nn`), take it at step 1. When
the user asks to start without naming it ("start", "start next", "what next" or the like),
show the choice and stop: the user picks from the plan's estimates, not from memory (L-73).

- List, numbered, every row of the work plan (map: work plan) not done, in wave and row
  order, then every item of its Parked table, in that table's order. Items not yet placed
  are not offered: they are no change yet, and `start B-nn` still takes one.
- The default is the row `in progress`, else the `next` row. When nothing is left to list,
  say that the plan is empty and that a grooming is due (Rituals), and stop.
- Show it in plain chat text (Asking the user), in this form, then send a notice titled
  `Start: adhoc` and stop. `<status>` is `in progress`, `next` or `planned`, with
  `, light lane` added for a row of a light-lane wave; a parked item's figures are its
  backlog estimate.

```
Start what? In the plan's order; reply "go" for <default number>.

 1. <change-name> · <status> · <size> · $<low>-<high> · <low>-<high> min
    <what it gives>
 n. B-nn <title> · parked until <comes back when> · <size> · $<low>-<high> · <low>-<high> min
    <its why, in one line>

Reply with the numbers (1, or 1,3,4), or "go" for <default number>. Several run unattended in this order, with every question asked first.
```

- **The answer.** The picks run in the list's order, whatever order the reply names them
  in. One pick, like a start that names the work, goes to step 1 and is no run: its gates
  stop for the user, so it asks none of the run's questions below, in any round (its push
  follows G2's "accept", Starting a change). The phase guard sees a run only in a reply made
  of the numbers alone (two or more different ones, apart by commas, white space or "and"),
  and only after a `Start` notice that was sent (profile: Scripts, phase guard): when the
  notice failed, send it again, then ask the user to send the numbers alone; when a reply
  picks several changes in other words, ask the user to send the numbers alone. Do both
  before the run's interview, or its first CLOSE waits for the user.
- **An item with no plan row.** A picked parked item, or one named by `start B-nn` that is
  parked or not yet placed, leaves the Parked table or the "Not yet placed" list and gets
  a plan row: a change name you give, its backlog estimate, its kind `team` or `other` as
  `effort-estimation` sets it (not the backlog's kind), and what it gives (its Parked
  "What it is", else its backlog title). Place the row right after the last picked plan
  row, or, when no plan row was picked, right above the row `in progress` or `next`. Set
  the item's backlog trigger to that change, update the plan's "At a glance" line, and
  record the move under "Changes to this plan".
- **Several picks are a chosen run**, unattended under the roster's standing authorization
  for it (Standing authorizations, L-73). Before its first change, one interview asks every
  picked change's step-2 questions (L-53) and two of the run's own: a spending cap (default
  none) and whether each accepted change is pushed (default yes). Record the answers in
  the first change's design under "Interview"; each later change's design copies them.
  The plan's "In progress" line names the run (`<first>; then <second>, <third> (a run
  chosen on <date>)`), and each row turns `in progress` at its own INTAKE (step 1). Each
  change starts right after the previous CLOSE, in the same session. At each CLOSE (CLOSE,
  the picked run): push only when the interview said so; keep the work plan, but hold a
  retro, a whole-spec review or a grooming that falls due until the last CLOSE, then run
  them, a grooming up to its plan brief, where the run stops. When the user set a cap,
  check it before the first change and after each CLOSE: when the session's cost so far
  (G2's `report --run` total; 0 before the first change) plus the next change's high
  estimate passes it, stop the run there, before any held ritual, with a notice that
  gives the cost so far, the changes left and the rituals due. The run's last notice lists each change
  with its result, and its cost and time against its estimate.

## 1. INTAKE and PROPOSE

1. Restate the intent in one sentence, having named the change before this step's reads
   (`SKILL.md`, Starting a change, Notices: the watchdog's description). The change is the one the user named, or picked at Choosing what to start; set its row in the work plan (map: work plan) `in progress`,
   and another row marked `next` or `in progress` back to `planned` (its change folder
   stays as it is; CLOSE sets its row `next` again, as the first row not done), since the plan holds one row
   `next` or `in progress` (CLOSE sets the next one). When a row whose change folder exists
   is started again, take it up at the phase its folder reached: PROPOSE when its proposal
   was not approved at G1, BUILD at the first unchecked task, VERIFY when every task is
   checked; say which in this restatement. Check the backlog (map: backlog) for items whose trigger matches,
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
   a wrong guess would change the proposal. Ask in short rounds of two to four questions,
   written as Asking the user says (`SKILL.md`, Starting a change): with the question tool,
   or in numbered plain chat text where that bullet says so; each question opens with its
   subject, and your recommended option comes first. Let each round's answers shape the
   next: when an answer opens a branch whose details now matter, the next round asks about
   that branch, as in a decision tree, until the proposal can be written without guessing
   (L-26, L-71). Do
   not ask what the repository, an accepted decision or a sensible default already
   answers. Record the answers in the design ("Interview"); everything else is an
   assumption recorded in the proposal.
   When the user leaves several changes to an unattended run, ask every one of those
   changes' questions in this first interview, since no later answer will come (L-53).
   Before that interview, probe the product on a throwaway data directory (profile:
   Running safely) for each question its behavior can answer, and ask only what it does
   not answer (L-62).
   When the change adopts a tool, run `/stack` now, then try its pick and the next-ranked
   option of its options table (or the one the user names) on the project before step 3's
   drafts rely on either: a scratchpad agent (Starting agents) installs both outside the
   project's build files (a one-off run with the package manager, profile: Build and
   environment, or a binary in the scratchpad), runs both on the real tree,
   and compares their results with a check of its own (a count by hand for a measuring
   tool), their speed and their errors (L-75).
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
   estimate and the change's kind (`team` or `other`, `effort-estimation`) into the
   change's row of the work plan (L-39), and add each risk that
   outlives the change to the risk register (map: risk register).
5. Run `/spec-review <change-name>` if there are delta specs; for a product change
   (step 2), start the `subject-matter-expert` in mode `spec` with the delta specs' paths beside it. Triage
   both reports by the findings policy and fix what is in scope; a new feature the expert
   proposes goes to the backlog.
   When the change adds a runtime or dev dependency, an outgoing connection or listening
   socket, or a credential, token or secret file, start the `security-architect`, named
   `[<change-name>] security review` as its record's run line gives, in mode
   `focused` with the paths of the proposal, the design and the delta specs, and the backlog
   line. When the report proposes probes, have a general-purpose agent on sonnet run them
   as written, each on a throwaway data folder inside the session scratchpad and never on
   the real data (profile: Running safely), with no network and no push; then continue the
   `security-architect` run with their results (or start it again in the same mode with the
   report's path and the results) and save that final report as the security review record
   (`security-review`, The record), and write its Decisions lines after triage. Triage
   it by the findings policy. A blocker holds G2 (the accept phase's Security blockers).
6. If the change makes a decision that outlives it, other than a tool's choice (step 2's
   `/stack` records that), run `/architect decide <question>`.
7. End with the **G1 brief**, and stop for the user's answer. In a run the user picked
   (L-73; roster, Standing authorizations) the Lead passes G1 itself: it shows the brief,
   sends no G1 notice (the phase guard reads a sent G1 notice as a G1 that waits for the
   user's "apply") and goes on to BUILD without stopping:

```
## G1: <change-name>
What changes for you: <2-4 plain sentences about behavior, no code>
Scenarios: <one line each>
Open questions: <each: its subject in one line (Starting a change, Asking the user),
                then "I recommend ... because ...">
Decision records: <each ADR this change drafts, with its title, or "None">
Size: small | medium | large      Estimate: $<low>-<high>, <low>-<high> min from G1 to G2
Risks: <RK-nn or "this change">, <likelihood>/<impact>, <one line> each; or "None above low"
Escalated findings so far: <none | list>
Reply "apply" to approve, or say what to change.
```

