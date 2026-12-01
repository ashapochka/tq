# Design: polish-cli-wording

## Interview

One round at PROPOSE (2026-11-30). The user chose:

- **Prompts:** go on standard error: add's `Title: `, and purge's task list and question.
- **Ctrl-C:** keeps today's output, a single line end on standard error, and exit status 130.
  This is now specified.
- **`-p 01`:** is read as `1`. Leading zeros count.
- **`--version` with more words:** is a usage error with exit status 2.

Everything else is decided below by the Lead from the backlog texts, the specs and the
existing behavior; the proposal lists the assumptions.

One escalation in BUILD (2026-12-01), found by the group 3 tests: failure-reporting's "A
closed output pipe ends quietly" said that an `add` cut off while asking for the title
stores nothing and a `purge` cut off before its question erases nothing. That held only
while the prompts went to standard output. The user chose to change the contract rather
than check the pipe before asking: a closed output pipe no longer stops the prompt, so
such an `add` stores the title it reads and exits 141, like `tq add some title`, and such
a `purge` takes its answer. The requirement is MODIFIED in the failure-reporting delta;
"Reader goes away before the title is asked for" and "Reader goes away before purge
asks" keep their names with new steps. The step "nothing is written to standard error"
stays exact.

## Spec review of the deltas (2026-11-30)

`docs/reviews/spec-review/2026-11-30-polish-cli-wording.md`: 13 findings (2 major, 11
minor), all fixed in the deltas:

- F-01: the "not a real date" requirement names values outside the calendar or the
  clock, and leaves a daylight-saving gap to its own requirement.
- F-02: the line a MODIFIED copy dropped is back. From here on, MODIFIED blocks are
  copied from the main spec by a script, not retyped.
- F-03, F-04: the prompt and interrupt rules stay in program-help, whose Purpose
  widens at archive to the command line as a whole (task 7.2).
- F-05: Ctrl-C at the title prompt stores nothing, in task-capture's new requirement "An
  ended or interrupted title prompt stores nothing".
- F-06: which data-location failures come before the prompt (`/mnt` and one that cannot
  be entered).
- F-07: "Bad due value reported before the title prompt" was added.
- F-08: how the example writes a word (shell quoting), with scenarios without title
  words and with a quoted title word.
- F-09: the two default-time refusal scenarios carry the exact text; the new requirement
  keeps only the example's form.
- F-10: "Purge erases nothing unless the user agrees" reads the answer the same way.
- F-11: `tq -h` and `tq --vers` were added to the scenarios.
- F-12: "Title ended without a line end".
- F-13: "Day outside the calendar refused with the accepted forms".

## D1. The split by job (B-93): a move, no text changed

ADR-16 rule 5: group 1 changes no wording. Every name keeps its signature and docstring.

`src/tq/render.py` becomes the package `src/tq/render/`:

| Module | Holds |
|---|---|
| `render/__init__.py` | a docstring only, a marker like the other layer packages': the layer's job and the three modules |
| `render/table.py` | `NO_TASKS`, `NO_DONE_TASKS`, `NOTHING_IN_BIN`, `_EMPTY`, `_COLUMN_GAP`, `_NOTHING`, `format_due`, `format_task_table`, `_priority_cell`, `_time_cell`, `_due_cell` |
| `render/results.py` | `format_confirmation`, `format_done`, `format_undone`, `format_removed`, `format_restored` (imports `format_due` from `table`) |
| `render/hints.py` | `TITLE_FIRST_HINT`, `format_give_a_time`, `format_dash_title_hint`, `format_unknown_time_zone`, `format_version`, `format_unreadable_configuration`, `format_task_in_bin` |

`src/tq/cli/parsers.py` keeps `top_parser`, `list_parser`, `done_parser`, `undo_parser`,
`rm_parser`, `restore_parser`, `_ids_parser` and `task_id_argument`. The new
`src/tq/cli/capture_parsers.py` takes what reads `add`'s and `when`'s words:
`split_at_double_dash`, `_dash_digit_words_are_values`, `add_parser`, `when_parser` and
`read_when_words`. Its docstring: "Argument parsers of `add` and `when`: the words of a
title and of a due time. Part of the presentation layer (see `tq.cli`)."

Callers change only their imports: `cli/__init__.py`, `capture.py`, `changes.py`,
`listing.py`, `purge.py`, `watch.py`.

Layer rules stay as they are (ADR-04):

- `_modules("render")` in `tests/unit/test_architecture.py` already takes a package
  folder.
- The bare `.astimezone()` allowance in `test_architecture_rules.py` changes from the
  file `render.py` to the `render` package (`parts[0] == "render"`), since `format_due`
  moves to `render/table.py`.
- `test_a_layer_marker_re_exports_nothing` gains `"render"`.
- `test_render_uses_only_the_standard_library_and_the_domain` in
  `tests/unit/test_architecture.py` also allows imports within the package (`tq.render`
  and its modules), since `results.py` imports `format_due` from `table.py`; the layer
  edges stay checked by `test_every_tq_import_follows_an_edge_adr_04_allows`.
- `qa/areas.json` maps `src/tq/render/**`, and the profile's user-visible text paths name
  `src/tq/render/`.
- RK-12 closes at CLOSE.

## D2. The top-level command line (program-help, B-86, B-61 points 3 and 4)

In `cli/__init__.py`, `_dispatch` changes in two places:

```python
if argv[0] == "--version":
    if len(argv) > 1:
        print(format_after_version(program, argv[1]), file=sys.stderr)
        return EXIT_USAGE
    print(format_version(program, settings.version))
    return EXIT_OK
handler = _COMMANDS.get(argv[0])
if handler is None:
    print(format_unknown_command(program, argv[0]), file=sys.stderr)
    return EXIT_USAGE
```

New in `render/hints.py`:

- `format_after_version(program: str, word: str) -> str` gives
  `f"{program}: unexpected '{word}' after --version. Try '{program} --version'."`. For
  example: `tq: unexpected 'x' after --version. Try 'tq --version'.`
- `format_unknown_command(program: str, word: str) -> str` gives
  `f"{program}: unknown option '{word}'. Try '{program} --help'."` when `word` starts
  with `-`, and otherwise `f"{program}: unknown command '{word}'. Try '{program} --help'."`
  (today's text).

`tq --help`, `tq -h` and every command's `--help` already print on standard output with
status 0 (argparse). The new scenarios pin that (see "Tests that pass on the current
code").

## D3. Prompts on standard error (program-help, the user's choice)

New module `src/tq/cli/prompts.py`, docstring: "Presentation layer: asking the user a
question at the terminal. Prompts go to standard error, so that standard output holds only
results." It has one function, with two uses (`add` and `purge`):

```python
def ask(question: str, stdin: TextIO) -> str:
    """Write ``question`` on standard error and read one line of the answer.

    When the input ends without a line end (Ctrl-D, or end of input after typing), the
    prompt's line is ended on standard error, so that what follows starts on its own line.

    Args:
        question: The prompt, written as is (no line end is added).
        stdin: Where the answer is read from.

    Returns:
        The line read, with its line end if it had one; ``""`` at the end of input.
    """
    print(question, end="", file=sys.stderr, flush=True)
    answer = stdin.readline()
    if not answer.endswith("\n"):
        print(file=sys.stderr)
    return answer
```

- `capture.py`: `_ask_for_title(stdin)` is removed. `add` calls `ask("Title: ", stdin)`.
  Ctrl-D gives `""`. The line is ended, then `check_new_task` raises "A title is
  required.", reported as `tq: A title is required.` with status 1.
- `purge.py`, `_ask`: the table lines go to standard error (`print(line,
  file=sys.stderr)`). `answer = ask(format_purge_question(len(tasks)), stdin)`. When
  `answer.strip().lower() not in ("y", "yes")`, it raises `TqError(NOTHING_ERASED)`.
  The separate end-of-input branch goes: `ask` ends the line, and `""` is not yes.
- Ctrl-C at a prompt: `KeyboardInterrupt` reaches `main`, which prints one line end on
  standard error and returns 130. That is unchanged.

## D4. Checks before the title prompt (task-capture, B-99)

`add_command` with no title words checks, in this order, before `ask`:

1. the due text (`check_due_text`), as today;
2. the priority: `parse_priority(args.priority)` from `tq.domain.priority`, when
   `args.priority` is not `None`;
3. the data location: `check_data_location(settings)`, new in `service/opening.py`.

```python
def check_data_location(settings: Settings) -> None:
    """Refuse the data location that ``open_task_service`` would refuse, creating nothing.

    Lets ``add`` refuse a location before it asks for a title.

    Args:
        settings: The configured names of the data directory and the database file.

    Raises:
        DataDirectoryError: If the data location is, or leads to, a folder under ``/mnt``.
        DataFolderNotOpenedError: If this user may not open the data location.
    """
    database_location(Environment.of_this_process(), settings)
```

The title step moves into `_title(words: list[str], stdin: TextIO, settings: Settings,
args: argparse.Namespace, now: datetime) -> str`, which keeps `add_command` near 25 lines.

## D5. Watch reads the tasks before its start line (task-reminders, B-99)

In `run_watch`, the start-up open also reads the active tasks, so that a damaged database
is reported before the start line:

```python
service = open_task_service(settings)
try:
    service.list_tasks()  # reads the tasks, so damage is reported before the start line
finally:
    service.close()
print(format_watch_start(settings.watch_interval_seconds), file=sys.stderr)
```

## D6. One hint for several tasks (task-completion, task-purge, B-61 point 1)

In `render/hints.py`:

- `format_task_names(ids: Sequence[int]) -> str`: `#1`; `#1 and #2`; `#1, #2 and #3`.
- `format_task_in_bin(program: str, ids: Sequence[int]) -> str`:
  - one ID: `Task #1 is in the bin; restore it first with: tq restore 1` (unchanged);
  - more: `f"Tasks {format_task_names(ids)} are in the bin; restore them first with:
    {program} restore {' '.join(map(str, ids))}"`.

`format_task_not_in_bin` in `cli/purge.py` (ADR-25: one command's text) does the same:

- one ID: `Task #1 is not in the bin; remove it first with: tq rm 1`;
- more: `Tasks #2 and #1 are not in the bin; remove them first with: tq rm 2 1`.

The IDs come in the order the error carries them, which is the order given.

## D7. The example of a time is a whole command (task-capture, B-61 point 2)

In `render/hints.py`:

```python
def format_add_example(program: str, title_words: Sequence[str], due_words: Sequence[str]) -> str:
    """An ``add`` command that gives the due words a time: ``tq add review --due today 17:00``.

    The words are quoted for the shell where needed. Title words that start with a dash go
    after ``--``, where ``add`` reads them as title words.
    """
```

- The command is `[program, "add", *title_words, "--due", *due_words, "17:00"]` joined
  with `shlex.join`.
- When any title word starts with `-`, it is `[program, "add", "--due", *due_words,
  "17:00", "--", *title_words]`.
- With no title words it is `tq add --due today 17:00`.

`capture.py` raises `TqError(f"{error} {format_give_a_time(format_add_example(program,
words, args.due))}")`, where `words` are the title words from the command line (empty
when the title is asked for). The result is `tq: Today at 09:00 has already passed. Give a
time, for example: tq add review --due today 17:00.` `when`'s example is unchanged.

## D8. A date or time that does not exist (task-capture, B-61 point 4)

`parse_due` in `domain/due/__init__.py` raises
`DueTimeError(f"{shown!r} is not a real date and time. Use {ACCEPTED_FORMS_HELP}.")`.
`when` reports the same, since it uses the same parse.

## D9. Priority hints and reading `add`'s words (task-capture, task-priority, B-61 points 5 and 6, B-63 point 2)

- `_parse_add_arguments` and `_short_option_lookalike` move from `capture.py` to
  `capture_parsers.py`. The first becomes public as
  `read_add_arguments(argv: list[str], program: str) -> argparse.Namespace`, next to
  `read_when_words`.
- `_short_option_lookalike` skips the word after `-p` and the word after `--priority`;
  today it skips only after `-p`.
- New in `render/hints.py`: `format_priority_hint(program: str) -> str` gives
  `f"{program} add: for a priority, write -p high (with a space)."`
- `read_add_arguments`, in order:
  1. A lookalike gives `unrecognized arguments: <word>`, then the title hint line. When
     the word starts with `-p`, the priority hint line follows. That covers `-p3`,
     `-phigh`, `-p=high` and `-pp`, and also `-pizza`, which argparse would read as
     `-p izza`, so the hint is fair there too.
  2. A `-p` or `--priority` that is the last word, or is followed by a word that starts
     with `-` and is not a dash and a digit, gives
     `parser.error("argument -p/--priority: expected one argument\n" + priority hint)`.
  3. The unknown-extras path is unchanged.
- Before both pre-scans, a `-h` or `--help` among the words before `--` prints `add`'s help
  and exits with status 0 (program-help: every command accepts `--help` whatever its other
  requirements say), so `tq add call -p --help` shows the help instead of a usage error.
  (Added in VERIFY, from the code review.)

## D10. Leading zeros in a priority number (task-priority, the user's choice)

In `parse_priority`, the key is `text.strip().lower()`. When
`key.isdigit()`, the key becomes `key.lstrip("0")`. So `01` and `003` match, while `0` and
`00` become `""` and are refused with the message as today, which quotes the text as
typed. The docstring names leading zeros. (Corrected during VERIFY: an `isascii()` guard
was dropped, since it changed no result.)

## D11. `when`'s hint (due-preview, B-99)

`read_when_words`: an unknown option gives `parser.error(f"unrecognized arguments:
{' '.join(extras)}\n{format_when_hint(program)}")`. The new
`format_when_hint(program: str) -> str` in `render/hints.py` gives
`f"{program} when: give only the words of a due time, for example: {program} when tomorrow 9am."`
`tq when` with no words keeps its usage error (status 2).

## D12. The data location's wording (failure-reporting, B-61 point 7 and the "data folder" note)

`storage/paths.py`, `_checked_directory`:

- written under `/mnt`: `The data location {directory} is under /mnt, where Windows
  drives are mounted and SQLite file locking is unreliable. Set XDG_DATA_HOME to a folder
  on the Linux filesystem, such as ~/.local/share.`
- only its resolved path is under `/mnt`: `The data location {directory} leads to
  {resolved}, which is under /mnt, where Windows drives are mounted and SQLite file
  locking is unreliable. Set XDG_DATA_HOME to a folder on the Linux filesystem, such as
  ~/.local/share.`

The shared tail is one module constant, `_MOUNT_ADVICE`.

`storage/failures.py`:

- `Cannot create the data location {folder}: {reason}. Create it yourself or set
  XDG_DATA_HOME to a folder you own.`
- `Cannot open the data location {folder}: permission denied. Check that you may open
  that folder and read and write the files in it.`

## D13. One "in the past" sentence (B-63 point 1)

In `domain/due/resolve.py`:

```python
def _past_error(moment: datetime) -> DueTimeError:
    """The error for a due time that is not in the future, the year written with four digits."""
    shown = f"{moment.year:04d}-{moment:%m-%d %H:%M}"
    return DueTimeError(f"The due time {shown} is in the past or now. It must be in the future.")
```

- `require_future` raises `_past_error(due)`.
- `_at` raises `_past_error(datetime.combine(day, wanted))`.
- `DISPLAY_FORMAT` has no other use and is removed.
- `0999-01-01 09:00` is written so in both places (today `require_future` writes
  `999-01-01 09:00`).
- The "as typed" in reopen-and-purge's archived design is history and is left alone.

## D14. B-63's test-side points (tests only)

- `tests/unit/test_architecture_rules.py`, `OPTION`: the bare `--` alternative becomes
  `(?<![\w-])--(?![\w-])`, with samples `'--'` and `(--)` that the pattern finds.
- The same file's `run_probe`: on a crash it asserts the return code with the child's
  standard error in the message, before anything else.
- `tests/unit/test_qa_files.py`: `_status_problems` uses `_is_archived` instead of
  writing the archive match again.

## Package tree and layers

```
src/tq/
  cli/
    __init__.py        D2
    parsers.py         D1 (top-level and ID parsers)
    capture_parsers.py D1, D9, D11 (new)
    prompts.py         D3 (new)
    capture.py         D3, D4, D7, D9
    purge.py           D3, D6
    watch.py           D5
  render/              D1 (new package; was render.py)
    __init__.py, table.py, results.py, hints.py
  service/opening.py   D4
  storage/paths.py, failures.py      D12
  domain/priority.py                 D10
  domain/due/__init__.py, resolve.py D8, D13
```

The layers are unchanged. `render` imports only the standard library (`shlex` is new) and
the domain. `cli/prompts.py` reads standard input and writes standard error: that is `cli`'s
job. `service/opening.py` keeps being the one place that knows the real environment.
There is no new abstraction beyond `ask`, which has two uses.

## Test strategy

- **Behavior** (pytest-bdd, in process, injected clock), one Gherkin scenario per spec
  scenario, in these features and their steps:
  - `program_help.feature` (`steps_command_line.py`);
  - `task_capture.feature` (`steps_capture.py`);
  - `task_priority.feature` (`steps_priority.py`);
  - `task_completion.feature` (`steps_lifecycle.py`);
  - `task_purge.feature` (`steps_purge.py`);
  - `task_list.feature` (`steps_list.py`);
  - `task_reminders.feature` (`steps_reminders.py`);
  - `due_preview.feature` (`steps_due.py`);
  - `failure_reporting.feature` (`steps_failures.py`).

  The changed MODIFIED scenarios change their feature text to the new spec text.
- **Unit:**
  - `ask`;
  - the new `render/hints.py` builders;
  - `read_add_arguments`'s lookalike, missing-value and `--priority -hot` cases;
  - `read_when_words`'s hint;
  - `parse_priority`'s leading zeros;
  - `_past_error` through `parse_due` (`0999-01-01 09:00`);
  - the `/mnt` link and data-location texts;
  - `check_data_location`.
- **End to end:** none new. The streams of a real process are already checked by the
  existing e2e tests. Those that assert the prompt on standard output are updated
  (`test_add_e2e.py`).
- **Existing tests that assert the old wording or stream** are updated in the group that
  changes it, so that they fail before the code for the right reason.
- **Gates:** ruff and mypy strict, 100% branch coverage of `src/tq` and `scripts/`.

## Tests that pass on the current code

These pass before any code change, by design (named with `--passing` at red):

- **Boundary guards** (they pin behavior that holds already):
  - "Program help on standard output";
  - "Help for the list command";
  - "Help for the add command stores nothing";
  - "Mistyped command refused";
  - "Preview with no expression";
  - "Purge accepts yes with spaces around it";
  - "Bad due value reported before the title prompt";
  - "Zero priority refused".

  The MODIFIED requirements' unchanged scenarios already have their Gherkin scenarios
  and need no new test.
- **Group 1:** a move under green, except the import and allowance changes, which are red
  first.
- **Group 6:** B-63's test points. Their red is a mutation the Lead runs: the old `--`
  pattern on `'--'`; dropping the stderr from `run_probe`'s assertion; a wrong archive
  match in `_is_archived`.

## ADR candidates

None. The split keeps ADR-04's layers and ADR-25's homes for one command's texts. The
prompt stream is a product rule, kept in program-help.

## Review fixes (VERIFY, 2026-12-01)

The first review round (code, UX, architecture, prompt audit, QA R-31) found 23 minor
findings and no defect. Fixed in this change:

- task-capture's "The example of a time is a whole add command" now states the `--` form
  D7 already chose, with the scenario "Example of a time puts a dash title word after the
  separator" (code review F-03, UX F-01).
- D2's refusals quote the word as typed (`'{word}'`), not with Python's repr, like the
  title hint (UX F-02).
- D9's `--help` rule above (code review, seen in passing).
- Tests: the first word after `--version` is the one named; a data location that cannot
  be entered is refused before the title prompt; a fitness test that a command's `cli`
  module never imports another command's (architecture F-04, ADR-25).
- Docstrings of `cli/parsers.py` and `format_task_not_in_bin`; the `isascii()` guard in
  `parse_priority` goes (it changes no result); a plainer dash-digit check in
  `capture_parsers`; the README tree and "data location" lines; ADR-25's Consequences;
  `.claude/rules/architecture.md`'s marker list; RK-04's path.

## Estimate

- **Counts:**
  - 6 task groups: 5 for the software engineer, 1 of tests only;
  - 1 Lead group for the docs;
  - 7 test-engineer runs (group 4's tests are split by layer) and 5 software-engineer runs;
  - about 60 files: 17 source, about 32 tests, 11 docs, specs and records;
  - 9 delta specs, 27 new scenarios, about 12 new public functions.
- **Reviewers:** the code reviewer, the UX reviewer, QA, and the architect's review (a new
  package).
- **Size:** large (6 groups, 60 files).
- **Comparables:**
  - settle-add-and-due-behavior: large, 5 groups, 75 files, $33.92, 67 min;
  - reopen-and-purge: large, 5 groups, 63 files, $28.87, 65 min;
  - add-task-notifications: large, 3 groups, 52 files, $26.41, 78 min.

  This change has more groups, and more maker runs, than any of them.
- **Estimate: large, $30-52, 60-120 min from G1 to G2.** The plan row said $27-52 and
  40-85 min. The time rises for the seventh test-engineer run and the four reviewers.

## Risks

- **This change: a prompt moved to standard error breaks a user's script** that read the
  question from standard output. Likelihood low, impact low: the answers and the results
  are unchanged, and the README says where prompts go.
- **This change: the split misses an importer**, so a module fails at import. Likelihood
  low, impact medium. Mitigation: mypy strict and the full test run in the green gate.
- **RK-12 (open): no room in `render.py` and `parsers.py`.** It closes with D1. At CLOSE,
  its status becomes closed with the commit.
