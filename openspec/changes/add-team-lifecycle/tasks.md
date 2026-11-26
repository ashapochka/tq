# Tasks

## 1. Team documents and agent frontmatter (tests first)

- [x] 1.1 Write `tests/unit/test_team_docs.py`:
  - every `.claude/agents/*.md` has frontmatter with only known keys (the documented set: `name`, `description`, `tools`, `disallowedTools`, `model`, `effort`, `permissionMode`, `maxTurns`, `autoCompactWindow`, `skills`, `mcpServers`, `hooks`, `memory`, `background`, `omitClaudeMd`, `isolation`, `color`, `initialPrompt`, `experimental`; corrected during review to the full documented set), and `model` and `effort` are present and in their allowed sets;
  - the tier table in `docs/team/roster.md` equals each agent's `model` and `effort`, with one row per agent file;
  - the guardrails: no agent defaults to fable, and every checker's tier is at least every maker's;
  - the `docs/team/prices.json` schema: per model, the five prices as non-negative numbers, an optional long-prompt tier, and `source` and `as_of`;
  - the `docs/team/agent-runs.csv` header;
  - the `docs/team/retro-log.md` headings (`## R-nn YYYY-MM-DD | changes: ... | rows: ...`);
  - every agent named in `.claude/commands/*.md` and the lifecycle skill exists;
  - every command that starts an agent tells the Lead to prefix the run description with `[<change-name>]`.

  Include checker tests on small samples: an unknown key, a misspelled `efffort`, a bad model, a table mismatch, a fable default. Run `uv run pytest tests/unit/test_team_docs.py` and confirm it fails because `docs/team/` does not exist and the agents have no `effort`.
- [x] 1.2 Write `docs/team/roster.md`:
  - roles and responsibilities, with the form of each role;
  - the RASI;
  - the tier table with the checker or maker kind, default model and effort, and the "raised by the Lead" column;
  - the guardrails;
  - the escalation and retro rules;
  - the standing authorizations, with the date they were approved.

  Also write `docs/team/prices.json` (the table in design.md, with its source and date, and Haiku's cache read marked assumed), `docs/team/agent-runs.csv` (header only), and `docs/team/retro-log.md` (header, no entries). Set `model` and `effort` in the four existing agents as in the proposal. Change nothing else in them. Run the tests: only the code-reviewer row and the command checks should still fail.

## 2. Cost tracking (tests first)

- [x] 2.1 Write `tests/unit/test_agent_costs.py` with synthetic transcripts built in `tmp_path`, shaped like the real records described in design.md:
  - project-folder resolution from a repository path;
  - a subagent run, with its meta, and a main-session file;
  - `[name]` prefix attribution, `adhoc` and `session`;
  - the effort mode and `mixed`;
  - pricing of each usage column, and the Haiku over-100K tier at 100,000 and 100,001 prompt tokens;
  - an unknown model, which gives an empty cost and a warning;
  - malformed and non-assistant lines, which are skipped and counted;
  - harvest twice, which gives the same CSV;
  - a grown run, which replaces its row;
  - a run whose transcript is gone, which keeps its row;
  - report filters `--change` and `--since`, and the unpriced count in the totals;
  - exit codes of `main()`: 0, 1 for no transcripts folder, 2 for bad arguments.

  Run it and confirm it fails because the modules do not exist.
- [x] 2.2 Implement `scripts/agent_costs.py` and `scripts/team_lib/` (`transcripts.py`, `pricing.py`, `ledger.py`): standard library only, each file at most 200 lines, Google-style docstrings with the contracts in design.md. Run the tests until they pass. Mutation-check, clearing `__pycache__` before each run:
  - price cache reads at the input rate;
  - drop the Haiku tier;
  - append instead of replacing by key;
  - ignore the description prefix.

  Confirm a named test fails for each, then restore. Run `uv run pytest tests/unit/test_architecture.py` for the size limit.
- [x] 2.3 Run `uv run python scripts/agent_costs.py harvest` and then `report` on the real transcripts. Check one run by hand against its JSONL: tokens and cost. Report the back-filled totals per agent, model and effort, and any unpriced model or skipped lines.

## 3. The code reviewer and the lifecycle

- [x] 3.1 Write `.claude/agents/code-reviewer.md`:
  - frontmatter: tools `Read, Grep, Glob`, `model: opus`, `effort: high`;
  - the role, its inputs, what it reads (`CLAUDE.md`, `.claude/rules/`, the change's proposal, delta specs and tasks, the diff file, the touched files);
  - the rubric from design.md;
  - the shared findings format;
  - mutation proposals as file:line, change and the test expected to fail;
  - what it does not judge.

  Confirm there is no Bash, Write or Edit in `tools`. Run the team-doc tests: the roster row should now pass.
- [x] 3.2 Write `.claude/skills/change-lifecycle/SKILL.md`. It holds:
  - the phases from intake to learn;
  - the G1 brief template;
  - the `acceptance.md` template with its sections;
  - the findings format and the three-class policy with examples;
  - the fast lane;
  - the per-spawn tier overrides and escalation rules, pointing at `docs/team/roster.md` rather than copying it;
  - the run-description prefix;
  - the mutation-run steps;
  - the close steps;
  - the retro procedure with its rules, marker and log entry.

  Write `.claude/commands/deliver.md`. Its `allowed-tools` are limited to the gates, `git diff`, `git status`, `git log`, the named scripts, `openspec instructions|validate|status`, the bytecode cleanup used by mutation runs, Read, Grep and Glob, plus Edit and Write because BUILD writes code (corrected during review). It loads the skill and runs BUILD through G2 for `$ARGUMENTS`.
- [x] 3.3 Add the `[<change-name>]` run-description instruction to the agent-start step of `/qa`, `/spec-review`, `/architect` and `/stack`. Change nothing else in them. Run `uv run pytest tests/unit/test_team_docs.py` until it passes.
- [x] 3.4 Update the guidance:
  - in `CLAUDE.md`, replace the "Commit or push only when asked" bullet with the lifecycle and authorizations wording from design.md, and confirm the line count does not grow;
  - in `openspec/config.yaml`, add a tasks rule (the final group includes a `code-reviewer` pass on the change's diff, and its report) and an archive guideline (write `acceptance.md`, run `agent_costs.py harvest`, and include the change's cost table);
  - verify both with `openspec instructions tasks --change add-team-lifecycle --json` and `openspec instructions archive --change add-team-lifecycle --json`.

## 4. Integration

- [x] 4.1 Draft ADR-15 with `/architect decide` (raised to fable / xhigh per the roster at the time; the user then limited fable to `audit`. Run prefixed `[add-team-lifecycle]`). Write it as `proposed`, add it to the index, and run `uv run pytest tests/unit/test_arch_docs.py`. It becomes `accepted` at G2 if the user accepts the change.
- [x] 4.2 Run every gate in `CLAUDE.md` and report exact counts.
- [x] 4.3 Run the new `code-reviewer` on this change's diff, with input built as `/deliver` would build it. Triage the findings by the policy, fix the in-scope ones, re-run the gates, and report the findings per class. If the agent is not registered yet, use a general-purpose stand-in given the agent file as its instructions, say so, and repeat with the real agent after a restart.
- [x] 4.4 Run `/architect review add-team-lifecycle` (it stops by itself without a TRIGGER) and `/qa add-team-lifecycle`, which is the scripted pass, since there is no user-visible change. Report both exactly.
- [x] 4.5 Run `uv run python scripts/agent_costs.py harvest` and `report --change add-team-lifecycle`. Write `openspec/changes/add-team-lifecycle/acceptance.md` from the template, with Stage 2 and Stage 3 proposed as backlog items with triggers. Present it as this change's G2.
