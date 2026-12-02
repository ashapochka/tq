# Tasks

Backlog items: group 1 serves B-108, group 2 B-105, group 3 B-104.

The test engineer writes the tests and the software engineer the source. The Lead writes
the docs and records. Groups 1 and 2 share one test-engineer run; group 3 has its own; one
software-engineer run makes all three green (their tests need none of each other's code).
Every `Run:` line uses `-q --tb=line -rf`.

## 1. One parser class, and the parser's own lines (B-108)

- [x] 1.1 Docs (Lead): the README tree gets `cli/command_parser.py` and `escaped`;
  `.claude/rules/architecture.md` gets "every parser is a `CommandParser`".
- [x] 1.2 Tests (test engineer), as D1 and D2 say:
  - `escaped`: no quotes, control characters (tab, line end, ESC, DEL, U+009B) written as
    escapes, others kept; `quoted` still passes its tests;
  - `CommandParser.error`: escapes a control character in the message, line ends
    included; quotes the `ignored explicit argument` value with `quoted`; prints
    `error_hint` after the error line, not escaped; exits with status 2;
  - the fitness test `test_every_parser_is_a_command_parser`, proven on a sample;
  - the program-help scenarios "Control character in an unrecognized argument written as
    an escape" and "Value given to a flag quoted in single quotes".
  - Tests: `tests/unit/domain/test_quoting.py`, `tests/unit/cli/test_command_parser.py`
    (new), `tests/unit/test_architecture_rules.py`, `tests/features/program_help.feature`,
    `tests/support/steps_command_line.py` only for steps no module has yet.
  - Reuse: the existing quoting tests and fitness-test checker style in
    `tests/unit/test_architecture_rules.py`; the steps of `steps_command_line.py`
    (including "the last line of standard error is").
  - Design: D1, D2, "Package tree and layers".
  - Signatures: `escaped(text: str) -> str` in `tq.domain.quoting`;
    `CommandParser(*args, **kwargs)` with `.error_hint: str | None` and `.error(message:
    str) -> NoReturn` in `tq.cli.command_parser`; `cli.main(argv, stdin, now, settings)
    -> int`.
  - Red: import errors for `escaped` and `tq.cli.command_parser`; the scenarios print the
    raw escape and `"don't"`; the fitness test lists the nine `argparse.ArgumentParser(`
    calls.
  - Run: `uv run pytest tests/unit/domain/test_quoting.py tests/unit/cli/test_command_parser.py tests/unit/test_architecture_rules.py tests/features/test_program_help.py -q --tb=line -rf`.

## 2. The hint for a command name after the IDs (B-105)

- [x] 2.1 README (Lead): the task ID form paragraph says `tq 3 done` is refused with a
  hint to write `tq done 3`.
- [x] 2.2 Tests (test engineer, same run as 1.2), as D3 says:
  - `format_command_first_hint`: one ID, several with `#2` quoted for the shell, words
    after the command kept in order, a control character escaped;
  - every scenario of the task-show delta's "A command name after the IDs gets a hint" and
    "A hint's words are written for the shell".
  - Tests: `tests/unit/test_render_messages.py`, `tests/features/task_show.feature`,
    `tests/support/steps_by_id.py` only for steps no module has yet.
  - Reuse: the steps of `steps_common.py`, `steps_command_line.py`, `steps_by_id.py`.
  - Design: D3.
  - Signatures: `format_command_first_hint(program: str, command: str, words:
    Sequence[str]) -> str` in `tq.render.hints`.
  - Red: import error for the new function; the scenarios miss the hint line.
  - Run: `uv run pytest tests/unit/test_render_messages.py tests/features/test_task_show.py -q --tb=line -rf`.

## 3. Reads without the write lock (B-104)

- [x] 3.1 Tests (test engineer), as D4 says:
  - `read_transaction`: the body sees one snapshot; it returns at once while another
    connection holds the write lock; an exception rolls back and is raised again;
  - `TaskStore.find` and `erasure.bin_tasks` return the snapshot under another
    connection's write lock, without waiting for the busy timeout;
  - the scenarios "Showing a task while another program writes" (task-show), "Purge asks
    while another program writes" and "Purge agreed while another program writes waits
    for the lock" (task-purge).
  - Tests: `tests/unit/storage/test_read_transaction.py` (new),
    `tests/features/task_show.feature`, `tests/features/task_purge.feature`, and the step
    modules `tests/support/steps_by_id.py`, `steps_purge.py` or `steps_failures.py` only
    for steps no module has yet.
  - Reuse: `tests/support/write_lock.py`; the write-lock steps of `steps_failures.py`
    ("another program holds a write lock on the task database ..."); the terminal steps of
    `steps_purge.py`; the fixtures of `tests/unit/storage/test_task_store_purge.py` (copy
    them; do not import from a test module).
  - Design: D4.
  - Signatures: `read_transaction(connection: sqlite3.Connection) ->
    AbstractContextManager[None]` in `tq.storage.connection`; `TaskStore.find(ids)`;
    `bin_tasks(connection, ids)` in `tq.storage.erasure`.
  - Red: import error for `read_transaction`; the lock tests and scenarios wait for the
    busy timeout and fail as busy.
  - Run: `uv run pytest tests/unit/storage/test_read_transaction.py tests/features/test_task_show.py tests/features/test_task_purge.py -q --tb=line -rf`.

## 4. Code and integration

- [x] 4.1 Code (software engineer): D1 to D4.
  - Code: `src/tq/cli/command_parser.py` (new), `src/tq/cli/parsers.py`,
    `src/tq/cli/capture_parsers.py`, `src/tq/cli/purge.py`, `src/tq/cli/watch.py`,
    `src/tq/cli/schedule.py`, `src/tq/render/hints.py`, `src/tq/domain/quoting.py`,
    `src/tq/storage/connection.py`, `src/tq/storage/task_store.py`,
    `src/tq/storage/erasure.py`.
  - Makes 1.2, 2.2 and 3.1 pass. Run: `uv run python scripts/run_gates.py`.
- [x] 4.2 Code review, UX review, `/architect review polish-task-id-form`, `/qa
  polish-task-id-form`, each with its triaged findings.
- [x] 4.3 RK-01: re-measure `tq watch --once` with check-hook-startup's method; record it.
- [x] 4.4 Gate: `uv run python scripts/run_gates.py`.
- [ ] 4.5 At archive: program-help's Purpose ends "..., prompts go to standard error, an
  interrupt ends with status 130, and a value the user typed is quoted the same way in
  every message." (spec review F-05).
