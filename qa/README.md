# QA

How `tq` is tested as a user would use it: the installed command, in a throwaway
sandbox, from outside. The QA engineer (`.claude/agents/qa-engineer.md`, run with
`/qa`) keeps this folder up to date; you can also run the scenarios yourself.

```
uv run python scripts/qa_run.py --all                 # every scenario
uv run python scripts/qa_run.py --since HEAD~1        # what covers files changed since a commit
uv run python scripts/qa_run.py --ids QA-001,QA-007   # chosen scenarios
uv run python scripts/qa_run.py --explore qa/scratch/try.md   # try commands, no checks
uv run python scripts/qa_run.py --list                # every scenario with its file, nothing run
uv run python scripts/qa_run.py --check-defects       # fail on an open, undeferred crash defect
```

Every scenario runs in a new temporary data directory with its own `HOME` and `TZ`;
your real tasks are never touched.

## Files

| File | What it holds |
|---|---|
| `scenarios/*.md` | executable transcripts (format below) |
| `charters.md` | exploration missions and the corner-case classes to sweep |
| `areas.json` | which source paths and spec capabilities belong to which areas (scenario tags) |
| `DEFECTS.md` | every defect, from discovery to verified fix |
| `LOG.md` | one entry per run |
| `scratch/` | throwaway trials (not committed) |

## Scenario format

```
## QA-012 Title of the scenario [tag, tag]
- origin: where it came from (a change, a defect, a session)
@db v2                         starting database: v1, v2, new, corrupt, empty, newer, directory, damaged, tasks N
@readonly                      no write permission on the data directory
@data-under-mnt                the data location is under /mnt (not with @db, @readonly, @noenter or @data-link-to-mnt)
@data-link-to-mnt              the data location is a symbolic link to a path under /mnt (not with @db, @readonly or @noenter)
@noenter                       the data folder has no search permission
@fake-powershell               a fake powershell.exe first on PATH that succeeds (`@fake-powershell fail`: fails)
@env TZ=Asia/Tokyo             an environment variable (not PATH, HOME, XDG_*, UV_*, PYTHON*)
@known D-03                    expected to fail until that defect is fixed
@stdin buy milk                input for the next command (escapes below)
@parallel 4                    run the next 4 commands at the same time (only exit status is checked)
@stdout-closed                 run the next command with its output already closed, as in `tq list | head -0`
@lock 6                        hold a write lock on the task database for 6 seconds, from the next command's start
@keep-wal                      leave the next command's writes in the write-ahead log, as a crash would
@signal INT 0.5                send the next command INT (or TERM, HUP, KILL) 0.5 seconds after it starts
@tty                           the next command's standard input is a terminal; @stdin text is typed into it
$ tq add buy milk              a command: it must be tq, and it runs without a shell
added #1  buy milk             expected standard output, one line each
! tq: some error               expected standard error ("!" and a space)
[exit 1]                       expected exit status (default 0; `[exit any]` accepts any status)
```

What the directives mean in detail:

- `@db`: `empty` is a zero-byte file, `newer` a database a far later `tq` made (version
  1000, no tables), `directory` a directory where the database file should be, `damaged` a
  database `tq` made whose tasks table has a damaged page, and `tasks N` (N of 1 or more) a
  database `tq` made holding active tasks #1 to #N titled `task 1` to `task N` (1000 tasks
  take well under a second).
- `@data-under-mnt`: the data location is a path directly under `/mnt` that does not exist
  (`/mnt/tq-qa-<name>`). The scenario fails if `tq` creates it. The runner never deletes
  anything there.
- `@data-link-to-mnt`: the data location is a symbolic link in the sandbox to
  `/mnt/tq-qa-<name>`, which does not exist; the scenario fails if `tq` creates it.
- `@noenter`: the data folder exists (with any `@db`) and has mode `0o600`, so it cannot be
  entered; the runner restores it before cleaning up.
- `@fake-powershell`: the commands find a fake `powershell.exe` first on `PATH`. It reads
  its input and exits 0; with `fail` it prints `fake powershell failed` and exits 1. The
  real one is never reached.
- `@env`: a line before the first command applies to every command (and to the `@db` kinds
  that run `tq`: `new`, `tasks N` and `damaged`). A line after a command applies from the
  next command on, and a later line for the same name replaces the earlier one from there.
  So a time zone can change partway through a scenario.
- `@stdin`: the value is trimmed, then `\n` is a new line, `\t` a tab, `\\` a backslash
  and `\xHH` the character with hexadecimal code HH (`\x07`, or `\x20` for a space, which
  is how a whitespace-only line is written). Any other backslash is an error. A final new
  line is added.
- `@lock N` (seconds, above 0): the lock is taken just before the next command starts and
  released N seconds later, even while that command is still waiting for it, so a lock
  shorter than `tq`'s busy timeout is waited out. The command after the locked one starts
  only once the lock is released.
- `@lock` and `@keep-wal` need a task database: start with `@db`, or a command that
  creates one. `@keep-wal` also needs it in write-ahead-log mode (`@db v1`, `v2` or `new`,
  or one a `tq` command made); on any other file, `@db empty` included, the scenario fails
  at that line.
- `@signal NAME N`: sent only if the command is still running. A command ended by a signal
  has exit status 128 plus the signal's number, as in a shell (INT 130, TERM 143, KILL
  137). Timing depends on the machine, so expect `[exit any]` and check the result with a
  later command.
- `@lock`, `@keep-wal` and `@signal` cannot apply to a command run with `@parallel`.
- `@tty`: the next command's standard input is a terminal (standard output and error are
  still captured), so `tq` asks its questions; `@stdin` text (with its final new line) is
  typed into it. The input does not end on its own: Ctrl-D, written `\x04`, ends it only at
  the start of a line, as in `@stdin y\n\x04`; after other text on the line it does not. A
  command that reads past the typed text waits until the runner's 60-second timeout. Not
  with `@parallel` or `@stdout-closed`.
- An empty standard-error line is written `!`, `! <BLANK>` or `! ` (the last with a
  trailing space, which editors tend to remove).

In a command, `<RANGE:1-5>` stands for `1 2 3 4 5` and `<DIGITS:4>` for `1000` (a 1 and
then zeros, n digits in all). An empty output line is written `<BLANK>` (blank lines in the file are ignored). In expected
text, `<TIME>` matches a displayed date and time such as `Wed 25 Nov 09:00`,
`<ANY>` matches any text, `<version>` is the version that `src/tq/config.toml` names, and a
line `...` matches any number of lines. Nothing printed
means nothing expected: an unlisted line on standard output or error is a failure.

Results: PASS, FAIL, KNOWN (fails, as its `@known` defect says it should) and FIXED?
(a known scenario passes: remove `@known` and mark the defect fixed). Exit status 1 for FAIL
or FIXED?.

## Run log

`LOG.md` has one entry per QA run, newest last, headed
`## R-nn YYYY-MM-DD | trigger: <what changed> | commit: <short sha or working-tree>`,
then what ran, the results and what was added. `tests/unit/test_qa_files.py` checks the
heading.

## Defects

`DEFECTS.md` has one block per defect:

```
### D-01 Short title
- severity: crash | wrong | rough
- status: open | fixed | verified | wontfix
- found: <commit> or pre-existing
- repro: tq done 99999999999999999999
- expected: what should happen
- actual: what happens
- scenario: QA-031
- fixed-in: <change name>              (fixed or verified; archived, or in progress)
- commits: <hash>[, <hash>]            (fixed or verified: the full 40-character hashes of the commits with the fix, added at the change's CLOSE; required once that change is archived)
- fixing: <change name>                (an open defect being fixed in a change in progress; replaced by fixed-in once fixed)
- deferred: B-18                       (an open defect knowingly postponed, or a fixed one whose change is archived and which QA has not verified: an open backlog item that names this defect)
- reason: why                          (wontfix)
```

`crash` is a traceback, data loss or corruption; `wrong` is a wrong result or a misleading
message; `rough` is cosmetic or ergonomic. IDs are never reused. An open or wontfix defect's
scenario carries `@known D-nn`; once fixed, the tag is removed. A fix starts with a failing
automated test in the project's test layers; QA verifies it on the installed command.
An open `crash` defect that is not deferred blocks archive (`--check-defects`).

Every outstanding defect names where its work is (B-36): an open one has `deferred` or
`fixing` (not both), and a fixed one whose change is archived has `deferred` while it
waits for QA. The QA engineer logs a new defect with neither; the Lead adds one when it
triages QA's report. When QA verifies a fix, it sets `verified` and removes the
`deferred` line; the Lead then closes that backlog item, or drops the defect from it, when
it reads QA's report. `tests/unit/test_qa_files.py` checks these fields, and
that the backlog item each `deferred` names mentions the defect.

## What the QA engineer does and does not do

Does: learn behavior from the README and specs, run scenarios and exploration through
`qa_run.py`, add scenarios for new features, log defects with an exact repro, write a run
entry, report. Does not: read `src/`, run `tq` any other way, fix defects, or write
outside `qa/`.
