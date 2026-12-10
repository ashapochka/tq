# QA

How `tq` is tested as a user would use it: the installed command, in a throwaway
sandbox, from outside. The QA engineer (`.claude/agents/qa-engineer.md`, run with
`/qa`) keeps this folder up to date; you can also run the scenarios yourself.

```
uv run python scripts/qa_run.py --all                 # every scenario, the slow set included
uv run python scripts/qa_run.py --pack                # every scenario but the slow set, which runs if the changes since HEAD select it
uv run python scripts/qa_run.py --slow                # only the slow set: the scenarios that wait on the real clock
uv run python scripts/qa_run.py --since HEAD~1        # what covers files changed since a commit
uv run python scripts/qa_run.py --ids QA-001,QA-007   # chosen scenarios
uv run python scripts/qa_run.py --explore qa/scratch/try.md   # try commands, no checks
uv run python scripts/qa_run.py --list                # every scenario with its file, nothing run
uv run python scripts/qa_run.py --check-defects       # fail on an open, undeferred crash defect
uv run python scripts/qa_run.py --log-heading NAME    # append the next run-log heading (qa-start does this)
uv run python scripts/qa_run.py --check-log           # check the run log's headings
```

Every scenario runs in a new temporary data directory with its own `HOME` and `TZ`;
your real tasks are never touched.

## Files

| File | What it holds |
|---|---|
| `scenarios/*.md` | executable transcripts (format below) |
| `charters.md` | exploration missions and the corner-case classes to sweep |
| `areas.json` | which source paths and spec capabilities belong to which areas (scenario tags), and which areas form the slow set |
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
@env TZ=Asia/Tokyo             an environment variable (not PATH, HOME, XDG_*, UV_*, PYTHON*, QA_*)
@known D-03                    expected to fail until that defect is fixed
@stdin buy milk                input for the next command (escapes below)
@parallel 4                    run the next 4 commands at the same time (only exit status is checked)
@stdout-closed                 run the next command with its output already closed, as in `tq list | head -0`
@lock 3                        hold a write lock on the task database for 3 seconds, from the next command's start
@keep-wal                      leave the next command's writes in the write-ahead log, as a crash would
@signal INT 0.5                send the next command INT (or TERM, HUP, KILL) 0.5 seconds after it starts
@tty                           the next command's standard input is a terminal; @stdin text is typed into it
@advance 62                    move the clock 62 seconds ahead for every later command (whole seconds)
@clock 2026-11-24 09:00        set the clock to that time for every later command (the @env TZ in force, else UTC; HH:MM or HH:MM:SS)
$ tq add buy milk              a command: it must be tq, and it runs without a shell
added #1  buy milk             expected standard output, one line each
! tq: some error               expected standard error ("!" and a space)
~ tq: 1 task due               expected notification line the fake powershell.exe received (needs @fake-powershell)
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
  its input, records the notification it was asked to show, and exits 0; with `fail` it
  records it too, then prints `fake powershell failed` and exits 1. The real one is never
  reached.
- `~` lines (only with `@fake-powershell`): after a command, the notifications the fake was
  asked to show while it ran: the title, then each text line; a lone `~` is an empty line. A
  command with no `~` line expects no notification. A `~` line cannot follow a command run
  with `@parallel`: a group's notifications are dropped, not checked.
- `@advance N` (whole seconds, above 0): the runner's own install of `tq` reads a clock that
  many seconds ahead from the next command on; several add up, and `@advance` never moves
  the clock back. `@db` setup runs on the real time. Only the wall clock moves: `@lock`, `@signal` and
  `tq`'s busy timeout still take real seconds (ADR-28). With `--tq` no clock is installed.
- `@clock YYYY-MM-DD HH:MM` (or `HH:MM:SS`): the runner's own install of `tq` reads exactly
  that time from the next command on (ADR-43). The time is read in the `@env TZ` in force at
  that line, else UTC, so `tq` shows the time written; a later `@env TZ` changes how it is
  shown, not the moment. Each command after it starts at that moment, and the clock then runs
  at the real rate inside the command; real time between commands does not count, so only
  `@advance` moves the clock on (it adds to the pinned time). A later `@clock` sets the clock
  outright, back as well as forward. A date or time that does not exist, a moment before
  1970-01-01 00:00 UTC, an unknown zone, and a time a daylight-saving change skips or repeats
  are refused before anything runs. `@db`
  setup still runs on the real time: make tasks dated against the pinned time with commands
  after the `@clock`. A slow scenario may not use `@clock` either. With `--tq` no clock is
  installed.
- The slow set: a scenario tagged with an area listed under `slow` in `areas.json` (today
  `real-clock`) waits on the real clock, because its point is the real clock (QA-127, the
  watch loop; QA-153, overdue marking). It runs with `--all`, `--slow`, by ID, or when a
  changed source file selects its area (never a spec alone); `--since` and `--pack` say when
  they leave it out. A slow scenario may not use `@advance` or `@clock`, and a scenario
  outside it may not hold `@lock` above 10 seconds: use `@advance` to let time pass. The
  runner refuses both before it runs anything.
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
  only once the lock is released. The runner's own install of `tq` waits 2 seconds for a
  write lock, not the shipped 5 (its copy of the configuration file sets
  `busy_timeout_seconds = 2`; an end-to-end test checks the shipped wait; ADR-32), so a
  lock of 3 seconds outlasts it and a scenario saves the rest. With `--tq` the command's
  own busy timeout applies, so the scenarios that expect the busy line (QA-083, QA-135 to
  QA-137, QA-204) fail against a `tq` that waits 3 seconds or more, and the scenarios that
  show a command does not wait (QA-134, QA-149, QA-150, QA-152, QA-204, QA-205) cannot
  catch a wait there: a command that waited would get the lock after 3 seconds.
- `@lock` and `@keep-wal` need a task database: start with `@db`, or a command that
  creates one. `@keep-wal` also needs it in write-ahead-log mode (`@db v1`, `v2` or `new`,
  or one a `tq` command made); on any other file, `@db empty` included, the scenario fails
  at that line.
- `@signal NAME N`: sent only if the command is still running. A command ended by a signal
  has exit status 128 plus the signal's number, as in a shell (INT 130, TERM 143, KILL
  137). Timing depends on the machine, so expect `[exit any]` and check the result with a
  later command.
- `@lock`, `@keep-wal` and `@signal` cannot apply to a command run with `@parallel`, and a
  `~` line cannot follow one.
- `@tty`: the next command's standard input is a terminal (standard output and error are
  still captured), so `tq` asks its questions; `@stdin` text (with its final new line) is
  typed into it. The input does not end on its own: Ctrl-D, written `\x04`, ends it only at
  the start of a line, as in `@stdin y\n\x04`; after other text on the line it does not. A
  command that reads past the typed text waits until the runner's 60-second timeout. Not
  with `@parallel` or `@stdout-closed`.
- An empty standard-error line is written `!`, `! <BLANK>` or `! ` (the last with a
  trailing space, which editors tend to remove).

In a command, `<RANGE:1-5>` stands for `1 2 3 4 5` and `<DIGITS:4>` for `1000` (a 1 and
then zeros, n digits in all); in expected text, `<DIGITS:4>` matches those same digits. An empty output line is written `<BLANK>` (blank lines in the file are ignored). In expected
text, `<TIME>` matches a displayed date and time such as `Wed 25 Nov 09:00`,
`<ANY>` matches any text, `<version>` is the version that `src/tq/config.toml` names, and a
line `...` matches any number of lines. Nothing printed
means nothing expected: an unlisted line on standard output or error is a failure.

Results: PASS, FAIL, KNOWN (fails, as its `@known` defect says it should) and FIXED?
(a known scenario passes: remove `@known` and mark the defect fixed). Exit status 1 for FAIL
or FIXED?. The last line ends with the pass's wall time, the install left out, as `in 189 s`.

Each FAIL, KNOWN and FIXED? prints one line naming the scenario and, for a FAIL or KNOWN,
what went wrong: usually the command, its line in the file and the first difference. When
a FAIL's standard output, standard error or notification (`stdout`, `stderr`, `toast`) did
not match, the lines below it show that stream's expected lines (without `! `), the lines
it printed (`(none)` for no lines) and the command's exit status:

```
QA-990 a title: `tq when tomorrow` (line 4): stdout: line 1: expected 'Thu 1 Jan 09:00', got 'Fri 2 Jan 09:00'
  expected stdout:
    Thu 1 Jan 09:00
  got stdout:
    Fri 2 Jan 09:00
  exit status: 0
```

## Run log

`LOG.md` has one entry per QA run, newest last, headed
`## R-nn YYYY-MM-DD | trigger: <the --trigger text, else the change name, else adhoc> | commit: <short sha or working-tree>`,
then what ran, the results and what was added. The heading is written by the workflow, not
by hand (B-160): `flow.py qa-start` appends it with `qa_run.py --log-heading TRIGGER`
(the next number, today's date, the trigger, which is `--trigger`, else the change's
name, else `adhoc`, and `working-tree` when a file outside `qa/` is changed or new, else
the short commit). The QA engineer writes the entry's lines under it, starting with a
`- scope:` line that says what the run covers, and changes no heading; `flow.py qa-end`
checks the log with `qa_run.py --check-log`, which also fails on a heading whose next line
is not `- scope:`. A heading left without an entry (the QA engineer did not run, or wrote
no entry) is deleted by the Lead (`/qa`, step 3). Entries before R-64 have a trigger that
describes what changed. A scripted pass's line copies the runner's
last line with its time (`in 189 s`), which the team-turnaround measure QS-11 reads.
The QA engineer runs no whole pass of its own: its entry gives the scripted pass it was given
(that line with its time) and its by-ID runs (the IDs and the runner's last line). The
`final --all` and whole-pack lines of entries before R-37 are not a template.
`tests/shared/unit/test_qa_files_shared.py` checks the heading.

## Defects

`DEFECTS.md` has one block per defect:

```
### D-01 Short title
- severity: crash | wrong | rough
- status: open | fixed | verified | wontfix
- found: <commit> or pre-existing
- escaped: <archived change> or none   (the change's name without its date; from D-14 on: the change whose G2 the defect got past, or none when it was found in its own change's VERIFY or lies in code older than the team's lifecycle; the Lead sets it at triage)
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
waits for QA. The QA engineer logs a new defect with neither, and without `escaped`; the
Lead adds one when it triages QA's report, with the `escaped` field the team's KPIs count
(B-117). When QA verifies a fix, it sets `verified` and removes the `deferred` line; the
Lead then closes that backlog item, or drops the defect from it, when it reads QA's report.
`tests/shared/unit/test_qa_files_shared.py` checks these fields (`escaped` from D-14 on: `none` or an
archived change), and that the backlog item each `deferred` names mentions the defect.

## What the QA engineer does and does not do

Does: learn behavior from the README and specs, run scenarios and exploration through
`qa_run.py`, add scenarios for new features, log defects with an exact repro, write a run
entry, report. Does not: read `src/`, run `tq` any other way, fix defects, or write
outside `qa/`.
