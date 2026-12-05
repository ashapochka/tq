# ADR-20 What the team learns is kept in one core record, with its evidence and where it is applied, and the retro keeps it current
- status: accepted
- date: 2026-11-27
- origin: speed-up-change-turnaround

## Context

The user wants the team built as a reusable core that carries what it learns
(speed-up-change-turnaround proposal, Why). The question: where does a lesson, a
practice or a user's correction live, so that a copied core reproduces it with its
evidence, and who keeps that record current? This change also adds several practices that
need a trial and a review date.

ADR-17 splits the team. The core is the agents, the skills and the team tooling, including
`roster.md`, `retro-log.md`, `.retro` and the ledger. The adapter is `CLAUDE.md`,
`.claude/rules/`, the commands, the profile, the specs and the scripts. "On another project
… the core is copied unchanged."

What the team has learned is spread over five places today:

- Retro observations and the user's answers are in `docs/team/retro-log.md`, an
  append-only log.
- Some user decisions sit inside the roster's tier and guardrail rows ("no fable raise: the
  user's decision of 2026-11-26", "never above sonnet", the reading of a maker's escape).
- Some lessons became procedure in skills and agents. For example, the lesson about a THEN
  that only says something is absent is in the `spec-writing` skill and the spec reviewer.
- Four lessons are in `CLAUDE.md` "Lessons learned", which is adapter.
- One user rule is held outside the repository (below).

Some lessons are in no core file:

- **A fresh Lead session per change.** In the retro log only. The Lead's cost share fell
  from 83% to 64%, to about 10 USD per change (R-02).
- **The measured context trim.** In the backlog only (B-44). The Lead's first call fell from
  about 106,000 to 42,363 tokens. The trim itself lives in the personal, git-ignored
  `.claude/settings.local.json`.
- **Reviewers stay on the stronger models.** This user rule decided R-02's ux-reviewer
  escalation, but no repository file states it.

The retro procedure (`change-lifecycle`, LEARN) covers tiers and cost. It has no step that
adds, reviews or retires a lesson.

The retro log names the product, so copying it as core would bring this project's history
along. The project-term check covers only agents and skills.

An edit to a skill named in an agent's `skills:` list needs a prompt audit (ADR-17), the
costliest single run (2.62 and 1.65 USD at R-02).

ADR-11 gives each fact one home: a rule lives where it is applied, and its reason in a
design or an ADR.

## Decision

1. **One record, in the core.** `docs/team/lessons.md` holds what the team learned and why,
   and is part of the core that ADR-17 describes.
   - It holds the why and the evidence, not the rule. The rule stays where it is applied: a
     skill, an agent, the roster, `CLAUDE.md` or a rule file (ADR-11).
   - An entry points to those places and does not copy their text.
2. **The shape of an entry.** Each entry is `## L-nn <title>`, and numbers are never reused.
   Its fields, in this order:
   - `kind`: `lesson`, `practice` or `user-correction`;
   - `status`: `applied`, `trial until R-nn`, or `retired at R-nn: <reason>`;
   - `since`: a date and a source (a retro ID, a gate of a named change, or `inherited`);
   - `evidence`: figures or quotes with the retro or change they come from, written so a
     reader needs nothing else. For a user-correction: the user's answer and its date;
   - `applied in`: one or more paths, each marked `core` or `adapter`. Every `adapter` line
     adds `on a new project:` and how to reproduce the lesson there, and how to measure it
     where a measurement exists.
3. **What becomes an entry.**
   - A retro observation the Lead acts on.
   - An answer from the user that corrects or sets the workflow, given at a retro, a gate
     or an escalation. It is recorded by that change's CLOSE at the latest.
   - A practice a change introduces, entered as `trial until` a named retro.
   - These are not entries: tier moves (they stay in the roster and the retro log, ADR-15),
     architecture decisions (ADRs, ADR-13) and product behavior (specs).
4. **The retro keeps the record current.** LEARN gains a step:
   - Each trial due at this retro becomes `applied` (with its evidence), is extended once to
     a named later retro, or is retired with a reason.
   - Each `applied in` place is checked to still state the practice.
   - New entries are added under point 3.
   - The retro-log entry lists the L-numbers it added or changed. Retired entries stay.
5. **Authority does not change.**
   - The Lead adds and updates entries, at the retro or at CLOSE, and reports them at the
     next G2, as for tier moves.
   - Applying a lesson to a core agent or skill follows the prompt-audit rule (ADR-13,
     ADR-17).
   - A lesson that would change a guardrail, a standing authorization, a gate, a setting or a
     permission is escalated (ADR-15).
   - The team never writes the user's personal settings. An entry says only how to apply and
     measure them.
   - An observation by the Lead alone enters only as a trial. A user-correction enters as
     `applied` once it is applied.
6. **Copying.** `lessons.md` travels unchanged with the core.
   - Its `adapter` lines are the checklist for the new project's adapter.
   - The adopting project's first retro reviews every entry, because the evidence comes from
     another project. Each entry is confirmed, put on trial or retired.
7. **Outside this record:**
   - which other `docs/team` records a new project starts empty (backlog);
   - which practices are right: that is the retro's judgment;
   - whether an `applied in` file really states the practice: the retro and the prompt audit
     check that.

## Options considered

| Option | Why not |
|---|---|
| Keep the current arrangement: the retro log, notes in the roster, skills, `CLAUDE.md` "Lessons learned" and the user's own memory | Two R-02 practices are in no core file. A user rule that decided an R-02 escalation is in no repository file. `CLAUDE.md` is adapter and is rewritten on a new project (ADR-17). Nothing gives a practice a review date, so a trial is never retired. |
| A lessons section in `retro-log.md` | The log is append-only history. A status change would rewrite past entries or be scattered across later ones. The log names the product, so it cannot be copied as it is. |
| Notes in `roster.md` | The roster states what to do now, and its tier table is tested. Adding evidence gives it a second reason to change and mixes rules with reasons (ADR-11). |
| A lessons skill loaded by the Lead | Skills carry procedure (ADR-17), and this is a record. It is edited at every retro, so if any agent listed it, every retro would need a prompt audit, the costliest run. Loading it would also put evidence into the Lead's context, which this change is trying to shrink. |
| One ADR per lesson | `docs/architecture/` is not part of ADR-17's core, so it does not travel. Each record needs a user gate (ADR-15). Trials and retirements would become chains of superseding records. |
| Grow `CLAUDE.md` "Lessons learned" | It is adapter, so it does not travel. It loads on every call of the Lead, which is most of the measured cost (ADR-15, R-02). |

## Consequences

- Point 1 and the fitness test amended by ADR-30 (lessons-into-skills, 2026-12-02): an
  applied lesson's rule lives in a core skill, unless the user's authority, a check or an
  always-on safety rule holds it.

**Easier:**
- A copied core brings its lessons, with the evidence and a list of what the new adapter must
  recreate.
- Every practice a change introduces has a named retro that confirms or retires it.
- A user's correction has one place to be found before a change is proposed.

**Harder:**
- One more file to keep at every retro and CLOSE.
- An entry can drift from the file it points to. The test sees paths, not meaning.

**This change:**
- Creates `docs/team/lessons.md` and seeds it with the lessons above and this change's
  practices, as trials until R-03.
- Adds the record to `change-lifecycle` (LEARN, CLOSE), the roster's opening lines and
  `STRUCTURE.md`.

**Fitness test**, in `tests/records/unit/test_team_docs.py`, with samples that break each rule:
- the headings are `L-nn`, unique and increasing;
- the fields appear in order;
- each status follows its pattern;
- no `trial until R-nn` names a retro at or before the last `R-nn` heading in
  `retro-log.md`, so an overdue trial fails;
- every `applied in` path exists;
- every `adapter` line has `on a new project:`;
- `lessons.md` passes the project-term check (its file joins the core files in
  `tests/records/unit/test_team_profile.py`).

The test cannot see whether a target file states the practice, or whether a correction was
missed. The retro and G2 cover those.

- Judged against QS-15 (the reusable team core, separate-team-core): the lessons record is a core record a copy carries with its entries.
- Point 7's first item (which other team records a new project starts empty) is settled by ADR-38 (move-team-records).
