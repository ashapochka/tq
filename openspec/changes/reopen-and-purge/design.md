# Design: reopen-and-purge

## Interview

PROPOSE interview with the user, 2026-11-29 (two rounds):

1. **Taking back `done`.** The command is `tq undo <ID>...`, and it takes back only
   `done`: it is not a general undo of the last command. A task in the bin is refused with
   "restore it first", as `done` refuses one.
2. **What purge erases.** Tasks in the bin, by ID, or `--all` for the whole bin. A named task
   that is not in the bin is refused ("remove it with tq rm first") and nothing is erased.
3. **Confirmation.** Purge lists what it will erase and asks `[y/N]`. Only `y` or `yes`
   erases, and `--yes` skips the question. Without a terminal to ask on and without
   `--yes`, it refuses and erases nothing.
4. **A declined purge** prints `Nothing erased.` and exits with status 1, so a script can
   tell that nothing happened.

G1 answers, 2026-11-29:

5. **Bytes on disk:** a plain delete (the architect's F-01, option a). RK-11 is accepted.
6. **B-62** stays in this change.
7. **B-52** joins this change: its trigger fired, and the user chose to close its gaps here
   rather than in close-spec-gaps (D9).

## Spec review of the deltas (2026-11-29)

`docs/reviews/spec-review/2026-11-29-reopen-and-purge.md`: 10 findings, 3 major and 7
minor. All were accepted and fixed in the deltas:

- F-01: "Removed tasks stay recorded" is MODIFIED to "until it is purged".
- F-02: very long IDs and leading zeros are covered for undo and purge.
- F-03: a clock is set in "Several tasks undone at once".
- F-04: both Purposes are extended, in the main specs.
- F-05: `--yes` prints neither the list nor the question.
- F-06: the check order puts the terminal last, with an empty-bin scenario for no terminal.
- F-07: the order of the lines is stated.
- F-08: the `--all` races are stated, with two scenarios.
- F-09: undo of a done task and a task that is not done.
- F-10: the reuse rule is cited from task-capture.

A requirement over 500 characters was split, as `openspec validate --strict` asked.

After G1, with B-52 added, a second review
(`docs/reviews/spec-review/2026-11-29-reopen-and-purge-2.md`) found 8 findings, 1 major
and 7 minor. All were accepted and fixed:

- F-01: the usage errors of `undo` and `purge` name their own messages, so they cannot pass
  before the commands exist.
- F-02: the attached priority forms are a case of task-capture's dash-word rule.
- F-03, F-04: purge's list and question go to standard output, in the line format of
  `list --bin`.
- F-05: scenarios for the list order at a terminal, `-y`, and a task not in the bin before
  the terminal check.
- F-06: ID `0` and an ID of thousands of digits for undo and purge.
- F-07: the line order of a mixed undo.
- F-08: purge gets its own capability, `task-purge`.

## Architecture draft (2026-11-29)

`/architect decide` drafted ADR-24, "Purge erases tasks in the bin for good, after a
question or --yes; IDs are never reused and rm still moves to the bin". It supersedes
ADR-07. The Lead wrote it `proposed` at PROPOSE (`docs/architecture/decisions/24-purge-from-bin.md`, with its index row). Its `supersedes` line, and ADR-07's `superseded` status and `superseded-by`, are added at CLOSE, since the docs test requires the pair to agree. Its findings:

- F-01 (major): a plain `DELETE` leaves the erased text readable in the file's free pages
  and in the write-ahead log. At G1 the user chose option (a), a plain delete, so RK-11 is
  accepted and in the register (D5).
- F-02 (minor): drivers.md's "Recoverable by default" and QS-07 are updated in this change
  (group 4, Lead).
- F-03 (minor): `parsers.py` and `render.py` are near the size limit. Where each new
  piece goes is in "Package tree and layers".
- F-04 (minor): a fitness test checks that `DELETE FROM tasks` appears only in the erasure
  module (D6).

Proposed register entries:

- RK-10: an erased ID can return if a migration rebuilds the tasks table. Open, low/medium.
- RK-11: erased text stays readable in the file. Accepted (the user's G1 choice), in the
  register.

## D1. Task-state rules in the domain (B-49)

New module `src/tq/domain/state_rules.py`, layer domain, imports only `tq.domain`:

```python
"""Domain layer: which state changes the tasks allow, as pure checks on tasks just read.

Storage calls these inside its transaction, on the tasks it has just read, so a check
and the write that follows see the same tasks (ADR-08, B-49).
"""


def check_none_in_bin(tasks: Sequence[Task]) -> None:
    """Refuse a change that needs every task out of the bin: ``done`` and ``undo``.

    Args:
        tasks: The tasks the command names, in the order given.

    Raises:
        TaskInBinError: Naming each task that is in the bin, in the order given.
    """


def check_all_in_bin(tasks: Sequence[Task]) -> None:
    """Refuse a change that needs every task in the bin: ``purge``.

    Args:
        tasks: The tasks the command names, in the order given.

    Raises:
        TaskNotInBinError: Naming each task that is not in the bin, in the order given.
    """
```

Each check has two callers. `check_none_in_bin` is called by `transitions.complete`
(replacing its inline check) and by `transitions.undo_done`. `check_all_in_bin` is called
by `erasure.bin_tasks` and by `erasure.purge`.

In `src/tq/domain/errors.py`, after `TaskInBinError`:

```python
class TaskNotInBinError(TqError):
    """A command needs tasks to be in the bin, and some are not.

    Attributes:
        ids: The IDs of the tasks that are not in the bin, in the order they were given.
    """

    def __init__(self, ids: Sequence[int]) -> None:
        """Build the message from the IDs. Raises ValueError if ``ids`` is empty."""
```

Its message is `"Task #<id> is not in the bin."` for each ID, joined by one space. An
empty `ids` raises `ValueError("a TaskNotInBinError needs at least one ID")`. The class
names no command line (ADR-16). `cli` adds the hint.

## D2. Undo in storage and the service (B-16)

`src/tq/storage/transitions.py` (docstring: "Changing the state of stored tasks: done, not
done, in the bin, back out of the bin."):

```python
def undo_done(connection: sqlite3.Connection, ids: Sequence[int]) -> list[Outcome]:
    """Put done tasks back on the active list, all or none; a task not done is left alone.

    Only the completion is undone: priority, due time and creation time stay as they were.

    Args:
        connection: A connection from ``open_connection``.
        ids: The IDs of the tasks. A repeated ID counts once.

    Returns:
        One outcome per distinct ID, in the order first given.

    Raises:
        UnknownTaskError: If any ID has no task. Nothing is changed.
        TaskInBinError: If any task is in the bin. Nothing is changed.
    """
```

In one `transaction`, it calls `load_tasks`, then `check_none_in_bin`. For each done task it
runs `UPDATE tasks SET completed_utc = NULL WHERE id = ?` (the existing `_SET_COMPLETED`
with `None`) and returns `Outcome(replace(task, completed=None), True)`. A task that is not
done gives `Outcome(task, False)`. `complete` uses `check_none_in_bin` in place of its
inline list.

`src/tq/storage/task_changes.py`: `TaskChanges.undo_done(self, ids: Sequence[int]) ->
list[Outcome]`, wrapped in `reported_as_tq_errors` like `restore`. Its Raises list is
`restore`'s plus `TaskInBinError`.

`src/tq/service/tasks.py`:

```python
def undo_done_tasks(self, ids: Sequence[int]) -> list[Outcome]:
    """Put done tasks back on the active list, all or none.

    Raises:
        TooManyTaskIdsError: If more IDs than the configured limit are given. Nothing is read.
        UnknownTaskError: If a task does not exist. Nothing is changed.
        TaskInBinError: If a task is in the bin. Nothing is changed.
    """
```

It calls `check_id_count(ids, self._settings.max_ids_per_command)`, then
`self._store.changes.undo_done(ids)`. `changed` is `False` for a task that was not done.

## D3. Purge in storage and the service (B-15)

New module `src/tq/storage/erasure.py`, layer storage ("Erasing tasks from the bin for
good: the only place that deletes rows (ADR-24)."):

```python
def bin_tasks(connection: sqlite3.Connection, ids: Sequence[int]) -> list[Task]:
    """Read the named tasks and check that every one is in the bin. Nothing is changed.

    Returns:
        The tasks, in the order each ID first appears.

    Raises:
        UnknownTaskError: If any ID has no task.
        TaskNotInBinError: If any task is not in the bin.
    """


def purge(connection: sqlite3.Connection, ids: Sequence[int]) -> list[Task]:
    """Erase the named tasks for good, all or none; every one must still be in the bin.

    IDs stay used: ``AUTOINCREMENT`` never gives them again. The rows are deleted plainly;
    the file is not scrubbed (ADR-24 rule 9).

    Returns:
        The erased tasks, as they were, in the order each ID first appears.

    Raises:
        UnknownTaskError: If any ID has no task. Nothing is erased.
        TaskNotInBinError: If any task is not in the bin. Nothing is erased.
    """
```

- `bin_tasks` runs `load_tasks` and `check_all_in_bin` inside one `transaction`, so it
  reads the same state that a write would see. The write lock is held only while it reads.
- `purge` runs one `transaction`: `load_tasks`, `check_all_in_bin`, and
  `executemany("DELETE FROM tasks WHERE id = ?", ...)` over the tasks.

`TaskChanges.bin_tasks(self, ids) -> list[Task]` and `TaskChanges.purge(self, ids) ->
list[Task]` are wrapped in `reported_as_tq_errors`. Their Raises lists are `restore`'s,
plus `TaskNotInBinError`.

`src/tq/service/tasks.py`:

```python
def tasks_to_purge(self, ids: Sequence[int] | None) -> list[Task]:
    """Return the tasks a purge would erase, checked. Nothing is changed.

    Args:
        ids: The IDs of the tasks, or ``None`` for every task in the bin.

    Returns:
        The named tasks in the order first given, or the bin in the order ``list --bin``
        shows it; an empty list for an empty bin.

    Raises:
        TooManyTaskIdsError: If more IDs than the configured limit are given. Nothing is read.
        UnknownTaskError: If a task does not exist.
        TaskNotInBinError: If a task is not in the bin.
    """


def purge_tasks(self, ids: Sequence[int]) -> list[Task]:
    """Erase tasks from the bin for good, all or none.

    Args:
        ids: The IDs ``tasks_to_purge`` returned. No limit is checked: ``--all`` may name
            more tasks than one command may type.

    Returns:
        The erased tasks, in the order given.

    Raises:
        UnknownTaskError: If a task no longer exists. Nothing is erased.
        TaskNotInBinError: If a task is no longer in the bin. Nothing is erased.
    """
```

- `tasks_to_purge(None)` returns `self.list_tasks(View.BIN)`.
- `tasks_to_purge(ids)` calls `check_id_count`, then `self._store.changes.bin_tasks(ids)`.
- `purge_tasks(ids)` returns `self._store.changes.purge(ids)`.

## D4. One way to add a task in the service (B-62)

- `NewTask` and `check_new_task` move unchanged, docstrings included, from
  `service/tasks.py` to the new `src/tq/service/new_task.py`, layer service ("Application
  layer: checking a new task's title, priority and due text before it is stored.").
- `cli/capture.py` imports `check_new_task` from there.
- `TaskService.add_task` is removed. `TaskService.store_new_task(new: NewTask, now:
  datetime) -> Task` stays, importing `NewTask` from `tq.service.new_task`.
- Tests that called `service.add_task(title, due_text, now, priority_text)` call
  `service.store_new_task(check_new_task(title, due_text, now, priority_text, settings),
  now)`. In `tests/unit/test_service.py` this is a local helper, `add(service, title,
  due_text, now, priority_text=None, settings=...) -> Task`, which keeps each test's
  meaning. Tests of `add_task`'s own checks (the first error wins, nothing is stored on an
  error) become tests of `check_new_task` and of storing nothing.
- After the move `service/tasks.py` is about 120 lines, and about 180 once D2 and D3 are
  added.

## D5. A plain delete (ADR-24 rule 9, the user's choice at G1)

Purge deletes the rows and nothing more: no `secure_delete`, no checkpoint. An erased
title can stay readable in the file until SQLite reuses the space (RK-11, accepted). No
test checks the file's bytes.

## D6. Fitness test: only the erasure module deletes rows (ADR-24 rule 8)

In `tests/unit/test_architecture_rules.py`: `delete_statements(paths: Iterable[Path]) ->
list[str]`, defined in the test file, returns `"<path relative to src/tq>:<line>"` for each
line that matches `DELETE\s+FROM\s+tasks`, case-insensitive. Its tests:

- a sample tree of two modules, each holding one such line, lists both;
- for the real `src/tq`, the list is exactly `["storage/erasure.py:<n>"]`, one entry whose
  path is `storage/erasure.py`.

The docstring cites ADR-24.

## D7. `undo` on the command line

- `src/tq/cli/parsers.py`:
  - `undo_parser(program: str) -> argparse.ArgumentParser` returns `_ids_parser(program,
    "undo", "Put done tasks back on the list, as they were before 'done'.")`.
  - `_task_id` is renamed `task_id_argument(text: str) -> int` (public, since `cli/purge.py`
    uses it too). Its behavior stays the same.
- The top parser's `commands:` epilog becomes, in this order:

  ```
  commands:
    add      add a task (see 'tq add --help')
    list     show the active tasks, most urgent first (--done, --bin for the others)
    done     mark tasks done; they leave the list and are kept
    undo     put done tasks back on the list
    rm       move tasks to the bin; nothing is erased
    restore  take tasks out of the bin
    purge    erase tasks in the bin for good; asks first
    when     show how a due time would be read, without adding a task
  ```

  `tq` is the configured program name, as today.
- `src/tq/render.py`: `format_undone(outcome: Outcome) -> str` ("Describe the result of
  putting one done task back on the list, or that it was not done.") returns `undone
  #<id>  <title>` when changed and `#<id> is not done` otherwise.
- `src/tq/cli/changes.py`: `undo_command(argv: list[str], stdin: TextIO, now: datetime,
  settings: Settings) -> int` ("Run ``undo``: put the named done tasks back on the list.").
  - Like `restore_command`, it uses `_change_tasks` with a local `undo(service, ids,
    moment)` that calls `service.undo_done_tasks(ids)`, and `format_undone`.
  - Like `done_command`, it turns `TaskInBinError` into `TqError(format_task_in_bin(...))`.
  - The module docstring names `undo`.
- `src/tq/cli/__init__.py`: `_COMMANDS` gains `"undo": undo_command` and `"purge":
  purge_command`, after `done` and after `restore`. The module docstring names `purge`.

Texts, exactly:

| Case | Stream | Text | Status |
|---|---|---|---|
| undone | stdout | `undone #1  buy milk` | 0 |
| not done | stdout | `#1 is not done` | 0 |
| in the bin | stderr | `tq: Task #1 is in the bin; restore it first with: tq restore 1` | 1 |
| unknown | stderr | `tq: There is no task #7.` | 1 |
| too many | stderr | `tq: At most 1000 task IDs can be given at once; 1001 were given.` | 1 |
| not an ID, no ID | stderr | argparse usage error, `tq undo: error: ...` | 2 |

## D8. `purge` on the command line

New module `src/tq/cli/purge.py`, layer presentation. It holds the purge parser, the
command and purge's own texts, so `parsers.py` and `render.py` stay under 200 lines (ADR-24
F-03).

```python
NOTHING_ERASED = "Nothing erased."
"""The error for a declined purge."""

NO_TERMINAL = (
    "Nothing erased: purge asks before it erases, and standard input is not a terminal. "
    "Add --yes to erase without asking."
)
"""The error for a purge without --yes whose standard input is not a terminal."""


def purge_parser(program: str) -> argparse.ArgumentParser:
    """Build the parser for ``purge``: task IDs or --all, and --yes."""


def format_purge_question(count: int) -> str:
    """The question before erasing: ``Erase 1 task for good? [y/N] `` (``tasks`` for more)."""


def format_erased(task: Task) -> str:
    """The line for one erased task: ``erased #3  buy milk``."""


def format_task_not_in_bin(program: str, ids: Sequence[int]) -> str:
    """The refusal of ``purge`` for tasks not in the bin, with the command that removes each."""


def purge_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run ``purge``: show the tasks, ask, and erase them for good.

    See ``tq.cli.changes`` for the Args, Returns and Raises of a handler.
    """
```

The parser:

- `prog=f"{program} purge"`, `allow_abbrev=False`, description `Erase tasks in the bin
  for good: they cannot be restored. Shows them and asks first.`;
- positional `ids`, `nargs="*"`, `type=task_id_argument`, `metavar="ID"`, help as in
  `_ids_parser` (`the task IDs, as '3' or '#3' (the second needs quotes in most shells)`);
- `--all`, `action="store_true"`, help `erase every task in the bin`;
- `-y`, `--yes`, `action="store_true"`, help `erase without asking`.

The texts:

- `format_purge_question(1)` is `Erase 1 task for good? [y/N] ` and
  `format_purge_question(2)` is `Erase 2 tasks for good? [y/N] `, each ending with one
  space and no line break.
- `format_task_not_in_bin("tq", [2])` is `Task #2 is not in the bin; remove it first with:
  tq rm 2`. Several IDs are joined by `. `, as `format_task_in_bin` joins them.

`purge_command`, in this order:

1. Parse. `args.all` with IDs calls `parser.error("give task IDs or --all, not both")`.
   Neither calls `parser.error("give task IDs, or --all for every task in the bin")`. Both
   exit with status 2.
2. Open the service, with `close()` in a `finally`.
3. `tasks = service.tasks_to_purge(None if args.all else args.ids)`. A `TaskNotInBinError`
   from here or from step 7 becomes `TqError(format_task_not_in_bin(settings.command,
   error.ids))`.
4. With no tasks (only `--all` can give none), print `NOTHING_IN_BIN` (from `render`) and
   return `EXIT_OK`.
5. Without `--yes`, when `stdin.isatty()` is false, raise `TqError(NO_TERMINAL)`. Nothing has
   been printed to standard output by then.
6. Without `--yes`, print each line of `format_task_table(tasks, now, View.BIN)`, then
   `print(format_purge_question(len(tasks)), end="", flush=True)`, then read
   `stdin.readline()`:
   - at the end of input (`""`), `print()`, so the error starts on its own line, then raise
     `TqError(NOTHING_ERASED)`;
   - when `answer.strip().lower()` is not `y` or `yes`, raise `TqError(NOTHING_ERASED)`.
   - Ctrl-C raises `KeyboardInterrupt`, which `main` turns into 130. Nothing has been erased.
7. `erased = service.purge_tasks([task.id for task in tasks])`.
8. Print `format_erased(task)` for each erased task, and return `EXIT_OK`.

Purge texts, exactly:

| Case | Stream | Text | Status |
|---|---|---|---|
| table | stdout | the `list --bin` lines, as `format_task_table` writes them | – |
| question | stdout | `Erase 2 tasks for good? [y/N] ` | – |
| erased | stdout | `erased #1  buy milk`, one per task | 0 |
| declined, empty, end of input | stderr | `tq: Nothing erased.` | 1 |
| no terminal | stderr | `tq: Nothing erased: purge asks before it erases, and standard input is not a terminal. Add --yes to erase without asking.` | 1 |
| not in the bin | stderr | `tq: Task #1 is not in the bin; remove it first with: tq rm 1` | 1 |
| empty bin (`--all`) | stdout | `Nothing in the bin.` | 0 |
| both / neither | stderr | `tq purge: error: give task IDs or --all, not both` / `tq purge: error: give task IDs, or --all for every task in the bin`, after the usage line | 2 |
| interrupted | stderr | an empty line | 130 |

## D9. The spec gaps of B-52

Scenarios of today's behavior, checked with the installed `tq` on a throwaway database at
G1. The code is expected to stay as it is: these tests pass on the current code (on the
code after groups 3 and 4 for the `undo` and `purge` ones). Each is made red by a mutation
the Lead runs (`mutation-spot-check`) before it is accepted with `--passing`. If one fails
on the current code, the software engineer makes it pass, as in any group.

| Scenarios | Mutation that must turn them red |
|---|---|
| "A repeated ID is done / removed / restored once" | `load_tasks`: `wanted = list(ids)` (no de-duplication) |
| "Repeated IDs count towards the limit for done / rm / restore / undo / purge" | `check_id_count`: `len(set(ids))` |
| "Exactly 1000 IDs accepted by rm / restore" | `check_id_count`: `>=` in place of `>` |
| "Text that is not an ID refused by rm / restore" | `task_id_argument`: return `0` instead of raising |
| "An ID with leading zeros is named without them by rm / restore" | `UnknownTaskError`: `f"{task_id:03d}"` in place of `digits_of(task_id)` |
| "An ID of thousands of digits is an unknown ID for restore" | `UnknownTaskError`: `str(task_id)` in place of `digits_of(task_id)` |
| "ID 0 is an unknown ID for done / rm / restore" | `parse_task_id`: raise `InvalidTaskIdError` for `0` |
| "Done of a done and an active task", "Remove of a removed and an active task" | `_stamp`: ignore `already` |
| "Restore of a removed and an active task" | `restore`: clear `removed_utc` for every task |
| "Reader of rm / restore / undo / purge output goes away", "Reader goes away before purge asks" | `exits.finish`: return 1 on a closed pipe |
| "Attached priority forms refused" | `_short_option_lookalike`: return `None` |

The MODIFIED texts change only wording, and their old scenarios stay as they are:

- "Removed tasks stay recorded" (the title is kept, and the bin shows the removal time);
- "Task identifiers are never reused" (removed and erased tasks);
- "A closed output pipe ends quietly" (the commands named).

The Purposes of task-priority, task-completion and task-removal are edited in the main
specs.

New steps, in `tests/support/`:

- `standard output holds exactly the line ...`;
- `the user runs `tq <command>` with the ID 1 given 1001 times`;
- `1000 tasks in the bin with IDs 1 to 1000` and `1000 done tasks with IDs 1 to 1000`;
- `... prints the line ... and then the line ...`;
- `the user runs each of ...` / `each prints a usage error whose last line is ...`;
- `the user runs `tq purge 1` at a terminal and the program reading its output has already
  closed the pipe`.

## Package tree and layers

```
src/tq/
  cli/
    __init__.py     (changed) the table of commands gains undo and purge
    parsers.py      (changed) undo_parser(), task_id_argument(), the help's command list
    changes.py      (changed) undo_command()
    capture.py      (changed) imports check_new_task from service.new_task
    purge.py        (new)     purge: its parser, question, texts and command
  render.py         (changed) format_undone()
  service/
    tasks.py        (changed) undo_done_tasks(), tasks_to_purge(), purge_tasks(); add_task removed
    new_task.py     (new)     NewTask, check_new_task() (moved)
  domain/
    state_rules.py  (new)     check_none_in_bin(), check_all_in_bin()
    errors.py       (changed) TaskNotInBinError
  storage/
    transitions.py  (changed) undo_done(); complete() uses check_none_in_bin()
    erasure.py      (new)     bin_tasks(), purge(): the only module that deletes rows
    task_changes.py (changed) undo_done(), bin_tasks(), purge()
```

Dependency rules (ADR-04) are unchanged:

- `cli` imports `service`, `domain` and `render`, never `storage` or `sqlite3`;
- `service` imports `domain` and `storage`;
- `storage` imports `domain`;
- `domain` imports only `domain`.

`cli/purge.py` holds text builders beside its command. `render.py` stays the home of the
texts shared by several commands, and it has 7 lines of room left after `format_undone`.
New abstractions:

- `state_rules` has two checks, each with two callers (D1);
- `erasure` has two functions, used by `TaskChanges`;
- no class is added.

## Test strategy

- **Unit** (`tests/unit/`):
  - `state_rules` with mixed task lists;
  - `TaskNotInBinError`'s message and its empty-list refusal;
  - `transitions.undo_done` and `erasure.bin_tasks` / `purge` through `TaskStore.changes`:
    all or none, the order, unknown IDs, the ID that stays used after the highest is
    purged;
  - the service methods with the ID limit;
  - `check_new_task` and the two-step add (D4);
  - the CLI texts (`format_undone`, `format_purge_question`, `format_erased`,
    `format_task_not_in_bin`);
  - `purge_command`'s order of checks with an injected stdin whose `isatty` is true or
    false;
  - the fitness test (D6).
- **Behavior** (`tests/features/`): every new spec scenario, run in-process through
  `cli.main` with an injected clock.
  - A step module, `tests/support/steps_purge.py`, holds the terminal answers. The `World`
    gains a way to run a command with a standard input that says it is a terminal
    (`isatty()` true). For the race scenarios, reading the answer first runs the other
    terminal's command on the same data home.
  - "Ctrl-C at the question" is a stdin whose `readline` raises `KeyboardInterrupt`.
- **End-to-end** (`tests/e2e/`), the installed `tq` as a subprocess, whose standard input
  is a pipe, not a terminal:
  - `done`, `undo`, `list`;
  - `rm`, then `purge --yes`, then `restore` refused;
  - `purge` without `--yes` refused with `NO_TERMINAL`, the task still in the bin.
- **Gates:**
  - ruff (lint and format, `--no-cache`) and strict mypy on `src/` and `scripts/`, as every
    change;
  - 100% branch coverage of `src/tq` and `scripts/` (ADR-18): every branch of
    `purge_command` has a unit or behavior test;
  - the traceability check: every new scenario has a Gherkin scenario of the same name.

## Tests that pass on the current code

- Group 1's migrated `test_service.py` tests pass before and after the move, by design (a
  refactor under green). `test_new_task.py` goes red on its import from
  `tq.service.new_task`.
- "A removed task keeps its ID" (MODIFIED, wording only) passes as before.

## ADR candidates

- ADR-24 (drafted by `/architect decide`, written `proposed` at PROPOSE):
  purge from the bin for good, after a question or `--yes`. It supersedes ADR-07, whose
  status becomes `superseded`, `superseded-by: ADR-24`, at CLOSE.
- ADR-08's Consequences line "There is no command to reopen a done task (B-16)" becomes
  "`undo` clears only the completion time, so a task done by mistake returns as it was
  (reopen-and-purge)". This is not a new decision.

## Estimate

- **Counts:**
  - 5 task groups (4 for the software engineer, 1 of B-52 tests that should pass on the
    current code) and 1 of integration checks;
  - 5 test-engineer runs (about 2, 6, 7, 7 and 7 test files), 4 software-engineer runs,
    and about 11 Lead mutations for B-52;
  - about 45 files: 14 source, 21 tests, 10 docs, specs and records.
- **Reviewers:** the code reviewer, the UX reviewer (new texts), QA, and the architect's
  review (new modules).
- **Size:** large, the first feature in a while: two commands, a question, a domain move
  and a service tidy.
- **Comparables:**
  - settle-add-and-due-behavior: large, 5 groups, 75 files, $33.92, 67 min;
  - route-external-reads-through-storage: large, 6 groups, 116 files, $32.98, 57 min;
  - add-workflow-script: large, 6 groups, 30 files, $30.30, 68 min.

  This change has fewer groups but more maker runs per group than those.
- **Estimate: large, $35-58, 55-110 min from G1 to G2.** At PROPOSE it was $25-40, 40-80
  min. B-52 adds medium, $15-28, 30-60 min alone, less the steps it shares with the new
  commands. This is above the costliest change so far ($33.92), by the user's choice at G1.

## Risks

- **This change: purge erases something the user wanted.** Likelihood low, impact high.
  Mitigation:
  - only tasks in the bin can be erased;
  - the list and question come first;
  - a pipe without `--yes` is refused;
  - storage checks again inside the transaction;
  - the tests never touch the real database (`CLAUDE.md`).
- **This change: a terminal the user runs `tq` in reports `isatty()` false** (an editor's
  task runner). Purge then refuses where the user expected a question. Likelihood low,
  impact low: the error says to add `--yes`.
- **RK-10 (proposed): an erased task's ID can return if a migration rebuilds the tasks
  table.** Likelihood low, impact medium. Mitigation: ADR-06's add-only migrations, and the
  scenario "A purged task's ID is not given again". In the register.
- **RK-11 (accepted, in the register): erased text stays readable in the file** until
  SQLite reuses the space. Likelihood medium, impact low. The user chose a plain delete at
  G1.
