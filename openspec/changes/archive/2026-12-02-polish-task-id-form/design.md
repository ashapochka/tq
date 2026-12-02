# Design

## Interview

Held on 2026-12-01, before the unattended run of the rest of wave 3 (L-53): for `tq 3
done` the user chose a hint with exit status 2, as previewed:

```
$ tq 3 done
usage: ...
tq: error: argument ID: 'done' is not a task ID. ...
tq: to run done on these tasks, write: tq done 3
(exit 2)
```

B-104 (reads without the write lock) and B-108 (the parser's own lines, placed here at the
CLOSE of close-spec-gaps) had no open question: B-104 does for `tq 3` and purge's list
what task-list already says for `tq list`; B-108 carries out the quoting requirement the
user chose in close-spec-gaps ("single quotes everywhere").

## D1. One parser class for every command (`src/tq/cli/command_parser.py`, new)

```python
class CommandParser(argparse.ArgumentParser):
    """An argparse parser whose usage errors repeat typed words safely (program-help).

    Attributes:
        error_hint: Lines printed after the error line of a usage error, or None.
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None: ...  # sets error_hint = None

    def error(self, message: str) -> NoReturn:
        """Print the usage and ``<prog>: error: <message>``, then error_hint, and exit 2.

        argparse's ``ignored explicit argument <repr>`` gets its value quoted with
        ``quoted``; then every control character left in the message is written as an
        escape (``escaped``), so typed words in ``unrecognized arguments:`` cannot reach the
        terminal raw. The hint is added after, as it is.
        """
```

- The value of `ignored explicit argument` is argparse's `repr` of the typed text. It is
  read back with `ast.literal_eval` (a `repr` of a string is always a valid literal) and
  written with `quoted`. The pattern: `^(argument \S+: ignored explicit argument )(.+)$`.
- All nine `argparse.ArgumentParser(` calls in `src/tq/cli/` become `CommandParser(`
  (`parsers.py` five, `capture_parsers.py` two, `purge.py`, `watch.py`).
- `read_add_arguments` and `read_when_words` set `parser.error_hint` to their hint lines
  and pass a one-line message to `parser.error`. A hint is never escaped, and the message
  never carries a line end of ours. So every control character in the message, line ends
  included, comes from typed text and is escaped.
- `parsers.py` is at 197 lines, so the class gets its own module (the 200-line rule).
- `ast` is already loaded at start-up (`inspect`, through `dataclasses`), so it adds no
  start-up cost. The new module joins the hook's path, and RK-01's trigger asks for a
  re-measure (task 4.3).

What the user sees:

```
$ tq list $'x\x1b[2J'
usage: tq list [-h] [--done | --bin]
tq list: error: unrecognized arguments: x\x1b[2J
$ tq list --done="don't"
usage: tq list [-h] [--done | --bin]
tq list: error: argument --done: ignored explicit argument 'don't'
```

## D2. `escaped` (`src/tq/domain/quoting.py`)

```python
def escaped(text: str) -> str:
    """Return ``text`` with each control character written as an escape, and no quotes.

    The rule of ``quoted`` without the quotes: each character of Unicode category Cc is
    written as Python writes it in a string literal (``\n``, ``\x1b``); every other
    character is kept.
    """
```

`quoted(text)` becomes `f"'{escaped(text)}'"`.

## D3. The hint for a command name after the IDs (B-105)

`src/tq/render/hints.py`:

```python
def format_command_first_hint(program: str, command: str, words: Sequence[str]) -> str:
    """The line after the usage error of ``tq 3 done``: the command written the right way.

    ``words`` are the other words, in order; the command is quoted for the shell
    (``shlex.join``), then control characters are escaped (``escaped``).
    """
```

Its output: `tq: to run done on these tasks, write: tq done 3`. For `tq 1 "#2" rm 3`:
`tq: to run rm on these tasks, write: tq rm 1 '#2' 3`.

`src/tq/cli/schedule.py`, a private helper and one line in `id_command`:

```python
_ID_COMMANDS = ("done", "undo", "rm", "restore", "purge")


def _command_first_hint(argv: list[str], program: str) -> str | None:
    """The hint for a command name right after the leading task IDs, or None."""
```

The first word that is not a task ID (`looks_like_task_id`) is the candidate. It gets a
hint when it is in `_ID_COMMANDS`, or when it is `dup` and one task ID is given: the
leading IDs plus the IDs right after the command, up to the first word that is not one
(corrected during apply, code review F-01: counting every other word took the numbers of
`--due nov 25` for IDs). The other words are the leading IDs, then the words after the command.
`id_command` builds the parser, sets `parser.error_hint = _command_first_hint(...)`, and
parses. The hint shows only if parsing fails, which it does, because the command word is
not a task ID. With no candidate, or a word that is not one of these commands, the
behavior is as before.

## D4. Reads without the write lock (B-104, `src/tq/storage/connection.py`)

```python
@contextmanager
def read_transaction(connection: sqlite3.Connection) -> Iterator[None]:
    """Run the body as one read: a single snapshot, without taking the write lock.

    ``BEGIN`` (deferred) starts a read transaction; in write-ahead-log mode it does not
    wait for another program's write lock and sees the data as it was before that
    program's unfinished change. Ends with ``COMMIT``, or ``ROLLBACK`` on any exception.
    """
```

`TaskStore.find` and `erasure.bin_tasks` use it instead of `transaction`. `load_tasks`'s
chunked reads then share one snapshot. `erasure.purge` keeps `transaction`: it re-reads
and checks under the write lock, so what it erases is still what the user agreed to
(task-purge, "Purge of the whole bin erases only what it listed").

## Package tree and layers

- `cli/command_parser.py` (new, presentation): `CommandParser`. It imports `argparse`,
  `ast`, `re`, `tq.domain.quoting`.
- `domain/quoting.py`: `escaped` added.
- `render/hints.py`: `format_command_first_hint` added (render -> domain).
- `storage/connection.py`: `read_transaction` added.

No new layer edge. The fitness test `test_messages_quote_values_only_through_quoted`
still holds: no `repr(`; `ast.literal_eval` is not `repr`.

A fitness test, `test_every_parser_is_a_command_parser` (`tests/unit/test_architecture_rules.py`),
fails on any `argparse.ArgumentParser(` call under `src/tq` outside `cli/command_parser.py`.
It cannot see a parser made through an alias, which is left to review. The rule line
goes in `.claude/rules/architecture.md`.

## Test strategy

- Unit:
  - `escaped` and `quoted` (`tests/unit/domain/test_quoting.py`);
  - `CommandParser.error`: escaping, the `ignored explicit argument` value, `error_hint`
    after the message and not escaped, exit 2 (`tests/unit/cli/test_command_parser.py`,
    new);
  - `format_command_first_hint` (`tests/unit/test_render_messages.py`);
  - `read_transaction` with `TaskStore.find` and `bin_tasks`, under another connection's
    write lock: they return at once with the snapshot (`tests/unit/storage/test_read_transaction.py`,
    new, reusing `tests/support/write_lock.py`);
  - the fitness test.
- Behavior: every scenario of the deltas.
- End-to-end: none new. The installed command adds nothing these layers miss.
- Tools, unchanged: ruff (`--no-cache`), mypy strict, pytest with 100% branch coverage.

## Spec review of the deltas

`docs/reviews/spec-review/2026-12-02-polish-task-id-form.md`: five findings, all fixed.
The hint's words follow `shlex.join` (POSIX quoting: `don't` becomes `'don'"'"'t'`), then
`escaped`, as its own requirement says. Showing under a lock answers from the snapshot with
the output and status of "Show tasks by ID". Purge's refusals and `Nothing in the bin.`
do not wait either: `bin_tasks` reads with `read_transaction`, and `--all` already reads
the bin view without a transaction. A `y` under the lock waits, then gets the busy error.

## ADR candidates

None. `CommandParser` carries out the program-help requirement. ADR-25, which keeps
shared parsers in `cli/parsers.py`, holds, because the class is the tool those parsers are
built with.

## Estimate

Counted: 3 task groups (2 test-engineer runs, 1 software-engineer run); about 22 files (7
source, 10 test, 3 delta specs, README, rules); 11 scenarios; 5 new public names; reviewers:
code, UX, architecture (a new module: likely `TRIGGER`), QA. Size **medium**. Comparable:
close-spec-gaps ($18.80, 75 min). Range **$11-24, 35-75 min** (the plan's estimate).

## Risks

- RK-01: a new module on the hook's path. Re-measured at task 4.3 with check-hook-startup's
  method. Above 45 ms in a round, `cli.capture` is imported only when needed, as RK-01
  says.
- A later Python may word `ignored explicit argument` differently. The pattern then does
  not match, and the message is only escaped. The behavior test fails, which is the signal.
  Low/low; it does not outlive the change.
