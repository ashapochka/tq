# tq

A minimalist command-line task tracker. Tasks are stored in a SQLite database
under `~/.local/share/tq/` (or `$XDG_DATA_HOME/tq/` when that is an absolute path; an
empty or relative `XDG_DATA_HOME` is ignored).
Keep that location on the Linux filesystem, not under `/mnt` (where WSL mounts Windows
drives, such as `/mnt/c`), directly or through a symbolic link: the Windows mounts have
weaker file locking and `tq` refuses to use them. `tq` needs Python 3.13 or newer.

Install with [uv](https://docs.astral.sh/uv/), from GitHub:

```
uv tool install git+https://github.com/ashapochka/tq
```

or from a checkout with `uv tool install .`. `tq --version` then prints the installed
version; run the same install command with `--reinstall` to update.

The version, the names and a few tuning values (the default due time, the wait for a
busy database, the most task IDs one command takes, how often `tq watch` checks, the
shorter wait of its check for a busy database, how long `--toast` waits for a
notification, and the trace's variable, file name and frame count) come from a configuration file that
is installed with `tq` (`src/tq/config.toml` in this repository) and read at every
start. `<version>` below stands for the version it names.

## Usage

```
tq add write report                      # no quotes needed around the title
tq add call dentist --due +2h            # due in two hours
tq add stand-up --due tomorrow 9am       # words after --due need no quotes either
tq add review --due fri 5pm              # the next Friday, 17:00
tq add taxes --due dec 15 10:00          # a date by month name
tq add call dentist -p high              # a high priority task
tq add -p h call dentist --due +2h       # -p may come before or between the title words
tq add --due friday 5pm -- call dentist  # due words first: end them with --
tq add                                   # asks "Title:" and reads the line as typed
tq when fri 5pm                          # shows how a due time is read; adds nothing
tq list                                  # shows the active tasks, most urgent first
tq 3 5                                   # shows tasks 3 and 5, whatever their state
tq 3 --due fri 17:00                     # gives task 3 a new due time
tq 3 5 --due none                        # removes the due time of tasks 3 and 5
tq dup 3 --due mon 9am                   # adds a copy of task 3, due on Monday
tq done 3                                # marks task 3 done; it leaves the list
tq undo 3                                # puts done task 3 back on the list
tq rm 2 4                                # moves tasks 2 and 4 to the bin; nothing is erased
tq restore 2                             # takes task 2 out of the bin
tq purge 4                               # erases task 4 from the bin for good, after asking
tq list --done                           # the done tasks, latest first
tq list --bin                            # the tasks in the bin, latest first
tq watch                                 # reminds you of each task when it comes due, until Ctrl-C
tq watch --once                          # one quick check, for your shell prompt
tq watch --toast                         # also shows a Windows notification (WSL)
tq --version                             # the installed version: "tq <version>"
tq                                       # with no command: the list of commands
tq --help                                # the same list; tq add --help and the like for one command
```

Options are written in full: `--pri` or `--don` is refused, not taken as an
abbreviation. When an option is given twice (`-p high -p low`), the last one
counts and the earlier one is not checked. A mistyped command or option is refused
with exit status 2 (`tq: unknown command 'lsit'. Try 'tq --help'.`), and so is a word
after `--version`.

**Output and prompts.** Results go to standard output; errors, warnings and the
questions `tq` asks (the `Title:` prompt, and purge's list and question) go to standard
error, so `tq add > out.txt` still shows the prompt and `out.txt` holds only the
`added` line. When the title is piped in (`echo call mom | tq add`), the `Title:` line is
ended after the answer is read, so a message that follows starts on its own line.
Ctrl-C stops any command (but `watch`, see below) with status 130, printing only a line
end; at the `Title:` prompt nothing is stored.

**Title.** All words that are not options are joined with single spaces. The
shell still interprets some characters before `tq` sees them (`' " ; & | ( ) * ? < > $ #`
and, in an interactive bash, `!`), so a title that contains them needs quotes,
or use plain `tq add` and type the title at the prompt. A title word that looks
like a negative number works as it is (`tq add -5 degrees outside`); a title with
any other word that starts with a dash (`-x`, `-pizza`) goes after `--`
(`tq add -- buy -pizza tonight`), and the error says so if you forget. A priority is
written with a space: `-p high`, not `-phigh`; the error says that too. Tabs, line breaks and other control characters
in a title become spaces. A title that is empty or only spaces is refused.

**Due time (`--due`).** Say it the way you would say it; case, extra spaces and
the word `at` do not matter. `--due` reads **all the words after it, up to the
next option**, so no quotes are needed. This means the title goes first
(`tq add call dentist --due tomorrow 9am`); to put the due words first, end
them with `--` (`tq add --due tomorrow 9am -- call dentist`). If you forget,
the error says which words were understood as the due time.

| You write | Meaning |
|---|---|
| `tomorrow`, `today`, `fri`, `friday` | that day; a weekday means the next such day (today if the time is still ahead) |
| `nov 25`, `25 nov`, `nov 25 2027` | that date; without a year, the next time it comes round |
| `2026-11-25`, `2026/11/25`, `2026.11.25`, `2027.1.31` | that date, year first; leading zeros are optional in the month and the day |
| `9am`, `5:30pm`, `5 pm`, `17:30`, `9:30`, `noon`, `midnight` | that time of day (`12am` is midnight, `12pm` is noon) |
| a date and a time together | `tomorrow 9am`, `fri 17:30`, `dec 15 10:00`, `fri@5pm`, `2026-11-25 09:00`, `2026-11-25T09:00` |
| `+30m`, `+2h`, `+1d`, `+1w`, `+1h30m`, `in 2 hours` | that long from now (days and weeks keep the clock time across daylight-saving changes) |
| a time alone, such as `17:30` | the next time the clock shows it: today if still ahead, otherwise tomorrow |

- A date with **no time** gets **09:00**. If that is already past today,
  `--due today` and a full date such as `2026-11-24` are refused with an example
  command that gives a time (`tq add review --due today 17:00`), while a weekday
  (`mon`) moves to next week and a month and day (`nov 24`) to the next time it comes
  round (`feb 29` to the next leap year).
- A weekday together with a date (`tuesday 2027-01-01`) is refused: give one or the
  other.
- A date or time that is not on the calendar or the clock (`2026-02-30`, `13 pm`,
  `25:00`) is refused, with the forms that are accepted.
- A time that is **not in the future** is refused, `today 8am` after 08:00 included.
- A time that the clocks skip when daylight-saving time starts (02:30 on that
  night in much of Europe) moves forward by the length of the jump; the
  confirmation shows the time used.
- Due times must be before **31 Dec 9999**.
- **Numeric dates that do not start with a four-digit year are refused, not guessed:**
  `3/4`, `25/11`, `03.04.2026`, `11-25` and `26-11-25` are all refused, even where only one
  order makes sense. Write the date as `YYYY-MM-DD` or with a month name, for example
  `jan 31`.
- A year-first date with a **trailing dot**, **spaces after its dots**, **mixed
  separators** or a **three-digit month or day** (`2026.11.25.`, `2026. 11. 25`,
  `2026.11-25`, `2026-011-25`) is refused. Write `2026.11.25`.
- A **bare hour** such as `9` is not a time. Write `9am` or `9:00`.
- A **minute** always takes two digits: `9:5` is refused. Write `9:05`.
- Only English day and month names are understood.

`tq when` takes the same words and prints how they would be read, without
adding anything, so you can check before you rely on it:

```
$ tq when fri 5pm
Fri 27 Nov 17:00
```

The confirmation after `add` shows the same form, so a wrong reading is
visible at once: `added #3  review  (due Fri 27 Nov 17:00)`. The year appears
only when it is not the current year.

**Time zone.** Times are read and shown in your local time zone, the one the `TZ`
variable names (or the system's). If `TZ` names a zone that does not exist, such
as a typo, `tq` prints one `tq: warning: ...` line, then goes on in UTC.

**Order of errors.** `add` checks the title, priority and due time before it
opens the task database, so a mistake you typed is reported even when the
database cannot be used. Plain `tq add` checks the priority, the due time and
the data location before it asks for the title, so you do not type a title for nothing.

**Listing (`tq list`).** One line per active task: `#id`, priority, due time, title.

```
$ tq list
#1  high  Wed 25 Nov 09:00            call dentist
#3  -     Tue 24 Nov 09:00 (overdue)  review taxes
#2  -     -                           buy milk
```

- The order is most urgent first: **priority** (high, medium, low), then the
  **soonest due time** (tasks with no due time last), then the lowest ID.
- Medium priority and a missing due time are shown as `-`. Due times are in your
  local time zone, written as in the `add` confirmation. A task whose due time is
  now or earlier gets `(overdue)` after it.
- With no active task it prints `No tasks.`. `list` changes nothing. It accepts
  only `--done` or `--bin`, one at a time.

**Finishing and removing (`done`, `undo`, `rm`, `restore`).** Each takes one or more task
IDs, written `3` or `#3` (the second needs quotes in most shells, because `#`
starts a comment), at most 1000 at once; an ID given twice counts once. A command
that names an unknown ID changes nothing and says which one; repeating a command is
harmless and says so.

- `tq done 1 3` marks tasks done. They leave `tq list` and are kept, with the
  time they were finished: `tq list --done` shows them, latest first, with that
  time in place of the due time.
- `tq undo 3` puts a task marked done by mistake back on the list, with its own
  priority and due time; marking it done again records the new time. A task that
  is not done gets `#3 is not done`, and a task in the bin must be restored first.
- `tq rm 2` moves a task to the **bin**. It asks nothing, because nothing is
  erased: the answer says how to take it back (`restore with: tq restore 2`), and
  `tq list --bin` shows what is there, latest first, with the time it was removed
  (and `(done)` for a task that was also done). Only `purge` erases.
- `tq restore 2` takes a task out of the bin. It does not change whether the task
  was done: a task that was done stays done (`tq undo` takes back `done`).
- A task in the bin cannot be marked done until it is restored.

**Showing, rescheduling and copying (`tq <ID>`, `dup`).** A command that starts with
task IDs, written as for `done`, works on those tasks, at most 1000 at once.

- `tq 3 5` shows the tasks one line each, in the order given, in the layout of
  `tq list`. It shows any task: one that is done or in the bin gets `(done)`,
  `(in the bin)` or `(done, in the bin)` after its due time (`#4  -  - (done)  water
  plants`). It changes nothing.
- `tq 3 5 --due fri 17:00` gives the tasks a new due time, all or nothing, and prints
  `rescheduled #3  call dentist  (due Fri 4 Dec 17:00)` once for each task. The words after
  `--due` are read as `add` reads them and refused the same way; `--due none` removes the
  due time (`(no due time)`). Priority and title stay as they were. Only active tasks
  can be rescheduled: a done task is refused with `put it back on the list first with:
  tq undo 3`, and one in the bin with `restore it first with: tq restore 3`. `watch`
  reminds a rescheduled task again at its new time.
- `tq dup 3` adds a copy of task 3, with its title and priority, as a new active task
  with a new ID, and confirms as `add` does (`added #7  water plants`). It copies a task
  in any state; the copy has the due time `--due` gives (`tq dup 3 --due sat 10am`), or
  none.
- A command name after the IDs is refused with a hint: `tq 3 done` ends with `tq: to run
  done on these tasks, write: tq done 3` (also for `undo`, `rm`, `restore`, `purge`, and
  `dup` after one ID).
- Showing tasks, and purge's list and question, do not wait while another program is
  writing, just as `tq list` does not; erasing after a `y` still waits, as every change
  does, and says the database is busy if the other program keeps it.

**Erasing for good (`purge`).** `tq purge 4 5` erases tasks that are in the bin;
`tq purge --all` empties the whole bin. It first lists the tasks in the line format of
`tq list --bin`, in the order given (for `--all`, the order `tq list --bin` shows), and
asks `Erase 2 tasks for good? [y/N]`, both on standard error: only
`y` or `yes`, in any letter case and with spaces around it allowed, erases, and any other answer, an empty line or Ctrl-D
prints `Nothing erased.` and exits with status 1. `--yes` (`-y`) erases without asking,
for scripts. Without `--yes`, purge asks only at a terminal: with input from a pipe it
refuses and erases nothing. A task that is not in the bin is refused (`remove it first
with: tq rm 3`), and then nothing is erased. `tq purge --all` with an empty bin prints
`Nothing in the bin.`; it erases only the tasks it listed, not one removed while it asks.
At most 1000 IDs can be typed at once, as for the other commands. An erased task cannot
be restored, and its number is never given to a new task. The file is not scrubbed: an
erased title can stay readable in `tq.db` until SQLite reuses the space.

**Reminders (`watch`).** `tq watch` runs in a spare tab or pane until Ctrl-C. It checks
when it starts and then every 30 seconds, and prints one line for each task whose due
time has come: `due #3  call mom  [high]  (Tue 24 Nov 17:00)`. Each task is reminded
once for each due time it is given, whichever `watch` reminds it: after `tq 3 --due …`
it is reminded again at the new time. Every task already past due and never reminded is
reminded at the next check, earliest first: the first `watch` after you upgrade can print
all your overdue tasks at once. Done tasks, tasks in the bin and
tasks with no due time are never reminded, and `undo` or `restore` does not remind a task
again. The reminders go to standard output and the start line to standard error, so
`tq watch >> reminders.log` keeps only the reminders. While another program is writing to
the database, a check is skipped silently and the next one catches up.

`tq watch --once` makes one check and exits, quickly enough to run at every shell prompt.
It prints nothing when nothing is due, waits at most a fraction of a second for a busy
database, and never creates or upgrades the database (any other command does that): after
you upgrade `tq`, run any command once, such as `tq list`, and restart a running `tq watch`. To
have reminders appear above your prompt, add these lines to your shell's start-up file;
they keep the exit status your prompt shows:

```bash
# ~/.bashrc
__tq_remind() { local last=$?; tq watch --once; return $last; }
PROMPT_COMMAND="__tq_remind${PROMPT_COMMAND:+; $PROMPT_COMMAND}"
```

```zsh
# ~/.zshrc
__tq_remind() { local last=$?; tq watch --once; return $last; }
precmd_functions+=(__tq_remind)
```

`--toast` (with `watch` or `watch --once`) also shows one Windows notification for each
check that reminds a task, titled `tq: 2 tasks due` with one `#<id>  <title>` line per
task. It stays on screen until you dismiss it. It needs WSL with Windows interop
(`powershell.exe` on your `PATH`); if it cannot be shown, `watch` says why once and keeps
printing the reminders. In the prompt hook, `--toast` holds the prompt while the
notification is shown, about half a second and at most 10 seconds, and only when a task
comes due; it reports a failure at each such prompt, since every prompt is a new run.

**Priority (`-p` / `--priority`).** One value: `high`, `medium` or `low`, or the
first letter (`h`, `m`, `l`), or a number (`1`, `2`, `3`, where 1 is the most
urgent; leading zeros count, so `01` is `1`), in any letter case. The default is medium. The confirmation shows the
priority only when it is not medium: `added #4  call dentist  [high]`.

Priority is not written inline in the title (such as `!!` or `#1`) because an
interactive shell would act on those characters first: `!` triggers history
expansion and `#` starts a comment, so `tq` would never see them. Counted
flags such as `-pp` are not supported either.

**Data.** Tasks are kept in `tq.db` inside the data location. The database
carries a schema version; an older database is upgraded in place the first time
the new `tq` opens it (version 2 added the priority column, and earlier tasks
become medium priority; version 3 added the done and removed times, and earlier
tasks stay active). A database made by a newer `tq` is refused, never modified; the
line names the file. An empty `tq.db` is used as a new database. `tq list` does not
wait while another program writes to the database: it shows the tasks as last saved.

When the database cannot be used, every command stops with one `tq: ` line that names
the file or folder and says what to do. A damaged database (`database disk image is
malformed`) is left as it is. SQLite's `.recover` command may save its tasks: with the
`sqlite3` shell installed (`sudo apt install sqlite3`), run `sqlite3 tq.db .recover |
sqlite3 recovered.db` in the data location (a message about `sqlite_sequence` does no harm),
then move `tq.db`, and any `tq.db-wal` and `tq.db-shm` next to it, aside and rename
`recovered.db` to `tq.db`. Otherwise restore the damaged file from a backup, or move it
aside (with those two files) and `tq` starts a new one. A folder in place of `tq.db`, or a
data location you may not open, is named as such; if that folder's own permissions look
right, check the folders above it (such as `~/.local/share`).

**Configuration file.** If the configuration file installed with `tq` is missing or
damaged, every command stops with one line such as `tq: cannot use the configuration file
…/config.toml: it does not exist. Reinstall tq.` and exit status 1. Reinstall with the
command you installed with, plus `--reinstall`: from GitHub,

```
uv tool install --reinstall git+https://github.com/ashapochka/tq
```

or `uv tool install --reinstall .` from a checkout.

**Tracing for troubleshooting (`TQ_TRACE`).** Set `TQ_TRACE=1` and every command appends
one line to `~/.local/state/tq/trace.jsonl` (or `$XDG_STATE_HOME/tq/trace.jsonl` when that
is an absolute path), so you, or an AI agent helping you, can see afterwards what a command
did without running it again. Unlike git's `GIT_TRACE=1`, `TQ_TRACE=1` writes only to that
file, never to the screen. Set `TQ_TRACE` to an absolute file path to write there instead
(its folder must exist). Unset, empty or `0` writes nothing; any other value, such as `true`
or a relative path, writes nothing and says so in one line on standard error. The trace
never changes a command's output or exit status: when the file cannot be written, `tq`
prints one line such as `tq: warning: cannot write the trace file '/x/t.jsonl': no such file
or directory; the command itself is not affected.` after the command's output and goes on. A
trace file that `tq` creates is readable by you only; a file you name that already exists
keeps its permissions.

Each line is one JSON object, for example:

```
{"v":1,"ts":"2026-12-14T10:15:30.123Z","run":"3f9a1c0d7b2e","tq":"<version>","event":"exit","data":"/home/you/.local/share/tq","cmd":"done","options":[],"ids":[99],"words":0,"exit":1,"error":{"kind":"UnknownTaskError","message":"There is no task #99."}}
```

It holds the time (UTC; when the command started, and for `tq watch` when that step
happened: its start, a failed check, or when it stopped), an id shared by the lines of one
run, the data location used, the command, its option names, its task IDs, how many other
words it had, the exit status, and for a failure the error's kind, the message you saw and,
for a crash, where in `tq` it happened. A usage error (exit status 2) is recorded as
`{"kind":"usage"}` without its message. The command is `id` for `tq <ID> …`, `unknown` for a
word that is not a command, and empty for a bare `tq`. It never holds a title, an option's value or a
word typed in place of a command. A message can quote what you typed, though, so read a
trace before you share it. `tq watch` adds a line when it starts (not with `--once`) and one for each check
that failed (a busy database, a notification that could not be shown). A command that is
killed leaves no line. The file is never trimmed; delete it when you no longer need it.

## Development

The project uses [uv](https://docs.astral.sh/uv/). Every check below is a hard
gate: all of them must pass before a change is considered done.

| What | Command |
|---|---|
| Install dependencies | `uv sync` |
| Lint | `uv run ruff check --no-cache` |
| Formatting | `uv run ruff format --check --no-cache` |
| Types (strict, `src/` and `scripts/`) | `uv run mypy` |
| Secret scan (gitleaks over the files a commit could carry) | `uv run python scripts/secret_scan.py` |
| All tests, with coverage (fails under 100% of `src/` and `scripts/`) | `uv run pytest --cov --numprocesses=auto --dist=loadfile` |
| One layer of tests | `uv run pytest -m unit`, `-m behavior` or `-m e2e` |
| Spec-to-test traceability | `uv run python scripts/check_traceability.py` |
| Spec validation (strict) | `openspec validate --all --strict` |
| Install the command on your PATH | `uv tool install .` |

`uv run python scripts/run_gates.py` runs every gate at once and prints one line per gate
(status, time, summary); it exits 0 only when all of them pass. With `--changed`, pytest
runs only the test sets your uncommitted changes select (product, tooling or records, plus
the shared tests), after a `Test sets:` line that names them; a change outside those areas
(such as `pyproject.toml` or `tests/support/`) selects them all, and the line says `all`. A
plain run is the full gate.

The agent team's analytics (cost, work, estimates, and where the time goes) are an
executable Jupyter notebook, `notebooks/team-analytics.ipynb`, committed with its charts;
`notebooks/README.md` says how to open and refresh it.

Conventions for contributors and for Claude Code are in `CLAUDE.md` and
`.claude/rules/`; this README stays the single copy of the package tree. `STRUCTURE.md`
maps the rest of the repository.

Tests lie at `tests/<area>/<layer>/`: the area is `product` (the `tq` package), `tooling`
(the scripts), `records` (the project's documents) or `shared` (tests that read more than
one of these, or the whole repository). They come in three layers, chosen by folder:

- `tests/<area>/unit/` (marker `unit`): one piece in isolation.
- `tests/product/features/` (marker `behavior`): Gherkin scenarios, one per scenario in
  the OpenSpec specs, run in-process with a controlled clock.
- `tests/product/e2e/` (marker `e2e`): the installed `tq` command run as a real
  subprocess. These tests need `uv tool install` to work, so they run slower.

Work is specified with [OpenSpec](https://github.com/Fission-AI/OpenSpec) under
`openspec/`. The scenarios in a spec are the contract: each has a Gherkin
scenario of the same name, and the traceability check fails if one is missing.
Tests are written, and seen failing, before the code that makes them pass.

## Architecture

The code is split by concern into four layers. Dependencies point inward only:
`cli` -> `render`, `service`, `domain`; `service` -> `storage`, `domain`;
`storage` -> `domain`.

```
src/tq/
  __init__.py          the package docstring; names and values come from config.toml (ADR-22)
  config.toml          the version, the names and the tuning values, read at every start
  cli/                 PRESENTATION: arguments, the "Title:" prompt, printing, exit codes
    __init__.py          run(), main(), the table of commands and dispatch to their handlers
    command_parser.py    CommandParser: the parser every command is built with; its usage errors escape typed words and add a hint line
    command_summary.py   summarize_command(): the command's words reduced to what a trace may keep: its name, option names, task IDs and a count (ADR-48)
    parsers.py           the top-level parser and those of list, done, undo, rm, restore, dup and the task ID form; the rule that reads -1h as a value
    capture_parsers.py   the parsers of add and when: the words of a title and of a due time, split at "--"
    prompts.py           ask(): a question on standard error and one line of the answer
    exits.py             the exit codes; finish(): flushes output; a closed output pipe ends silently with status 141
    trace_output.py      print_trace_warning(), trace_start(), trace_failed_check(), trace_stop(): the trace calls main and watch share (ADR-48)
    capture.py           add and when: the "Title:" prompt, storing a task, previewing a due time
    listing.py           list: the active tasks, the done tasks or the bin
    changes.py           done, undo, rm and restore: one all-or-nothing step, one line per task
    schedule.py          the task ID form (show, reschedule with --due) and dup: one line per task
    purge.py             purge: its parser, the question, its texts and the command
    watch.py             watch: its parser, its texts and the loop that reminds of due tasks (--once, --toast)
  render/              PRESENTATION helpers: pure text builders (ADR-16); no printing
    __init__.py          package marker and the layer's docstring; re-exports nothing
    table.py             the task table, the task ID form's lines (format_task_lines) and format_due, and the empty-list lines
    results.py           the one-line results: format_confirmation, format_done, format_undone, format_removed, format_restored, format_rescheduled
    hints.py             the command-line hints, the version line and the time-zone and configuration warnings
  service/             APPLICATION: the sequence of steps for each user action
    __init__.py          package marker and the layer's docstring; re-exports nothing
    tasks.py             TaskService: one method per user action
    state_changes.py     StateChangeService, reached as TaskService.changes: done, undo, rm and restore, all or none
    new_task.py          NewTask, check_new_task(): the checks of a new task before it is stored
    due_text.py          check_due_text(), check_due_or_none(): reads --due text, explaining a likely slip
    opening.py           open_task_service(): the service on the user's real database
    reminders.py         claim_reminders(), show_desktop_notification(): what tq watch reminds, and how; on_busy hears of a busy check (the trace)
    settings.py          load_settings(): the configuration file, read once at every start
    time_zone.py         unknown_time_zone(), judge_time_zone(): a TZ value that names no known zone
    tracing.py           Tracer: the opt-in trace of one process; loads the line's formatter only when tracing is on (ADR-48)
  domain/              DOMAIN: rules that stay true whatever the storage or screen
    __init__.py          package marker
    settings.py          Settings: the configuration's values (frozen), passed down from cli.run
    task.py              Task (frozen value object: is_overdue(), is_done, is_removed, is_active),
                         Outcome, and validate_title()
    task_ids.py          parse_task_id(), looks_like_task_id(): "3" or "#3" to a number
    digits.py            int_from_digits(), digits_of(): numbers of any length to and from digits
    quoting.py           quoted(), escaped(): a typed value for a message, control characters escaped, in single quotes or without
    views.py             View (active, done, bin) and select(): which tasks a view shows
    state_rules.py       check_none_in_bin(), check_all_in_bin(), check_none_done(): which state changes the tasks allow (B-49)
    priority.py          Priority (high=1, medium=2, low=3) and parse_priority()
    ordering.py          sort_by_urgency(), sort_by_completion(), sort_by_removal(): list orders
    due/                 parse_due(): pure function from text and "now" to a UTC moment
      __init__.py          parse_due(), longest_valid_prefix(), the accepted-forms help text
      normalize.py         lowercase, spaces, "@", the filler word "at"
      offsets.py           +30m, +1h30m, +1w, in 2 hours
      dates.py             today/tomorrow, weekdays, month names, year-first dates, refusal of other numeric dates
      times.py             17:30, 9:30, 9am, 5:30pm, noon, midnight
      resolve.py           combines date and time against "now"; the 09:00 default; "must be in the future"
      plain_words.py       has_plain_word(): whether the words left after a due time hold a plain word (B-211)
    errors.py            TqError and the input and task errors (storage errors live in storage, ADR-16)
    trace.py             trace_line(): a trace line from the command's summary and outcome, never its free text (ADR-48)
    command_summary.py   CommandSummary: what a trace keeps of a command line: its name, option names, task IDs and a count of its other words
  storage/             PERSISTENCE: everything that touches the disk
    __init__.py          package marker
    paths.py             data_folder() (the unchecked path, for the trace), data_directory(), database_path(), database_location(); refuses /mnt and anything inside it, and a folder that cannot be opened
    environment.py       Environment: the TZ, XDG_DATA_HOME, XDG_STATE_HOME, home and PATH values of the process, and a variable named by a setting
    trace_file.py        trace_target(), append_line(), new_run_id(): where the trace goes and its owner-only appends (ADR-48)
    zone_database.py     ZoneDatabase: whether the system has time zones and knows a name
    configuration.py     ConfigurationFile: reads and checks config.toml into Settings
    failures.py          storage failures as TqError: not writable, not creatable, not opened, a folder, not a database, damaged, busy
    connection.py        open_connection(), open_existing_connection(): full synchronization; enable_write_ahead_log(): the switch, retried while locked; transaction(): all or nothing; read_transaction(): one snapshot without the write lock
    schema.py            schema version (read without a lock), table creation, migrations, refusing a newer database
    epoch.py             to_epoch(), from_epoch(): moments to and from the stored whole seconds
    rows.py              task_from_row(), load_tasks(): reading tasks, refusing unknown IDs (in chunks)
    transitions.py       complete(), undo_done(), remove(), restore(): changing the state of tasks, all or none
    rescheduling.py      reschedule(): a new due time, or none, for active tasks, all or none; clears the reminded mark
    erasure.py           bin_tasks(), purge(): erasing tasks from the bin for good, the only module that deletes rows (ADR-24)
    task_store.py        TaskStore: owns the SQLite connection; add(), all_tasks(), find(), close(), and .changes
    task_changes.py      TaskChanges: complete(), undo_done(), remove(), restore(), reschedule(), bin_tasks(), purge() on the store's connection
    reminders.py         claim_due_tasks(): marks the due tasks not yet reminded; reads before it locks, creates nothing (ADR-14); clear_reminded()
    desktop.py           WindowsToast: a Windows notification through powershell.exe; the only module that starts a program (ADR-14)
```

Dependency rules (checked by `tests/shared/unit/test_architecture.py`):

- `domain` uses the standard library only and does no I/O: no `print`,
  `input`, `sys`, `os` or `sqlite3`.
- `storage` imports `domain` and may use `sqlite3`, `os` and `pathlib`. It
  never imports `service` or `cli`.
- `service` imports `domain` and `storage`. It does not import `cli`,
  `argparse` or `sys`.
- `render` is pure text formatting for the screen: it imports `domain` and the
  standard library only, returns strings, and never prints or reads input.
- `cli` is the only place that reads arguments or stdin, prints, or exits. It
  imports `service`, `render` and `domain` (the error classes, the values it
  passes on such as `View` and `Outcome`, and the accepted-forms help text), never `sqlite3` or `tq.storage`.

Where state lives: objects hold state (`TaskStore` owns the connection and
lends it to its `changes`,
`TaskService` holds its store, `Task` is a frozen value). Transformations are
plain functions (`parse_due`, `validate_title`).

Design guardrails (no premature abstraction, size limits, docstring format) are
in `.claude/rules/architecture.md`.

## License

MIT, see [LICENSE](LICENSE).
