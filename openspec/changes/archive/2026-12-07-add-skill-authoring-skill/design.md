# Design: add-skill-authoring-skill

## Interview

Asked 2026-12-07, one round; the answers:

1. **Who loads it:** every agent that edits team files. The user chose this over "the Lead
   only", which the Lead recommended.
2. **Evals:** light and required for a new or rewritten skill, agent or command file: 3
   realistic prompts run by subagents with and without the skill (or old against new), only
   assertions that tell the two apart, results in the change folder; small edits skip it; no
   eval suite or runner (recommended, chosen).
3. **Self-eval:** yes, this change runs the method on the new skill itself (recommended,
   chosen; adds about $2-5 and 10-20 min).
4. **Sources:** quote passages verbatim with the licence notices. The user chose this over
   "own words, cite by name", which the Lead recommended.

## Context

- ADR-30: an applied lesson's rule lives in a core skill. ADR-17: skills and agents are core
  and carry no project fact; ADR-21: the roster's by-path form lets an agent read a skill by
  path instead of loading it in frontmatter.
- `prompt-audit` checks an edit to a skill or agent after it is written; nothing says how to
  write it.
- Existing tests already check every skill's frontmatter, that every skill is used (listed by
  an agent or named in `change-lifecycle`), and that core files name no project fact
  (`tests/records/unit/test_team_profile.py`). The core scan reads every `*.md` under
  `.claude/skills/`; `LICENSE.txt` is not scanned.
- Sources: research.md (Area A) and Anthropic's skill-creator and plugin-dev
  skill-development, agent-development and command-development, all Apache-2.0.

## Decisions

### D1 The skill

`.claude/skills/skill-authoring/SKILL.md`, under 200 lines, no `allowed-tools`; the
description says what and when, in the team's form (what, then "Use when ..."). The Lead
writes the text at BUILD from the source reader's passages; this design lists the outline
only. Sections:

- **When to use.**
- **Skills.** Frontmatter: `name` equals the folder, lowercase letters, digits and hyphens,
  at most 64; `description` at most 1,024 characters, no XML tags, says what and when. Body
  under 500 lines. Reference files one level deep, each named with when to read it, a table
  of contents in one over 100 lines. No `allowed-tools` field. A core skill names no project
  fact and reads the profile and the map for them.
- **Agents.** `name`; a `description` with what and when; the fewest tools the role needs;
  `model` and `effort` from the roster's tiers; a `skills:` list, or a skill read by path for
  a mode; a body in the second person giving its inputs, lane, report format and work record.
- **Commands.** `description`, `argument-hint`, `allowed-tools`; the body is directives to
  the agent, with `$ARGUMENTS`.
- **Writing.** Imperative form in skills; explain the why instead of capitalised MUSTs; keep
  it lean; generalise beyond the examples; give a default rather than a menu; a rule that
  must always hold goes into a check or a hook.
- **Evals first.** When required (a new or rewritten skill, agent or command file; small
  edits skip). The steps: write 3 realistic prompts and draft assertions; run the baseline
  (no skill, or the old version) and the new version in parallel subagents writing to the
  scratchpad; grade each assertion per output; keep only assertions that tell the two apart;
  revise and rerun until the new version passes them; record the prompts, the assertions, a
  results table and what changed in `evals.md` in the change folder.
- **After writing.** The prompt audit at VERIFY (`prompt-audit`).

About 8 short verbatim quotes from the sources, each marked as a quote with its source's
short name (skill-creator, plugin-dev).

### D2 The licence files

In the skill folder: `LICENSE.txt` is the Apache-2.0 text as in skill-creator's folder,
"Copyright 2026 Anthropic, PBC."; `NOTICE.md` gives each source's URL, fetched 2026-12-07,
the passages quoted, and that they are excerpts placed among the team's own text, as
Apache-2.0 section 4(b) asks of modified files. Both sources are Apache-2.0 (plugin-dev's
LICENSE is the Apache License 2.0; research.md said MIT, corrected in the proposal).
`NOTICE.md` and `SKILL.md` name no project fact.

### D3 The loaders

- `.claude/agents/prompt-auditor.md`: frontmatter `skills:` gains `skill-authoring`; "What to
  look for" says a new or rewritten skill, agent or command file is judged against
  `skill-authoring` too.
- `.claude/agents/drafter.md`: body says that when the brief asks for the text of a skill,
  agent or command file, it reads `.claude/skills/skill-authoring/SKILL.md` first (by path,
  not frontmatter).
- `docs/team/roster.md`, Skills table: the prompt-auditor row adds `skill-authoring`; the
  drafter row adds "by path when drafting a skill, agent or command file: `skill-authoring`".
- `.claude/skills/change-lifecycle/SKILL.md`, Starting a change: one bullet: write or edit a
  skill, agent or command file with `skill-authoring`, a new or rewritten one evals first.
- `STRUCTURE.md`, the `.claude/skills/` entry: "one folder each with a SKILL.md file, and any
  licence and notice files its sources need".

### D4 The self-eval

Prompts:

- E1 a new skill (how this team writes commit messages);
- E2 a new agent (a read-only agent that checks the docs' links);
- E3 a new command (`/estimate`, which runs the effort-estimation skill on a backlog item).

Candidate assertions, kept only when they tell the runs apart:

- A1 name rules;
- A2 the description says what and when;
- A3 the description is at most 1,024 characters, no XML;
- A4 the skill body is under 500 lines;
- A5 no project fact in a core file;
- A6 the read-only agent has only read tools;
- A7 the agent sets model and effort and ends with a work record;
- A8 the command body directs the agent and uses `$ARGUMENTS` with an `argument-hint`;
- A9 a new skill comes with an evals plan;
- A10 rules give their reason.

Runs: general-purpose stand-ins on sonnet / medium, writing only to the session scratchpad;
the baseline runs are told not to read the new skill and start before it is written; the
with-skill runs come after; one grader run (sonnet) fills the results table. Results go in
`evals.md` in this folder.

## Test strategy

- Unit (records only; no product behavior): four tests in
  `tests/records/unit/test_team_docs.py`, beside `test_the_reviewers_list_the_diff_first_skill`:
  (a) the prompt-auditor lists `skill-authoring` in its frontmatter and its roster row;
  (b) the drafter reads `.claude/skills/skill-authoring/SKILL.md` by path in its body, not in
  its frontmatter, and its roster row names it; (c) `change-lifecycle`'s "Starting a change"
  section names `skill-authoring`; (d) the skill folder holds `LICENSE.txt` whose text starts
  with the Apache License Version 2.0 header, and `NOTICE.md` naming both source URLs;
  (corrected during apply, after the code review) (d) also checks the licence's copyright
  line and its end-of-terms line, and (e) a fifth test, in
  `tests/records/unit/test_team_profile.py`, checks that no skill's `SKILL.md` holds the
  literal arguments placeholder, which the loader would replace (the prompt audit's F-01).
- Existing tests already check the new skill's frontmatter, that it is used, and that core
  files name no project fact (`tests/records/unit/test_team_profile.py`).
- Behavior and end-to-end: none; `tq` does not change.
- Gates: ruff (`--no-cache`), mypy strict, 100% branch coverage of `src/` and `scripts/`,
  traceability, `openspec validate --all --strict`.
- Package tree: unchanged (README has no skills entry). No new abstraction.

## Estimate

Size: medium. Estimate: $10-21, 40-80 min (B-144's $8-16, 30-60 min, plus the self-eval).
Comparables: add-architecture-method-skills $15.49, lessons-into-skills $13.87,
research-team-skills $9.98.

## Risks

- This change: the prompt-auditor reads about 150-200 more lines per run. Likelihood low,
  impact low.
- This change: the licence notice is incomplete. Likelihood low, impact medium. Mitigation:
  D2 and test (d).
- This change: the edited drafter and prompt-auditor may run their old text in this session
  (L-37). Likelihood low, impact low; noted at G2.
- None outlives the change; no register entry is proposed.
