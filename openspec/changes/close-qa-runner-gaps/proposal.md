# Proposal

## Why

The QA runner (`scripts/qa_run.py`) cannot set up several situations the QA charters ask
for, so QA has had to skip them or test them only through the automated suites. The
largest gap: it cannot hold a write lock, so QA never verified the fix of D-09 (a lock
held past the busy timeout), and the defect log's rule is that QA verifies every fix. It
also cannot put the data location under `/mnt`, and the specs say only that `tq add`
refuses one there, with an unspecified error. The runner imports test code to build old
databases, so a script depends on `tests/` and mypy has to search `tests/`. Smaller gaps
in the scenario format and the records were logged by QA runs R-05, R-12, R-14, R-15 and
R-16. Backlog item B-20 collects all of them, and the user chose to close all of them in
this change.

## What Changes

- **Starting states**: `@db` gains `empty` (a zero-byte database file), `newer` (a
  database a later `tq` made) and `directory` (a directory where the file should be).
  `@data-under-mnt` puts the data location under `/mnt`, at a path that does not exist,
  and fails the scenario if `tq` creates anything there.
- **During a command**: `@lock N` holds a write lock on the task database for N seconds
  while the next command runs. `@keep-wal` leaves the next command's writes in the
  write-ahead log, as a crash would. `@signal NAME N` sends INT, TERM, HUP or KILL to the
  next command N seconds after it starts. A command ended by a signal gets exit status 128
  plus the signal's number, as in a shell.
- **Environment**: an `@env` line after a command applies from the next command on. A
  line before the first command applies to the whole scenario, as now, so a time zone can
  change partway through a scenario.
- **Input and output**: `@stdin` accepts `\t`, `\\` and `\xHH` as well as `\n`, so a tab,
  a control character or a whitespace-only line can be typed. An empty standard-error
  line can be written `!` or `! <BLANK>` as well as `! `.
- **Modes**: `--list` prints every scenario with its file. `--explore` on a file with no
  scenario heading says so and exits 2 instead of printing nothing.
- **Old databases**: the builders move from `tests/support/old_database.py` to
  `scripts/qa_lib/old_database.py`. The tests import them from there, and
  `mypy_path = "tests"` goes from `pyproject.toml`.
- **Spec**: the `/mnt` refusal moves from task-capture to failure-reporting as its own
  requirement, in failure-reporting's one-line `tq: ` format. It covers every command
  that reads or changes the tasks, and a location that reaches `/mnt` through a symbolic
  link. A mistake typed to `add` is still reported first. Scenarios cover `add`, `list`, a
  link and an empty title. The behavior does not change: `tq` already does all of this
  (checked by hand).
- **Records**: D-01, D-02, D-03, D-07, D-08 and D-09 get their `commits:` line, and the
  defect-log test loses its exemption for them, so a missing line fails the gate. `PLAN.md`
  and `openspec/spec-review-accepted.md` map to no QA area. The failure-reporting and
  program-help capabilities map to their areas.
- **Docs**: `qa/README.md` documents every new directive and mode. ADR-10 and
  `.claude/rules/storage.md` say that `XDG_DATA_HOME` is followed only when it is set to an
  absolute path (B-50).
- **QA** (in this change's `/qa` run): a scenario for D-09 with `@lock`, which verifies
  it; scenarios for the new starting states and for `/mnt` with `add` and `list`; a
  time-zone change partway through a scenario (the charter's "Travel"); QA-082's second
  command gets its own `@stdout-closed`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `failure-reporting`: a new requirement, "A data location under /mnt is refused", with
  the scenario moved from task-capture (its THEN now in the one-line format) and three new
  scenarios (`tq list`, a symbolic link, an empty title).
- `task-capture`: "Durable and atomic storage" loses its `/mnt` clause and that
  scenario.

## Impact

- Code: `scripts/qa_run.py`, `scripts/qa_lib/transcript.py`, `scripts/qa_lib/sandbox.py`,
  `scripts/qa_lib/runner.py`, `scripts/qa_lib/explore.py`, new
  `scripts/qa_lib/old_database.py`, and (split off for the 200-line limit, corrected during
  apply) new `scripts/qa_lib/model.py`, `directives.py`, `process.py` and `locations.py`.
  No change under `src/`.
- Tests: `tests/unit/qa/` (transcript, runner, CLI), `tests/unit/test_qa_files.py`,
  `tests/unit/storage/test_old_database.py` and the seven other importers of the
  builders, `tests/support/old_database.py` (removed), `tests/features/task_capture.feature`,
  `tests/features/failure_reporting.feature`, and a step in `tests/support/`.
- Records and docs: `qa/DEFECTS.md`, `qa/areas.json`, `qa/README.md`, `qa/scenarios/`
  (by QA), `pyproject.toml`, `docs/architecture/decisions/10-data-directory.md`,
  `.claude/rules/storage.md`, `STRUCTURE.md`.
- Backlog: B-20
- Decisions: none new. ADR-10 gets a dated consequence line and the word "absolute". ADR-12
  (QA is black-box) holds: the runner builds a "newer" database from SQLite's
  `user_version` alone, and it builds the old ones as earlier versions made them, as
  before.
- No dependency, database or schema change, and no change to what `tq` does.

## Assumptions

- A data location directly under `/mnt` (`/mnt/tq-qa-<name>`) is safe to name. `/mnt` is
  owned by root, so a `tq` whose refusal broke could not create anything there as an
  ordinary user. The runner never deletes anything under `/mnt`; it only checks.
- A read transaction held by the runner keeps `tq`'s write in the write-ahead log when
  `tq` closes the database, because `tq`'s connection is not the last one. Copying the
  three files before the runner closes its own connection and writing them back afterwards
  leaves the database as a crash would. The test engineer's tests check this against real
  SQLite.
- A database with `PRAGMA user_version = 1000` and no tables is what a far newer `tq`
  looks like from outside: `tq` refuses it by its version before reading any table.
- No existing scenario puts `@env` after a command or a backslash other than `\n` in
  `@stdin` (checked), so the new meanings change no existing scenario.
