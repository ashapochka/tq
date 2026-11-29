# Tasks

Backlog items: group 1 serves B-87, group 2 serves B-88, group 3 serves B-89, and group 4
serves B-88 and B-89. One test-engineer run writes the tests of groups 1 to 3 (three test
files). The Lead makes them green: the code is in guard scripts, and the agent file and
records are the Lead's lane.

## 1. The red judge reads spaced parameter ids (Lead)

- [x] 1.1 Tests (test engineer), as design.md D2 says, in `tests/unit/test_flow_red.py`:
  a `PASSED` line whose id holds a space in its parameter part is read with its whole id; a
  `FAILED` line with such an id keeps its message; a `FAILED` line with such an id and a
  message holding brackets splits at the first `] - `; an id with no parameter part and a
  message holding brackets and ` - ` keeps its id and message (boundary guard); the real
  pytest run reads a parametrized test whose id is `a b` (a new test beside
  `test_the_real_pytest_summary_reads_as_expected`).
  - Tests: `tests/unit/test_flow_red.py`.
  - Reuse: `X`, `SUMMARY`, `norm`; `red_judge`, `red_step` from `scripts/flow_red.py`;
    `run_steps` from `scripts/flow_steps.py`; `ROOT` from `tests/support/team_files.py`.
  - Design: D2, D7.
  - Signatures: `red_judge(ids: Sequence[str], passing: Sequence[str]) -> Judge`;
    `red_step(ids: Sequence[str], passing: Sequence[str]) -> Step`.
  - Red: the spaced-id tests fail, since the line is not read (`no test ran` or `MISSING`);
    the boundary guard passes.
  - Run: `uv run pytest tests/unit/test_flow_red.py -q --tb=line -rf`.
- [x] 1.2 `OUTCOME` in `scripts/flow_red.py` (Lead), as D2 says. Makes 1.1 pass. Run:
  `uv run python scripts/run_gates.py`.

## 2. The QA engineer's table and its test (Lead)

- [x] 2.1 Tests (test engineer), as D4 says, in `tests/unit/test_maker_commands.py`: the
  mapping of required forms, `guard_allows`, the three QA sample tests and the
  `qa-engineer` parameter of the real-file test.
  - Tests: `tests/unit/test_maker_commands.py`.
  - Reuse: its own `sample`, `table_rows`, `command_table_problems`, `guard_problems`;
    `AGENTS`, `ROOT` from `tests/support/team_files.py`.
  - Design: D3 (the rows, for the good QA sample), D4.
  - Signatures: `command_table_problems(text: str, mode: str) -> list[str]`;
    `guard_allows(mode: str, command: str) -> bool` (in the test file);
    `maker_allows(mode: str, tool_input: dict[str, object], project: Path) -> bool` from
    `scripts/guard_makers.py`; `decide(mode: str, payload: object, project: Path) -> Decision`
    from `scripts/claude_guard.py`.
  - Red: `test_the_agent_file_table_matches_the_guard[qa-engineer]` fails with
    `['no table under "## Commands the hook denies"']`; the sample tests pass by design (the
    checker is in the test file), proved by a mutation the Lead runs.
  - Run: `uv run pytest tests/unit/test_maker_commands.py -q --tb=line -rf`.
- [x] 2.2 The table in `.claude/agents/qa-engineer.md` (Lead), as D3 says. Makes 2.1 pass.
  Run: `uv run python scripts/run_gates.py`.

## 3. The project hook sends `tq` to a test database (Lead)

- [x] 3.1 Tests (test engineer), as D5 and D7 say, in `tests/unit/test_claude_guard.py`:
  the changed real-database tests (D7's list) expecting `rewrite`; `sandboxed`, including a
  data home with a space; `sandbox_data_home` under a pinned `HOME`; the rewrite keeps the
  other `tool_input` fields; each real-home form asks with `REAL_HOME_REASON` (the
  assignments with `~`, `$HOME`, `${HOME}`, the pinned absolute home, a trailing `/`, a
  quoted value, an empty value and `''`; `unset XDG_DATA_HOME; tq list`;
  `env -u XDG_DATA_HOME tq list`; `env --unset=XDG_DATA_HOME tq list`; an `export` of the
  real home on its own line); the test data home, `$(mktemp -d)` and another absolute
  value are left alone (`none`); a real-home assignment in a command that does not name
  `tq` is left alone; the script prints the rewrite in the shape D5 gives, with no
  `permissionDecision`; the script prints the real-home ask; a rewritten command run by
  `bash` sees the test data home, also after a here-document and a `cd`.
  - Tests: `tests/unit/test_claude_guard.py`.
  - Reuse: its own `bash`, `run_script`, `output_of`, `PROJECT`; `monkeypatch.setenv("HOME", ...)`.
  - Design: D5, D7.
  - Signatures: `decide(mode: str, payload: object, project: Path) -> Decision`;
    `Decision(kind: str, reason: str = "", updated_input: dict[str, object] | None = None)`;
    `claude_guard.sandboxed(command: str, data_home: Path) -> str`;
    `claude_guard.sandbox_data_home() -> Path`; `claude_guard.REAL_HOME_REASON: str`;
    `guard_shell.points_tq_at_real_data(command: str, home: Path) -> bool`. Reach the new
    names through their modules (D7).
  - Red: the rewrite tests fail with `'ask' == 'rewrite'`-style assertions; the real-home
    asks fail with `'none' == 'ask'`; the new names fail with `AttributeError`; the
    left-alone cases pass (boundary guards).
  - Run: `uv run pytest tests/unit/test_claude_guard.py -q --tb=line -rf`.
- [x] 3.2 `scripts/claude_guard.py` and `scripts/guard_shell.py` (Lead), as D5 says. Makes
  3.1 pass. Run: `uv run python scripts/run_gates.py`.

- [x] 3.3 Follow-up found in BUILD (design D3, D4, D5 "Revised in BUILD"), tests (test
  engineer): in `tests/unit/test_maker_commands.py`, drop `"uv run tq"` from the `qa-bash`
  forms and make the good QA sample the revised D3 rows; in `tests/unit/test_guard_makers.py`,
  add `scripts/guard_real_data.py` to `test_the_new_guard_scripts_are_protected`. The Lead's
  part (the new `scripts/guard_real_data.py`, the protected list, the QA table, the profile
  and `STRUCTURE.md`) is written first; these tests pass on it and are proved by mutation.
  - Tests: `tests/unit/test_maker_commands.py`, `tests/unit/test_guard_makers.py`.
  - Run: `uv run pytest tests/unit/test_maker_commands.py tests/unit/test_guard_makers.py -q --tb=line -rf`.

- [x] 3.4 Review fixes (code review F-01 to F-05, F-08; design D5 "revised in VERIFY"), tests
  (test engineer) in `tests/unit/test_claude_guard.py`, then the Lead's code in
  `scripts/guard_shell.py`.
  - Run: `uv run pytest tests/unit/test_claude_guard.py -q --tb=line -rf`.

## 4. Docs and records (Lead)

- [x] 4.1 `CLAUDE.md`, `docs/team/profile.md`, `STRUCTURE.md` and L-44 in
  `docs/team/lessons.md`, as D6 says. Checked by `tests/unit/test_team_docs.py`,
  `tests/unit/test_team_profile.py` and `tests/unit/test_structure_map.py` where they apply.
  Run: `uv run python scripts/run_gates.py`.

## 5. Integration checks (Lead)

- [x] 5.1 The `verify` task (architecture candidates), the code review, the prompt audit and
  `/qa`, as D8 says; the live hook check for the G2 demo; triage by the findings policy.
- [x] 5.2 Every gate in `CLAUDE.md`, through the gate command, with exact counts.
