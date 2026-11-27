# Tasks

The Lead builds this change: the makers do not exist until it lands.

## 1. The maker guard (adapter), test first

- [x] 1.1 Write the decision-table tests for `test-write`, `code-write` and `maker-bash` in `tests/unit/test_guard_makers.py` (a file of its own, corrected during apply) (allowed and denied paths; symlinks leaving a lane; relative and missing paths; the guard and gate scripts denied to `code-write`; the allowed gate commands; `--fix`, `ruff format` without `--check`, `uv add`, `uv sync`, other programs and shell operators denied; malformed input denied). See them fail (unknown mode). Run: `uv run pytest tests/unit/test_guard_makers.py`.
- [x] 1.2 Write `scripts/guard_makers.py` and route the new modes from `claude_guard.decide`. Make 1.1 pass at 100% branch coverage, mypy strict, both scripts under 200 lines. Run: `uv run pytest --cov tests/unit/test_guard_makers.py tests/unit/test_claude_guard.py` and `uv run mypy`.

## 2. Fitness tests for the team, test first

- [x] 2.1 In `tests/unit/test_maker_lanes.py` (a file of its own, corrected during apply), with a breaking sample first and a docstring citing ADR-19:
  - every `kind: maker` agent has a Bash hook and a Write|Edit hook calling the guard with `maker-bash` and its own write mode, and only tools the hooks cover (corrected during apply);
  - the guard's write roots equal the profile's source and test paths;
  - the guard and gate scripts are outside the `code-write` roots.

  See them fail (no maker agents yet). Run: `uv run pytest tests/unit/test_maker_lanes.py`.

## 3. Agents, skill, profile and roster

- [x] 3.1 Write `.claude/agents/test-engineer.md` and `.claude/agents/software-engineer.md` (core: no project terms; frontmatter as in the design). Then write `.claude/agents/ux-reviewer.md` and `.claude/skills/cli-ux-heuristics/SKILL.md` (at most about 60 lines; no tools).
- [x] 3.2 Profile: add `user-visible text` to Paths and the note that maker lanes are set by the guard. Roster: Roles, Skills, RASI, Tiers and Guardrails as the design says. Makes 2.1 and the existing team-doc and term tests pass. Run: `uv run pytest tests/unit/test_team_docs.py tests/unit/test_team_profile.py`.

## 4. Lifecycle and decision

- [x] 4.1 Rewrite `change-lifecycle` section 2 BUILD as ADR-19 rule 5, with the fingerprint command. Also:
  - route the findings policy's auto-fixes by lane;
  - make the fast lane use the pair;
  - add the UX reviewer to VERIFY on user-visible text;
  - add "who does which step" to `tdd-red-green`;
  - name the makers in `/deliver`.

  Run: `uv run pytest tests/unit/test_team_docs.py tests/unit/test_team_profile.py`.
- [x] 4.2 Write `docs/architecture/decisions/19-maker-lanes.md` (status `proposed`) from the architect's draft, and its index row. Run: `uv run pytest tests/unit/test_arch_docs.py`.
- [x] 4.3 Prompt audit (ADR-13, ADR-17) on the three new agents, the new skill, `tdd-red-green`, the lifecycle skill and `/deliver`. Apply the fixes, then rerun the team tests. Run every gate in `CLAUDE.md`.

## 5. Smoke test of the pair

- [x] 5.1 In the main tree (corrected during apply: the hooks resolve paths against the project directory, so a separate worktree would deny every write; the smoke files were removed afterwards), run `test-engineer` then `software-engineer` on one synthetic task: a pure helper with two behaviors. Follow the new BUILD loop: confirm red, check the fingerprint, run the gates. Have each maker try one write outside its lane, and confirm the hook denies it. Remove the smoke files and record the cost, the loops, the denials and the fingerprint result for G2.

## 6. Verify

- [x] 6.1 Code review on the diff (`code-reviewer`), triage, and the proposed mutations.
- [x] 6.2 `/architect review add-builder-agents`, which stops by itself when nothing structural changed, and its report if it ran.
- [x] 6.3 `/qa add-builder-agents`: scripted pass and an exact report. `tq` is unchanged.
- [x] 6.4 Write `acceptance.md`, including the smoke-test record and the cost.
