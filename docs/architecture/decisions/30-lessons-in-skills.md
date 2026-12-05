# ADR-30 An applied lesson's rule lives in a core skill, unless the user's authority, a check or an always-on safety rule holds it
- status: accepted
- date: 2026-12-02
- origin: lessons-into-skills

## Context

- ADR-20 point 1 says the lessons record "holds the why and the evidence, not the rule. The rule stays where it is applied: a skill, an agent, the roster, `CLAUDE.md` or a rule file (ADR-11)."
- Of the 58 entries in `docs/team/lessons.md`, 23 have no `.claude/skills/` path under `applied in`: L-03 to L-08, L-10 to L-13, L-23, L-25, L-27, L-29, L-36, L-41, L-45 to L-48, L-51, L-52 and L-57.
- An agent learns a rule only if the file holding it is in its context. Today such files include the roster, a command, `PLAN.md`, `CLAUDE.md` and `.claude/rules/testing.md`. Several of them are adapter files and do not travel with the core: "On another project, the adapter is rewritten … and the core is copied unchanged" (ADR-17, Consequences).
- Skills carry procedure (ADR-17). An agent loads the skills its `skills:` line names when it starts. The Lead reads its skills when the work needs them.
- How widely skills are loaded: `findings-format` is named by 8 of the 9 agents (all except `stack-evaluator`). `tdd-red-green` is named by the two makers and the Lead (roster, Skills). `change-lifecycle` has 511 lines, while every other skill has 26 to 85.
- ADR-17 guardrail: "An edit to a skill named in an agent's `skills:` list counts as an edit to that agent and needs a prompt audit." ADR-20 point 5 applies this to lessons. The `change-lifecycle` skill runs the prompt audit only in VERIFY. CLOSE step 4 records corrections after G2, and its other steps run no audit. The prompt auditor cost 0.62 to 1.12 USD per run at R-03 (L-24).
- ADR-20 rejected "a lessons skill loaded by the Lead": the record changes at every retro, and loading it would put the evidence into the Lead's context. That reason applies to the record, not to the rules.
- At the PROPOSE interview of lessons-into-skills (2026-12-02), the user decided:
  - (a) Procedure lessons move into the core skill that loads when that work starts. The old place keeps a one-line pointer. Lessons enforced by code or configuration stay, with a stated reason.
  - (b) `lessons.md` stays the record of evidence. A new lesson is written into a skill at the retro or CLOSE, and the team-docs test checks this.
  - (c) The roster keeps the user's tier and authorization decisions. The retro procedure that applies them moves to a skill loaded at the retro.
- No quality scenario covers the team's reuse on another project. The drivers name team turnaround (QS-09, QS-10). The reuse goal is the user's intent, recorded in ADR-17 and L-19.

## Decision

1. **Home.** The rule of every lesson whose status is `applied` or `trial until R-nn` lives in a core skill (`.claude/skills/<name>/SKILL.md`).
   - Choose the narrowest existing skill that every role acting on the lesson loads when that work starts. Create a new skill only when none fits.
   - A lesson with several actors puts each actor's side in a skill that actor loads. The Lead's side goes in `change-lifecycle`, or in `team-retro` for the retro.
   - The skill states the rule in general terms (it must pass the project-term check). The project facts the rule needs stay in the profile or the adapter (ADR-17).
2. **Pointer.** The place that held the rule keeps one line that names the skill and the L-number.
   - It may keep the project facts the rule uses (variable names, paths, scripts). It does not restate the rule.
   - The record keeps its `adapter:` lines with `on a new project:`, as ADR-20 point 2 says.
3. **Exceptions.** Exactly three reasons may keep a lesson's rule outside skills. An entry states its reason in an optional field `outside skills: <reason>: <why, one sentence>`, placed between `evidence` and `applied in`.
   - `authority`: a tier, guardrail or standing authorization the user decided. It lives in `docs/team/roster.md` (ADR-15, ADR-17 guardrails). Only the decision lives there: the procedure that applies it lives in a skill.
   - `enforced`: a test, guard, hook or machine-read configuration refuses a violation. The `why` names that file in backticks.
   - `always-on`: the rule must hold on every call of every session, whatever the work. It lives in the project instructions, which are adapter. Today only the real-data rule qualifies (L-45, L-47).
   - An entry names either a core skill or a reason, never both. A `retired` entry needs neither.
4. **When the rule is written.** A new lesson's rule goes into its skill when its entry is written.
   - During a change: it is part of that change's diff, and the VERIFY prompt audit sees it.
   - At G2's answer, at CLOSE, or at the retro: the Lead runs the prompt auditor on that skill diff before the commit (ADR-17, ADR-20 point 5).
   - A tier move is still the only edit that needs no audit.
5. **The retro's procedure lives in a `team-retro` skill**, which the Lead reads at the retro. This covers today's LEARN section of `change-lifecycle` and the roster's "Retro rules": the steps, what counts as an escape, and one step. The roster keeps the tier table, the guardrails and the standing authorizations.
6. **What stays.** ADR-20's other points hold: the record, its fields, its trials and its authority. This record amends ADR-20 point 1 (its second bullet) and its fitness test. It narrows ADR-11 for team lessons only. ADR-11 still decides where project facts and conventions live.
7. **Out of reach.** This record does not decide:
   - whether a skill's text really states the lesson (the prompt audit and the retro check that);
   - which skill is the narrowest (the Lead's judgment, checked by the prompt audit);
   - the user's assistant memory notes.

## Options considered

| Option | Why not |
|---|---|
| Keep ADR-20 point 1: the rule stays where it was first applied | 23 of 58 lessons are in no skill. Rules in adapter files do not travel with the core (ADR-17). A rule reaches an agent only if the file holding it happens to be in its context. The user chose (a). |
| Every lesson into a skill, with no exceptions | The user's tier and authorization decisions are the user's authority. The roster records them, and a test keeps the roster equal to the agents' frontmatter (ADR-15, ADR-17; the user's answer (c)). A skill cannot refuse a violation the way a guard or test does. The real-data rule must hold even when no skill is loaded (L-47). |
| Count a core agent's body as a home | An agent body loads for one role only, and the Lead has none. The user chose skills. |
| One lessons skill that holds every rule | ADR-20 rejected this. It would be edited at every retro, and every agent naming it would need a prompt audit each time. It would load every rule for every role. Spreading rules by kind of work is what makes them load when that work starts. |
| A free-text reason instead of three fixed ones | A test cannot check free text, so reasons would drift into "it was easier here". The three reasons come from the user's interview and the proposal. |
| A rule recorded at CLOSE or the retro is written into its skill in the next change's diff, where VERIFY audits it | The lesson would go unapplied until then, and the fitness test would need a "pending" state that is a loophole. A user's correction is meant to apply at once (`change-lifecycle`, Starting a change: "in the same turn"). |

## Consequences

**Easier:**
- A lesson reaches every agent that does the work, because the skill loads when that work starts.
- More of what the team learned travels as core. L-10, L-11, L-12, L-25, L-46, L-48 and L-57 are adapter-only today. After this change their rules are in skills, so a new project's adapter checklist (the `adapter:` lines) is shorter.
- The Lead's always-loaded context shrinks:
  - `CLAUDE.md` "Lessons learned" (about 9 lines) becomes one pointer.
  - The roster's Retro rules (about 17 lines) and LEARN (about 27 lines of `change-lifecycle`) move to `team-retro`, which is read only at the retro.
  - `change-lifecycle` gains a few short lines.
  - Not measured. The measure is G2's first-call figure (`report --run`, L-02), before and after.

**Harder:**
- Every new lesson edits a skill, so every retro or CLOSE that records one runs a prompt audit (about 0.6 to 1.1 USD per run, L-24). This counts against QS-10.
- Skills grow with every retro. A lesson put in `findings-format` adds to the context of 8 agents, and every edit to it counts as an edit to those 8 agents. Rule 1's "narrowest skill" is the guard against this (RK-25).
- Rules that were always loaded are now loaded only when the work starts. Once `CLAUDE.md` holds only a pointer, L-11 and L-12 reach the Lead only through the skills it reads. That is why rule 1 puts the Lead's side in `change-lifecycle`.
- Copying:
  - `authority` entries carry another user's decisions in the roster. The adopting project's first retro reviews them (ADR-20 point 6), and the new user confirms the roster.
  - `enforced` and `always-on` entries keep their `adapter:` lines with `on a new project:`.
  - Moved rules must be written in general terms to pass the project-term check. The concrete facts stay adapter (rule 2).

**This change:**
- Moves the lessons and adds `team-retro`.
- Updates the format note in `lessons.md` and the roster's Skills table.
- Adds one line to ADR-20 under Consequences: "Point 1 and the fitness test amended by ADR-30 (lessons-into-skills)."
- Adds the index row.
- Adds rule 4 to `change-lifecycle` CLOSE step 4 and to `team-retro`.

**Fitness test**, in `tests/records/unit/test_team_docs.py`, extending `lessons_problems`. Each rule gets a sample that breaks it:
- The fields are `kind, status, since, evidence, [outside skills], applied in`, in this order. `outside skills` is optional.
- An `applied` or `trial until` entry has at least one `core:` sub-item whose path matches `.claude/skills/<name>/SKILL.md`, or an `outside skills` field. It cannot have both. A `retired` entry is accepted with neither.
- `outside skills` matches `(authority|enforced|always-on): \S.*`.
- `authority` requires a `core: \`docs/team/roster.md\`` sub-item.
- `enforced` requires the `why` to name an existing file, by a path relative to the project root, in backticks, that is not a Markdown file, since a document cannot refuse anything.
- `always-on` requires an `adapter:` sub-item whose path is the map's `project instructions` key, read through the map reader so the core test names no project file (amended by ADR-37).
- The real record passes.

The test cannot see whether the skill states the rule, whether the chosen skill is the narrowest, whether every acting role loads it, or whether a file named under `enforced` really fails on a violation. The prompt audit and the retro cover those.

**Deferred:** a size limit per skill. Trigger: a retro finds that a skill's growth raised the cost per run of the agents that load it (RK-25).

Judged against QS-15 (the reusable team core, separate-team-core): a lesson's rule in a core skill travels with a copy of the core.
