# ADR-35 Level 2 of the workflow engine stays deferred: the Lead still starts every maker, and an engine that starts makers must meet four conditions recorded here
- status: accepted
- date: 2026-12-04
- origin: decide-engine-level-2

## Context

- **The question.** Should a level-2 engine start the maker agents itself, so the Lead makes
  fewer calls per BUILD task group? Two mechanisms were tried: `claude -p --agent` started
  from the workflow script (`scripts/flow.py`), and a Claude Code workflow for each BUILD
  task group. A third outcome is neither. Two constraints apply. The engine stops after
  each red run so that the Lead confirms red itself (ADR-19 rule 5b). G1 and G2 stay the
  user's (ADR-15). Both were confirmed at this change's interview (design, Interview).
- **What forces it now.** ADR-23's comeback trigger fired. R-06 measured 7.7 to 21 scripted
  Lead calls per task group in the three changes with a maker pair, VERIFY included,
  against level 1's floor of four (`docs/team/retro-log.md`, R-06). The Lead was 70% of the
  cost at R-08, and the target is 50% or less (QS-14, B-125). R-08 named this change as
  the plan's answer to that share (`docs/team/retro-log.md`, R-08 outliers).
- **The spike** (`spike.md` of the change decide-engine-level-2, archived with it; 2026-12-04, Claude Code 2.1.336):
  - *Hooks under `--agent`:* they fire. A write outside the lane was refused (S2), and so
    was a Bash option outside the allow-list (S3). Both appear in `permission_denials`.
  - *Hooks under a workflow agent:* they fire (W1).
  - *Skills under `--agent`:* not loaded (S1). There was no skill text in the transcript.
    The test engineer's frontmatter lists `tdd-red-green`, `findings-format` and
    `work-record` (`.claude/agents/test-engineer.md`).
  - *Skills under a workflow agent:* loaded (W1).
  - *Effort under `--agent`:* the shell's `CLAUDE_EFFORT` (`medium`) applied, not the
    frontmatter's `low` (S1). Under a workflow agent it is unknown.
  - *Cost:* `--agent` reports `total_cost_usd`, `session_id` and `permission_denials` (S1
    to S3: $0.0188 to $0.0461 a run). A workflow reports tokens only (W1).
  - *Transcripts:* a headless run lands in the worktree's own project folder, which harvest
    never reads. If one landed in this project's folder, harvest would count it as a Lead
    session: `scripts/team_lib/transcripts.py:187-188` counts every top-level `*.jsonl` as
    `lead` and reads no `agent-setting` line. A workflow agent lands at `<Lead
    session>/subagents/workflows/<run>/agent-<id>.jsonl`, one level deeper than harvest's
    glob, `*/subagents/agent-*.jsonl` (`transcripts.py:189`). Its meta `description` would
    attribute it to the change if the glob reached it.
  - *Worktrees and the lanes:* the workflow's worktree is inside the project
    (`.claude/worktrees/<run>`). The maker guard measures lane roots from
    `CLAUDE_PROJECT_DIR` (`scripts/claude_guard.py:146`, `scripts/guard_makers.py:142-151`),
    so it refused the test engineer's own `tests/` write there (W1). A headless worktree
    outside the project got its own root, and its lane worked.
  - *The chained red step:* fingerprint save, a headless test engineer, then `flow.py red`
    ran unchanged and in order. The Lead read the failures afterwards (S3).
  - *Environment:* a headless run inherits the shell's environment, including an
    `ANTHROPIC_API_KEY`, which the API refused in the spike (401). The spike reran with it
    unset, on the user's own login.
  - *Approval prompts:* a hook denial comes back to the agent as text. A plain approval
    prompt was not met, so "a `-p` run denies a call that needs approval" still rests on one
    source (ADR-23).
- **Facts from earlier records.**
  - A workflow script has no shell access and takes no input during a run (ADR-23, one
    source: the workflows page).
  - The Lead's call costs about $0.057 to $0.098 (ADR-23, from R-04).
  - R-08: $173.47 over eight changes, about $21.7 a change, of which the Lead's 70% is about
    $15.2 (`docs/team/retro-log.md`, R-08).
  - The makers' time boxes are 10 minutes (`docs/team/kpis.md`, Time boxes; L-40).
- **Calls saved, desk arithmetic.**
  - Level 1's floor per maker task group is four Lead calls: two agent starts and two steps
    (ADR-23).
  - With the stop after red, level 2's floor is two: one call chains save, test engineer
    and red; one chains software engineer and green.
  - Two calls saved per group. For a change with three maker task groups (an illustration,
    not a measure) that is 6 calls, about $0.34 to $0.59, or 2 to 4% of the Lead's $15.2 a
    change.
  - The measured 7.7 to 21 calls per group sit 3.7 to 17 above level 1's floor. Those extra
    calls are not agent starts, and level 2 does not remove them.
- **Hypothesis, not measured.** R-08 said level 2 would move maker runs out of the Lead's
  context. A headless run's result still reaches the Lead, through the Bash call's output
  instead of the Agent tool's result, and the Lead needs the maker's stated failures to
  confirm red. So the context saved is the call overhead, not the report.
- **Drivers:** QS-14 (the Lead's share), then QS-10 (cost per change), then QS-09
  (turnaround). Protected: the specs-first constraint, ADR-19's guarantees (lanes, the
  Lead's red confirmation, the other-lane fingerprint) and ADR-15's two user gates. Left
  out: every product scenario (QS-01 to QS-08), which this procedure does not touch.

## Decision

1. **Level 2 stays deferred.** The Lead still starts every maker through the Agent tool and
   runs the workflow script's steps (ADR-23 rule 4). Until a later record adopts level 2,
   no maker is started by `claude -p` or by a Claude Code workflow, except in a spike whose
   cost is added by hand at G2.
2. **A Claude Code workflow per BUILD task group is declined.** A workflow takes no input
   during a run, so it cannot stop after red; one workflow can then hold only one maker
   run, which is what one Agent call already is. It cannot run the fingerprint or red steps
   itself (no shell). In worktree isolation the maker guard refuses the maker's own lane
   (W1). This holds for every version where a workflow takes no input during a run.
3. **`claude -p --agent` started from `scripts/flow.py` is the mechanism a comeback starts
   from.** An adoption change must build all of the following, which settle ADR-23's four
   open points:
   1. *Harvest's attribution.* The engine runs the maker in the main checkout, not a
      worktree, so the lanes and fingerprints work as now. Harvest tells a headless maker
      session from a Lead session by its `agent-setting` line, counts it as an agent run of
      that agent, and takes its change from a `[change]` prefix the engine puts in the
      prompt. A fixture test pins both: a top-level session with an `agent-setting` line is
      not `lead`, and a missing prefix gives `adhoc`. Harvest prices the run from its
      transcript, as every run; `total_cost_usd` is only a cross-check.
   2. *A maker outside the Lead's view.* The engine waits for its maker, one maker at a
      time, and never leaves a maker running after its task returns. It passes
      `--max-budget-usd` and the role's tier as `CLAUDE_EFFORT`, which the spike showed
      applies. It refuses to start when `ANTHROPIC_API_KEY` is set, unless the user has
      decided that key may be used. It prints the maker's `result`, `permission_denials`
      and `session_id` in its report. The adoption change adds RK-35 to the register.
   3. *The Lead's red confirmation.* One engine task chains fingerprint save, test engineer
      and `flow.py red`, then stops whatever the result. The software engineer is started by
      a separate task, only after the Lead has compared each failure with the maker's
      stated reason (ADR-19 rule 5b). No task chains both makers.
   4. *The run time boxes.* The engine wraps each maker in `timeout` with the role's box
      from the KPI record (L-40); an overrun is killed and reported as an overrun, with its
      partial result, and the other-lane fingerprint check still runs after it. The
      Lead starts the engine's task as a background command and keeps its time box and
      status timer beside it (L-40, L-56), as for any long run: a foreground call would
      block the Lead's status lines for up to the whole box. Rule 3.2 forbids only a maker
      left running after the engine's task returns.
4. **Comeback condition, in two steps.** (a) When a retro after R-09 shows the lead-share
   KPI still above 50% and the Lead's BUILD calls per maker task group at 6 or fewer, so
   that the two calls level 2 saves are a third or more of them, B-129 runs a re-spike of
   S1 on the then-current Claude Code. The BUILD calls of a change are its rows in
   `docs/team/lead-calls.csv` (the Lead's scripted Bash calls) before its first `review
   diff` row (the start of VERIFY), plus its maker runs in `docs/team/agent-times.csv`,
   divided by its maker task groups (its `tasks.md`); VERIFY is left out, unlike R-06's
   figure. (b) The re-spike decides: when it shows the
   agent's frontmatter skills loaded under `--agent`, the adoption change is placed in the
   plan; otherwise B-129 is parked again with the Claude Code version tested, until (a)
   holds at a later retro on a newer Claude Code version. Until (b)
   holds, an engine would run makers without `tdd-red-green` and `work-record`.
   Note of 2026-12-09 (split-lead-share-kpi, B-162): the single lead-share KPI was split
   per kind of change; step (a) now reads the Lead's share of cost in other changes
   (`lead-share-other`) above its 40% target in place of "the lead-share KPI still above
   50%", since level 2 saves BUILD calls and makers' BUILD work is what other changes
   hold (the user's choice, 2026-12-09).
5. This record changes no lane, guard, tier, lifecycle step or gate. G1 and G2 stay the
   user's (ADR-15).

## Options considered

| Option | Why not, or why chosen |
|---|---|
| **Keep: the Lead starts each maker with the Agent tool, and the workflow script runs the steps (ADR-23)** | **Chosen.** Every ADR-19 guarantee holds, the agent's skills, effort and hooks apply, and harvest attributes every run. Cost: about 2 Lead calls per maker task group more than level 2's floor (about 2 to 4% of the Lead's cost per change) |
| Level 2 by `claude -p --agent` chained in `flow.py`, stopping after red | Hooks fire and the chain runs (S2, S3), but the agent's skills do not load (S1): the makers would lose `tdd-red-green` (red for the right reason) and `work-record` (the KPI records). Effort comes from the shell; transcripts fall outside harvest or count as Lead sessions; it inherits the shell's API key. All this for about 2 calls a group. Kept as the comeback's starting point (rule 3) |
| Level 2 by a Claude Code workflow per BUILD task group | Cannot stop for red within a run, so it saves no call over the Agent tool. No shell for the fingerprint and red steps. Its in-project worktree breaks the maker guard (W1); without isolation it is the Agent tool with extra steps. Cost in tokens only, outside harvest's glob. The user's opt-in to the Workflow tool covered the spike run only (design, Interview) |
| Decline level 2 for good | The facts that rule it out depend on the Claude Code version (S1's skills), and the user's QS-14 target is not met. A re-spike costs about $0.05 and answers the open point |

## Consequences

- **Easier:** the lifecycle, the guards, harvest and the KPI records stay as they are. The
  four open points are settled before a comeback, so an adoption change builds rather than
  decides.
- **Harder:** the Lead keeps about two calls per maker task group that level 2 would
  remove. QS-14 must be met by other levers, chiefly delegation (L-61, ADR-34), measured at
  R-09.
- **Trade-off accepted:** ADR-19's guarantees and the cost ledger's accuracy (QS-10 and
  QS-14 are measured from harvest) over about 2 to 4% of the Lead's cost per change
  (QS-14). Sensitivity point: where a maker's transcript lands, and what harvest reads in
  it, decide whether QS-14's own measure is right. Either way an unattributed maker run
  raises the measured lead share: in the project folder its cost counts as the Lead's;
  outside it, its cost is not counted at all and the total falls.
- **Must change now:** B-73 moves to Done, with this record as its outcome. A new backlog
  item holds rule 4's comeback (B-129). Harvest's silence about transcripts it does not
  read is its own backlog item (B-130). No rule, test or guard changes.
- **Deferred:** the adoption change, triggered by rule 4. It builds rule 3's points 1 to 4,
  with fixture tests for harvest's attribution and unit tests for the engine's refusal,
  budget, effort and timeout arguments (subprocess stubbed), and adds RK-35. Approval
  prompts under `-p` (one source) are checked in its re-spike.
