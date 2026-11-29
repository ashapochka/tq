# Tasks

Backlog items: group 1 serves B-74; group 2 serves B-74 and B-76. One test-engineer run
writes group 1's test. The Lead writes everything else (the agent files, the lifecycle and
the records are the Lead's lane).

## 1. The command tables and their test (Lead)

- [x] 1.1 Test (test engineer), as design.md D3 says.
  - Tests: `tests/unit/test_maker_commands.py` (new).
  - Reuse: `AGENTS`, `ROOT` from `tests/support/team_files.py`; the file layout of
    `tests/unit/test_team_docs.py` (checker, sample tests, real-file tests).
  - Design: D3 (the checker, its problems and wording, the tests), D2 (the two tables, as the
    real files will hold them).
  - Signatures: `command_table_problems(text: str, mode: str) -> list[str]` (in the test
    file); `maker_allows(mode: str, tool_input: dict[str, object], project: Path) -> bool`
    from `scripts/guard_makers.py`.
  - Red: the two real-file cases fail with `no table under "## Commands the hook denies"`; the
    sample tests pass by design (D3).
  - Run: `uv run pytest tests/unit/test_maker_commands.py -q --tb=line -rf`.
- [x] 1.2 The agent files (Lead): `.claude/agents/test-engineer.md` and
  `.claude/agents/software-engineer.md`, as D2 says, and the new test in the profile's
  watched paths (D1). Makes 1.1 pass. Run: `uv run python scripts/run_gates.py`.

## 2. The lifecycle and the records (Lead)

- [x] 2.1 `.claude/skills/change-lifecycle/SKILL.md`: PROPOSE step 3, BUILD steps 2, 3 and 5,
  and the after-the-last-group paragraph, as D4 says. Checked by
  `tests/unit/test_team_docs.py`. Run: `uv run python scripts/run_gates.py`.
- [x] 2.2 L-44 in `docs/team/lessons.md` (D5), and `STRUCTURE.md` if
  `tests/unit/test_structure_map.py` asks for the new test. Checked by
  `tests/unit/test_team_docs.py` and `tests/unit/test_structure_map.py`. Run:
  `uv run python scripts/run_gates.py`.

## 3. Integration checks (Lead)

- [x] 3.1 The `verify` task (architecture candidates), the code review, the prompt audit and
  `/qa`, as D7 says; triage by the findings policy.
- [x] 3.2 Every gate in `CLAUDE.md`, through the gate command, with exact counts.
