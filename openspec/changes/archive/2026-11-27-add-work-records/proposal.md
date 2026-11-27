# Proposal

## Why

The cost ledger (`docs/team/agent-runs.csv`) says what each agent run cost and which change it belonged to, by the `[<change-name>]` prefix of its description. It does not say what the run did, or which backlog item it served. A change often closes several items (the next product change will close B-19, B-21 and B-31), so neither the retro nor G2 can show an agent's contribution per backlog item, only its spend per change. B-30 asks for a short structured work record at the end of each agent run, kept beside the ledger. Its trigger has fired: Stage 3 (B-28) is archived, and the user chose it as the next change at the G1 of add-builder-agents.

## What Changes

- **Every agent ends its final report with a work record**: three short lines saying which backlog items the run served, which tasks it did, and which findings it raised. A new core skill, `work-record`, gives the format; every agent lists it in its skills.
- **The Lead tells each agent which backlog items its run serves**, in the spawn prompt: the change's items, or the task group's. The agent copies them; it does not choose them.
- **`agent_costs.py harvest` also writes `docs/team/work-records.csv`**: one row per agent run, with the change, the agent, the backlog items, tasks and findings from the record, and the files the run wrote. The files are not self-reported: harvest reads them from the run's Write and Edit calls in its transcript, so they cannot be misremembered. Like the ledger, rows outlive Claude Code's transcript cleanup.
- **A new report, `agent_costs.py work`**, groups runs per backlog item and agent: runs, cost (joined from the ledger), tasks, findings raised and files written. It takes `--change`, `--since` and `--item B-nn`. Runs without a record (every run before this change, the Lead's sessions) show under "no item", so nothing is silently dropped.
- **The lifecycle uses it**: G2's "Team cost" section adds `work --change <name>`, and the retro reads `work --since <date>` beside the cost report.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` does not change, so the change sets `skip_specs: true`.

## Assumptions

- A run that serves several backlog items shows its full cost under each item; the report's total counts each run once. Splitting a run's cost between items would be a guess.
- The Lead's own work is not recorded per item: one Lead session spans several changes, and its cost is already reported per session.
- Files changed through Bash are not seen. The makers' Bash is limited to the gates by their hooks, and the QA engineer's runner writes only to throwaway directories, so in practice the Write and Edit calls are the whole picture.
- "Findings accepted" stays where the Lead already records it, the acceptance report's Reviews table (per agent: auto-fixed, backlog, escalated, dismissed). See the G1 question.

## Impact

- New: `.claude/skills/work-record/SKILL.md`; `scripts/team_lib/work.py`; `docs/team/work-records.csv` (written by harvest); unit tests for both.
- Changed:
  - `scripts/team_lib/transcripts.py` also reads each run's final report and the files it wrote;
  - `scripts/agent_costs.py` writes the work records at harvest and gains the `work` report;
  - all eight agent definitions list `work-record` and say to end with it;
  - the lifecycle skill (starting agents, G2, retro), `docs/team/roster.md` (Skills table), `STRUCTURE.md` and `docs/team/profile.md` (the new file and report).
- Prompt audit: required, because agent definitions and skills change (ADR-13, ADR-17).
- Decision: none new. This extends ADR-15's cost ledger, which already reads the run transcripts; the record format is a skill, as the findings format is.
- Backlog: completes B-30. B-36 (every open defect names its backlog item) is related but has its own trigger and stays open.
