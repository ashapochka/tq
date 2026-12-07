---
name: skill-authoring
description: How to write a skill, an agent file or a command file to the standard - frontmatter, size, what loads when, the writing style - and how to test a new or rewritten one against a baseline, evals first. Use when writing, rewriting or editing a skill, agent or command file, or drafting its text.
---

# Skill authoring

The team improves itself by editing its instruction files, and every agent that loads one
follows it literally. Write each file for that reader: an agent with only its own tools,
inputs and the files it is told to read, who cannot ask what was meant.

Quoted passages come from Anthropic's skill-creator and plugin-dev skills (Apache-2.0; see
`NOTICE.md` in this folder). The rest is the team's own text.

## Which files this covers, and when evals are required

| File | Where | Evals first |
|---|---|---|
| A skill | its own folder, `SKILL.md` | new or rewritten |
| An agent | one file in the agents folder | new or rewritten |
| A command | one file in the commands folder | new or rewritten |

A rewrite replaces most of a file's body or its structure, or adds a new section of
rules. Every other edit (one or a few rules, steps or loader lines, a reference, a word
or a number) is a small edit: it skips the evals, and the prompt audit still reads it.

A rewrite is made inside a change, whose folder holds its evals record; one that comes up
at a retro or a grooming becomes a planned change. A retro's split of a grown skill by
kind of work (`team-retro`, step 5) that moves text without changing it is a small edit:
the prompt audit reads it, and it skips the evals.

## Skills

- **Frontmatter.** `name` equals the folder name: lowercase letters, digits and hyphens,
  at most 64 characters, no leading, trailing or doubled hyphen. `description` is at most
  1,024 characters, has no XML tags, and says what the skill does and when to use it. No
  other field: a core skill grants no tools.
  > include both what the skill does AND specific contexts for when to use it. All "when
  > to use" info goes here, not in the body. (skill-creator)

  The team's form: a noun phrase that says what, then a sentence "Use when ...".
- **Size.** The description loads at every start; the body loads when the skill is used.
  Keep the body under 500 lines.
  > Keep SKILL.md under 500 lines; if you're approaching this limit, add an additional
  > layer of hierarchy along with clear pointers about where the model using the skill
  > should go next to follow up. (skill-creator)
- **Reference files** sit one level deep in the skill's folder. `SKILL.md` names each one
  and when to read it; a reference file over 100 lines starts with a table of contents.
  > Information should live in either SKILL.md or references files, not both.
  > (plugin-dev)
- **A loader, in the same change.** A skill nobody loads changes nothing. A new skill is
  listed in an agent's `skills:` or read by path in its body (either way also in that
  agent's roster row, the by-path form as the roster shows it), or named by the process
  skill (`change-lifecycle`) at the step that uses it. A project's domain skill is the
  exception: it lives in the domain skills folder (map: domain skills), and an agent that
  cites that key finds it there, so no core file names it (ADR-40); it is written evals
  first like any other skill. Write the loader with the skill; when you only draft
  the file, name the loader it needs and where, next to the draft, and leave the evals to
  whoever starts the agents.
- **No project facts in a core skill.** The product's name, its command, its scripts and
  the paths of its source and specs live in the project profile and the map; a core skill
  names the profile section or the map key instead. Paths of the team's own files are not
  project facts. This holds for examples too: write `<change-name>` and `B-nn`, not a
  real change, item or count of this project, since the skill travels to projects that
  have none of them.

## Agents

- **Frontmatter.** `name` equals the file name. `description` says what the agent does and
  when to start it, and whether it is read-only or a maker with a lane.
- **Tools.** Give the fewest the role needs: a checker gets only the read and search tools;
  a maker gets write tools and a hook that holds it to its lane.
  > **Best practice:** Limit tools to minimum needed (principle of least privilege)
  > (plugin-dev)
- **Model and effort** come from the roster's tiers, not from the writer's guess: a new
  agent gets its rows in the roster (its role, its tier and its skills) in the same
  change, with a tier inside the roster's guardrails that the user agrees at PROPOSE.
  Change a tier only as the roster says.
- **Skills.** List in `skills:` the skills every run needs; a skill only some modes need is
  read by its path in the body, so the other runs do not load it.
- **Body.** Write it in the second person ("You are ..."). Say what the prompt gives, what
  to read, the lane (what it may write, or that it writes nothing), what is out of the
  lane, the report's format, and that the report ends with a work record.

## Commands

- **Frontmatter.** `description` (one line, what the command does), `argument-hint` (the
  arguments, for autocomplete) and `allowed-tools` (the fewest the command needs).
- **Body.** It becomes the agent's instructions when the user types the command.
  > Write commands as directives TO Claude about what to do, not as messages TO the user.
  > (plugin-dev)

  Use the arguments placeholder (a dollar sign followed by `ARGUMENTS` in capitals, as the
  existing command files show) for what the user typed; say what to do when it is missing
  or wrong. A skill's text never holds the placeholder itself: the loader replaces it
  with the arguments of the call, so the rule would arrive blank.
- A command that starts an agent gives it the inputs its agent file names, and no opinion
  of the work.

## Writing

- Use the imperative in skills and the second person in agent bodies. Give a default, not
  a menu of options.
- Explain the reason for a rule; the reader then applies it to cases the text did not
  name.
  > If you find yourself writing ALWAYS or NEVER in all caps, or using super rigid
  > structures, that's a yellow flag — if possible, reframe and explain the reasoning so
  > that the model understands why the thing you're asking for is important.
  > (skill-creator)
- Keep it lean: add only what the reader would not do by itself.
  > Remove things that aren't pulling their weight. (skill-creator)
- Write the rule, not the example: a file that only works for the cases it was tested on
  fails on the next one.
- A rule that must hold every time goes into a check or a hook, not only into prose.
- State each rule in one place and point to it from the others; two copies drift.

## Evals first

Test a new or rewritten file against a baseline before it is merged. A file nobody tested
may change nothing, or change the wrong thing.

1. **Prompts.** Write 3 realistic prompts, the kind of request the file's reader really
   gets. Cover each kind of file the change writes.
2. **Assertions.** Draft what a good result does, each one checkable by reading the
   output: a field, a limit, a step taken or left out.
   > Good assertions are objectively verifiable and have descriptive names (skill-creator)
3. **Baseline.** Before writing (a new file) or before editing (a rewrite), run each prompt
   in a subagent without the file, or with a copy of the old version. Start all runs in
   one turn; each writes only to the scratchpad.
   > - **Creating a new skill**: no skill at all.
   > - **Improving an existing skill**: the old version. (skill-creator)
4. **Write the file**, then run the same prompts with it, the same way.
5. **Grade.** Check every assertion on every output. Drop an assertion that passes or fails
   for both: it tells the two apart in nothing.
   > assertions that always pass regardless of skill (non-discriminating) (skill-creator)
6. **Revise and rerun** until the new version passes the assertions that are left, or say
   why one is left failing.
7. **Record** in `evals.md` in the change folder: the prompts, the assertions (kept and
   dropped, with the reason), a table of the results per run, and what the file changed
   after grading.

The runs cost money: use a cheaper tier for them than for the writing, and keep to 3
prompts unless one kind of file needs its own.

## After writing

The prompt audit (`prompt-audit`) reads every edit to these files, at the point the
process skill sets: it checks how the text is written, against the files it touches. The
evals check that the text changes what the reader does.
