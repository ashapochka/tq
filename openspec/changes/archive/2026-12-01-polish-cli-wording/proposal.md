# Proposal

## Why

`tq`'s command line has collected small rough edges that the reviews and QA runs since
2026-11-27 deferred until the wording could change in one place. That wording lives in
`render.py` (198 of 200 lines) and `cli/parsers.py` (196), which have no room left (RK-12).

- **B-93**: split `render.py` and `cli/parsers.py` by job first, changing no text (ADR-16
  rule 5).
- **B-61**: wording deferred by the UX reviews and QA:
  - with several IDs, the bin hints are glued together (`... tq restore 1. Task #2 ...`);
  - `add`'s "give a time" example is an option fragment;
  - `tq --versoin` is called an "unknown command";
  - `tq --version x` prints the version anyway;
  - `13 pm` gets no accepted forms;
  - `-phigh` and a bare `-p` get no priority hint;
  - the `/mnt` refusal through a symbolic link names only the link;
  - "data folder" appears where the specs say "data location";
  - the prompts go to standard output, so `tq purge 1 > out.txt` hides the question;
  - Ctrl-D and Ctrl-C at `add`'s `Title:` prompt are not specified, and neither is what an
    interrupt prints.
- **B-63**: five minor points from a code review:
  - the "in the past" sentence is built twice, with two date forms;
  - a skip in the dash-word check that no test pins;
  - three test-side points.
- **B-86**: `tq --help`, `--help` on every command, a mistyped command, and a bare
  `tq when` have no specified behavior. task-reminders claims a per-command `--help` that
  task-list and task-capture contradict (spec review F-01, major).
- **B-99**: points from QA:
  - `-p 01` is undecided;
  - a weekday together with a date is not in the README;
  - `tq when -p high` gets no hint;
  - under `/mnt`, `add` asks for the title before it refuses;
  - a watch on a damaged database prints its start line first;
  - purge's answer with spaces around it is undecided;
  - Ctrl-D after a partial answer leaves the error on the prompt's line.

## What Changes

- **The split (B-93), a move with no text changed.** `render.py` becomes a package
  `render/` with three modules:
  - `table.py`: the task table and the time format;
  - `results.py`: the one-line result of each command;
  - `hints.py`: hints, warnings and refusal texts.

  `cli/parsers.py` keeps the top-level and ID parsers. `add`'s and `when`'s parsers and
  readers move to `cli/capture_parsers.py`.
- **Help and the top-level command line (B-86, B-61):**
  - `tq --help` prints on standard output and exits with status 0;
  - every command accepts `--help` (`-h`), prints its help on standard output and exits
    with status 0. This is stated once, in program-help, and task-list, task-capture and
    task-reminders refer to it;
  - a mistyped command keeps `tq: unknown command 'lsit'. Try 'tq --help'.` (status 2);
  - a word starting with a dash in the command's place gets `tq: unknown option '-V'. Try
    'tq --help'.`;
  - any word after `--version` is a usage error naming it (the user's choice);
  - `tq when` with no words stays a usage error with status 2;
  - `tq when -p high` gets a second line `tq when: give only the words of a due time, for
    example: tq when tomorrow 9am.`
- **Prompts on standard error (the user's choice).** The prompts are `add`'s `Title: `
  and purge's task list with its question. Standard output keeps only the results. When
  the input ends without a line end (Ctrl-D after typing), the prompt's line is ended
  first, so the error starts on its own line.
- **Ctrl-D and Ctrl-C at the title prompt.**
  - Ctrl-D: `tq: A title is required.` with status 1, and nothing stored.
  - Ctrl-C: status 130, nothing stored, and only a line end on standard error. That is
    today's interrupt output, now specified for every command but `watch` (the user's
    choice).
- **Before the title prompt**, `add` with no title words checks the priority and the data
  location, so a `-p` mistake or a refused location is reported before the user types a
  title.
- **Watch** checks that it can read the tasks before it prints its start line, so a
  damaged database gives only the damaged-database line.
- **Wording:**
  - one hint names every task in the bin: `tq: Tasks #1 and #2 are in the bin; restore
    them first with: tq restore 1 2`. The same goes for purge's `remove them first with:
    tq rm 1 2`;
  - `add`'s example is a whole command built from what the user typed: `Give a time, for
    example: tq add review --due today 17:00.`;
  - a date or time that does not exist (`13 pm`, `0 am`, `2026-02-30`) lists the accepted
    forms;
  - an attached priority (`-phigh`, `-p=high`, `-p3`, `-pp`) and a `-p` or `--priority`
    with no value end with `tq add: for a priority, write -p high (with a space).`;
  - the `/mnt` refusal names both paths when a link leads there;
  - "data folder" and "data directory" become "data location" in the three messages that
    name it.
- **`-p 01` is read as `1`** (the user's choice): a priority number may have leading
  zeros; `0` and `00` stay refused.
- **Purge's answer** may have spaces around it (` yes ` erases).
- **B-63's code points:**
  - one `_past_error` builds the "in the past" sentence and writes the year with four
    digits (`0999-01-01 09:00`);
  - `add`'s argument reading moves next to `when`'s as `read_add_arguments`;
  - the word after `--priority` is skipped like the word after `-p`, and a test pins it.
- **B-63's test points:**
  - the fitness checker's bare `--` pattern;
  - `run_probe`'s lost standard error;
  - the duplicated archive match in `test_qa_files.py`.
- **README**: a weekday together with a date is refused; the prompts' stream; the package
  tree.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `program-help`: `tq --help`, per-command `--help`, an unknown command or option, words
  after `--version`, the prompts' stream, and what an interrupt prints.
- `task-capture`: the title prompt's Ctrl-D; checks before the prompt; `add` written in
  full besides `--help`; the priority hint after an attached priority; the give-a-time
  example; a date or time that does not exist.
- `task-priority`: leading zeros; a `-p` with no value.
- `task-completion`: one bin hint for several tasks.
- `task-purge`: the list and question on standard error; spaces around the answer; one
  not-in-bin hint for several tasks.
- `task-list`: `list` accepts `--help` besides its views.
- `task-reminders`: watch's `--help` refers to program-help; a damaged database is
  reported before the start line.
- `due-preview`: `tq when` with no words; the hint after an option given to `when`.
- `failure-reporting`: the data-location wording; the `/mnt` link naming both paths; the
  refusal before the title prompt; a closed output pipe no longer stops `add`'s title
  prompt or `purge`'s question, since both are on standard error (the user's choice in
  BUILD, 2026-12-01).

## Impact

- Backlog: completes B-93, B-61, B-63, B-86 and B-99.
- Decisions: no new ADR. The split keeps ADR-04's layers: `render` stays one layer, now a
  package whose `__init__.py` is a marker, as the other layer packages' are. ADR-16 rule
  5 holds: group 1 moves code and changes no text. ADR-25 holds: `add`'s and `when`'s
  parsers stay in `cli`. RK-12 (no room in `render.py` and `parsers.py`) closes with
  the split.
- Code:
  - `render/` (new package);
  - `cli/__init__.py`, `parsers.py`, `capture_parsers.py` (new), `capture.py`,
    `prompts.py` (new), `changes.py`, `listing.py`, `purge.py`, `watch.py`;
  - `service/opening.py`;
  - `storage/paths.py`, `failures.py`;
  - `domain/priority.py`, `domain/due/__init__.py`, `domain/due/resolve.py`.
- Tests:
  - the features and steps of the nine modified capabilities;
  - unit tests for the render modules, the parsers, the priority, the due errors and the
    storage messages;
  - test imports moved to the new modules;
  - the architecture tests' render allowance and marker check;
  - B-63's three test points.
- Docs: `README.md` (tree, prompts, the weekday-with-date line), `qa/areas.json` (the
  render package), the profile's user-visible text paths, the risk register (RK-12
  closed).
- Data: none.

## Assumptions

- The interrupt output, a single line end on standard error, is today's behavior, kept by
  the user's choice and now specified.
- `--help` written after other words of a command (`tq list --done --help`) also shows
  that command's help. That is argparse's behavior and is not specified further.
- The give-a-time example uses 17:00 as today, also when 17:00 has passed. Changing the
  example time is outside this change.
- The interrupt rule does not cover `watch`, whose Ctrl-C is its normal stop (status 0,
  task-reminders).
