# Tasks

## 1. The gate contract (fitness test first)

- [x] 1.1 Write `tests/unit/test_coverage_gate.py` (docstring cites ADR-18). It contains a checker for the coverage settings and a pragma-reason checker, each tested first on a sample that breaks it. Then add the repository assertions (`source` names `tq` and `scripts`, `branch`, `patch` contains `subprocess`, `parallel`, `fail_under = 100`, no bare `pragma: no cover` in `src/` or `scripts/`). See them fail for the right reason against today's `pyproject.toml`. Run: `uv run pytest tests/unit/test_coverage_gate.py`.
- [x] 1.2 Check the coverage changelog for the first version that supports `patch = ["subprocess"]`. Then change `pyproject.toml`: the coverage settings above, `exclude_also` for the `__main__` guard, and a `coverage` lower bound in the dev group. Then `uv sync`. Makes 1.1 pass. Run `uv run pytest --cov` and record the per-file gaps: the gate now fails below 100%, as expected, until group 2 is done.
- [x] 1.3 Type-check the scripts (G1 answer 2): add `scripts` to `[tool.mypy] files`, with a fitness assertion in `test_coverage_gate.py` that it is listed (seen failing first), and fix the strict errors (3 in `scripts/qa_lib/sandbox.py` today) without `# type: ignore`. Run: `uv run mypy` and `uv run pytest tests/unit/test_coverage_gate.py`.

## 2. Close the script gaps (a failing test is not possible for coverage gaps: each new test is seen reaching the named lines in the coverage report)

- [x] 2.1 `scripts/claude_guard.py` (81%: lines 66, 75, 99-100, 141-154, 158): tests in `tests/unit/test_claude_guard.py`. Run: `uv run pytest --cov tests/unit/test_claude_guard.py`.
- [x] 2.2 `scripts/architecture_candidates.py` (87%), `scripts/arch_lib/checks.py`, `scripts/arch_lib/source.py`: tests in `tests/unit/test_architecture_candidates.py`.
- [x] 2.3 `scripts/qa_lib/files.py`, `qa_lib/explore.py`, `qa_lib/selection.py`, `qa_lib/runner.py`, `qa_lib/sandbox.py`, `qa_lib/transcript.py`, `scripts/qa_run.py`: tests under `tests/unit/qa/`.
- [x] 2.4 `scripts/agent_costs.py`, `scripts/team_lib/ledger.py`, `scripts/check_traceability.py`, `scripts/spec_review_candidates.py`: tests in their existing test files.
- [x] 2.5 Any line no test can reach: delete it (or exclude it with `# pragma: no cover - <reason>`), and note each case for G2. Then `uv run pytest --cov` passes at 100%.

## 3. Decision and docs

- [x] 3.1 Write `docs/architecture/decisions/18-full-branch-coverage.md` (status `proposed`, no `supersedes` link until G2) from the architect's draft, and its index row in `docs/architecture/README.md`. Run: `uv run pytest tests/unit/test_arch_docs.py`.
- [x] 3.2 Update the floor wherever the gate is stated: the `CLAUDE.md` gate comment, the `docs/team/profile.md` Gates line, the `README.md` gate table, and `.claude/rules/testing.md` (100% branch, scripts included, the pragma rule, citing ADR-18). Run: `uv run pytest tests/unit/test_team_profile.py tests/unit/test_readme_tree.py tests/unit/test_arch_docs.py`.
- [x] 3.3 BACKLOG: B-26 stays open until the archive (the backlog test needs the archived change). Run every gate in `CLAUDE.md`.

## 4. Verify

- [x] 4.1 Code review: write the diff for the `code-reviewer` agent as the change-lifecycle skill describes, run the review, triage the findings, and run the proposed mutations (including loosening each coverage setting, which the fitness test must catch).
- [x] 4.2 `/architect review gate-script-coverage` (it stops by itself when nothing structural changed), and its report if it ran.
- [x] 4.3 `/qa gate-script-coverage`: a smoke run of the QA runner, whose code this change tests, with an exact report of the results.
- [x] 4.4 Write `acceptance.md`, including every line deleted or excluded in 2.5.
