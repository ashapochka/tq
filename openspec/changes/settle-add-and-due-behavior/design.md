# Design

## Interview

Asked at PROPOSE (L-26), 2026-11-27: one round triaging the whole-spec review, then two
rounds on B-21 and B-19.

| Question | Answer |
|---|---|
| Which review findings this change takes | The majors (F-01..F-04) and the add/due minors (F-07, F-09, F-10, F-14); the rest are backlog B-52..B-57 |
| F-05, split task-capture | Keep it in the backlog (it is B-01); not in this change |
| A due time in a daylight-saving gap | Shift forward, as today, and specify it |
| An unknown `TZ` | Warn on standard error, then go on in UTC |
| A repeated `-p` or `--due` | The last one wins, as today; specify it |
| `5 pm`, `5:30 pm` | Accept them; B-01 waits (its trigger is narrowed to the next due-form change) |
| Tabs and control characters in a title | Replace each with a space |
| `tq` alone, `--version` | `tq` alone prints the help on standard error (exit 2); `tq --version` prints `tq 0.1.0` |
| A title starting with a dash | Specify today's rule and add a hint about `--` to the usage error |
| D-04, the year 9999 | An honest message; the limit stays "before 31 Dec 9999" |

Assumptions (not asked: the code, ADR-16 or a sensible default answers them):
- For F-01, today's behavior is specified: `today` and a full date are refused, a weekday
  and a month-day roll forward. It follows the "earliest future occurrence" rules the spec
  already states for weekdays and month names. B-03 (`today 8am` after 08:00) is refused
  as past, like any explicit time.
- Input before the database: `add` checks title, priority and due value before opening
  the database. This is the order B-21's last observation asked to be stated, generalized
  from the due value to all three.
- F-09 is fixed by giving "Only options given" the error check. The two requirements stay;
  moving a scenario between requirements would mean removing and re-adding it under
  OpenSpec's MODIFIED rule, for no gain to a reader.
- Titles already stored with a tab are left as they are; the rule applies when a task is
  added.

## Spec review of the deltas (2026-11-27)

14 findings: 1 major, 13 minor.
- Fixed in the deltas: F-01 (D-10 scenarios for `done` and `rm`, and the leading-zero
  rule), F-02 (a waiting title line), F-03 (an offset rule whose output depends on the
  zone), F-04, F-06, F-07 (the edge at 31 Dec 00:00 and 30 Dec 23:59), F-08 (one
  confirmation with priority and due time), F-09 (an earlier value is not checked), F-10,
  F-11 (control characters defined), F-12 (any unknown `--` word).
- F-05: tasks.md 5.6, at archive.
- Backlog: F-14 (autumn overlap) is B-58.
- Dismissed: F-13. Both descriptions fit the one message ("is in the past or now. It must
  be in the future.").

## 1. Command-line hints move to `cli` (ADR-16 rules 1 and 2)

### `domain/errors.py`

- `TaskInBinError(ids)`: the message becomes `Task #<id> is in the bin.` per ID, joined by
  one space. `from tq import COMMAND_NAME` goes away.
- New `DefaultTimePassedError(DueTimeError)`:
  ```python
  class DefaultTimePassedError(DueTimeError):
      """A date-only due value names today, and the default time has already passed.

      Attributes:
          default_time: The time of day that was used, 09:00.
      """

      def __init__(self, default_time: time) -> None: ...
  ```
  Message: `Today at 09:00 has already passed.` (`f"Today at {default_time:%H:%M} has already passed."`).
- New `PartlyRecognizedDueError(UnrecognizedDueError)`:
  ```python
  class PartlyRecognizedDueError(UnrecognizedDueError):
      """The due text is not understood, but its first words are a valid due time.

      Attributes:
          understood: Those first words, as typed, joined by spaces.
      """

      def __init__(self, message: str, understood: str) -> None: ...
  ```
- New `DueTooFarError(DueTimeError)` (section 2).

### `domain/due/resolve.py` and `service/due_text.py`

- `_fixed` raises `DefaultTimePassedError(wanted)` instead of the sentence with
  `--due today 17:00`.
- `check_due_text` raises
  `PartlyRecognizedDueError(f"{error} Only {prefix!r} reads as a due time.", prefix)` from
  the original error. The title advice leaves the service.

### `render.py` (new pure functions; hint texts only)

```python
TITLE_FIRST_HINT = "If the rest is your title, put the title first, or write -- after the due time."


def format_give_a_time(example: str) -> str:
    """The hint after "Today at 09:00 has already passed.": ``Give a time, for example: <example>.``"""


def format_task_in_bin(ids: Sequence[int]) -> str:
    """The refusal of ``done`` for tasks in the bin, with the command that restores each."""
```

`format_task_in_bin([5])` returns the wording the specs already use:
`Task #5 is in the bin; restore it first with: tq restore 5`. Several IDs are joined by
`. `, as today.

### `cli`

- `add_command`:
  - `PartlyRecognizedDueError` is re-raised as `TqError(f"{error} {TITLE_FIRST_HINT}")`.
  - `DefaultTimePassedError` is re-raised as
    `TqError(f"{error} {format_give_a_time('--due today 17:00')}")`.
  - Both use `from error`. The text `add` prints is unchanged.
- `when_command`:
  - `DefaultTimePassedError` gets `format_give_a_time(f"{COMMAND_NAME} when today 17:00")`.
  - `PartlyRecognizedDueError` passes through as it is, without the title advice.
- `done_command`: `TaskInBinError` is re-raised as `TqError(format_task_in_bin(error.ids))`.

Resulting texts (all on standard error, exit 1):
- `tq add x --due today` at 10:00 (unchanged):
  `tq: Today at 09:00 has already passed. Give a time, for example: --due today 17:00.`
- `tq when today` at 10:00:
  `tq: Today at 09:00 has already passed. Give a time, for example: tq when today 17:00.`
- `tq when tomorrow 9am call`:
  `tq: Unrecognized due time 'tomorrow 9am call'. Use <ACCEPTED_FORMS_HELP>. Only 'tomorrow 9am' reads as a due time.`
- `tq add --due tomorrow 9am call dentist` (unchanged):
  `... Only 'tomorrow 9am' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.`

### Fitness test (`tests/unit/test_architecture_rules.py`)

A checker reads every module under `src/tq/domain`, `src/tq/service` and `src/tq/storage`
with `ast`. It looks at every string constant and f-string that is not a docstring, and
reports each one that:
1. has a `{COMMAND_NAME}` placeholder followed directly by a space and the name of a
   command (the keys of `tq.cli._COMMANDS`, read by the test); or
2. contains an option, i.e. matches `(?<![\w-])--[a-z]` or `(?<![\w-])-[a-z]\b`. Only the
   double-dash form is required if the single-letter form gives false hits; say which.

It is tried first on samples:
- today's `TaskInBinError` f-string (`f"{COMMAND_NAME} restore {task_id}"`);
- the `"Give a time, for example: --due today 17:00."` text;
- the storage message `f"... a newer version of {COMMAND_NAME} (schema ..."`, which must
  not be reported, because ADR-16 rule 1 lets a message name the program.

The real-code test then asserts an empty list. Imports of `COMMAND_NAME` stay allowed
(ADR-16 rule 1; trial audit H-02).

## 2. Due values

- **Spaced am/pm** (`domain/due/normalize.py`): `normalize` joins a clock word
  (`\d{1,2}` or `\d{1,2}:\d{2}`) and a following separate word `am` or `pm` into one word,
  so `5 pm` reads as `5pm` and `fri 5:30 pm` as `fri 5:30pm`. Docstrings of `normalize`
  and `times` say so. `ACCEPTED_FORMS_HELP` is unchanged.
- **D-04**: new class in `domain/errors.py`, with the other error classes (raised by
  `parse_due` in `domain/due/__init__.py`):
  ```python
  class DueTooFarError(DueTimeError):
      """The due time is on or after 31 Dec 9999 local time, or too far away to compute."""
  ```
  - `parse_due` raises it when the resolved local date is 9999-12-31 or later, and when
    computing the moment overflows. Python's date limits give `OverflowError`, or
    `ValueError` for a year past 9999.
  - A date that does not exist (`2026-02-30`, `2026-13-45 25:99`) still gets
    `'<text>' is not a real date and time.`
  - Message: `f"{shown!r} is too far in the future; {COMMAND_NAME} accepts due times before 31 Dec 9999."`
    The fitness rule allows it: `accepts` is not a command.
- **D-05** (`cli/parsers.py`): a word that starts with a dash followed by a digit is never
  an option, for `add` and `when`. So `--due -1h` and `when -1h` reach the due parser, and
  `-5 degrees` stays a title.
  - argparse already does this for words that are negative numbers (`-5`). The engineer
    extends it to `-1h` with the smallest readable means.
  - A pre-pass in `cli/parsers.py` is one option. Setting the parser's
    `_negative_number_matcher` to `^-\d` is another; it is private, so it needs a comment
    with the reason and a test that fails if Python drops it.
  - The software engineer picks one and says which.
- **Daylight-saving gap, F-01, B-03, F-07, a repeated `--due`**: today's behavior. These
  tests pass on the current code; they are made red by a mutation (section 5).

## 3. Titles and the command line

- **Control characters** (`domain/task.py`): `validate_title(raw)` first replaces each
  character whose `unicodedata.category` is `Cc` (exactly U+0000-U+001F and U+007F-U+009F,
  as the spec states: tab, newline, Ctrl-A, DEL and the rest) with one space, then trims, then refuses an empty result as today. The docstring says
  so.
- **Dash title hint** (`cli/capture.py`, `render.py`): `add` parses with
  `parse_known_intermixed_args`.
  - When the first unrecognized word starts with one dash (not two), the handler calls
    `parser.error(f"unrecognized arguments: {' '.join(extras)}\n{format_dash_title_hint(word)}")`.
    Any other unrecognized word gives argparse's usual error.
  - New in `render`:
    ```python
    def format_dash_title_hint(word: str) -> str:
        """``tq add: if '<word>' is part of the title, write -- before the title words.``"""
    ```
  - Full output of `tq add -x marks the spot` (standard error, exit 2):
    ```
    usage: tq add [-h] [--due WORD [WORD ...]] [-p LEVEL] [title ...]
    tq add: error: unrecognized arguments: -x
    tq add: if '-x' is part of the title, write -- before the title words.
    ```
- **D-06** (`cli/parsers.py`): every `ArgumentParser` gets `allow_abbrev=False`.
  `tq list --don` gives `tq list: error: unrecognized arguments: --don` (exit 2).
  `tq add report --pri high` gives `tq add: error: unrecognized arguments: --pri`
  (exit 2, no dash hint because it starts with two dashes; corrected during apply: with
  intermixed parsing `high` becomes a title word, code review F-09).
- **D-10**: an ID of any length that names no task is reported as
  `There is no task #<the digits without leading zeros>.`, among the others in the order
  given, exit 1, nothing changed. Today `parse_task_id`'s `int()` fails above Python's
  4300-digit limit, and argparse turns the failure into a usage error. The software
  engineer picks the mechanism. A process-wide change to Python's digit limit
  (`sys.set_int_max_str_digits`) would need a written reason and must work on
  Python 3.10.0, which lacks it.
- **`tq` alone** (`cli/__init__.py`): `_dispatch` prints `top.print_help(sys.stderr)` and
  returns `EXIT_USAGE` (2).
- **`--version`**: `top_parser()` gains
  `parser.add_argument("--version", action="version", version=f"{COMMAND_NAME} {installed_version()}", help="show the installed version and exit")`,
  so `tq --help` lists it.
  - `_dispatch` handles `argv[0] == "--version"` by printing `f"{COMMAND_NAME} {installed_version()}"` and returning 0.
  - New in `cli/parsers.py`:
    ```python
    def installed_version() -> str:
        """The version of the installed ``tq`` package, from its metadata (``importlib.metadata``)."""
    ```
  - Output: `tq 0.1.0`.

## 4. Failures

- **Input before the database** (`service/tasks.py`, `cli/capture.py`):
  ```python
  @dataclass(frozen=True)
  class NewTask:
      """A task checked and ready to store: clean title, due moment in UTC or None, priority."""

      title: str
      due: datetime | None
      priority: Priority


  def check_new_task(
      title: str, due_text: str | None, now: datetime, priority_text: str | None = None
  ) -> NewTask:
      """Check the title, priority and due text in that order; raise the first error."""
  ```
  - New `TaskService.store_new_task(self, new: NewTask, now: datetime) -> Task` stores a
    checked task.
  - `add_task` keeps its signature and becomes `check_new_task` then `store_new_task`, so
    existing callers are untouched. `NewTask` has its two uses there and in `add_command`.
  - `add_command` gets the title (prompting as today), calls `check_new_task`, and only then
    `open_task_service()` and `store_new_task`.
- **Unknown TZ**: new module `cli/time_zone.py` (presentation layer: it reads the
  environment and the system's zone files):
  ```python
  def unknown_time_zone(environ: Mapping[str, str]) -> str | None:
      """Return TZ's value when it names no time zone the system knows and no offset rule; else None."""
  ```
  - Not set or empty: `None`.
  - A leading `:` is dropped before the checks below.
  - An absolute path: known if the file exists.
  - Known if `zoneinfo.ZoneInfo(name)` loads; `ZoneInfoNotFoundError` and `ValueError`
    count as not loaded.
  - Known if it matches a POSIX rule with an offset:
    `^([A-Za-z]{3,}|<[A-Za-z0-9+-]+>)[+-]?\d{1,2}(:\d{2}){0,2}`, which covers `EST5EDT`,
    `UTC-3` and `<+03>-3`.
  - If `zoneinfo.available_timezones()` is empty, the system has no zone database to judge
    by: `None`. This is checked only on the failure path.
  - `cli.main` calls it first, with `os.environ`, and prints
    `render.format_unknown_time_zone(value)` to standard error:
    ```python
    def format_unknown_time_zone(value: str) -> str:
        """``tq: warning: TZ is '<value>', which is not a known time zone; times are read and shown in UTC.``"""
    ```
    The exit status is the command's own.
- **B-31**: `add` with a closed output is today's behavior. Its two scenarios pass on the
  current code and are made red by a mutation of `exits.finish`'s `BrokenPipeError`
  branch.

## 6. A closed item names its commits (L-30)

Corrected during apply: the rule below was first built with optional `commits` and 7- to
40-character hashes; "Corrected during apply", item 8, makes it required, with full
hashes, exempt sets, and phrases that exempt a closure without work.

The user set this rule during BUILD. It is in this change because its own CLOSE writes
the first `commits` lines, and the format tests would refuse them.

- `tests/unit/test_backlog.py`:
  - `commits` is a known field, allowed only on Done items;
  - its value is one or more hashes separated by `, `, each 7 to 40 lowercase hex
    characters, naming a commit (`git cat-file -e <hash>^{commit}`);
  - it is optional, because items closed before this change have none (the lifecycle
    requires it from now on).
- `tests/unit/test_qa_files.py`: `commits` is allowed only on a `fixed` or `verified`
  defect, with the same value rule.
- `tests/unit/test_arch_docs.py`: `commits` is allowed only on a register entry whose
  status is `closed`, with the same value rule.
- The hash check is a shared helper if the three tests can import one from
  `tests/support/`; otherwise each test has its own few lines.

## Corrected during apply (VERIFY findings)

Fixes made after the first round of reviews, 2026-11-27. The user decided one escalation
then (the dash words below).

1. **A past year-1 date is "in the past", not "too far"** (UX F-01, code review F-01,
   confirmed: `tq when 0001-01-01 00:30` said "too far in the future" in UTC and
   Europe/Berlin).
   - `_at` turns an `astimezone` failure into `OverflowError` only when
     `day.year == datetime.max.year`.
   - For a low year it raises the same `DueTimeError` that `require_future` raises for a
     past time, with the text as typed:
     `The due time 0001-01-01 00:30 is in the past or now. It must be in the future.`
     (`DISPLAY_FORMAT` writes year 1 as `1`, so build this one from the shown text).
   - Spec: "Reject a due time in the past".
2. **Words that start with a known short option are refused with the dash hint** (code
   review F-03; the user chose "refuse, with the hint").
   - Today argparse reads `-pizza` as `-p izza`, `-plow` as `-p low`, and `-hot` as `-h`.
   - `add` now refuses, before the database, any word before `--` that starts with one
     dash, is longer than two characters, and is not a dash-digit word.
   - The value right after a separate `-p` is not such a word.
   - The refusal is the same usage error and hint as `-x`:
     `tq add: if '-pizza' is part of the title, write -- before the title words.`, exit 2.
   - `-p high`, `--priority high` and `--priority=high` keep working; `-phigh` is refused
     (only the single-dash attached form).
   - Spec: "Titles that start with a dash" (unchanged; the code now meets it).
3. **No version lookup on ordinary commands** (architecture F-01, code review F-02).
   - `_dispatch` builds `top_parser()` only for no arguments, `-h`/`--help` and an unknown
     command.
   - `--version` is registered with `action="store_true"` and its help text, so building
     the parser reads no metadata.
   - `import importlib.metadata` moves inside `installed_version()`, with a comment.
   - New `render.format_version(version: str) -> str` returns `f"{COMMAND_NAME} {version}"`,
     the one place the line is built.
   - Fitness test in `tests/unit/test_architecture_rules.py`: `tq list` run in a
     subprocess with a throwaway data directory does not import `importlib.metadata` (QS-06,
     RK-01).
4. **The fitness checker finds a bare `--` and a literal command** (architecture F-03,
   code review F-05).
   - It also reports `(?<![\w-])--(?=\s|$|[.,])`, and the program name written literally
     before a command name.
   - New samples: the old title-first sentence, and `"... restore it first with: tq restore 3"`.
5. **`domain/digits.py` gets unit tests** (code review F-04; the mutation `str(rest)` for
   the zero padding survived all 2412 tests).
   - Round trips for `0`, `000`, 1000 and 1001 digits, `10**1000`, `10**1000 + 1`, and `"1" + "0" * 2500`.
   - One CLI case, `tq done 1` followed by 4400 zeros.
6. **`parse_due` builds its error only when it raises** (code review F-06): a small
   `_too_far(shown: str) -> DueTooFarError`.
7. **`"​"` written as an escape** in `tests/unit/domain/test_title_control_characters.py`
   (code review F-08).
8. **`commits` becomes required, as full hashes** (prompt audit F-01, F-02, F-05).
   - `tests/support/commit_hashes.py`: a hash is exactly 40 lowercase hex characters.
   - `test_backlog.py`: a Done item needs `commits` unless its ID is in a frozen exempt set
     (every Done item in `BACKLOG.md` now, which have none) or it is `closed: dropped:`.
     A dropped item may have the line.
   - `test_qa_files.py`: a `fixed` or `verified` defect needs `commits` once its `fixed-in`
     change is archived, unless its ID is in a frozen exempt set (the fixed or verified
     defects of changes already archived). Today's D-04, D-05, D-06 and D-10 name an
     unarchived change, so they pass until CLOSE adds their line.
   - `test_arch_docs.py`: a `closed` entry needs `commits`, unless its mitigation says it was
     closed without a commit of work (the text `without a commit`). No entry is closed
     today, so there is no exempt set.
   - Each rule gets a sample it must reject and one it must accept.
   - Second round (prompt-audit rerun F-01, F-03): a dropped backlog item needs `commits`
     too, unless its reason says `no work in this repository`; the dropped items closed
     before the rule (B-05, B-10, B-34, B-44) join the exempt set; the register's error names
     its phrase: `a closed entry needs 'commits', or 'without a commit' in its mitigation (L-30)`.

## Package tree and layers

```
src/tq/
  render.py            + TITLE_FIRST_HINT, format_give_a_time, format_task_in_bin,
                         format_dash_title_hint, format_unknown_time_zone
  cli/__init__.py      bare tq prints help; --version; the TZ warning first
  cli/parsers.py       allow_abbrev=False; dash-digit words; --version; installed_version
  cli/capture.py       hints for add and when; check before open; dash-title hint
  cli/changes.py       done adds the restore hint
  cli/time_zone.py     NEW: unknown_time_zone (presentation: reads the environment)
  service/due_text.py  raises PartlyRecognizedDueError
  service/tasks.py     NewTask, check_new_task, TaskService.store_new_task
  domain/errors.py     TaskInBinError without the hint; DefaultTimePassedError,
                       PartlyRecognizedDueError, DueTooFarError; no COMMAND_NAME import
  domain/task.py       validate_title replaces control characters
  domain/due/          normalize joins spaced am/pm; parse_due raises DueTooFarError;
                       resolve raises DefaultTimePassedError
  domain/task_ids.py   long IDs (D-10), if the mechanism lives here
```

Dependency rules are unchanged (ADR-04): `cli` imports `render`, `service` and `domain`;
`render` imports `domain`. `cli/time_zone.py` imports only the standard library. Each
module stays under 200 lines; `cli/capture.py` grows the most, and the engineer may move
the hint wrapping into a helper in the same module.

## Test strategy

- **Behavior (Gherkin)**: one scenario per spec scenario, same names. That is new and
  changed scenarios in `task_capture.feature` (or `task_capture_flexible_due.feature`
  where the requirement already lives), `due_preview.feature`, `failure_reporting.feature`,
  `task_priority.feature`, `task_list.feature`, `task_removal.feature`, and the new
  `program_help.feature` with `test_program_help.py`. Each run is in-process through
  `cli.main` with a pinned clock and `TZ`.
- **Unit**:
  - errors: the new classes, their attributes, the messages without hints;
  - render: the hint and warning texts;
  - normalize: spaced am/pm, and that `dec 5 pm` is not read as a time;
  - `parse_due`: the 9999 limit, overflow vs not-a-real-date;
  - `validate_title`: control characters;
  - `unknown_time_zone`: unset, empty, a known zone, `:Europe/Berlin`, an absolute path,
    `EST5EDT`, `UTC-3`, `<+03>-3`, `Nowhere/Land`, and no zone database (monkeypatched);
  - `check_new_task`: order and result;
  - parsers: `allow_abbrev`, dash-digit words;
  - D-10 with a 4400-digit ID;
  - the fitness test with its samples.
- **End-to-end** (installed command in a subprocess):
  - `tq --version`;
  - `tq` alone;
  - the TZ warning with a real `TZ=Nowhere/Land`, because the C library's fallback is what
    is being specified;
  - `add` with a closed pipe, both cases;
  - D-10 through the real argument path.
- **Coverage**: 100% branch coverage of `src/` and `scripts/` (ADR-18), unchanged.
- **Tools**: ruff check and format with `--no-cache` (CLAUDE.md), mypy strict on `src/` and
  `scripts/`, the traceability check, and `openspec validate --all --strict`, all through
  `scripts/run_gates.py`.

## 5. Tests that pass on the current code

These specify today's behavior. Each is red under a mutation the Lead runs at BUILD step 2
(`mutation-spot-check`):

| Scenario(s) | Mutation |
|---|---|
| Due time in the daylight-saving gap | `_at` returns `datetime.combine(day, wanted, tzinfo=local_now.tzinfo)` (fixed offset) |
| Today's weekday / month and day without a time after the default time | `_next_weekday` returns `moment` without the week roll; `_next_month_and_day` starts at `local_now.year` with no `> local_now` filter |
| Today's full date without a time after the default time; Today with a time already passed | drop the `time_was_defaulted` branch / `require_future` in `_fixed` |
| Dotted date, Month-first dashed date (message) | change the ambiguity message's `YYYY-MM-DD` |
| Second due option wins; Second priority option wins | `action="append"` reading the first value |
| Whitespace-only title argument | prompt when the joined words are blank |
| Title given as separate words; Task without a due time; Confirmation uses local time | change `format_confirmation`'s separator |
| Soonest due time first…; Priority outranks due time; Listing twice | invert the due-time key / print a column differently |
| The three restore scenarios with 08:00 | none needed: their GIVEN changed, not the code; they must pass |
| Reader of add output goes away; Reader goes away before the title is asked for | `finish` returns 0 on `BrokenPipeError` |
| Time zone written as an offset rule is not warned about | a guard, red once the warning exists if the regex is dropped |
| Title starting with a negative number; …after the separator | a guard against the D-05 change |
| Confirmation with a priority and a due time | swap the priority and due parts in `format_confirmation` |
| Unreadable first due option is not checked; Invalid first priority option is not checked | `action="append"` checking every value |
| Unknown long option refused by add | a guard against the dash-title hint (two dashes get no hint) |
| Day before the limit accepted (23:59 on 30 Dec) | move the limit to `>= date(9999, 12, 30)` |
| An ID with leading zeros is named without them | format the ID from the text as typed |

## ADR candidates

None new. At archive the Lead amends ADR-16's Consequences:
- the fitness test checks raised strings for commands and options, not `COMMAND_NAME`
  imports (trial audit H-02);
- rules 1 and 2 were applied by `settle-add-and-due-behavior`.

`.claude/rules/dates.md` loses "the existing due hints move there in the change that
settles B-21".

## Estimate

Counts:
- 4 task groups, with 6 maker runs: 2 test-engineer runs (groups 1+2, 3+4) and 4
  software-engineer runs;
- about 36 files: about 14 source, 16 tests, 6 docs and records;
- about 50 scenarios added or changed, out of 86 in the deltas (the rest are copied
  unchanged into MODIFIED blocks);
- 11 new public names;
- reviewers: code, UX (user-visible text changes), QA; architecture only if the candidates
  script prints a trigger; no prompt audit (no agent, skill or team files);
- no decision draft (an amendment only);
- no risk rated high.

Size: **large** (4 groups and more than 20 files).

Comparable changes:
- fix-database-errors: 5 groups, 42 files, $24.84;
- speed-up-change-turnaround: 5 groups, 39 files, $19.52;
- add-team-lifecycle: 4 groups, 30 files, $16.17.

Range: **$16-27**. That is their range, widened by about $2 for the UX reviewer, which none
of them ran. The Lead's session also carries the whole-spec review and this proposal; G2
reports that.

Time: only two past changes record minutes (21 and 27, both smaller), so there are fewer
than three comparables. The range is widened: **60-120 min** from G1 to G2.

## Risks

| Risk | Likelihood / impact | Mitigation |
|---|---|---|
| RK-03 (register): the unknown-TZ check warns about a valid `TZ` | low / medium | reduce: accept zone names, `:` and absolute paths, and POSIX offset rules; stay silent without a zone database; unit tests per form |
| This change: large (4 groups, 6 maker runs), so a late group finds that an earlier group's design is wrong | medium / medium | reduce: groups ordered so hints (1) precede the due and `add` changes that use them; the gate command after every group |
| This change: the D-05 fix relies on argparse internals | low / medium | reduce: a test that fails if the mechanism stops working; the engineer names the choice |
