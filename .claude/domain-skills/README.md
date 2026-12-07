# Domain skills

This project's domain skills: what the subject matter expert knows about the product's
domain, from sourced research. They are the project's adapter, not the team core (ADR-40):
a copy of the core leaves them behind and starts this folder with this file only.

## Form

One folder per skill, `<name>/SKILL.md`, in a core skill's form (`skill-authoring`):

- frontmatter with `name`, equal to the folder name (lowercase letters, digits and
  hyphens), and `description`, what the skill covers and when to read it; no other field;
- a body under 500 lines; reference files, if any, one level deep in the folder;
- the date of its research, and a Sources section: each source with its title, URL and
  the date it was fetched, so a reader knows how old the facts are.

A skill here may name the product: it belongs to this project. No core file names a skill
here; an agent finds them through the map's `domain skills` key.

## Changing them

A new or rewritten skill is written evals first (`skill-authoring`); every edit gets the
prompt audit, since it becomes the expert's instructions (ADR-40 rule 6).
