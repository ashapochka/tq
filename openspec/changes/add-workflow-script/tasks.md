# Tasks

Backlog items: every group serves B-72. One test-engineer run writes the tests of groups 1
and 2. The software engineer writes group 1's scripts. The Lead writes groups 2 and 3 (the
guard list, the profile, the lifecycle, the QA command and the records).

## 1. The workflow script (software engineer)

- [x] 1.1 Tests (test engineer), as design.md D2 to D4 and D8 say:
  `tests/unit/test_flow.py` and `tests/unit/test_flow_red.py`, with the judges, `run_steps`
  with a fake runner, the report's exact lines, every task builder's steps,
  `first_commit_scope`, `watched_paths`, `newest_session`, `main`'s exit statuses, and the
  one real `uv run pytest -q -rA` run through `red_step`. They fail because the modules do
  not exist. Run: `uv run pytest tests/unit/test_flow.py tests/unit/test_flow_red.py`.
- [x] 1.2 Code (software engineer): `scripts/flow.py`, `scripts/flow_steps.py` and
  `scripts/flow_red.py`, as D1 to D4 say. Makes 1.1 pass. Run:
  `uv run python scripts/run_gates.py`.

## 2. Protect the script (Lead)

- [x] 2.1 Test (test engineer, in the same run as 1.1), as D5 says: the three files join the
  scripts `tests/unit/test_guard_makers.py` checks are protected. Red until 2.2. Run:
  `uv run pytest tests/unit/test_guard_makers.py tests/unit/test_maker_lanes.py`.
- [x] 2.2 Guard (Lead): the three files join `PROTECTED_SCRIPTS` in
  `scripts/guard_makers.py` and the profile's guard list, in D5's order. Makes 2.1 pass. Run:
  `uv run python scripts/run_gates.py`.

## 3. Lifecycle, QA command and records (Lead)

- [x] 3.1 The profile's Scripts line, the BUILD, VERIFY and G2 text of
  `.claude/skills/change-lifecycle/SKILL.md`, `.claude/commands/qa.md` steps 1, 2, 4 and 5,
  and `STRUCTURE.md`, as D6 says. Checked by `tests/unit/test_team_docs.py` and
  `tests/unit/test_team_profile.py`. Run: `uv run python scripts/run_gates.py`.
- [x] 3.2 L-42 in the lessons record (D6); RK-07 was written to the risk register at PROPOSE.
  Checked by `tests/unit/test_team_docs.py` and `tests/unit/test_arch_docs.py`. Run:
  `uv run python scripts/run_gates.py`.

## 4. Integration checks (Lead)

- [x] 4.1 `scripts/architecture_candidates.py` (through the new `verify` task), and
  `/architect review add-workflow-script` if it prints a TRIGGER; its report.
- [x] 4.2 The `code-reviewer` pass on the change's diff, and the triaged findings.
- [x] 4.3 The prompt audit of the lifecycle, the QA command, the profile, the lessons record
  and `STRUCTURE.md`, and the triaged findings.
- [x] 4.4 `/qa add-workflow-script` (a confirmation run, through `qa-start` and `qa-end`) and
  an exact report of its results.
- [x] 4.5 The gate command, with exact counts, then the acceptance report (G2).

## 5. Read-only search for the makers (Lead; added during BUILD at the user's request, runs before group 4)

- [x] 5.1 Tests (test engineer), as design.md D10 says: `tests/unit/test_guard_search.py`,
  the `test-bash` and `code-bash` rows and reasons in `tests/unit/test_guard_makers.py`, and
  `scripts/guard_search.py` among the protected scripts; also the I001 import order in
  `tests/unit/test_flow.py` and `tests/unit/test_flow_red.py`. Red until 5.2. Run:
  `uv run pytest tests/unit/test_guard_search.py tests/unit/test_guard_makers.py`.
- [x] 5.2 Guard (Lead): `scripts/guard_search.py`, `scripts/guard_makers.py` (the search
  check, the reasons, `PROTECTED_SCRIPTS`), the profile's guard list and ADR-19's
  amendment, as D10 says. Makes 5.1 pass. Run: `uv run python scripts/run_gates.py`.

## 6. The QA engineer searches too (Lead; added at G2 at the user's request)

- [x] 6.1 Tests (test engineer), as design.md D11 says, in `tests/unit/test_claude_guard.py`.
  Red until 6.2. Run: `uv run pytest tests/unit/test_claude_guard.py`.
- [x] 6.2 Guard (Lead): `scripts/claude_guard.py` (`_check_qa_bash`, `QA_BASH_REASON`), the QA
  agent's text, ADR-12's amendment and L-41, as D11 says. Makes 6.1 pass. Run:
  `uv run python scripts/run_gates.py`.

## 7. The real-data guard reads Python code by its tokens (Lead; added at G2 at the user's request)

- [x] 7.1 Tests (test engineer), as design.md D12 says, in `tests/unit/test_guard_embedded.py`
  and `tests/unit/test_claude_guard.py`. Red until 7.2. Run:
  `uv run pytest tests/unit/test_guard_embedded.py tests/unit/test_claude_guard.py`.
- [x] 7.2 Guard (Lead): `scripts/guard_embedded.py` and `scripts/guard_shell.py`, as D12 says,
  and L-43. Makes 7.1 pass. Run: `uv run python scripts/run_gates.py`.
