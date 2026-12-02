# Tasks

Backlog items: every group serves B-107. One test-engineer run (group 1); the Lead makes
it green (group 2: records, skills, agents and docs, all in the Lead's lane) and does
group 3.

## 1. The lessons record's check (test engineer)

- [x] 1.1 Tests, as design.md D3 and D4 say.
  - Tests: `tests/unit/test_team_docs.py` (`lessons_problems` and its helpers with the
    seven rules of D4; `GOOD_LESSONS` and `lessons_root` so the good sample has a core
    skill, an `enforced`, an `authority` and an `always-on` entry; one breaking sample per
    new rule in `test_each_lessons_rule_has_a_sample_that_breaks_it`; the existing
    retired-entry test still passes; the real record's test passes the profile's project
    instructions path).
  - Reuse: `BACKTICKED`, `LESSON_FIELD`, `LESSON_SUBITEM`, `lesson_entries`,
    `lesson_status_problem` and `lesson_item_problems` in the same file; the `tmp_path`
    fixture; a profile-path reader of `tests/unit/test_team_profile.py` if one exists
    (import it rather than copy it).
  - Design: D3, D4, Test strategy.
  - Signatures: `lessons_problems(text: str, last_retro: int, root: Path, *, instructions:
    str) -> list[str]`.
  - Red: `test_the_lessons_record_is_valid_and_has_its_seed_entries` fails, listing the 23
    entries of design.md Context with `an applied lesson needs a core skill in applied in,
    or outside skills`; the sample tests pass (they test the checker itself, a boundary the
    Lead accepts with `--passing` after a mutation of one new rule).
  - Run: `uv run pytest tests/unit/test_team_docs.py -q --tb=line -rf`.

## 2. The skills, agents and records (Lead)

- [x] 2.1 Lead: the new `.claude/skills/team-retro/SKILL.md`; `change-lifecycle`: the
  Rituals row, Starting a change, Starting agents, PROPOSE step 3, BUILD, CLOSE step 4,
  sections 6 and 7 (D1, D2). Run: `uv run python scripts/run_gates.py`.
- [x] 2.2 Lead: `tdd-red-green`, `review-checklist`, `findings-format`, `spec-writing`,
  `architecture-evaluation`, `exploratory-testing` (D1); `code-reviewer`,
  `solution-architect`, `spec-reviewer`, `qa-engineer` (D1); `docs/team/roster.md` (D2);
  `CLAUDE.md` (D5). Run: `uv run python scripts/run_gates.py`.
- [x] 2.3 Lead: `docs/team/lessons.md`: the format note (D3) and the 23 entries'
  `applied in` lines or `outside skills` fields (D1). Makes 1.1 pass. Run:
  `uv run python scripts/run_gates.py`.
- [x] 2.4 Lead: ADR-30 and its index row (proposed until G2; the draft is in the design's
  D6 and the architect's report), ADR-20's amendment line, RK-25 (proposed until G2),
  `STRUCTURE.md` if a skill list changes, `BACKLOG.md`, `PLAN.md`. Run:
  `uv run python scripts/run_gates.py`.

## 3. Integration checks

- [x] 3.1 `/qa lessons-into-skills` and an exact report of its results (the product is
  unchanged: the pack).
- [x] 3.2 `/architect review lessons-into-skills` (it stops by itself when nothing
  structural changed), and its report if it ran.
- [x] 3.3 A `code-reviewer` pass on the change's diff, a `prompt-auditor` pass on the edited
  skills, agents, roster, lessons record and `CLAUDE.md`, and the triaged findings.
