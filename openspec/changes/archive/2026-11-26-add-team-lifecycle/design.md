# Design

## Context

See proposal.md. Facts that shape the design:

- Claude Code stores each subagent run as `~/.claude/projects/<slug>/<session>/subagents/agent-<id>.jsonl` with `agent-<id>.meta.json`. The slug is the repository path with `/` replaced by `-`, for example `-home-asher-prj-openspectest`. The main session is `<session>.jsonl` beside that folder. These facts were checked on this machine on 2026-11-26 and are not a documented interface.
  - `meta.json` carries `agentType`, `description` and `model`.
  - Every `assistant` record carries `effort`, `message.model` and `message.usage`. `usage` holds `input_tokens`, `cache_creation.ephemeral_5m_input_tokens`, `cache_creation.ephemeral_1h_input_tokens`, `cache_read_input_tokens`, `output_tokens` (thinking included) and `server_tool_use.web_search_requests`.
  - One API response is written once per content block, up to six copies with identical `usage` and the same `message.id`. Responses are counted once by `message.id`; counting records would overstate usage about 2.5 times (found during apply).
  - A background run's completion notice also reports a token total, which the script does not use.
- List prices, taken from the bundled `claude-api` skill's `shared/models.md` and `shared/prompt-caching.md` on 2026-11-26, in USD per million tokens:

  | Model | Input | Output | Cache read | 5-minute write | 1-hour write |
  |---|---|---|---|---|---|
  | Fable 5.2 | 8 | 40 | 0.20 | 10 | 16 |
  | Opus 5.5 | 4 | 20 | 0.20 | 5 (1.25×) | 8 (2×) |
  | Sonnet 5.5 | 2 | 10 | 0.10 | 2.5 | 4 |
  | Haiku 5.5, prompt up to 100K | 0.10 | 0.50 | not stated | 0.125 | 0.20 |
  | Haiku 5.5, prompt over 100K | 0.50 | 2.50 | not stated | 0.625 | 1.00 |

  The Haiku cache-read price is not stated. The file sets it to 0.1× input and lists it under `"assumed"`. Web search is counted but not priced, because no price was found in the bundled docs.
- Subagent frontmatter supports `model` (sonnet, opus, haiku, fable, inherit or a full ID) and `effort` (low, medium, high, xhigh, max). The Agent tool can override both per spawn. Unknown keys are silently ignored. `CLAUDE_CODE_EFFORT_LEVEL` would override every effort; the user confirmed it is not set. Source: code.claude.com/docs/en/sub-agents, read 2026-11-26.
- Subagents cannot spawn subagents, so the Lead has to be the main session. Agent files register reliably only after a restart.
- `requires-python` is 3.10, so `tomllib` is unavailable and the price table is JSON. Tooling is standard-library only. The 200-line limit applies to `scripts/`.

## Goals / Non-Goals

**Goals:**
- Two user touchpoints per change, plus escalations.
- An independent review of every change's code.
- A tier for every agent that can be justified by measured cost and value, and changed by rule rather than by feeling.
- Cost records that survive the transcript cleanup.

**Non-Goals:**
- Exact billing: the figures are list-price equivalents.
- Tracking the cost of agents outside this project.
- A dashboard.
- Enforcing the lifecycle by hooks: it is a procedure the Lead follows, checked by the acceptance report.
- Changing what the existing agents judge.

## Decisions

**The lifecycle is a skill plus a thin command.** The procedure is long and needed only when a change moves. As a skill it loads on demand instead of sitting in `CLAUDE.md`. `/deliver <change-name>` is the entry point for "build through G2" and has the `allowed-tools` it needs. Proposing stays the existing `openspec-propose` flow, with the skill adding the G1 brief at its end. Acceptance is the user's word "accept", which the skill maps to the close steps.
- Rejected: one command per phase. That means more entry points for the user to remember, against the goal.
- Rejected: hooks that force the sequence. Brittle, and a settings change.

**Phases:**
1. **INTAKE / PROPOSE.** Backlog and ADR check, proposal, `/spec-review <change>`, and `/architect decide` when a decision is needed. Ends with the **G1 brief**, in chat:
   - what changes for the user, in plain words;
   - each scenario in one line;
   - open questions, each with a recommendation;
   - the cost estimate class (small, medium or large).
2. **BUILD.** Tasks test-first and the gates, looped. Builder escalation applies once Stage 3 exists; until then the Lead builds.
3. **VERIFY.** The four reviews run in parallel where possible:
   - `code-reviewer` on the diff;
   - `/architect review` if a TRIGGER is printed;
   - `/qa <change>`;
   - mutation checks the reviewer proposed, run by the Lead.

   The Lead then triages by the findings policy, auto-fixes, re-runs the gates, and caps re-review at one round.
4. **G2.** Write `acceptance.md` and show it.
5. **CLOSE**, on "accept": commit, archive (the existing archive guidance applies), commit, then harvest costs.
6. **LEARN.** After every 4th archive, run the retro.

**One findings format:** `id | source | class (auto-fix, backlog, escalate) | severity (blocker, major, minor) | file:line | evidence (quote) | proposal | confidence`. New agents emit it. The Lead maps the existing agents' reports onto it during triage, and Stage 2 moves them onto it. The class is the Lead's call, not the agent's: agents propose, the Lead triages.

**The acceptance report (`acceptance.md`)** is archived with the change. Sections:
- Outcome: what the user can now do.
- Demo: a transcript from a throwaway data directory.
- Gates: exact counts.
- Reviews, one line each: agent, model and effort, findings by class.
- Auto-fixed.
- Backlogged, with IDs.
- **Decisions for you**, each with a recommendation.
- Team cost: the script's table for this change.
- Tier changes, if any.

Saving it in the repository makes the retro possible without transcripts.

**The code reviewer** (`model: opus`, `effort: high`, tools Read, Grep, Glob).
- Input, written by `/deliver`:
  - the change name and base commit;
  - a diff file in the session scratchpad (`git diff <base> -- . ':!openspec/changes'`);
  - the paths of the change's proposal, delta specs and tasks;
  - the instruction to read `.claude/rules/` and `CLAUDE.md`.
  Never the Lead's assessment.
- Rubric:

  | Category | Covers |
  |---|---|
  | `correctness` | the code gives wrong results |
  | `error-path` | unhandled, wrong or leaky errors |
  | `contract-drift` | the code does what no scenario says, or a scenario is not implemented |
  | `test-weakness` | an assertion that cannot fail, or a missing boundary. Proposes a mutation as file:line, change and the test expected to fail |
  | `readability` | a non-specialist reviewer would stumble |
  | `rule-violation` | quotes the rule |
  | `security` | input handling, paths, injection |
  | `simplification` | the same behavior with less code |

- Out of its lane: spec wording, ADR conformance, runtime behavior.
- Read-only, so it cannot run tests. The Lead runs proposed mutations: apply, delete `__pycache__`, run the named test, restore. The reason is a lesson from the last change, where a same-second restore reused stale bytecode.
- Rejected: the built-in `/code-review` skill. It is generic, its output is not in our format, and its model is not pinned.
- Rejected: giving the reviewer Bash. That would widen it to writes through the shell, and the diff file is enough.

**Model and effort tiers.** Tier order is haiku < sonnet < opus < fable. Each agent is either a *checker* (reviewers, QA, architect, stack evaluator) or a *maker* (none yet; Stage 3 adds them). Guardrails:
- A checker's default tier is at least every maker's.
- Raise effort before the model.
- No agent defaults to fable: it is a per-spawn raise for named cases.
- A tier change outside these rules escalates.

Frontmatter is the default; the roster's "raised by the Lead" column lists the per-spawn overrides. QA moves to sonnet / high as the first measured downgrade: its value comes mostly from black-box isolation and scripted scenarios. The retro checks whether exploratory findings fall. Defaults stay in frontmatter, not in the commands, so the format test can check one place.

**Cost tracking.**
- `scripts/agent_costs.py harvest`:
  - finds this repository's transcript folder from its path;
  - reads every subagent run and every main-session file;
  - prices each assistant message by its own model and prompt size, which matters for Haiku's 100K tier;
  - writes one row per run and model to `docs/team/agent-runs.csv`. The key is `run_id,model`, and a harvest replaces existing rows by key, so a running session is updated rather than duplicated. Rows whose transcript has gone are kept.
- Row columns: `run_id, date, change, agent, model, effort, messages, input, cache_write_5m, cache_write_1h, cache_read, output, web_searches, cost_usd`.
- `agent` is the `agentType`, or `lead` for the main session.
- `change` comes from a `[name]` prefix of the run description, otherwise `adhoc`. Lead rows are `session`. Attributing the Lead per change is out of reach without markers; G2 shows the Lead's session total.
- `effort` is the run's effort when every response used the same one, otherwise `mixed`.
- A model without a price gives an empty cost and a warning line.
- `scripts/agent_costs.py report [--change NAME] [--since YYYY-MM-DD]` prints a table per agent, model and effort: runs, total tokens, cost, cost per run. The totals line counts unpriced runs separately.
- Rejected: reading the completion notices. They cover background runs only and carry no model or cache split.
- Rejected: the `/cost` command. It covers the session only, with no split by agent.
- Rejected: an external tool or `ccusage`. That is a dependency, and the user prefers standard-library tooling.

**The retro** is a procedure in the skill, not a script. It reads the ledger report since the last retro and the `acceptance.md` files of the changes it covers. For each agent it computes:
- cost per run;
- accepted findings;
- dismissed findings;
- defects that escaped it: found later by QA, the user or another reviewer in its lane;
- builder red loops, once builders exist.

Its rules:
- **Down one step on trial for 2 changes** if all of the agent's accepted findings in the window were mechanical and none escaped. The trial is effort first.
- **Up one step** for any escaped blocker or major.
- **Revert a trial** if an escape is attributed during it.

The entry goes to `docs/team/retro-log.md` as `## R-nn date | changes covered | ledger rows`. A marker `docs/team/.retro` lists the archives covered, like `docs/architecture/.audited`. Allowed tier changes are edited into frontmatter and `roster.md` and reported in the next G2 under "Tier changes".

**CLAUDE.md wording.** The bullet "Commit or push only when asked. Use the scratchpad for temporary files." becomes:
- "Lifecycle: changes follow the `change-lifecycle` skill. The user approves a proposal (G1) and accepts the result (G2); between them do not ask. After "accept", commit, archive and commit. Fix in-scope findings without asking and escalate the rest. Push only when asked. Use the scratchpad for temporary files."

The net line count stays the same.

**Package tree** (tooling, outside the `tq` layers):

```
scripts/
  agent_costs.py          CLI: harvest | report (argparse, prints)
  team_lib/
    __init__.py
    transcripts.py        find the project folder, iterate runs -> RunUsage records
    pricing.py            load prices.json, price one message's usage
    ledger.py             read/merge/write agent-runs.csv, aggregate for report
```

These are plain functions and frozen dataclasses (`MessageUsage`, `RunUsage`, `Price`). There is no new abstraction, protocol or class hierarchy. The split follows the job:
- reading Claude Code's format, which changes when Claude Code changes;
- pricing, which changes when prices change;
- the ledger, which changes when the report changes.

Docstring contracts:
- `transcripts.project_dir(repo: Path, home: Path) -> Path` raises nothing and returns a path that may not exist.
- `transcripts.runs(project: Path) -> Iterator[RunUsage]` skips unreadable lines and counts them in `RunUsage.skipped`.
- `pricing.cost(usage: MessageUsage, prices: dict[str, Price]) -> float | None` returns None for an unknown model.
- `ledger.merge(existing, new) -> list[Row]` replaces by key and keeps the rest.

**Test strategy.** The change is tooling, so only unit tests apply. There is no behavior or end-to-end layer, because `tq` does not change.
- `tests/unit/test_agent_costs.py` uses synthetic transcripts built in `tmp_path`, shaped like the real records above but with invented values. It covers:
  - project-folder resolution;
  - prefix attribution and `adhoc`;
  - effort mode and `mixed`;
  - each price column and the Haiku long-prompt tier;
  - an unknown model;
  - malformed lines;
  - idempotent merge and the replace-by-key update;
  - report filters by change and since;
  - the `main()` exit codes.
- `tests/unit/test_team_docs.py` covers:
  - the frontmatter of every `.claude/agents/*.md`: known keys only, `model` and `effort` in their allowed sets;
  - the roster tier table equals the frontmatter;
  - the checker-at-least-maker guardrail and no fable default;
  - the `prices.json` schema, which includes `source` and `as_of`;
  - the ledger header;
  - retro-log headings;
  - every agent named in the commands and the skill exists;
  - the run-description prefix instruction is present in the commands that spawn agents.

Each test is seen failing before its code is written. Gates: ruff (`--no-cache`, the project's rule set), the existing pytest suite with the 90% branch coverage floor, and the traceability check and `openspec validate`, which are unaffected. mypy runs on `src/` only, as configured.

**ADR candidate:** ADR-15, *Agent team lifecycle, gates and model tiers*. It covers the two gates, the findings policy, the Lead as main session, the tiering guardrails and cost-based tuning. It extends ADR-12 and ADR-13 and is drafted with `/architect decide`, raised to fable / xhigh per the new roster.

## Risks / Trade-offs

- **The transcript format is internal to Claude Code and may change.** Mitigations:
  - the parser skips what it cannot read and reports counts;
  - a harvest that finds zero runs, when runs are expected, says so;
  - the tests document the shape it relies on.
- **List-price figures mislead on a subscription.** Every report heading says "API list-price equivalent". The retro compares roles relative to each other.
- **Lead cost is not per change.** G2 shows the Lead's session total, and the retro uses the ratio of agent cost to Lead cost. Markers per change are deferred.
- **The QA downgrade could hide defects.** It is the first trial and is reverted by the retro rule on any escape. A pre-release audit raises QA to opus.
- **Fewer user touchpoints means mistakes surface later.** Escalation classes are conservative: any scenario change, ADR conflict or irreversible step escalates. G2 lists every auto-fix.
- **New agent files may not register mid-session.** The first `/deliver` runs after a restart. The apply tasks note it.
- **The ledger grows by about ten rows per change.** That is acceptable for years, and the report filters by date.

## Migration Plan

There is no data to migrate. The first harvest back-fills every transcript still on disk, from 2026-11-25 onward, with `change` set to `adhoc` where no prefix exists. To roll back, revert the commit; the four agents fall back to opus with the session's effort.
