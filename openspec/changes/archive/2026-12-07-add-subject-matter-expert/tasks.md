# Tasks

Backlog items: every group serves B-155. One test-engineer run (group 1); one devops-engineer
run (group 2); the Lead does group 3 and makes tests (a) to (g) pass; group 4 is the
integration checks.

## 1. The wiring tests (test engineer)

- [x] 1.1 Tests (a) to (h) of design.md Test strategy.
  - Tests: `tests/records/unit/test_team_profile.py`, `tests/records/unit/test_team_docs.py`,
    `tests/team/unit/test_time_analysis.py`, `tests/shared/unit/test_structure_map_shared.py`,
    `tests/tooling/unit/team/test_structure_keys.py`.
  - Reuse: the helpers already in those files (`frontmatter`, `listed_skills`,
    `roster_skill_rows`, `agent_files`, `REVIEWERS`); `SKILL_PATH`, `skills_read_by_path` and
    `frontmatter` in `tests/support/team_files.py`; `core_files` and the map readers in
    `tests/support/map_key_checks.py` (FT-6 to FT-9 go beside FT-1 to FT-5, their check
    functions in that helper module so the samples can call them).
  - Design: D1, D2, D5, Test strategy, ADR-40 (Consequences, Fitness tests).
  - Signatures: new check functions in `tests/support/map_key_checks.py`, each returning a list
    of problem strings like the existing FT checks (the test engineer names them).
  - Run: `uv run pytest tests/records/unit/test_team_profile.py tests/records/unit/test_team_docs.py tests/team/unit/test_time_analysis.py tests/shared/unit/test_structure_map_shared.py tests/tooling/unit/team/test_structure_keys.py -q --tb=line -rf`.
  - Red: each fails because the agent, the command, the domain skills and the wiring do not
    exist yet.

## 2. The role group (devops engineer)

- [x] 2.1 `ROLE_GROUPS`: `subject-matter-expert` joins "reviewers". Makes (h) pass.
  - Code: `scripts/team/team_lib/time_analysis.py`.
  - Tests: `tests/team/unit/test_time_analysis.py`.
  - Design: D5.
  - Signatures: none new.
  - Run: `uv run pytest tests/team/unit/test_time_analysis.py -q --tb=line -rf`.

## 3. The agent, the skills, the command and the wiring (Lead)

- [x] 3.1 Lead: the research runs, one per domain skill, general-purpose on sonnet / medium,
  writing to the scratchpad (D2).
- [x] 3.2 Lead: the evals plan and the baseline runs (D6).
- [x] 3.3 Lead: `.claude/agents/subject-matter-expert.md`, the four domain skills and
  `.claude/commands/consult.md` (D1, D2, D3).
- [x] 3.4 Lead: the with-runs, the grading and `evals.md` in the change folder (D6).
- [x] 3.5 Lead: the wiring (D4, D5): roster, `change-lifecycle`, `STRUCTURE.md` (the key and
  the entry), `.claude/domain-skills/README.md`, the Consequences lines in ADR-17 and ADR-38,
  `skill-authoring`'s loader bullet (ADR-40 is written, proposed, at PROPOSE). Makes (a) to (g)
  pass. Run: `uv run python scripts/run_gates.py`.

## 4. Integration checks

- [x] 4.1 The `verify` task.
- [x] 4.2 A `code-reviewer` pass on the change's diff, and a `prompt-auditor` pass (the
  change adds agent, skill and command files), with the triaged findings.
- [x] 4.3 `/qa add-subject-matter-expert` and an exact report of its results (the product is
  unchanged: the pack).
- [x] 4.4 `/architect review add-subject-matter-expert` only if the verify task prints
  TRIGGER.
