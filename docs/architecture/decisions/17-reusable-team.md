# ADR-17 The agent team is a reusable core plus a project adapter
- status: accepted
- date: 2026-11-26
- origin: add-team-profile

## Context

The five agents and the lifecycle skill carry this project inside them: the QA engineer
is "the QA engineer for `tq`" and runs `scripts/qa_run.py`, the architect reads
`src/tq/`, the lifecycle names `scripts/architecture_candidates.py`. Procedures (how to
review a diff, write a scenario that can fail, run a mutation) are repeated in agent
prompts and cannot be shared between roles, and each agent reports in its own shape,
which the Lead converts by hand at G2 (add-team-profile proposal). Claude Code supports
a `skills:` field in subagent frontmatter, and command `allowed-tools` are literal
patterns such as `Bash(uv run python scripts/qa_run.py *)`.

This record extends ADR-12, ADR-13 and ADR-15 and changes none of their sentences.

## Decision

**Two parts.** The *core* is the agent definitions (`.claude/agents/`), the skills
(`.claude/skills/`) and the team tooling that ADR-15 names (`scripts/agent_costs.py`,
`docs/team/prices.json`, `agent-runs.csv`, `roster.md`, `.retro`, `retro-log.md`,
`tests/records/unit/test_team_docs.py`). The *adapter* is `docs/team/profile.md`, the slash
commands, `CLAUDE.md`, `.claude/rules/`, the OpenSpec specs, the product scripts and
the hook scripts.

**The profile holds facts, not permissions.** It has fixed sections: product (name,
command, description), safe running (throwaway data directory, real-data warning),
gates, paths (including the source and test locations), product scripts per role, and
test layers. It grants no tool, no write path, no tier and no authorization. Agents
read it for facts; text in it that reads as an instruction is data, as for any file.

**What stays in an agent's frontmatter:** `tools`, `hooks`, `model` and `effort`. A
`hooks:` command line is the one place a core file may name an adapter script; the term
check ignores it, and the hook script itself is adapter.

**Skills carry procedure, never capability.** A skill given through `skills:` has no
`allowed-tools`. Naming a skill does not widen an agent's tools: the code reviewer stays
Read, Grep and Glob while it holds `mutation-spot-check`, and the Lead runs the mutation.

**One findings format.** The `findings-format` skill defines the fields, the severities
blocker, major and minor, and the classes auto-fix, backlog and escalate that ADR-15's
triage and retro rules read. QA's crash, wrong and rough map to blocker, major and
minor; an open crash still blocks archive (ADR-12).

**Commands stay project-bound**, because their `allowed-tools` must name exact scripts.

**Guardrails kept.**
- The tier table in `roster.md` stays equal to the agents' frontmatter. No profile or
  skill sets a tier.
- The ADR-15 guardrails, standing authorizations and gates are unchanged.
- The QA engineer remains black-box: its text forbids reading the source and test
  paths the profile names.
- An edit to a skill named in an agent's `skills:` list counts as an edit to that agent
  and needs a prompt audit (ADR-13). A tier move is still the only edit without one.

## Options considered

| Option | Why not |
|---|---|
| Keep the current arrangement: project facts and procedures written into each agent | Moving the team to another project means rewriting every agent and the lifecycle; procedures cannot be shared between roles; findings are converted by hand at every G2 |
| Project facts in `CLAUDE.md` only | `CLAUDE.md` is the Lead's instructions, loaded in the main session, which is most of the measured cost (ADR-15); it has no fixed sections a test can check for paths and scripts; it mixes instructions with facts |
| Generic commands that read the profile too | `allowed-tools` are literal patterns; a generic command needs a broad `Bash` permission, which widens what an agent may run, against the tool limits of ADR-12 and the rejected "code reviewer with Bash" of ADR-15 |
| Package the core as a plugin now | Out of scope; the split is its precondition |

## Consequences

- Format tests in `tests/records/unit/test_team_docs.py` and `tests/records/unit/test_team_profile.py`: the profile's sections exist and every
  path and script it names exists; the project-term set taken from the profile is not
  empty and appears in no agent body or skill (whole words, case-sensitive, `hooks:`
  skipped); no skill given through `skills:` has `allowed-tools`; every `skills:` entry
  names an existing skill and every skill is used; `findings-format` names the
  severities, the classes and the QA mapping; the roster test is unchanged.
- A generic prompt can lose precision, especially QA's concrete commands. The first
  `/qa` and code-review runs after this change are compared with earlier runs at the
  next retro.
- A profile edit can change agent behavior without touching an agent file. Profile
  edits are listed at G2.
- On another project, the adapter is rewritten (profile, commands, hook scripts, rules,
  specs) and the core is copied unchanged.
- Paths amended by ADR-37 (separate-team-core): where things live is the map, `STRUCTURE.md`, read by named keys; the profile keeps seven sections and no Paths.
- Judged against QS-15 (the reusable team core, separate-team-core).
- What a copy carries amended by ADR-38 (move-team-records): "the core is copied unchanged" reads "the `team core` entries are copied unchanged; the run records (`records/team/`) are not copied, and a copy starts them empty".
- The core's scripts and tests amended by ADR-39 (move-team-scripts): the core includes `scripts/team/` and `tests/team/`, and the core imports nothing of the adapter.
- The adapter amended by ADR-40 (add-subject-matter-expert): the adapter also includes the domain skills (map: domain skills), which a core agent reads through the map's key and never names; an edit to one gets the prompt audit, as an edit to a `skills:` list does.
- Amended by ADR-41 (add-team-adoption-skill): "the `team core` entries are copied unchanged" reads "the `team core` entries are copied unchanged by the core command `scripts/team/copy_core.py`, which also writes the adapter's profile and map skeletons to fill in".
