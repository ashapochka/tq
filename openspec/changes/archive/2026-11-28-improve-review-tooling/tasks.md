# Tasks

Backlog items: group 1 serves B-11; group 2 serves B-11 and B-60; group 3 serves B-11 and
B-60. The test engineer writes every test in one run. The software engineer writes the
script of group 1. The Lead writes the agents, skills, command and records of groups 2
and 3, and runs the mutation checks.

## 1. Candidate script without `no-failure-scenario` (software engineer)

- [x] 1.1 Tests (test engineer), as design.md D1 says: in
  `tests/unit/test_spec_review_candidates.py`, the exact five headings in order, the
  removed heuristic test, and the clean-spec tuple. Confirm that the headings test fails
  because `no-failure-scenario` is printed. Run:
  `uv run pytest tests/unit/test_spec_review_candidates.py`.
- [x] 1.2 Code (software engineer), as D1 says, in `scripts/spec_review_candidates.py`.
  Makes 1.1 pass. Run: `uv run python scripts/run_gates.py`.

## 2. Records checks: the accepted list and saved reports (Lead)

- [x] 2.1 Tests (test engineer, in the same run as 1.1), as design.md D2 and D3 say: the
  new `tests/unit/test_spec_review_records.py` with `accepted_problems`,
  `report_problems`, one breaking sample per rule, the good samples, the real list and
  the real report folder, and the categories-match-the-agent test. The real-file tests
  are red until 2.2 creates the list and the folder. Run:
  `uv run pytest tests/unit/test_spec_review_records.py`.
- [x] 2.2 Records (Lead): `openspec/spec-review-accepted.md` and
  `docs/reviews/spec-review/calibration-key.md` as D2 and D4 say. Makes 2.1 pass.
- [x] 2.3 Mutations (Lead): for each checker, turn off rule 6 of D2 and rule 2 of D3 in
  turn, restore each, and name the test that fails.

## 3. Agents, skills, command and docs (Lead)

- [x] 3.1 Tests (test engineer, in the same run as 1.1), as design.md D8 says:
  `tests/unit/test_team_docs.py` and `tests/unit/test_team_profile.py` name the
  `prompt-auditor`. Confirm that they fail because the agent file and its roster row do
  not exist yet. Run: `uv run pytest tests/unit/test_team_docs.py tests/unit/test_team_profile.py`.
- [x] 3.2 Agents and skills (Lead), as D6 and D7 say: `.claude/agents/prompt-auditor.md`,
  `.claude/skills/prompt-audit/SKILL.md`, `.claude/agents/spec-reviewer.md`, and the
  roster's rows and RASI column. Makes 3.1 pass.
- [x] 3.3 Command and docs (Lead), as D5 and D9 say: `.claude/commands/spec-review.md`,
  the lifecycle, the profile, the lessons record and `STRUCTURE.md`. Run:
  `uv run python scripts/run_gates.py`.

## 4. Verify

- [x] 4.1 Calibration (Lead): `/spec-review calibrate`, both reports saved with their
  Decisions and Result (D4).
- [x] 4.2 Code review, prompt audit (a general-purpose stand-in following
  `.claude/agents/prompt-auditor.md`, over the agent, skill, command and team-record
  files), QA, and the architecture review if the candidates script prints a TRIGGER;
  triage the findings (Lead).
- [x] 4.3 Write `acceptance.md` and stop at G2 (Lead).
