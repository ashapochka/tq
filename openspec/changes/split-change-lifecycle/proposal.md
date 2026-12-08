# Proposal

## Why

`.claude/skills/change-lifecycle/SKILL.md` has 663 lines, 48,870 bytes, about 12,000 tokens.
After a compaction Claude Code keeps only the first ~5,000 tokens of a skill, so a long Lead
session loses most of the lifecycle exactly when it is long (B-146). B-149 asks for a trial
of the evals on a split: does the old skill and the new one produce different behavior. At
this change's PROPOSE interview (2026-12-08) the user chose a core under ~5,000 tokens with
one reference file per phase, and chose that the trial's result decides skill-authoring's
exemption for a split that only moves text.

## What Changes

- **`change-lifecycle` becomes a core plus phase files**, all in
  `.claude/skills/change-lifecycle/`, one level deep: `SKILL.md` (the core, at most 20,000
  characters), `agents.md`, `propose.md`, `build.md`, `verify.md`, `accept.md`, `close.md`,
  `groom.md` (design D1).
- **The core** keeps the frontmatter (description revised), the opening paragraph and flow
  diagram, a new `## Phase files` table, a reading rule, `## Rituals`, `## Starting a change`,
  the findings format and policy, and `## 6. LEARN: the retro`.
- **Text moves unchanged**; every `##`/`###` heading and step number keeps its exact text, so
  the pointers in lessons, agents, commands, skills, CLAUDE.md, ADRs, the plan and
  `openspec/config.yaml` still resolve and none is edited (D2).
- **The tests that read the skill** read the whole lifecycle through a helper
  `lifecycle_text()`; new tests guard the core's size, the table, the contents lines and the
  headings (D4).
- **Trial evals** of the old skill against the new, three prompts, recorded in `evals.md`
  (D6); **skill-authoring's exemption** kept or dropped by the result (D7).
- **`STRUCTURE.md`**: the `.claude/skills/` entry says `change-lifecycle` holds phase files.
- **A phase guard** (added at G1 at the user's request, L-69): a hook, `scripts/guard_phase.py`,
  holds a phase's steps until its phase file is read in the session (again after a
  compaction), BUILD until the user's "apply", G2 until a passing verify task and CLOSE until
  the user's "accept"; only the user lifts it, by writing `phase-guard off` (D9, ADR-42
  proposed).
- **RK-25**: a proposed one-line change at G2 (D8).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This is team tooling; `tq` and its specs do not change (`skip_specs: true`).

## Impact

- Backlog: B-146, B-149
- Tests (test engineer, one run): `tests/records/unit/test_team_docs.py`,
  `tests/records/unit/test_team_profile.py`, and the helper in `tests/support/team_files.py`.
- Tests, run B: `tests/tooling/unit/test_guard_phase.py` (new), `tests/tooling/unit/test_guard_makers.py`.
- Lead: `scripts/guard_phase.py`, `scripts/guard_makers.py` (`PROTECTED_SCRIPTS`), `.claude/settings.json` (four hooks),
  `docs/team/profile.md` (Scripts), ADR-42; `.claude/skills/change-lifecycle/SKILL.md` and the seven new phase files;
  `evals.md` in the change folder; `STRUCTURE.md` (the `.claude/skills/` entry);
  `.claude/skills/skill-authoring/SKILL.md` only if the trial drops the exemption.
- Risk register: RK-47 added at PROPOSE; RK-25's mitigation line proposed at G2.
- Not changed: the product, its specs, `src/`, the gate command, the 51 `applied
  in` entries and the pointers into the skill.

## Assumptions

- The pointers into the skill resolve through the core's Phase files table, since headings and
  step numbers are unchanged (D2).
- Both test files already import `support.team_files`, so the helper lives there.
- One test-engineer run is enough: two test files and one support module.
- The baseline runs of the trial on the old skill are done; the new-skill runs follow the
  split.
