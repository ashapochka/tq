# Tasks

Backlog items: group 1 serves B-102 and B-69; group 2 serves B-69.

The test engineer writes the tests and the software engineer the source. The Lead writes
the docs and records. Every `Run:` line uses `-q --tb=line -rf`.

## 1. The prompt's line end and the priority refusal's quotes

- [x] 1.1 README (Lead): the "Output and prompts" paragraph says that a piped answer ends
  the `Title: ` line, so an error starts on its own line.
- [x] 1.2 Tests (test engineer), as D1 and D2 say:
  - `ask`: piped `milk\n` ends the line (`Title: \n`); a terminal answer `milk\n` does
    not (`Title: `); a piped empty line ends it; end of input and an answer without a line
    end end it once, at a terminal or not;
  - `parse_priority`'s message for `urgent`, `4` and `don't`, exactly;
  - the program-help scenarios "Title prompt on standard error" (now at a terminal),
    "Piped title answer ends the prompt's line" and "Piped empty title answer puts the
    error on its own line";
  - the task-priority scenarios "Unknown priority name", "Priority number out of range"
    and "Unknown priority with an apostrophe quoted like any other";
  - the task-capture scenario "Impossible calendar value", and the Gherkin comments of
    "Ask for a missing title" and "Reject an empty title" (D3: "Prompt answered with an
    empty line" moves under the second);
  - the closed-pipe e2e test that pipes `call mom\n` now expects `Title: \n`.
  - Tests: `tests/unit/cli/test_prompts.py`, `tests/unit/domain/test_priority.py`,
    `tests/features/program_help.feature`, `tests/features/task_priority.feature`,
    `tests/features/task_capture.feature`, `tests/e2e/test_command_line_e2e.py`, and
    the step modules `tests/support/steps_capture.py`, `tests/support/steps_priority.py`
    or `tests/support/steps_command_line.py` only for steps no module has yet.
  - Reuse: `World` and its terminal input (`tests/support/world.py`); the steps of
    `tests/support/steps_common.py`, `steps_capture.py`, `steps_priority.py`,
    `steps_command_line.py` and `steps_purge.py` (its "at a terminal" steps); the
    existing tests in `tests/unit/cli/test_prompts.py` and
    `tests/unit/domain/test_priority.py`.
  - Design: D1, D2, D3, "Test strategy".
  - Signatures: `ask(question: str, stdin: TextIO) -> str` in `tq.cli.prompts`;
    `parse_priority(text: str) -> Priority` in `tq.domain.priority`; `cli.main(argv,
    stdin, now, settings) -> int`.
  - Red: the piped cases miss the line end; the apostrophe case gets double quotes;
    "Impossible calendar value" and the two other priority scenarios pass on the current
    code (`--passing`, proved by the D3 mutations).
  - Run: `uv run pytest tests/unit/cli/test_prompts.py tests/unit/domain/test_priority.py tests/features/test_program_help.py tests/features/test_task_priority.py tests/features/test_task_capture.py tests/e2e/test_command_line_e2e.py -q --tb=line -rf`.
- [x] 1.3 README tree (Lead): the line of `domain/quoting.py` (new).
- [x] 1.4 Tests (test engineer), as D2 says (found at BUILD: six more messages quote with
  `repr`):
  - `quoted`: the D2 examples, a tab, a line break, DEL (U+007F) and U+009B;
  - one apostrophe case for each of the six other messages of D2's table, in the unit
    module that already tests that message (corrected during apply: three of them cannot
    be reached with an apostrophe, D2; their tests pin the single quotes with an ordinary
    value in group 4);
  - the program-help scenarios "Task ID with an apostrophe quoted in single quotes", "Due
    value with an apostrophe quoted in single quotes" and "Control character in a quoted
    value written as an escape".
  - Tests: `tests/unit/domain/test_quoting.py` (new), `tests/unit/domain/test_task_ids.py`,
    `tests/unit/domain/due/test_parse_due.py`, `tests/unit/domain/due/test_dates.py`,
    `tests/unit/test_service.py` or the module that tests `check_due_text`'s "Only ...
    reads as a due time" message, `tests/features/program_help.feature`,
    `tests/support/steps_command_line.py` only for steps no module has yet.
  - Reuse: the steps of 1.2 and of `tests/support/steps_common.py`,
    `steps_command_line.py`, `steps_due.py`; the existing tests of each message.
  - Design: D2.
  - Signatures: `quoted(text: str) -> str` in `tq.domain.quoting`; `parse_task_id(text:
    str) -> int` in `tq.domain.task_ids`; `parse_due(text, now, settings)` in
    `tq.domain.due`; `cli.main(argv, stdin, now, settings) -> int`.
  - Red: `tq.domain.quoting` does not exist; each apostrophe case gets double quotes; the
    control-character scenario passes on the current code (`repr` escapes it; mutation:
    `quoted` that keeps control characters).
  - Run: `uv run pytest tests/unit/domain/test_quoting.py tests/unit/domain/test_task_ids.py tests/unit/domain/due/test_parse_due.py tests/unit/domain/due/test_dates.py tests/unit/test_service.py tests/features/test_program_help.py -q --tb=line -rf`.
- [x] 1.5 Code (software engineer): D1 and D2.
  - Code: `src/tq/cli/prompts.py`, `src/tq/domain/quoting.py` (new),
    `src/tq/domain/priority.py`, `src/tq/domain/task_ids.py`,
    `src/tq/domain/due/__init__.py`, `src/tq/domain/due/dates.py`,
    `src/tq/service/due_text.py`.
  - Makes 1.2 and 1.4 pass. Run: `uv run python scripts/run_gates.py`.

## 2. Scenarios that already hold

- [x] 2.1 Tests (test engineer), as D3 says; every test here passes on the current code
  and is accepted with `--passing` once its D3 mutation turns it red:
  - task-list: "Done view lists the highest ID first among tasks done at once", "Bin view
    lists the highest ID first among tasks removed at once", and the local date added to
    "Titles line up";
  - task-completion: "Text that is not an ID refused" and "No ID given" with their
    messages and status 2;
  - task-removal: "No ID given to rm" and "No ID given to restore" with their messages
    and status 2;
  - task-purge: "Abbreviated option refused by purge";
  - task-reminders: "Watch refuses an abbreviated option".
  - Tests: `tests/features/task_list.feature`, `tests/features/task_completion.feature`,
    `tests/features/task_removal.feature`, `tests/features/task_purge.feature`,
    `tests/features/task_reminders.feature`, and the step modules
    `tests/support/steps_list.py`, `steps_lifecycle.py`, `steps_purge.py` or
    `steps_reminders.py` only for steps no module has yet.
  - Reuse: the steps of `tests/support/steps_common.py`, `steps_list.py`,
    `steps_lifecycle.py`, `steps_command_line.py`, `steps_purge.py` and
    `steps_reminders.py`.
  - Design: D3.
  - Signatures: `cli.main(argv, stdin, now, settings) -> int`.
  - Red: none on the current code (`--passing`); each is red under its D3 mutation.
  - Run: `uv run pytest tests/features/test_task_list.py tests/features/test_task_completion.py tests/features/test_task_removal.py tests/features/test_task_purge.py tests/features/test_task_reminders.py -q --tb=line -rf`.
- [x] 2.2 Green (Lead): no code; the gate command passes.

## 3. Integration (Lead)

- [ ] 3.1 At archive: task-removal's Purpose ends "Only `purge` erases, from the bin, after
  a confirmation unless `--yes` is given." (F-05 of 2026-11-30).
- [x] 3.2 Code review: the `code-reviewer` on the change's diff, and its triaged findings.
- [x] 3.3 `/architect review close-spec-gaps` (it stops by itself when nothing structural
  changed), and its report if it ran.
- [x] 3.4 UX review: the `ux-reviewer` on the diff (it touches `src/tq/cli/`,
  `src/tq/domain/` text and `README.md`).
- [x] 3.5 `/qa close-spec-gaps`, with an exact report of its results.
- [x] 3.6 Gate: `uv run python scripts/run_gates.py` and `openspec validate --all --strict`.

## 4. Review fixes (VERIFY, first round)

- [x] 4.1 Spec, design and docs (Lead): program-help's quoting requirement names the
  messages of `tq` and leaves out the `unrecognized arguments:` line, with the scenario
  "Control character in an unknown command written as an escape"; D2's table gains the
  four `render/hints.py` sites; `.claude/rules/architecture.md` gains the quoting rule;
  B-108 for the parser's own line.
- [x] 4.2 Tests (test engineer):
  - the four `render/hints.py` functions with an escape character in the value
    (`format_dash_title_hint`, `format_unknown_time_zone`, `format_after_version`,
    `format_unknown_command`), and the new program-help scenario;
  - the fitness test of D2 ("Corrected during apply"), first shown failing on a sample
    that holds each form;
  - `test_numeric_dates_with_unknown_order_are_refused` asserts the message starts with
    the word in single quotes; `test_parse_due.py:125` and `test_task_ids.py:19` expect
    single quotes, not `repr`;
  - delete `test_the_question_alone_is_written_before_the_answer_is_read`;
  - `TerminalInput` gains `echo: bool = True`, replacing `_SilentTerminal`; one step for
    the last line of standard error, taking both wordings.
  - Tests: `tests/unit/test_render_messages.py` or the module that tests `render/hints.py`,
    `tests/unit/test_architecture_rules.py`, `tests/unit/domain/due/test_dates.py`,
    `tests/unit/domain/due/test_parse_due.py`, `tests/unit/domain/test_task_ids.py`,
    `tests/unit/cli/test_prompts.py`, `tests/features/program_help.feature`,
    `tests/support/world.py`, `tests/support/steps_command_line.py`,
    `tests/support/steps_reminders.py`.
  - Run: `uv run pytest tests/unit/test_cli_hints.py tests/unit/test_render_messages.py tests/unit/test_architecture_rules.py tests/unit/domain tests/unit/cli/test_prompts.py tests/features -q --tb=line -rf`.
- [x] 4.3 Code (software engineer): the four `render/hints.py` messages use `quoted`.
  - Code: `src/tq/render/hints.py`.
- [x] 4.4 Gates, the QA pass of the fixes, and the reruns of the reviewers whose findings
  changed code.
