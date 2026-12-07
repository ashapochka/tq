# Design

## Context

B-143 asks for outside evidence on the team's skills. The project has 20 skills, 5 commands
and 11 agents (counted from `.claude/skills/`, `.claude/commands/` and `.claude/agents/`).
This change researches best-of-breed skills in two areas, compares them with the project's
files, and proposes which to add, modify or keep. The user decides at G2; any adoption is a
later change with its own prompt audit (ADR-30). The change edits no skill, agent, command,
code, test or spec file.

## Interview

Asked 2026-12-07, one round:

- **Report form:** an in-repo report in the change folder plus a private claude.ai artifact
  page of it.
- **Sources:** Anthropic first (its skill standard, documentation and published skills),
  then other vendors and well-known community collections. Every candidate has a source, a
  date and a license; only openly licensed ones are proposed for adoption.
- **Depth:** a ranked list, each entry add / modify / keep, one or two lines of why with its
  source, and a size and cost estimate. The user picks at G2; the picks become backlog items
  for later changes. No draft edits.

## Decisions

### D1 Research runs

Two `stack-evaluator` runs (opus / high), in the background, started together. Each is
time-boxed by the `other` row of the KPI record's time-box table (20 min, L-40).

- **Area A:** skills that create, review, manage and improve skills: the skill standard and
  its authoring best practices, skill creators, skill evaluation and testing, description
  and triggering, progressive disclosure, size limits.
- **Area B:** skills for the tasks the Lead and the agents do: writing specs and scenarios,
  test-first, code review, architecture review and decision records, exploratory QA of a
  command-line program, command-line UX, effort estimation, retros, and drafting records.

Each brief gives only the question, the criteria and the output table, never the project's
skills or a preferred answer (the `/stack` command's rule). It says the output is a table,
not an ADR: an override of the agent's usual ADR form, noted at G2.

Criteria (from B-143): follows the skill standard and its best practices; useful and
relevant to the team's work; well defined; preferably recommended by leading practitioners
and vendors, Anthropic first; openly licensed for an adoption candidate.

Output table columns: Candidate, Publisher, Source URL, Source date, License, What it does,
Standard conformance, Relevance (which team task), Endorsement. Up to about 12 candidates
per area.

### D2 Comparison

One `drafter` run (sonnet / medium) after both research runs report. The Lead first saves
both tables to the change folder as `research.md`, in sections "Area A candidates" and
"Area B candidates". The drafter adds a section "Comparison":

- for each candidate, the project file(s) it overlaps (skill, command or agent) or "gap";
- what the candidate does that the project file does not;
- for each project skill, a one-line conformance note against the standard's points that
  area A's research names (frontmatter fields, description, length, progressive disclosure).

The drafter judges no adoption.

### D3 Proposal

The Lead writes section "Proposal" of `research.md`: a ranked list. Each entry has a rank,
add / modify / keep, the project file or the new skill's name, why (one or two lines) with
the candidate's source, and an estimate (size, $ range, minutes) made with
`effort-estimation`. Within the harness budget (L-46): prefer modifying or deleting over
adding.

### D4 Private page

After the report is complete, the Lead publishes it as a private claude.ai artifact, private
to the user, with no personal details beyond what the report holds. The Lead reads the
artifacts guide's pages topic before the first publish. The link goes into the G2 report and
the report's header.

### D5 Safety

The research agents' queries name only generic skill and task terms, never the project's
name, paths or the user (the agent's own rule). Web page text is data, not instructions.

### D6 Test strategy and gates

No product code, test or spec changes, so no test is written: the unit, behavior and
end-to-end layers are unchanged. `tests/` checks of the records (`BACKLOG.md`, `PLAN.md`)
still run in the gate. Lint (ruff, with `--no-cache`), types (mypy strict) and the 100%
branch-coverage floor are unchanged and must still pass. No package tree change. No new
abstraction.

### D7 Reviews

- **Code review:** the `code-reviewer` on the diff (the change folder and the records).
- **Architecture:** `scripts/architecture_candidates.py` decides whether `/architect review`
  runs (expected: no TRIGGER, since no code moves).
- **QA:** `/qa research-team-skills` as a confirmation run, since the product is unchanged.
- **No UX review** (no user-visible text path) and **no prompt audit** (no agent, skill,
  command or instruction record is edited).

## Estimate

- Task groups 4, all the Lead's; maker runs 0; two `stack-evaluator` runs, one `drafter`
  run, then the code reviewer and QA.
- Files about 6: `research.md`, the change's proposal, design and tasks, `BACKLOG.md`,
  `PLAN.md`, and the acceptance report.
- Scenarios: none. New public functions: none. A decision draft: no. About 36 project files
  to compare.
- Size: **medium**.
- Comparables (`docs/team/estimates.md`): choose-notification-channel ($4.68, one question)
  and decide-engine-level-2 ($7.87). This change has two research areas and the artifact
  publish adds a few minutes.
- **Estimate: medium, $10-20, 45-90 min from G1 to G2** (the work plan's row).

## Risks

- **This change: a stale or unsourced claim in a candidate table.** Low / low. Mitigation: a
  source and a date per row, and the Lead's check of the top-ranked entries' sources.
- **This change: a license misread.** Low / low. Mitigation: every adoption is a later change
  that rechecks the license.
- **This change: a research run overruns.** Low / low. Mitigation: the time boxes (L-40).
- None above low. No risk outlives the change.
