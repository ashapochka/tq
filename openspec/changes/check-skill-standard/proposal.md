# Proposal

## Why

`skill-authoring` (Skills) states limits for every skill: a name of lowercase letters,
digits and hyphens of at most 64 characters; a description of at most 1,024 characters, with
no XML tags, that says when to use the skill; a body under 500 lines; reference files one
level deep, each named in `SKILL.md`, a table of contents in one over 100 lines, none naming
another. No check holds them. The existing check,
`test_every_skill_has_a_name_and_description_and_no_tools`, only tests that `name` equals the
folder, that a description exists and that there is no `allowed-tools`. research-team-skills'
rank 2 says a rule that must always hold belongs in a check; it would have caught the size of
`change-lifecycle`, which split-change-lifecycle (B-146) has now brought within the limits
(B-147). Two edits go with it: `prompt-audit` audits these points on every skill edit, not
only on a new or rewritten file, and `mutation-spot-check`'s description says what the skill
does but not when to use it.

## What Changes

- **The skill test checks every skill** against the limits above: the core skills
  (`.claude/skills/*/SKILL.md`) and the project's domain skills
  (`.claude/domain-skills/*/SKILL.md`), nine checks, each reported as a problem string
  `<skill name>: <what>` (design D1).
- **Two helpers** in `tests/support/team_files.py`: `skill_folder_files` and
  `skill_standard_problems` (D2).
- **Tests of the checker** on samples that break each check first, and the repository test
  `test_every_skill_meets_the_standard` (D3).
- **`mutation-spot-check`'s description** says when to use the skill (D4).
- **`prompt-audit`'s `authoring-standard` category** covers the standard's points for every
  edited skill, and the loader, tools and evals record only for a new or rewritten file (D4).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` and its specs do not change (`skip_specs: true`).

## Impact

- Backlog: B-147
- Tests (test engineer, one run): `tests/records/unit/test_team_profile.py` and the helpers in
  `tests/support/team_files.py`.
- Lead: `.claude/skills/mutation-spot-check/SKILL.md`, `.claude/skills/prompt-audit/SKILL.md`.
- Not changed: the product, its specs, `src/`, `scripts/`, the gate command; no ADR and no map
  entry changes.

## Assumptions

No interview was held: the backlog item, the research and the standard answer the scope.

- A1 The domain skills are checked too: `skill-authoring` says a domain skill is written like
  any other skill; they all pass today.
- A2 "Says when" is checked as: one sentence of the description starts with `Use ` (the 25
  skills today use `Use when`, `Use for`, `Use at` or `Use before`; only `mutation-spot-check`
  has none).
- A3 The body limit follows `skill-authoring`'s wording "under 500 lines": a body of 500 lines
  or more fails. The body is the text after the frontmatter's closing `---`.
- A4 A table of contents is a line `Contents:` or a heading `## Contents` within the reference
  file's first 20 lines (the form `change-lifecycle`'s `agents.md` and `build.md` use).
- The change lands after split-change-lifecycle (B-146), so `change-lifecycle` passes.
- One test-engineer run is enough: one test file and one support module.
