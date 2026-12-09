# Change lifecycle: INTAKE and PROPOSE

Part of the `change-lifecycle` skill; read it at INTAKE.
Its `SKILL.md` holds the flow, Rituals, Starting a change and the findings policy,
which hold here too.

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
6. If the change makes a decision that outlives it, run `/architect decide <question>`.
7. End with the **G1 brief**, and stop:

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

