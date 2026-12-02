# Tasks

Backlog items: every group serves B-110; group 1 also serves B-111 (the coverage tests of
`qa/areas.json`). Two test-engineer runs: one for group 1, one for groups 2 and 3. One
software-engineer run makes groups 1 and 2 green (merged: both change the runner; green
when both groups' tests pass). The Lead makes group 3 green (`scripts/flow.py` is a guard
script) and writes group 4.

## 1. The runner: fake clock, slow set and pack (test engineer, then software engineer)

- [x] 1.1 Tests, as design.md D1, D2 and D4 say.
  - Tests: `tests/unit/qa/test_fake_clock.py` (new: `shifted_datetime`, `apply` in a
    subprocess, `install_clock_shim`, `install_tq`'s shim and its `SandboxError`, `@advance`,
    `build_env`'s offset and the refused `QA_` prefix, the three fitness tests of D1);
    `tests/unit/test_architecture_rules.py` (`clock_reads` widened, with its sample);
    `tests/unit/qa/test_selection.py` (`Areas.slow` and its load error, the slow rule, the
    left-out reason, `select_pack`, `slow_set`, `slow_set_problems`);
    `tests/unit/qa/test_qa_run_cli.py` (`--pack`, `--slow`, the refusal of D2's problems,
    the help and the docstring usage); `tests/unit/test_qa_files.py` (D4: untracked files,
    the capabilities of changes in progress).
  - Reuse: `scenario()`, `fake_command()` and `run_one()` from `tests/support/qa_fakes.py`;
    the `qa` and `fake_tq` fixtures and `run()` of `tests/unit/qa/test_qa_run_cli.py`;
    `make()` and `write_areas()` of `tests/unit/qa/test_selection.py`; the real-`tq` fixture
    of `tests/unit/qa/test_run_directives.py` (read how it is built; share it through
    `tests/support/` rather than copy it); `tracked_files()` of `tests/unit/test_qa_files.py`;
    `clock_reads()` and `modules()` of `tests/unit/test_architecture_rules.py` (move them to
    `tests/support/` if the new test needs them).
  - Design: D1, D2, D4.
  - Signatures: `qa_lib.clock_shim.apply(environ: Mapping[str, str]) -> None`;
    `qa_lib.clock_shim.shifted_datetime(base: type[datetime], offset_seconds: int) ->
    type[datetime]`; `qa_lib.clock_shim.OFFSET_VARIABLE`;
    `qa_lib.files.install_clock_shim(site_packages: Path) -> None`;
    `qa_lib.files.install_tq(repo: Path, root: Path) -> Path` (today's);
    `Command.clock_offset: int`; `Pending.clock_offset: int`;
    `qa_lib.sandbox.build_env(root: Path, data: Path, settings: dict[str, str],
    clock_offset: int = 0) -> dict[str, str]`; `Areas.slow: list[str]` (default `[]`, after
    `widen`); `qa_lib.selection.select(paths, scenarios, areas) -> Selection` (today's);
    `qa_lib.selection.select_pack(paths: list[str], scenarios: list[Scenario], areas:
    Areas) -> Selection`; `qa_lib.slow_set.slow_set(scenarios: list[Scenario], areas:
    Areas) -> list[str]`; `qa_lib.slow_set.slow_set_problems(scenarios: list[Scenario],
    areas: Areas) -> list[str]`; `clock_reads(source: str) -> list[str]` (today's, widened).
  - Red: each new test fails on a missing module, function, attribute, mode or directive, or
    on the rule's effect absent. Passing on today's tree by design (boundary guards; the Lead
    proves each by mutation): the two D4 tests, D1's fitness tests 1 and 2 on the real
    source, and the widened `clock_reads` on today's source.
  - Run: `uv run pytest tests/unit/qa/test_fake_clock.py tests/unit/test_architecture_rules.py
    tests/unit/qa/test_selection.py tests/unit/qa/test_qa_run_cli.py
    tests/unit/test_qa_files.py -q --tb=line -rf`.

- [x] 1.2 Code (software engineer, one run for groups 1 and 2), as D1, D2, D5, D6 and D8 say. Makes 1.1 and 2.1 pass.
  - Code: `scripts/qa_lib/clock_shim.py` (new), `files.py`, `model.py`, `directives.py`,
    `transcript.py`, `sandbox.py`, `selection.py`, `runner.py`, `explore.py`,
    `fake_powershell.py`, `expand.py`, `matching.py`; `scripts/qa_run.py`; a new module where
    a file would pass 200 lines.
  - Design: D1, D2, D5, D6, D8.
  - Signatures: as 1.1 and 2.1.
  - Run: `uv run python scripts/run_gates.py`.

## 2. The runner: toast lines, digits in expected output, the pass's time (test engineer, then software engineer)

- [x] 2.1 Tests, as design.md D5, D6 and D8 say.
  - Tests: `tests/unit/qa/test_toast_lines.py` (new: the fake's record, `take_toasts`, the
    runner's comparison and message, explore's `~` lines);
    `tests/unit/qa/test_transcript.py` (`~` lines, the refusal without `@fake-powershell`);
    `tests/unit/qa/test_more_directives.py` (`<DIGITS:n>` in expected lines,
    `expand_digits`); `tests/unit/qa/test_runner.py` (D8: `summarize`'s time) and
    `tests/unit/qa/test_qa_run_cli.py` (the summary line of a run ends `in <s> s`).
  - Reuse: `scenario()`, `fake_command()` and `run_one()` from `tests/support/qa_fakes.py`;
    the fake-`tq` builders of `tests/unit/qa/test_more_directives.py`;
    `notification_of()` of `tests/support/fake_powershell.py` only as a model of the payload
    (the runner's fake is `scripts/qa_lib/fake_powershell.py`).
  - Design: D5, D6, D8.
  - Signatures: `qa_lib.runner.summarize(results: list[Result], seconds: float) ->
    tuple[str, int]`; `Command.expected_toast: list[str]`;
    `qa_lib.fake_powershell.take_toasts(folder: Path) -> list[str]`;
    `qa_lib.fake_powershell.install_fake_powershell(folder: Path, mode: str) -> None`
    (today's); `qa_lib.expand.expand_digits(text: str) -> str`;
    `qa_lib.matching.match_lines(expected: list[str], actual: list[str]) -> str | None`
    (today's); `qa_lib.transcript.parse_scenarios(text: str, source: str) ->
    list[Scenario]` (today's).
  - Red: each new test fails on a missing function or attribute, an unread `~` line, or the
    digits not matched.
  - Run: `uv run pytest tests/unit/qa/test_toast_lines.py tests/unit/qa/test_transcript.py
    tests/unit/qa/test_more_directives.py tests/unit/qa/test_runner.py
    tests/unit/qa/test_qa_run_cli.py -q --tb=line -rf`.
  - Green: task 1.2 makes these pass too.

## 3. The workflow tasks run the pack (test engineer, then Lead)

- [x] 3.1 Tests, as design.md D3 says (written in the same test-engineer run as 2.1).
  - Tests: `tests/unit/test_flow.py`.
  - Reuse: `step()`, `status_of()` and the fake runner of `tests/unit/test_flow.py`.
  - Design: D3.
  - Signatures: `flow.qa_end_steps(folder: str, since: str = "HEAD") -> tuple[Step, ...]`;
    `flow.fixes_steps(snapshot: str, out: str, since: str = "HEAD") -> tuple[Step, ...]`;
    `flow.main(argv: Sequence[str] | None = None, runner: Runner = subprocess.run) -> int`
    (today's).
  - Red: `qa-end` and `fixes` run `--all` and refuse `--since`.
  - Run: `uv run pytest tests/unit/test_flow.py -q --tb=line -rf`.
- [x] 3.2 Code (Lead): `scripts/flow.py`, as D3 says. Makes 3.1 pass. Run:
  `uv run python scripts/run_gates.py`.

## 4. QA files, docs and the team's instructions (Lead)

- [x] 4.1 `qa/areas.json` (`slow`, `real-clock`), the scenarios of D7, `qa/README.md`. Run:
  `uv run python scripts/run_gates.py` and `uv run python scripts/qa_run.py --ids
  QA-128,QA-129,QA-171,QA-172,QA-173,QA-174,QA-175,QA-191`.
- [x] 4.2 `.claude/agents/qa-engineer.md`, `.claude/commands/qa.md`,
  `.claude/skills/change-lifecycle/SKILL.md`, `docs/team/profile.md` (Scripts; the watched
  list gains `tests/unit/qa/test_fake_clock.py`), `STRUCTURE.md`, as D3 says. Run:
  `uv run python scripts/run_gates.py`.
- [x] 4.3 ADR-28 and its index row (proposed until G2), `BACKLOG.md`, `PLAN.md`. Run:
  `uv run python scripts/run_gates.py`.

- [x] 4.4 The team-turnaround quality attribute scenario(s) the architect proposes (`/architect
  decide`), written into `docs/architecture/drivers.md` as proposed until G2; ADR-28 cites
  them. Run: `uv run python scripts/run_gates.py`.

## 5. Integration checks

- [x] 5.1 `/qa speed-up-qa` and an exact report of its results, with the pack's time
  (R-37: 0 defects; `qa-end`'s pack 199 of 199 in 181 s; the slow set by hand 2 of 2 in
  141 s; the last `fixes` pack 199 of 199 in 179 s).
- [x] 5.2 `/architect review speed-up-qa` (it stops by itself when nothing structural
  changed), and its report if it ran (did not run: the `verify` task printed no TRIGGER).
- [x] 5.3 A `code-reviewer` pass on the change's diff, a `prompt-auditor` pass on the edited
  instruction files, and the triaged findings (code review 4 passes, 19 findings, all
  fixed; prompt audit 4 passes, 6 findings, all fixed; see acceptance.md).
