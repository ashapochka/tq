# Tasks

Backlog items: every group serves B-92. One test-engineer run writes group 1's tests; one
software-engineer run makes them green. The Lead writes the docs.

## 1. The seven runner features (test engineer, then software engineer)

- [x] 1.1 Tests, as design.md D1 to D3 say.
  - Tests: `tests/unit/qa/test_more_directives.py` (new); `tests/support/qa_fakes.py` if a
    fake needs a new mode.
  - Reuse: `scenario()` and `run_one()` from `tests/support/qa_fakes.py`; the fake `tq` and
    the real-`tq` fixtures of `tests/unit/qa/test_runner.py` and
    `tests/unit/qa/test_run_directives.py` (read how they are built; reuse, do not copy,
    where a fixture can be shared through `tests/support/`).
  - Design: D1, D2, D3.
  - Signatures: `Command.tty: bool`; `Pending.tty: bool`; `Scenario.db_tasks: int`;
    `Scenario.noenter: bool`; `Scenario.data_link_to_mnt: bool`;
    `Scenario.fake_powershell: str | None`; `expand_command(text: str) -> str` in
    `qa_lib.expand`; `data_home(root: Path, scenario: Scenario) -> Path` and
    `prepare(scenario: Scenario, data: Path, tq: Path, env: dict[str, str]) -> None` in
    `qa_lib.sandbox` (today's signatures);
    `build_env(root: Path, data: Path, settings: dict[str, str]) -> dict[str, str]`
    (today's; the fake folder is added by the runner, not by a scenario setting).
  - Red: every new test fails (unknown directive, missing attribute or function, or the
    feature's effect absent); the clash messages fail on wording.
  - Run: `uv run pytest tests/unit/qa/test_more_directives.py -q --tb=line -rf`.
- [x] 1.2 Code (software engineer), as D1 to D3 say. Makes 1.1 pass.
  - Code: `scripts/qa_lib/model.py`, `directives.py`, `transcript.py`, `expand.py`,
    `sandbox.py`, `process.py`, `runner.py`, `explore.py`, and a new module where a file
    would pass 200 lines.
  - Run: `uv run python scripts/run_gates.py`.

## 2. Docs (Lead)

- [x] 2.1 `qa/README.md` (D4). Run: `uv run python scripts/run_gates.py`.
