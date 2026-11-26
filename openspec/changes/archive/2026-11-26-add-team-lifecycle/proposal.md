# Proposal

## Why

Four advisory agents exist (spec reviewer, solution architect, stack evaluator, QA engineer), but nothing ties them into one flow. The main session is conductor, spec author, test writer, engineer and backlog keeper at once, and that load is what exhausted its context in the last change. Nobody reviews the code diff independently. The user is pulled into every step: propose, apply, commit, archive, commit, plus each finding. Every agent runs on the most expensive everyday model with no recorded cost, so there is no basis for choosing a cheaper one. This is Stage 1 of three. It adds the flow, the missing code reviewer, a model and effort mapping, and cost tracking from actual usage. Stage 2 (a project profile and reusable skills) and Stage 3 (the engineer, test engineer and UX reviewer agents) follow as separate changes.

## What Changes

- **A change lifecycle** as a project skill (`.claude/skills/change-lifecycle/SKILL.md`) with a `/deliver <change-name>` command. The user is involved at two gates only:
  - **G1, approve the proposal.** Intake, backlog check, proposal, spec review and any ADR draft all end in one *decision brief*: what behavior changes, in plain words, and each open question with a recommendation.
  - **G2, accept the result.** Build, gates, code review, architecture review (when triggered) and QA all end in one *acceptance report*, saved as `acceptance.md` in the change folder.
  - **Fast lane.** A defect fix under an existing spec skips G1.
  - **Close.** After the user says "accept", the Lead commits, archives and commits without a further request.
- **A findings policy** that sorts every agent finding into one of three classes:
  - *auto-fix*: mechanical, reversible, in scope; fixed and re-verified, then reported;
  - *backlog*: real but out of scope; written to `BACKLOG.md` with a trigger;
  - *escalate*: contradicts a spec, an ADR or the user's intent, is outward-facing or irreversible, or would need a scenario changed; becomes a G2 decision with a recommendation.
  All agents return findings in one shared format.
- **A code reviewer** subagent (`.claude/agents/code-reviewer.md`, read-only: Read, Grep, Glob). It reviews a change's diff for:
  - correctness and error paths;
  - drift between the code and its spec scenarios;
  - tests that cannot fail, proposing concrete mutations that the Lead runs;
  - readability for a reviewer who is not a low-level specialist;
  - rule violations and security.
  It does not judge spec wording (spec reviewer), structure against ADRs (architect) or runtime behavior (QA). It is given the code and the contract, never the Lead's opinion.
- **A model and effort mapping** in `docs/team/roster.md`: roles, RASI, the tier of each agent, when the Lead raises it per spawn, and the guardrails. The guardrails are: a checker's tier is never below a maker's; raise effort before the model; escalate a builder after two red gate loops. Agent frontmatter gets `model` and `effort` set to match:

  | Agent | Default model / effort | Raised by the Lead |
  |---|---|---|
  | spec-reviewer | opus / **medium** (user's request at apply, 2026-11-26) | – |
  | code-reviewer | opus / high | to fable on error-handling or cross-layer changes |
  | solution-architect | opus / **medium** (same) | to fable / xhigh for `audit` (also `decide` until the first run cost 2.7 USD; changed at the user's request on 2026-11-26) |
  | stack-evaluator | opus / high | – |
  | qa-engineer | **sonnet / high** (was opus) | to opus for a pre-release audit |

  The Lead is the main session, set by the user to opus / high.
- **Cost tracking from actual usage.** `scripts/agent_costs.py` (with `scripts/team_lib/`) reads the run transcripts Claude Code already stores. For each subagent run, and for the Lead per session, it takes the model, effort and token counts: input, cache writes, cache reads, output and web searches. It prices them from `docs/team/prices.json`, which holds list prices with their source and date, and appends them idempotently to `docs/team/agent-runs.csv`. It reports cost per agent, model, effort and change. Runs are attributed to a change through a `[<change-name>]` prefix in the agent's run description. The G2 report includes the change's cost table. Figures are API list-price equivalents: on a subscription they compare roles but are not a bill.
- **Cost optimization in a retro.** It runs after every 4 archived changes and writes an entry to `docs/team/retro-log.md`. It compares each agent's cost with its value: findings accepted or dismissed, defects that escaped it, builder red loops. Then it moves tiers by fixed rules: one step down on trial when a role's findings were all mechanical, one step up when a defect escaped it. Moves within the guardrails are applied and reported. Moves outside them are escalated.
- **Standing authorizations** (approved by the user on 2026-11-26), written into `CLAUDE.md`:
  - commit and archive after acceptance;
  - fix in-scope findings without asking;
  - adjust agent tiers within the guardrails.
  Push stays on request only.
- **Format tests.** Agent frontmatter may use only known keys, because Claude Code silently ignores a misspelled key. `model` and `effort` values must be valid. The roster table must equal the frontmatter, and the checker-above-maker guardrail must hold. Plus the format of the prices file, ledger and retro log.
- Out of scope:
  - the project profile, the reusable skills and decoupling the agents from `tq` (Stage 2);
  - the engineer, test engineer and UX reviewer agents (Stage 3);
  - a state or "what next" script;
  - CI, and any change to product code, specs or the database.

## Capabilities

### New Capabilities
<!-- None: tooling and process only. The change sets skip_specs: true. -->

### Modified Capabilities
<!-- None. -->

## Impact

- New:
  - `.claude/skills/change-lifecycle/SKILL.md` (the procedure, findings format and policy, and the G1 and G2 templates)
  - `.claude/commands/deliver.md`
  - `.claude/agents/code-reviewer.md`
  - `docs/team/`: `roster.md`, `prices.json`, `agent-runs.csv`, `retro-log.md`
  - `scripts/agent_costs.py` and `scripts/team_lib/`
  - `tests/unit/test_team_docs.py` and `tests/unit/test_agent_costs.py`
- Edited:
  - the frontmatter of the four existing agents (`model`, `effort`)
  - `.claude/commands/{qa,spec-review,architect,stack}.md` (the run-description prefix)
  - `CLAUDE.md`: the lifecycle and authorizations replace "Commit or push only when asked"; net line count unchanged
  - `openspec/config.yaml`: a tasks rule for code review and an archive step for the acceptance report and cost harvest
- **ADR needed:** yes. ADR-15 records the team lifecycle, its gates and the model tiers, drafted with `/architect decide`. It contradicts no accepted ADR. It extends ADR-12 (advisory agents, black-box QA) and ADR-13 (decision log and advisory agents).
- Backlog: this change completes no item. It touches B-13 (saving spec-review reports): the acceptance report now keeps a summary of each review. Stage 2 and Stage 3 will be added as backlog items with triggers at archive.
- The transcripts read by the cost script live outside the repository (`~/.claude/projects/`). Claude Code deletes them after its cleanup period, so the ledger has to be harvested at each G2.
- No product code, specs, dependencies or database change. No settings, hooks or permissions change.
