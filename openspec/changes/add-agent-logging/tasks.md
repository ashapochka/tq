# Tasks

Backlog items: every group serves B-220.

Every `Run:` line uses `-q --tb=line -rf`.

## 1. Domain and storage (software engineer)

- [x] 1.1 Settings and config (B-220): `Settings` gains `trace_variable`, `trace_file` and
  `trace_frames`; `config.toml` holds them; the loader reads them.
  - Tests: `tests/product/unit/storage/test_configuration_file.py`,
    `tests/product/unit/service/test_load_settings.py`, `tests/conftest.py`.
  - Reuse: `tests/support/configuration.py`; the existing settings fixtures of the two test files.
  - Design: D1, D5, D7.
  - Signatures: `Settings.trace_variable: str`, `Settings.trace_file: str`,
    `Settings.trace_frames: int`.
  - Code: `src/tq/domain/settings.py`, `src/tq/storage/configuration.py`, `src/tq/config.toml`.
  - Run: `uv run pytest tests/product/unit/storage/test_configuration_file.py tests/product/unit/service/test_load_settings.py -q --tb=line -rf`
- [x] 1.2 `Environment.state_home` and `variable` (B-220): the state home and the variable read
  turn green.
  - Tests: `tests/product/unit/storage/test_environment.py`.
  - Reuse: the existing environment tests in that file; `tests/support/`.
  - Design: D1, D5, D7.
  - Signatures: `Environment.state_home() -> Path`; `Environment.variable(name: str) -> str`.
  - Code: `src/tq/storage/environment.py`.
  - Run: `uv run pytest tests/product/unit/storage/test_environment.py -q --tb=line -rf`
- [x] 1.3 `summarize_command` and `trace_line` (B-220): the pure summary and line builder turn
  green, including a unit test that a refusal message holding the lone surrogate `"\udcff"` is
  written as a valid line; frames are read with `walk_tb` or `tb_next` and the code object's
  attributes only (D2).
  - Tests: `tests/product/unit/domain/test_trace.py` (new), `tests/product/unit/cli/test_command_summary.py`
    (new; the summary's tests, moved out of `test_trace.py`).
  - Reuse: `tests/support/configuration.py` for a `Settings` value; `tests/support/`.
  - Design: D2, D5, D6, D7.
  - Signatures: `CommandSummary(command: str, options: tuple[str, ...], ids: tuple[int, ...],
    words: int)`; `summarize_command(argv: Sequence[str], command_names: Collection[str]) ->
    CommandSummary`; `trace_line(event: str, at: datetime, run: str, data: str, summary:
    CommandSummary, settings: Settings, exit_status: int | None = None, error: BaseException |
    None = None) -> str`.
  - Code: `src/tq/domain/command_summary.py` (`CommandSummary`), `src/tq/domain/trace.py` (`trace_line`; corrected during apply), `src/tq/cli/command_summary.py`
    (`summarize_command`: the layers below the cli name no option, D5).
  - Run: `uv run pytest tests/product/unit/domain/test_trace.py tests/product/unit/cli/test_command_summary.py -q --tb=line -rf`
- [x] 1.4 `trace_target`, `append_line`, `new_run_id`, `TraceNotWrittenError` and
  `TraceSettingError` (B-220): the storage tests turn green.
  - Tests: `tests/product/unit/storage/test_trace_file.py` (new).
  - Reuse: the environment helpers of `tests/product/unit/storage/test_environment.py`;
    `tests/support/`.
  - Design: D1, D3, D5, D6, D7.
  - Signatures: `TraceTarget(path: Path, make_folder: bool)`; `trace_target(environment:
    Environment, settings: Settings) -> TraceTarget | None`; `append_line(target: TraceTarget,
    line: str) -> None`; `new_run_id() -> str`; `TraceNotWrittenError(path: Path, reason: str)`;
    `TraceSettingError(variable: str, value: str)`.
  - Code: `src/tq/storage/trace_file.py`.
  - Run: `uv run pytest tests/product/unit/storage/test_trace_file.py -q --tb=line -rf`

## 2. Service and command line (software engineer)

- [x] 2.1 `Tracer` (B-220): one warning on the first failed write or an unknown `TQ_TRACE`
  value, then silence; the line's `data`; the lazy import of `tq.domain.trace` once a target
  exists; a tracer with no target does nothing.
  - Tests: `tests/product/unit/service/test_tracing.py` (new).
  - Reuse: the service test helpers in `tests/support/`; the settings fixture of
    `tests/product/unit/service/test_load_settings.py`.
  - Design: D2, D3, D4, D5, D7.
  - Signatures: `Tracer.for_this_process(summary: CommandSummary, now: datetime, settings:
    Settings) -> Tracer`; `Tracer.for_environment(environment: Environment, summary:
    CommandSummary, now: datetime, settings: Settings) -> Tracer`; `Tracer.start(at: datetime) -> str | None`;
    `Tracer.check_failed(at: datetime, error: TqError) -> str | None`;
    `Tracer.finish(exit_status: int, error: BaseException | None = None) -> str | None`.
  - Code: `src/tq/service/tracing.py`.
  - Run: `uv run pytest tests/product/unit/service/test_tracing.py -q --tb=line -rf`
- [x] 2.2 `main` and `_dispatch` (B-220): every command ends with its trace line; the scenarios
  of requirements 1 to 8 turn green.
  - Tests: `tests/product/features/command_trace.feature` (new),
    `tests/product/features/test_command_trace.py` (new), `tests/support/steps_trace.py` (new),
    `tests/product/e2e/test_trace_e2e.py` (new), `tests/product/e2e/conftest.py`,
    `tests/shared/unit/test_architecture_rules.py` (the three fitness tests of D7).
  - Passing before the code (flow.py red --passing): the scenarios "No trace is written when
    TQ_TRACE is not set", "TQ_TRACE set to 0 writes no trace and no warning", "An empty TQ_TRACE
    writes no trace and no warning", and the fitness tests on `secrets`/`random`/`uuid` and on
    the source-reading traceback names.
  - Reuse: `tests/support/cli_runner.py`, `tests/support/command_run.py`,
    `tests/support/crash_writer.py`, `tests/support/e2e_helpers.py`, `tests/support/configuration.py`;
    the step modules of `tests/product/features/test_failure_reporting.py` and
    `tests/product/features/test_task_completion.py`.
  - Design: D2, D3, D5, D7.
  - Signatures: `Tracer.for_this_process`, `Tracer.finish` (see 2.1); `main` prints a returned
    warning as `tq: warning: <warning>` on stderr (corrected during apply).
  - Code: `src/tq/cli/__init__.py`.
  - Run: `uv run pytest tests/product/features/test_command_trace.py tests/product/e2e/test_trace_e2e.py tests/shared/unit/test_architecture_rules.py -q --tb=line -rf`
- [x] 2.3 `watch` (B-220): the five watch scenarios (requirement 9) turn green.
  - Tests: `tests/product/features/command_trace.feature`,
    `tests/product/features/test_command_trace.py`, `tests/support/steps_trace.py`.
  - Reuse: the watch steps of `tests/product/features/test_task_reminders.py`;
    `tests/support/fake_powershell.py`; `tests/support/`.
  - Design: D3, D4, D5, D7.
  - Signatures: `watch_command(..., tracer: Tracer | None = None)`; `Tracer.start`,
    `Tracer.check_failed` (see 2.1).
  - Code: `src/tq/cli/watch.py` (and a split-out module if it passes 200 lines).
  - Run: `uv run pytest tests/product/features/test_command_trace.py tests/product/features/test_task_reminders.py -q --tb=line -rf`

## 3. Docs, decisions and QA (Lead)

- [x] 3.1 `README.md`: a section "Tracing for troubleshooting" (how to switch it on, the default
  path, what a line holds and never holds, the unknown-value warning, "a command that is killed
  leaves no line", the example line); the package tree lines for the three new modules and the
  `environment.py` line; the `config.toml` copies.
- [x] 3.2 ADR-48 (written at PROPOSE; accepted at G2) and the consequence lines in ADR-22, ADR-10
  and ADR-47; `.claude/rules/storage.md` (the boundary list gains `trace_target`, `append_line`,
  `new_run_id`, `TraceNotWrittenError`, `TraceSettingError`; the surroundings list gains the
  state home and random bytes) and `.claude/rules/architecture.md` (rule 9's import list gains
  `secrets`, `random`, `uuid`); `docs/architecture/drivers.md` (the attribute "Diagnosable after
  the fact" and QS-20, `assumed`; QS-19's measure also scans the trace written with
  `TQ_TRACE=1`); RK-01's note and RK-57's review trigger adds connect-google-calendar (B-215).
- [x] 3.3 Brief the QA engineer, at VERIFY, to add a QA scenario file for the trace (on, off,
  unwritable, the unknown-value warning, watch), with a `TQ_TRACE=<absolute path>` inside each
  scenario's throwaway folder.
