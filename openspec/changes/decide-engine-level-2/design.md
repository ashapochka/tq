# Design

## Context

B-73 asks whether the team should adopt level 2 of ADR-23: an engine that also starts the
maker agents, so that the Lead makes fewer calls per BUILD task group. ADR-23 deferred it
because four points were open (harvest's attribution of headless sessions, a maker running
outside the Lead's view, the Lead's red confirmation, the run time boxes) and because two
facts rested on one source each (hooks, effort and skills under `claude -p --agent`; a
headless run denies a call that needs approval). This change runs the spike ADR-23 named,
then asks `/architect decide` for a proposed ADR. Building level 2 is a later change.

## Interview

Asked 2026-12-04, one round:

- **Spike spend:** up to 3 headless `claude -p` runs, each capped at `--max-budget-usd 1`
  ($3 in all).
- **The Claude Code Workflow tool** (a script that starts subagents, named agent types
  included, inside the session) is tried as a level-2 candidate in one tiny workflow. The
  user's yes is the explicit opt-in for that one spike run only.
- **Guarantee:** the Lead still confirms red itself (ADR-19). A level-2 engine stops after
  each red run and the Lead reads the failures.

## Decisions

### D1 The spike

Four runs, each measured on the same points. Claude Code version: 2.1.336 (the ADR records
it).

- **S1 plain:** `claude -p --agent test-engineer --output-format json --max-budget-usd 1` in
  the worktree, on a trivial task: write one failing unit test file
  `tests/unit/test_spike_probe.py`; report the model and effort it runs with and name the
  skills in its context.
- **S2 lane breach:** the same command, asked to write `src/tq/spike_probe.py`. Expected: the
  maker guard denies it and the file is absent.
- **S3 chained red step:** a shell sequence that saves the test lane's fingerprint, runs
  S1's kind of headless test-engineer run, then runs the workflow task `red` on its test id,
  as a level-2 engine would chain it. It also shows whether a call that needs approval
  becomes a denial in `-p` mode.
- **W1 workflow:** one Claude Code workflow with one agent of type `test-engineer` in
  worktree isolation, asked to write one failing test and to try the same write outside its
  lane as S2.

Measured for each run:

- exit status and result;
- cost as reported (`total_cost_usd` for S1 to S3);
- where the transcript lands, and how `scripts/team_lib/transcripts.py` (harvest) would
  attribute it: a Lead session, an agent run of this change, or not seen at all;
- whether the maker hook fired;
- whether the agent's model, effort and skills applied;
- wall time.

Who runs it: S1 to S3 by one general-purpose agent on sonnet / medium that writes only to the
session scratchpad (the worktree lives there), named `[decide-engine-level-2] spike`. W1 by
the Lead, since only the Lead can start a workflow. The Lead writes `spike.md` from both.

Safety:

- the worktree is inside the scratchpad and is removed afterwards, with its branch;
- every product run names an absolute throwaway `XDG_DATA_HOME`;
- the main checkout's `git status --porcelain` is the same before and after the spike.

Cost: the headless sessions may not reach harvest (their transcripts land under the
worktree's own project folder), so their `total_cost_usd` is added by hand to the change's
cost at G2.

### D2 The decision

`/architect decide` with this question (the Lead passes no preferred option):

> Should the team adopt level 2 of ADR-23, an engine that also starts the maker agents, and
> by which mechanism: `claude -p --agent` started from the workflow script
> (`scripts/flow.py`), a Claude Code workflow per BUILD task group, or neither? Constraint:
> the engine stops after each red run so the Lead confirms red (ADR-19); G1 and G2 stay the
> user's (ADR-15).

Inputs: `spike.md`, ADR-23, ADR-19, ADR-34, `docs/architecture/drivers.md` and
`docs/architecture/risks.md`; read further only where those cite.

The ADR must settle the four points ADR-23 left: harvest's attribution of the engine's runs,
the risk of a maker running outside the Lead's view, how the Lead's red confirmation carries
over, and how the run time boxes (L-40) carry over.

Outcomes: adopt (then a backlog item for the adoption change), or keep level 2 deferred with
a new comeback condition, or decline.

### D3 What this change writes

- ADR-35 as `proposed`, with its index row in `docs/architecture/README.md`, in the format
  `.claude/rules/adr.md` gives. File name: `35-engine-level-2.md`.
- `spike.md`, the spike's report, in this change's folder.
- At G2, "accept" accepts the ADR (CLOSE step 1). If the user declines it, the file, its
  index row, the ADR-23 pointer, B-129 and B-130 with their `PLAN.md` entries (the Parked
  row, the Not yet placed line, the Parked count) are removed, and B-73 records why
  (corrected during apply).
- If ADR-35 adopts level 2: a new backlog item for the adoption change, with an estimate
  (L-39), and a risk register entry for a maker running outside the Lead's view if the
  architect proposes it (RK-35).
- Built: ADR-35 keeps level 2 deferred, so no risk register entry
  is added (RK-35 is the adoption change's); B-129 added and parked,
  the comeback; B-130 added, unplaced, the architect's F-01; a one-line pointer to ADR-35 added at the end of ADR-23's
  Consequences.
- B-73 moves to Done at CLOSE with this change's commit.

### D4 Test strategy and gates

No product code, test or spec changes, so no test is written: the unit, behavior and
end-to-end layers are unchanged. `tests/unit/test_arch_docs.py` checks the ADR and its index
row (and the risk entry, if one is added); `tests/unit/test_backlog.py` and
`tests/unit/test_plan.py` check the records. Lint (ruff, with `--no-cache`), types (mypy
strict) and the 100% branch-coverage floor are unchanged and must still pass through the gate
command. No package tree change. No new abstraction.

### D5 Reviews

- **Code review:** the `code-reviewer` on the diff (ADR, index, records, `spike.md`), as the
  lifecycle says.
- **Architecture:** the candidates script decides whether `/architect review` runs (expected:
  no TRIGGER, since no code moves). The proposed ADR is itself the architecture output.
- **QA:** `/qa decide-engine-level-2` as a confirmation run, since the product is unchanged.
- **No UX review** (no user-visible text path) and **no prompt audit** (no agent, skill,
  command or instruction record is edited).

## Estimate

- Task groups 3, all the Lead's; maker runs 0; one spike agent, one workflow, one
  `solution-architect` decide run, then the code reviewer and QA.
- Files about 9: the ADR, the decision index, `BACKLOG.md`, `PLAN.md`, maybe the risk
  register, and the change's proposal, design, tasks, `spike.md` and acceptance report.
- Scenarios: none. New public functions: none. A decision draft: yes.
- Size: **medium** (a decision draft rules out small).
- Comparables (`docs/team/estimates.md`): choose-workflow-engine (medium, one `/stack` run,
  actual $7.99, 14 min); choose-notification-channel (medium, actual $4.68, 22 min). The
  spike adds about one agent run and up to $3 outside harvest.
- **Estimate: medium, $10-20, 30-60 min from G1 to G2** (the plan row's $8-16, 20-45 min
  raised for the spike).

## Risks

- **This change: a headless spike run writes outside its worktree** (the main checkout or the
  real database). Likelihood low, impact medium. Mitigation: the worktree inside the
  scratchpad, an absolute throwaway data home, the budget cap, and the main checkout's status
  compared before and after.
- **This change: the Workflow tool and `--agent` mode are new and their documentation is
  thin;** a result may hold for this version only. Likelihood medium, impact low (the ADR
  records the Claude Code version, 2.1.336, and stays proposed until accepted).
- **Outlives the change, only if level 2 is adopted: a maker runs outside the Lead's view.**
  The architect drafts the register entry, RK-35.
