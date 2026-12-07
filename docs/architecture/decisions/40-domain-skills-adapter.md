# ADR-40 A project's domain skills are adapter: they live in their own folder, named by the map's `domain skills` key, and a core agent finds them through it
- status: accepted
- date: 2026-12-07
- origin: add-subject-matter-expert

## Context

- B-155 (`BACKLOG.md`) adds a read-only core agent, `subject-matter-expert` (SME), that consults on the product's domain. Its domain skills cover scheduling, task management, task notifications and the market of task trackers. The user decided at this change's PROPOSE interview that the agent is team core (ADR-17: no project fact) and that its domain skills are adapter.
- The core is the set of map entries with the key `team core`, and `.claude/skills/` is one of them (ADR-38 rule 1; `STRUCTURE.md`, the `.claude/skills/` entry). The checks read a folder entry recursively: `core_files()` takes "a folder entry's `*.md`, `*.json` and `*.py` files at any depth" (`tests/support/map_key_checks.py`). The term check and FT-2/FT-5 read that set (ADR-38 rule 7). A copy copies the `team core` entries with their content (ADR-38 rule 4).
- `test_agents_name_only_existing_skills_and_every_skill_is_used` (`tests/records/unit/test_team_profile.py`) requires every `.claude/skills/*/SKILL.md` to be listed in some agent's `skills:` list, read by path in an agent body, or named in `change-lifecycle`. Each of those forms names the skill in a core file.
- The profile has exactly seven sections, and where things live is the map's job (ADR-37 rules 1 and 7). A core file cites a location as `(map: KEY)`, and a backticked path that a map key covers is a gate finding (ADR-37 rule 8, ADR-38 rule 6).
- `skill-authoring` names three loader forms: "listed in an agent's `skills:` or read by path in its body ... or named by the process skill". All three name the skill.
- Changes under `.claude/` and under `docs/` both select the records test set (`scripts/gate_sets.py`).
- Hypothesis, not verified here: Claude Code resolves an agent's `skills:` frontmatter only against the skills it discovers in `.claude/skills/`. An adapter folder elsewhere is therefore read by path, not preloaded.
- Drivers: QS-15 (served first: a copy needs no edit to a core file) and QS-10 (a change costs no more than its estimate; touched through the audit and load cost). Left out: QS-09 and the product's scenarios, since no product or gate path changes.

This record amends ADR-17 (what the adapter is) and ADR-38 rule 4 (what a copy creates). It changes no other record's sentences.

## Decision

1. **Home.** A project's domain skills live in `.claude/domain-skills/<name>/SKILL.md`, outside `.claude/skills/`. Their form is a core skill's form: `name` equals the folder name, there is a `description`, there is no other frontmatter field and no `allowed-tools`, and reference files sit one level deep. Skills carry knowledge and procedure, never capability (ADR-17).
2. **Key.** The map gains the entry `.claude/domain-skills/` (key: domain skills), a `one` key. The folder holds a `README.md` with the format of rule 1. The README keeps the folder tracked and existing when it holds no skill, so FT-1's "every value exists" holds for a project with none.
3. **How a core agent finds them.** A core agent cites `(map: domain skills)` and reads every `*/SKILL.md` directly under that folder: first the descriptions, then the bodies of the skills the question touches. It never names a domain skill, in its frontmatter or its body. When the folder holds no skill, the agent says so in its report instead of answering from unsourced memory.
4. **Not core.** The `domain skills` entry never carries `team core`. It does not lie under a `team core` entry, and no `team core` entry lies under it. A copy leaves the domain skills behind and creates the folder with its `README.md` only, as ADR-38 rule 4 has the run records start from their format.
5. **The checks.** The project-term check, FT-2 and FT-5 do not read the domain skills: they are adapter and may name the product. The "every skill is used" check stays over `.claude/skills/`. New fitness tests are listed under Consequences.
6. **Edits.** A new or rewritten domain skill is written evals first (`skill-authoring`). Every edit to a domain skill counts as an edit to each agent that cites `(map: domain skills)` and needs the prompt audit, extending ADR-17's guardrail for `skills:` lists.
7. **Out of reach:** which other agents read the key; the domain skills' content and how often it is refreshed; the SME's tier and the phases that start it; whether the Lead reads the key directly (it may, the same way).

## Options considered

| Option | Why not |
|---|---|
| Keep the current arrangement: every skill in `.claude/skills/`, the SME listing its domain skills in `skills:` | The core agent names project skills (against ADR-17 and QS-15). A copy carries this project's market survey. The term check fails once a domain skill names the product. |
| Domain skills in `.claude/skills/`, their sub-entries tagged `domain skills` and subtracted from `team core` | Claude Code would discover them natively, but the `team core` value becomes "a folder minus some sub-entries", a new map rule. `core_files()`, FT-3, FT-5, the term check, the "every skill is used" check and the copy would all need the same carve-out, and one folder would have two owners. |
| Domain skills in `.claude/skills/` under a name prefix (`domain-*`) | The same carve-outs, keyed by a naming grammar that no map key records (against ADR-37's one place). |
| A profile section listing the domain skills | The profile has exactly seven sections and holds no locations (ADR-37 rule 7). The list would repeat paths the map must also describe. |
| A `many` key tagged on each domain skill's own entry | Every new skill edits the map. A project with no domain skill has no entry, and FT-1 requires a `many` key to have at least one, so an adopter's gate fails. |
| The same folder key on `docs/domain/` | Equally workable, and it selects the same test set. Not chosen because these files are loaded into agents like rules and skills, so they belong in the Claude Code setup folder, and a later move to native discovery stays inside `.claude/`. |

## Consequences

- **Easier:** the SME stays core and unchanged across projects. A copy leaves the domain behind with no list to maintain. The existing core checks need no carve-out. A new domain skill edits only the adapter folder, not the map.
- **Harder:** the domain skills are not natively discovered, so they load only through an agent that reads the key. The SME pays a Glob plus Reads per run. Every domain-skill edit runs a prompt audit (about 0.6 to 1.1 USD, L-24), which counts against QS-10.
- **Must change now (add-subject-matter-expert):** the `STRUCTURE.md` entry and its key-table row; `.claude/domain-skills/README.md`; a Consequences line in ADR-17 ("the adapter also includes the domain skills (map: domain skills; ADR-40)") and in ADR-38 ("rule 4: a copy also creates the `domain skills` folder with its README only (ADR-40)"); `skill-authoring`'s loader bullet gains the fourth form; the SME's roster row cites `(map: domain skills)`.
- **Fitness tests** (they read the map, so they go in `tests/shared/unit/`, with samples that break each check in `tests/tooling/unit/team/test_structure_keys.py`):
  - FT-6, form: every `*/SKILL.md` under the `domain skills` value has `name` equal to its folder, a description, and no `allowed-tools` or other field.
  - FT-7, apart: the `domain skills` path does not lie under any `team core` path, and none lies under it.
  - FT-8, a loader: when the folder holds a skill, at least one agent cites `(map: domain skills)`.
  - FT-9, no names: no core file contains a domain skill's folder name as a backticked token. The term check cannot see these names.
  - What the tests cannot see: whether the SME really reads the skills, and whether their facts are current. The SME's evals and review cover those.
- **For the next project that adopts the core:** the key table lists `domain skills`, so it is on the adapter checklist (ADR-37); the copy brings the SME and an empty folder with its README; until the project writes its own domain skills (evals first), the SME reports that it has none; the adoption skill (B-145) should name this step; nothing of this project's market research travels.
- **Deferred:** a refresh rule for the sourced market facts. Trigger: the first SME answer found resting on an outdated source.
- Judged against QS-15 and QS-10. The sensitivity point is the `domain skills` key's value, read by every agent that cites it. The trade-off is between QS-15 (a clean split) and native discovery, which no scenario asks for; the design favours QS-15.
- Amended by ADR-41 (add-team-adoption-skill): rule 4: the copy writes the folder's README from the source's.
