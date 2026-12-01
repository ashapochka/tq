# Design: reschedule-and-duplicate

## Interview

PROPOSE interview with the user, 2026-12-01 (two rounds):

1. **What rescheduling changes.** Only the due time. `--due none` removes it. Title and
   priority stay as they are; there is no `-p` in this change.
2. **Which tasks.** Only active tasks can be rescheduled: a done task or one in the bin is
   refused, with how to bring it back. `dup` copies a task in any state, so a done task can
   be repeated; the copy is always a new active task.
3. **Reminders.** A new due time is a new deadline: the reminded mark is cleared, so `watch`
   reminds the task once more when the new time comes.
4. **What `dup` copies.** The title and the priority. `--due` is optional: without it, or
   with `--due none`, the copy has no due time. It confirms with `add`'s line.
5. **Confirmation of a reschedule.** `rescheduled #3  call dentist  (due Fri 4 Dec 17:00)`;
   `(no due time)` after `--due none`.
6. **`tq 3` alone** shows the task (the user's choice over a usage error), whatever its
   state.
7. **Several IDs.** `tq 3 5 --due fri` reschedules both, all or nothing (the user's choice
   over one ID). `dup` takes one ID.

Assumptions, not asked: `none` works only in the ID form and `dup`, not in `add` (a new
task has nothing to remove) or `when`. The ID form and `dup` keep the 1000-ID limit and the
"repeated ID counts once" rule of `done`. A reschedule to the same due time still prints
`rescheduled` and clears the reminded mark. `dup` reads the source task and adds the copy in
two steps, not one transaction: a source purged in between is still copied as it was read.

## Spec review of the deltas (2026-12-01)

`docs/reviews/spec-review/2026-12-01-reschedule-and-duplicate.md`: 11 findings, 3 major and
8 minor, all accepted and fixed in the deltas: the hash form quoted for the shell (F-01);
the copy checked active (F-02); a done task past its due time shown without `(overdue)`
(F-03); the example of a time stated per command, with the IDs as numbers (F-04); the last
`--due` counts (F-05); "prints exactly the line" where nothing may be stored (F-06); the
1000-ID boundary accepted (F-07); the three-task form and the order unknown, bin, done
(F-08); `dup` and the ID form take no other option (F-09); `task-by-id` split into
`task-show` and `task-rescheduling` (F-10); task-reminders' Purpose at archive (F-11).

## D1. The task ID form on the command line

`_dispatch` in `src/tq/cli/__init__.py` checks the first word after `--help` and
`--version`, before the command table:

```python
if looks_like_task_id(argv[0]):
    return id_command(argv, stdin, now, settings)
```

Every word goes to `id_command`, the first ID included. A first word that is not a task ID
and not a command is still an unknown command or option.

New in `src/tq/domain/task_ids.py`:

```python
def looks_like_task_id(word: str) -> bool:
    """Whether a word is written as a task ID, ``3`` or ``#3`` (any number of digits)."""
```

It uses the existing `_TASK_ID` pattern, so `0` and a thousand-digit number are IDs (an
unknown task later), and `-3`, `3a` or `#` are not.

### Parsers (`src/tq/cli/parsers.py`)

The ADR-25 fitness test treats every `cli` module outside `exits`, `parsers`,
`capture_parsers` and `prompts` as a command module that may import only those. The two
new parsers therefore go into the shared `parsers.py` (about 116 + 55 lines, under the 200
line limit), and the new command module imports them from there.

```python
def id_parser(program: str) -> argparse.ArgumentParser:
    """Build the parser for the task ID form: task IDs, then an optional --due."""


def dup_parser(program: str) -> argparse.ArgumentParser:
    """Build the parser for ``dup``: one task ID, then an optional --due."""
```

`id_parser`: `prog=program`, `usage=f"{program} ID [ID ...] [--due WORD [WORD ...]]"`,
`allow_abbrev=False`, description `Show tasks by ID, or give them a new due time with
--due.`; positional `ids`, `nargs="+"`, `type=task_id_argument`, `metavar="ID"`, help `the
task IDs, as '3' or '#3' (the second needs quotes in most shells)`; option `--due`,
`nargs="+"`, `metavar="WORD"`, help `the new due time; all following words are read:
{ACCEPTED_FORMS_HELP}; or none to remove the due time`.

`dup_parser`: `prog=f"{program} dup"`, `allow_abbrev=False`, description `Add a copy of a
task as a new active task, with the same title and priority. Without --due the copy has no
due time.`; positional `id`, one value, `type=task_id_argument`, `metavar="ID"`, help `the
task to copy, as '3' or '#3'`; option `--due`, `nargs="+"`, `metavar="WORD"`, help `the
copy's due time; all following words are read: {ACCEPTED_FORMS_HELP}; or none for no due
time`.

Both are read with `parse_args`, so `tq 1 x`, `tq 1 -p high`, `tq 1 --due`, `tq dup`,
`tq dup 1 2`, `tq dup x`, `tq dup 1 -p low` and `tq dup 1 --due` are argparse usage errors
with status 2. A repeated `--due` keeps the last one's words (argparse's `store`), as
`add` does; `--help` after `--due` is still read as help.

### The top help (`top_parser`)

The epilog's command lines become, in this order (the new lines are `dup` and `ID`):

```
commands:
  add      add a task (see '{program} add --help')
  dup      add a copy of a task, with a new due time if given (--due)
  list     show the active tasks, most urgent first (--done, --bin for the others)
  ID       show tasks by ID; with --due, give them a new due time (see '{program} 1 --help')
  done     mark tasks done; they leave the list and are kept
  undo     put done tasks back on the list
  rm       move tasks to the bin; nothing is erased
  restore  take tasks out of the bin
  purge    erase tasks in the bin for good; asks first
  when     show how a due time would be read, without adding a task
  watch    remind you of tasks as they come due (--once for a shell prompt)
```

### The command module (`src/tq/cli/schedule.py`, new)

The handlers follow the module contract of `capture.py` and `changes.py` (Args `argv`,
`stdin`, `now`, `settings`; returns `EXIT_OK`; raises `TqError` or `SystemExit`).

```python
def id_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run the task ID form: show the named tasks, or give them a new due time (--due)."""


def dup_command(argv: list[str], stdin: TextIO, now: datetime, settings: Settings) -> int:
    """Run ``dup``: add a copy of one task, with the due time --due gives, if any."""
```

`id_command`:

1. `args = id_parser(settings.command).parse_args(argv)`.
2. Without `--due`: open the service, `tasks = service.show_tasks(args.ids)`, close it,
   print each line of `format_task_lines(tasks, now)`.
3. With `--due`: `due = check_due_or_none(" ".join(args.due), now, settings)` before the
   database is opened; then `tasks = service.reschedule_tasks(args.ids, due)`; print
   `format_rescheduled(task, now)` per task.
4. `TaskInBinError` becomes `TqError(format_task_in_bin(program, error.ids))`, and
   `TaskDoneError` becomes `TqError(format_task_done(program, error.ids))`.
5. `DefaultTimePassedError` becomes `TqError(f"{error} {format_give_a_time(example)}")`
   with `example = format_due_example(program, [str(i) for i in args.ids], args.due)`: the
   IDs as numbers in the order given (`tq "#2" 01 --due today` gives `tq 2 1 --due today
   17:00`), so a `#` never reaches the example. `args.due` is the last `--due`'s words
   (argparse keeps the last): `tq: Today at 09:00 has already passed. Give a time, for
   example: tq 1 --due today 17:00.`
6. `PartlyRecognizedDueError` and the other due errors pass through unchanged: there is no
   title to put first, so `add`'s title hint does not apply.

`dup_command`: `args = dup_parser(...).parse_args(argv)`; `due = None` without `--due`,
otherwise `check_due_or_none(...)` before opening; `task = service.duplicate_task(args.id,
due, now)`; print `format_confirmation(task, now)`. `DefaultTimePassedError` as in step 5
with `format_due_example(program, ["dup", str(args.id)], args.due)`: `tq dup 1 --due today
17:00`.

`_COMMANDS` gains `"dup": dup_command`.

## D2. Reading `none` (`src/tq/service/due_text.py`)

```python
def check_due_or_none(due_text: str, now: datetime, settings: Settings) -> datetime | None:
    """Read a --due text that may also be ``none`` (any letter case): no due time.

    Returns:
        ``None`` for ``none``; otherwise what ``check_due_text`` returns.

    Raises:
        DueTimeError: As ``check_due_text`` raises it.
    """
```

`none` is the whole text after stripping and folding the letter case; `none tomorrow` is
read by `check_due_text` and refused as unrecognized.

## D3. The domain: done tasks are refused

`src/tq/domain/errors.py`:

```python
class TaskDoneError(TqError):
    """A command needs done tasks to be put back on the list first.

    Attributes:
        ids: The IDs of the done tasks, in the order they were given.
    """

    def __init__(self, ids: Sequence[int]) -> None: ...
```

Message `Task #<id> is done.` per ID, joined by spaces; `ValueError("a TaskDoneError needs
at least one ID")` on no IDs, as `TaskInBinError`.

`src/tq/domain/state_rules.py`:

```python
def check_none_done(tasks: Sequence[Task]) -> None:
    """Refuse a change that needs every task not done: rescheduling.

    Raises:
        TaskDoneError: Naming each done task, in the order given.
    """
```

Rescheduling calls `check_none_in_bin` first, then `check_none_done`: a task both done and
in the bin gets the bin message.

## D4. Storage

`src/tq/storage/rescheduling.py` (new; `transitions.py` is about the states and near its
line limit):

```python
def reschedule(
    connection: sqlite3.Connection, ids: Sequence[int], due: datetime | None
) -> list[Task]:
    """Give tasks a new due time, or none, all or none; clear their reminded mark.

    Args:
        connection: A connection from ``open_connection``.
        ids: The IDs of the tasks. A repeated ID counts once.
        due: The new due time (timezone-aware), or ``None`` to remove it.

    Returns:
        The tasks as they are afterwards, in the order each ID first appears.

    Raises:
        ValueError: If ``due`` is not timezone-aware.
        UnknownTaskError: If any ID has no task. Nothing is changed.
        TaskInBinError: If any task is in the bin. Nothing is changed.
        TaskDoneError: If any task is done. Nothing is changed.
    """
```

One transaction: `load_tasks` (an unknown ID is refused first), `check_none_in_bin`,
`check_none_done`, then per task
`UPDATE tasks SET due_utc = ? WHERE id = ?`, then `clear_reminded(connection, ids)` in the
same transaction. Clearing `announced_utc` is what makes `watch` remind the task again
(task-reminders).

BUILD amendment (2026-12-01): ADR-14 rule 1 keeps every write of `announced_utc` in
`storage/reminders.py` (then `test_only_the_claim_writes_announced_utc`, renamed in VERIFY to
`test_only_storage_reminders_writes_announced_utc`). The clearing therefore
lives there, beside the claim, and `rescheduling.py` calls it:

```python
def clear_reminded(connection: sqlite3.Connection, ids: Sequence[int]) -> None:
    """Clear the reminded mark of tasks, so that ``watch`` reminds them again.

    Runs on the caller's connection, inside the caller's transaction; commits nothing.

    Args:
        connection: A connection from ``open_connection``, in a transaction.
        ids: The IDs of the tasks. An unknown ID changes nothing.
    """
```

It runs `UPDATE tasks SET announced_utc = NULL WHERE id = ?` per ID. `.claude/rules/storage.md`
says that `claim_due_tasks` sets the mark and `clear_reminded` clears it for a rescheduled
task; ADR-14's rule is unchanged (the claim alone sets it, and one module writes it).

`TaskChanges.reschedule(self, ids: Sequence[int], due: datetime | None) -> list[Task]`
wraps it in `reported_as_tq_errors`, with the storage errors listed as the other
`TaskChanges` methods list them.

`TaskStore.find(self, ids: Sequence[int]) -> list[Task]`: reads the named tasks in one
transaction with `load_tasks`, in the order each ID first appears; raises
`UnknownTaskError` and the storage errors. Nothing is changed.

## D5. The service (`src/tq/service/tasks.py`)

```python
def show_tasks(self, ids: Sequence[int]) -> list[Task]:
    """Return the named tasks, in the order first given. Nothing is changed.

    Raises:
        TooManyTaskIdsError: If more IDs than the configured limit are given. Nothing is read.
        UnknownTaskError: If a task does not exist.
    """


def reschedule_tasks(self, ids: Sequence[int], due: datetime | None) -> list[Task]:
    """Give active tasks a new due time, or none, all or none.

    Raises:
        TooManyTaskIdsError: As in ``show_tasks``.
        UnknownTaskError, TaskInBinError, TaskDoneError: Nothing is changed.
    """


def duplicate_task(self, task_id: int, due: datetime | None, now: datetime) -> Task:
    """Add a new active task with the title and priority of another, in any state.

    Args:
        task_id: The task to copy. It is left as it was.
        due: The copy's due time, or ``None``.
        now: The creation time of the copy. Must be timezone-aware.

    Returns:
        The stored copy, with its new ID.

    Raises:
        UnknownTaskError: If the task does not exist. Nothing is stored.
    """
```

`duplicate_task` is `self._store.find([task_id])[0]`, then `self._store.add(source.title,
due, now, source.priority)`.

BUILD amendment (2026-12-01): with the three methods `service/tasks.py` reaches 230 lines,
over the 200-line limit (`test_modules_stay_within_the_size_limit`). It is split by job, as
ADR-04 does when a module crowds, by composition, as storage reaches its state changes as
`store.changes`:

- new `src/tq/service/state_changes.py`: `class StateChangeService` with
  `__init__(self, store: TaskStore, settings: Settings)` and the four state changes moved
  as they are: `complete_tasks`, `remove_tasks`, `restore_tasks`, `undo_done_tasks`.
- `src/tq/service/tasks.py`: `TaskService.__init__` keeps its signature and sets
  `self.changes = StateChangeService(store, settings)` on the same store; `TaskService`
  keeps `store_new_task`, `list_tasks`, `show_tasks`, `reschedule_tasks`,
  `duplicate_task`, `tasks_to_purge`, `purge_tasks` and `close` (closing stays its job).
- `src/tq/cli/changes.py` calls `service.changes.complete_tasks(...)` and the other three
  the same way.

VERIFY amendment (2026-12-01): the first split made `StateChangeService` the base class of
`TaskService`, which breaks "no inheritance for code reuse" (`.claude/rules/architecture.md`;
architecture review F-01). It is replaced by the composition above, and a fitness test now
allows a class only the bases `Exception`, the `TqError` family, `Enum` and `IntEnum`
(architecture review F-03).

## D6. Render

`src/tq/render/results.py`:

```python
def format_rescheduled(task: Task, now: datetime) -> str:
    """Describe a rescheduled task in one line.

    Returns:
        For example ``rescheduled #1  call dentist  [high]  (due Wed 25 Nov 10:00)``, or
        ``rescheduled #1  call  (no due time)``.
    """
```

The priority part is `  [<label>]` for a priority other than medium, as in
`format_confirmation`.

`src/tq/render/table.py`:

```python
def format_task_lines(tasks: Sequence[Task], now: datetime) -> list[str]:
    """Lay out tasks as the active list does, with each task's state after its due time.

    The time cell is the due time as ``tq list`` writes it (``-`` when there is none),
    followed by `` (overdue)`` for an active overdue task only, `` (done)``, `` (in the
    bin)`` or `` (done, in the bin)`` (a done task past its due time is not overdue). The columns are aligned as in ``format_task_table``.
    """
```

The alignment is shared with `format_task_table` through one private helper, so both
tables pad the same way. `tasks` is never empty here (the ID form names at least one).

`src/tq/render/hints.py` (texts used by both new commands, or paired with an existing
one):

```python
def format_task_done(program: str, ids: Sequence[int]) -> str:
    """The refusal of a reschedule for done tasks, with the command that undoes ``done``."""


def format_due_example(program: str, command_words: Sequence[str], due_words: Sequence[str]) -> str:
    """A command that gives the due words a time: ``tq 1 --due today 17:00``, quoted for the shell."""
```

`format_task_done`, one ID: `Task #2 is done; put it back on the list first with: tq undo
2`; several: `Tasks #3, #1 and #2 are done; put them back on the list first with: tq undo
3 1 2` (names by `format_task_names`). `format_due_example` is `shlex.join([program,
*command_words, "--due", *due_words, "17:00"])`.

## Package tree and layers

README "Architecture" tree changes (the Lead writes them before the group whose green gate
reads them):

- `cli/`: `__init__.py` line unchanged; `parsers.py` becomes `the top-level parser and
  those of list, done, undo, rm, restore, dup and the task ID form`; new `schedule.py
  the task ID form (show, reschedule with --due) and dup: one line per task`.
- `render/`: `results.py` adds `format_rescheduled`; `table.py` becomes `the task table,
  the task ID form's lines (format_task_lines) and format_due, and the empty-list lines`;
  `hints.py` unchanged.
- `domain/`: `task_ids.py` becomes `parse_task_id(), looks_like_task_id(): "3" or "#3" to a
  number`; `state_rules.py` adds `check_none_done()`.
- `storage/`: new `rescheduling.py  reschedule(): a new due time, or none, for active
  tasks, all or none; clears the reminded mark`; `task_store.py` adds `find()`;
  `task_changes.py` adds `reschedule()`; `reminders.py` adds `clear_reminded()` (D4
  amendment).
- `service/`: new `state_changes.py  StateChangeService, reached as TaskService.changes: done,
  undo, rm and restore, all or none` (D5 amendment).
- `service/`: `due_text.py` becomes `check_due_text(), check_due_or_none(): reads --due
  text, explaining a likely slip`.

Layers are unchanged: `cli` -> `render`, `service`, `domain`; `service` -> `storage`,
`domain`; `storage` -> `domain`. No new abstraction: each new function has its caller
named above. `cli/schedule.py` imports only the shared `cli` modules (ADR-25).

## Test strategy

- **Unit:** `looks_like_task_id`; `TaskDoneError` and `check_none_done`; `reschedule` in
  storage (all or nothing for unknown, bin and done tasks; the bin message wins; the
  reminded mark cleared; `None` removes the due time; a repeated ID once; order given);
  `TaskStore.find`; the three service methods (the ID limit before reading); `check_due_or_none`
  (`none`, `NONE`, ` None `, `none tomorrow` refused); `format_rescheduled`,
  `format_task_lines` (each mark, alignment derived from widths), `format_task_done`,
  `format_due_example` (a `#1` word quoted).
- **Behavior:** every scenario of the deltas (task-show, task-rescheduling,
  task-duplication, task-reminders' new ones, program-help's changed ones) through `cli.main` with the injected clock.
- **End-to-end:** none new. The new commands run through the same `run()` entry point and
  add no stream, environment or process behavior of their own (testing rules: do not write
  a behavior scenario again end-to-end).
- Gates as in `CLAUDE.md`: ruff (lint and format, `--no-cache`), mypy strict, pytest with
  100% branch coverage of `src/` and `scripts/` (ADR-18), the traceability check and
  `openspec validate --all --strict`.

## Tests that pass on the current code

- program-help's "Help for the list command", "Help for the add command stores nothing",
  "Mistyped command refused" and "Unknown option in the place of a command refused" are
  unchanged scenarios inside MODIFIED requirements.
- task-reminders' four existing scenarios of "Each task is reminded once".

## ADR candidates

None. The task ID form is a command-line form, stated in the specs; it does not change a
layer, a rule or a recorded decision. ADR-25 is kept by placing the parsers in
`cli/parsers.py`.

VERIFY amendment (2026-12-01, architecture review F-02): this change settles what ADR-14
left "out of reach" to the change that first changes a due time: a new due time re-arms
the reminder. It reverses no rule of ADR-14, so it is recorded as a dated consequence line
on ADR-14, not a new record, with QS-08's response ("one reminder for each due time") and
the "Recoverable by default" attribute (a reschedule is taken back by giving the old time
again) in `docs/architecture/drivers.md`.

VERIFY amendment (2026-12-01, UX review F-01): `add` reads a due word that starts with a
dash and a digit (`-1h`) as a value (task-capture, "A due value may start with a dash").
The ID form and `dup` read `--due` "as add reads it", so the helper that makes such words
values moves from `cli/capture_parsers.py` into the shared `cli/parsers.py` as
`dash_digit_words_are_values(parser: argparse.ArgumentParser) -> None`, and `add_parser`,
`id_parser` and `dup_parser` all call it: `tq 1 --due -1h` and `tq dup 1 --due -1h` are
refused as unrecognized times, status 1, as `add` refuses it.

## Estimate

Counted: 4 task groups (3 test-engineer runs, 3 software-engineer runs); about 32 files
(about 12 source, 16 test, 4 docs and records); 35 scenarios added or changed; 12 new
public functions or methods and one error class; reviewers: code, UX, QA, architecture
(a new module and a new form of the command line: likely `TRIGGER`). Size **large** (more
than 20 files). Comparable: reopen-and-purge (two commands, $28.87, 65 min),
add-task-notifications ($26.41, 78 min), polish-cli-wording ($28.23, 96 min). Range
**$25-45, 60-110 min** from G1 to G2.

## Risks

- This change, low/medium: the first word of a command now has two readings (a command or
  a task ID). A future command whose name is all digits is impossible, so no clash can
  arise; noted here only. No register entry.
- This change, low/low: `parsers.py` grows to about 170 lines, close to the 200 line limit
  (drivers.md). The next parser added will need a split; RK-12's lesson applies. No new
  register entry.
