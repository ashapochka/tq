# Proposal

## Why

The user asked to "convert lessons to skills (which is a natural way to learn)" (B-107).
Today a lesson's rule lives wherever it was first applied (ADR-20): in a skill, but also in
the roster, an agent or command file, a rule file, `PLAN.md` or `CLAUDE.md`. 23 of the 58
lessons have their rule in no skill. An agent learns such a lesson only if the one file that
holds it happens to be in its context, and a rule in an adapter file (`CLAUDE.md`, a rule
file, a command, `PLAN.md`) does not travel with the core to another project. A skill loads
when the work it is about starts, for every agent that does that work, and it is core.

## What Changes

- **Procedure lessons move into core skills.** 14 of the 23 lessons are procedure an agent
  follows; each moves into the narrowest skill that every role acting on it loads when that
  work starts: `tdd-red-green` (L-10, L-11, L-12), `review-checklist` (L-11),
  `findings-format` (L-23), `spec-writing` (L-36), `architecture-evaluation` (L-27),
  `exploratory-testing` (L-52), `change-lifecycle` (the Lead's side of L-08, L-12, L-13,
  L-25, L-46, L-48, L-57) and a new `team-retro` skill (L-07). The place that held the rule
  keeps a one-line pointer to the skill.
- **A new `team-retro` skill** holds the retro procedure: the LEARN section of
  `change-lifecycle` and the roster's "Retro rules" (trial down, step up, revert, what an
  escape is, one step). It loads at the retro only, so the Lead no longer carries it in every
  session.
- **The other 9 stay where they are, with a stated reason** in a new `outside skills`
  field of the lessons record: `authority` for the user's tier and authorization decisions
  the roster records (L-03, L-04, L-05, L-06, L-51; the user's answer at the interview),
  `enforced` for lessons a guard or test refuses to break (L-29, L-41), and `always-on` for
  the real-data safety rule, which must hold on every call of every session (L-45, L-47).
- **A lesson recorded after VERIFY is audited too.** When CLOSE or the retro writes a new
  lesson into a skill, the Lead runs the prompt auditor on that skill's diff before the
  commit (ADR-17 requires an audit for every edit to an agent's skill).
- **`CLAUDE.md` "Lessons learned"** becomes one pointer line; its four lessons live in
  `spec-writing` (L-09, already) and `tdd-red-green`.
- **The lessons record's check** (`tests/unit/test_team_docs.py`) requires every applied or
  trial lesson to name a core skill in `applied in`, or to give `outside skills` with one of
  the three reasons, each backed by what it claims (the roster, a checking file, the
  project instructions); both at once is refused.
- **ADR-30** (drafted by `/architect decide`) amends ADR-20 point 1: an applied lesson's
  rule lives in a core skill unless one of the three reasons holds; the retro and CLOSE
  write a new lesson into a skill and have it audited.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` and its specs do not change.

## Impact

- Backlog: B-107
- Decision: ADR-30 (drafted by `/architect decide`), amending ADR-20 point 1 and its
  fitness test; ADR-20's other points hold. A proposed register entry, RK-25 (skills grow
  with every retro).
- Tests (test engineer): `tests/unit/test_team_docs.py` (the lessons record's check and its
  samples).
- Lead: `docs/team/lessons.md` (the format note and the 23 entries);
  `.claude/skills/tdd-red-green/SKILL.md`, `review-checklist`, `findings-format`,
  `spec-writing`, `architecture-evaluation`, `exploratory-testing`, `change-lifecycle` and
  the new
  `.claude/skills/team-retro/SKILL.md`; `.claude/agents/code-reviewer.md`,
  `solution-architect.md`, `spec-reviewer.md`, `qa-engineer.md`; `docs/team/roster.md`
  (Skills table, Retro rules); `CLAUDE.md`; ADR-30, ADR-20's amendment line and the
  decision index; `docs/architecture/risks.md` (RK-25, if accepted); `STRUCTURE.md` if it
  lists the skills; `BACKLOG.md`; `PLAN.md`.
- Not changed: the product, its specs, the scripts, the gate command, the guards, the
  commands' steps (they already point the Lead at the right place; their lesson lines stay
  as adapter lines).

## Assumptions

- A skill named in an agent's `skills:` line is read when the agent starts, so the edited
  skills take effect for this change's own reviewers; an edited agent file takes effect from
  the next session (L-37). Said at G2.
- Moving text keeps its meaning: no rule is loosened or tightened, only its home changes.
  The prompt audit checks this against the diff.
- The memory notes the user's assistant keeps outside the repository are not part of the
  team and are not changed.
