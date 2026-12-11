---
name: prompt-audit
description: What to check when auditing edits to a team's instruction files - contradictions, steps an agent cannot follow, ambiguous instructions, project facts in core files, formats that disagree with what reads them, stale references and duplicates that drifted. Use when auditing agent, skill, command or team-record edits.
---

# Prompt audit

An instruction file is read by an agent that cannot ask what was meant. Audit each
changed instruction as that agent would meet it: with only its own tools, its inputs and
the files it is told to read.

Read the diff first, then each file it touches where a finding needs context: the other
instructions of the same agent or skill, the skills an agent names, the files a step
cites, and the test or script that reads a format the instruction describes.
When a changed instruction moves, adds or removes a step that a guard hook enforces (a
hook that denies a command or a write), read that guard's script too, and check that the
step still passes it.

## Rubric

Each name below is a finding category.

- `contradiction`: two instructions that disagree, in one file or between a changed line
  and a file it touches. Quote both. Two wordings of the same rule that agree are not a
  contradiction.
- `unfollowable-step`: a step the agent cannot carry out with its tools, inputs or write
  lane (a read-only agent told to write, a step that needs an input the brief does not
  give), a step that a guard hook denies for that agent (a command form or a write the
  hook refuses), or a reference to a file, script, option, heading or skill that does not
  exist. Check the reference and the guard; do not assume either.
- `ambiguous-instruction`: two reasonable readings that lead to different actions, a term
  the files never define, or a trigger with no test ("when needed", "if relevant").
- `core-leak`: a project fact (the product's name or command, a product script, a path of
  the product's source or specs) written into the core instead of the project profile or
  the map, which the core reads for such facts (a location by its key in the map). The
  core is the agents, the skills and the team's own tooling and records (the roster, the
  lessons record, the retro log, the cost script with its ledger and prices, and the test
  of the team docs). The adapter is the profile, the map (`STRUCTURE.md`), the commands, the project instructions, the conventions, the specs, the product scripts
  and the hook scripts, and it may name project facts. Paths of the team's own files are
  not project facts. A `hooks:` command line in an agent's frontmatter may name an adapter
  script.
- `format-drift`: a format an instruction describes (a heading, a record line, a table,
  a field order) that disagrees with the test or script that reads or checks it. Quote
  both sides.
- `stale-reference`: a pointer to a section, step number, lesson, decision or skill that
  moved, was renamed or no longer says what the pointer claims.
- `duplicate-drift`: one rule stated in two places that now differ. Name the one that
  should hold the rule and propose that the other point to it.
- `authoring-standard`: a skill, agent or command file that misses the standard in
  `skill-authoring` where no category above fits: for every edited skill, its frontmatter
  (the name's form, equal to its folder name; a description of at most 1,024 characters,
  with no XML tags, that says when to use the skill; no field but `name` and
  `description`), its body under 500 lines and its reference files (one level deep,
  each named in `SKILL.md`, a table of contents in one over 100 lines, none naming
  another); for a new or rewritten file, also its loader, tools and evals record, and for
  an agent or command file its frontmatter as `skill-authoring` gives it.

## Not findings

- Wording preferences and style, when the instruction can be followed as written.
- A tier-only edit (model or effort in an agent's frontmatter and its roster row).
- A rule the user decided: the audit says how an instruction is written, not whether the
  team should work differently. Raise a rule that cannot be followed as written as
  `unfollowable-step`, quoting it.

## Severity

- **blocker**: an agent following the text would change or lose the user's real data, or
  switch off a guard.
- **major**: an agent following the text would do the wrong work, skip a required step,
  or break a gate or a lane; a format that fails its test.
- **minor**: a reader would hesitate or need a second file to be sure, but the right
  action is still the likely one.
