# Tasks

Backlog items:

- groups 1 and 6 serve B-93 and B-63;
- group 2 serves B-86, B-61 and B-99;
- group 3 serves B-61 and B-99;
- group 4 serves B-61, B-63 and B-99;
- group 5 serves B-61 and B-63;
- group 7 serves all five.

The test engineer writes the tests and the software engineer the source. The Lead writes
the docs and records, and runs group 6's mutations. One test-engineer run serves groups 1
and 6 (they share `test_architecture_rules.py`). Groups 3 and 4 each have two
test-engineer runs, behavior and unit, and one software-engineer run. Every `Run:` line
uses `-q --tb=line -rf`.

## 1. Split `render.py` and `cli/parsers.py` by job, no text changed (B-93)

- [x] 1.1 README tree (Lead), before the test-engineer run: the `render/` package with
  `__init__.py`, `table.py`, `results.py`, `hints.py` in place of `render.py`;
  `capture_parsers.py` under `cli/`; `parsers.py`'s line says "the top-level and task-ID
  parsers". `qa/areas.json` maps `src/tq/render/**`; the profile's user-visible text paths
  name `src/tq/render/`.
- [x] 1.2 Tests (test engineer), as design D1 says:
  - the imports of `tq.render` names in the four test files below come from
    `tq.render.table`, `tq.render.results` or `tq.render.hints`, as D1's table places each
    name;
  - in `test_architecture_rules.py`, the bare `.astimezone()` allowance names the
    `render` package, and `test_a_layer_marker_re_exports_nothing` gains `"render"`.
  - Tests: `tests/unit/test_render.py`, `tests/unit/test_render_messages.py`,
    `tests/unit/test_render_version.py`, `tests/unit/test_cli.py`,
    `tests/unit/test_architecture_rules.py`.
  - Reuse: the tests' own fixtures; `SRC`, `modules()` and `imports_in_marker` in
    `test_architecture_rules.py`.
  - Design: D1.
  - Signatures: unchanged. Every moved name keeps its signature.
  - Red:
    - the render tests fail with `ModuleNotFoundError: No module named 'tq.render.table'`
      (or `results`, `hints`);
    - the marker test fails because `src/tq/render/__init__.py` does not exist;
    - `test_readme_tree.py` fails on the Lead's tree lines (named by the Lead).
  - Run: `uv run pytest tests/unit/test_render.py tests/unit/test_render_messages.py tests/unit/test_render_version.py tests/unit/test_cli.py tests/unit/test_architecture_rules.py tests/unit/test_readme_tree.py -q --tb=line -rf`.
- [x] 1.3 Code (software engineer): D1, a move only.
  - Code: `src/tq/render.py` (removed), `src/tq/render/__init__.py`,
    `src/tq/render/table.py`, `src/tq/render/results.py`, `src/tq/render/hints.py` (new),
    `src/tq/cli/parsers.py`, `src/tq/cli/capture_parsers.py` (new),
    `src/tq/cli/__init__.py`, `src/tq/cli/capture.py`, `src/tq/cli/changes.py`,
    `src/tq/cli/listing.py`, `src/tq/cli/purge.py`, `src/tq/cli/watch.py`.
  - Makes 1.2 pass. Run: `uv run python scripts/run_gates.py`.

## 2. Help, unknown commands, `--version` and `when`'s words (B-86, B-61, B-99)

- [x] 2.1 Tests (test engineer):
  - program-help scenarios:
    - "Words after the version option refused";
    - "Program help on standard output";
    - "Help for the list command";
    - "Help for the add command stores nothing";
    - "Mistyped command refused";
    - "Unknown option in the place of a command refused";
  - due-preview scenarios:
    - "Preview with no expression";
    - "Option given to preview";
  - unit tests for `format_after_version`, `format_unknown_command` (both branches) and
    `format_when_hint`.
  - Tests: `tests/features/program_help.feature`, `tests/features/due_preview.feature`,
    `tests/support/steps_command_line.py`, `tests/support/steps_due.py`,
    `tests/unit/test_render_messages.py`.
  - Reuse: the `run` fixture (`tests/support/cli_runner.py`); the existing steps in
    `steps_command_line.py`, `steps_due.py` and `steps_common.py`. Bindings:
    `tests/features/test_program_help.py`, `tests/features/test_task_capture_flexible_due.py`
    (which binds `due_preview.feature`).
  - Design: D2, D11.
  - Signatures: `format_after_version(program: str, word: str) -> str`,
    `format_unknown_command(program: str, word: str) -> str`,
    `format_when_hint(program: str) -> str`, all in `tq.render.hints`.
  - Red: the version, unknown-option and `when` hint scenarios fail on their expected
    lines; the unit tests fail with `ImportError`. Passing by design (`--passing`):
    "Program help on standard output", "Help for the list command", "Help for the add
    command stores nothing", "Mistyped command refused", "Preview with no expression".
  - Run: `uv run pytest tests/features/test_program_help.py tests/features/test_task_capture_flexible_due.py tests/unit/test_render_messages.py -q --tb=line -rf`.
- [x] 2.2 Code (software engineer): D2, D11.
  - Code: `src/tq/cli/__init__.py`, `src/tq/cli/capture_parsers.py`,
    `src/tq/render/hints.py`.
  - Makes 2.1 pass. Run: `uv run python scripts/run_gates.py`.

## 3. Prompts on standard error, and what comes before them (B-61, B-99)

- [x] 3.1 Behavior tests (test engineer):
  - program-help scenarios:
    - "Title prompt on standard error";
    - "Purge question on standard error";
    - "Answer ended without a line end";
    - "Add interrupted at the title prompt";
  - program-help: "Title ended without a line end";
  - task-capture scenarios:
    - "Prompt ended without a title";
    - "Bad due value reported before the title prompt";
    - "Bad priority reported before the title prompt";
    - "Windows mount refused before the title prompt";
  - task-purge:
    - "Purge after confirming" (its standard-error line);
    - "Purge accepts yes with spaces around it";
  - task-reminders: "Watch reports a damaged database before it starts".
  - failure-reporting (the BUILD escalation, design "Interview"): "Reader goes away before
    the title is asked for" and "Reader goes away before purge asks", with their new
    steps; `tests/e2e/test_command_line_e2e.py`'s closed-pipe `add` test follows them.
  - Tests: `tests/features/program_help.feature`, `tests/features/task_capture.feature`,
    `tests/features/task_purge.feature`, `tests/features/task_reminders.feature`,
    `tests/support/steps_command_line.py`, `tests/support/steps_capture.py`,
    `tests/support/steps_purge.py`, `tests/support/steps_reminders.py`.
  - Reuse:
    - the terminal stdin and the Ctrl-C step in `steps_purge.py`;
    - the `/mnt` steps in `steps_failures.py`;
    - the damaged-database step of "Damaged task database reported";
    - the bounded watch run "for 1 minute and then presses Ctrl-C" in `steps_reminders.py`.
  - Design: D3, D4, D5.
  - Signatures: none new at this layer.
  - Red: each scenario fails on its standard-error expectation (prompt on standard
    output today; the title asked before the priority and location checks; watch's start
    line before the damage line). Passing by design: "Purge accepts yes with spaces
    around it", "Bad due value reported before the title prompt".
  - Run: `uv run pytest tests/features/test_program_help.py tests/features/test_task_capture.py tests/features/test_task_purge.py tests/features/test_task_reminders.py -q --tb=line -rf`.
- [x] 3.2 Unit and end-to-end tests (test engineer):
  - `ask`: the question goes on standard error with no line end; an answer with a line
    end adds nothing; `""` and an answer without a line end get one line end on standard
    error;
  - `check_data_location`: refuses a location under `/mnt` and creates nothing;
  - the existing tests that assert the prompt or purge's table on standard output change
    to standard error.
  - Tests: `tests/unit/cli/test_prompts.py` (new), `tests/unit/service/test_opening.py`
    (new or existing), `tests/unit/test_cli.py`, `tests/unit/test_cli_purge.py`,
    `tests/e2e/test_add_e2e.py`, `tests/e2e/test_purge_e2e.py`.
  - Reuse: `capsys`; `configured_settings` from `tests/support/configuration.py`;
    `tests/support/e2e_helpers.py`.
  - Design: D3, D4.
  - Signatures: `ask(question: str, stdin: TextIO) -> str` in `tq.cli.prompts`;
    `check_data_location(settings: Settings) -> None` in `tq.service.opening`.
  - Red: `ModuleNotFoundError: No module named 'tq.cli.prompts'`; `ImportError` for
    `check_data_location`; the changed stream expectations.
  - Run: `uv run pytest tests/unit/cli/test_prompts.py tests/unit/service/test_opening.py tests/unit/test_cli.py tests/unit/test_cli_purge.py tests/e2e/test_add_e2e.py tests/e2e/test_purge_e2e.py -q --tb=line -rf`.
- [x] 3.3 Code (software engineer): D3, D4, D5.
  - Code: `src/tq/cli/prompts.py` (new), `src/tq/cli/capture.py`, `src/tq/cli/purge.py`,
    `src/tq/cli/watch.py`, `src/tq/service/opening.py`.
  - Makes 3.1 and 3.2 pass. Run: `uv run python scripts/run_gates.py`.

## 4. Hints for several tasks, the example of a time, and priority hints (B-61, B-63, B-99)

- [x] 4.1 Behavior tests (test engineer):
  - task-completion scenarios:
    - "Several tasks in the bin refused by done";
    - "Several tasks in the bin refused by undo";
  - task-purge: "Several tasks not in the bin refused by purge";
  - task-capture scenarios:
    - "Today with the default time already passed" and "Today's full date without a
      time after the default time" (their exact new lines);
    - "Example of a time without title words";
    - "Example of a time quotes a title word";
    - "Attached priority forms refused" (its new last line);
  - task-priority scenarios:
    - "Priority option without a value" (its new lines);
    - "Dash word after the priority option";
    - "Priority number with a leading zero";
    - "Zero priority refused";
  - the existing scenarios or steps that assert the glued bin hint or the old
    give-a-time fragment are updated to the new text.
  - Tests: `tests/features/task_completion.feature`, `tests/features/task_purge.feature`,
    `tests/features/task_capture.feature`, `tests/features/task_priority.feature`,
    `tests/support/steps_lifecycle.py`, `tests/support/steps_purge.py`,
    `tests/support/steps_capture.py`, `tests/support/steps_priority.py`.
  - Reuse: the existing steps of those modules and `steps_common.py`; the clock steps in
    `steps_due.py`.
  - Design: D6, D7, D9, D10.
  - Signatures: none new at this layer.
  - Red: each fails on its expected line. Passing by design: "Zero priority refused" (a
    boundary guard).
  - Run: `uv run pytest tests/features/test_task_completion.py tests/features/test_task_purge.py tests/features/test_task_capture.py tests/features/test_task_priority.py -q --tb=line -rf`.
- [x] 4.2 Unit tests (test engineer):
  - `format_task_names` for one, two and three IDs;
  - `format_task_in_bin` and `format_task_not_in_bin` for one and several IDs (the old
    "joins with a full stop" test changes);
  - `format_add_example`: title words, no title words, a title word with a dash (the
    `--` form), a word that needs quoting;
  - `format_priority_hint`;
  - `read_add_arguments`:
    - lookalike `-phigh` gives both lines, `-hot` the title line only;
    - `-p` last;
    - `-p -hot` and `--priority -hot`;
    - `-p -5` is a value;
  - `parse_priority`: `01`, `003`, `0`, `00`, ` 02 `.
  - Tests: `tests/unit/test_render.py`, `tests/unit/test_cli_hints.py`,
    `tests/unit/test_cli_lifecycle.py`, `tests/unit/test_cli_purge.py`,
    `tests/unit/domain/test_priority.py`, `tests/unit/cli/test_capture_parsers.py` (new).
  - Reuse: the files' own fixtures and helpers.
  - Design: D6, D7, D9, D10.
  - Signatures:
    - `format_task_names(ids: Sequence[int]) -> str`,
      `format_add_example(program: str, title_words: Sequence[str], due_words:
      Sequence[str]) -> str` and `format_priority_hint(program: str) -> str` in
      `tq.render.hints`;
    - `format_task_not_in_bin(program: str, ids: Sequence[int]) -> str` in
      `tq.cli.purge`;
    - `read_add_arguments(argv: list[str], program: str) -> argparse.Namespace` in
      `tq.cli.capture_parsers`.
  - Red: `ImportError` for the new names; the changed hint texts.
  - Run: `uv run pytest tests/unit/test_render.py tests/unit/test_cli_hints.py tests/unit/test_cli_lifecycle.py tests/unit/test_cli_purge.py tests/unit/domain/test_priority.py tests/unit/cli/test_capture_parsers.py -q --tb=line -rf`.
- [x] 4.3 Code (software engineer): D6, D7, D9, D10.
  - Code: `src/tq/render/hints.py`, `src/tq/cli/purge.py`, `src/tq/cli/capture.py`,
    `src/tq/cli/capture_parsers.py`, `src/tq/domain/priority.py`.
  - Makes 4.1 and 4.2 pass. Run: `uv run python scripts/run_gates.py`.

## 5. The wording of due errors and of the data location (B-61, B-63)

- [x] 5.1 Tests (test engineer):
  - task-capture: "Hour outside the clock refused with the accepted forms" and "Day
    outside the calendar refused with the accepted forms";
  - failure-reporting:
    - "Data location linked to a Windows mount refused" (names both);
    - the two "cannot be opened" scenarios ("data location");
  - unit tests:
    - `parse_due` on `13 pm` and `2026-02-30` lists the forms;
    - `0999-01-01 09:00` is written with four digits by `require_future` and by the
      year-1 path;
    - the two `/mnt` texts;
    - the two data-location texts;
  - the existing tests asserting "data folder", "data directory" or the old texts change.
  - Tests: `tests/features/task_capture.feature`, `tests/features/failure_reporting.feature`,
    `tests/support/steps_failures.py`, `tests/unit/domain/due/test_parse_due.py`,
    `tests/unit/domain/due/test_resolve.py`, `tests/unit/storage/test_paths.py`,
    `tests/unit/storage/test_failures.py`, `tests/e2e/test_failures_e2e.py`.
  - Reuse: the `/mnt` and permission steps in `steps_failures.py`; the fixtures of each
    unit file.
  - Design: D8, D12, D13.
  - Signatures: unchanged (`parse_due`, `require_future`, `database_location`,
    `DataFolderNotCreatedError(folder: Path, reason: str)`,
    `DataFolderNotOpenedError(folder: Path)`).
  - Red: each fails on its expected text.
  - Run: `uv run pytest tests/features/test_task_capture.py tests/features/test_failure_reporting.py tests/unit/domain/due/test_parse_due.py tests/unit/domain/due/test_resolve.py tests/unit/storage/test_paths.py tests/unit/storage/test_failures.py tests/e2e/test_failures_e2e.py -q --tb=line -rf`.
- [x] 5.2 Code (software engineer): D8, D12, D13.
  - Code: `src/tq/domain/due/__init__.py`, `src/tq/domain/due/resolve.py`,
    `src/tq/storage/paths.py`, `src/tq/storage/failures.py`.
  - Makes 5.1 pass. Run: `uv run python scripts/run_gates.py`.

## 6. B-63's test-side points (tests only; in the test-engineer run of group 1)

- [x] 6.1 Tests (test engineer), as D14 says:
  - the bare `--` pattern with the `'--'` and `(--)` samples;
  - `run_probe`'s crash assertion with standard error;
  - one archive match in `test_qa_files.py`.
  - Tests: `tests/unit/test_architecture_rules.py`, `tests/unit/test_qa_files.py`.
  - Reuse: the samples and helpers already in both files.
  - Design: D14.
  - Signatures: none.
  - Red: passing by design (`--passing`). The Lead proves each by a mutation: the old
    pattern fails the new samples; `run_probe` without stderr hides a crash; a broken
    `_is_archived` fails both callers.
  - Run: `uv run pytest tests/unit/test_architecture_rules.py tests/unit/test_qa_files.py -q --tb=line -rf`.

## 7. Docs and records (Lead)

- [x] 7.1 `README.md`:
  - the prompts go on standard error;
  - a weekday together with a date (`--due tuesday 2027-01-01`) is refused;
  - `-p 01` is read as `1`;
  - the help and unknown-command lines.
- [x] 7.2 At archive: program-help's Purpose is rewritten (spec review F-03, F-04) as
  "Says how `tq`'s command line works as a whole: `tq` alone and `--help` list the
  commands, `--version` names the installed version, an unknown command or option is
  refused, prompts go to standard error, and an interrupt ends with status 130."
  `docs/architecture/risks.md`: RK-12's status at CLOSE. `BACKLOG.md` and `PLAN.md` at
  CLOSE.
- [x] 7.3 Gate: `uv run python scripts/run_gates.py` and `openspec validate --all --strict`.
