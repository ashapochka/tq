# Design: improve-qa-runner

## Interview

None: the wave-4 answers (L-51) cover it. Scope decided by the Lead under L-51 (see the
proposal: two parts parked as B-101, the padding token dropped).

## D1. Parsing (`model.py`, `directives.py`, `transcript.py`, `expand.py`)

- `Command.tty: bool = False`, `Pending.tty: bool = False`; `@tty` (no value) sets it for
  the next command.
- `Scenario.db` gains the kinds `tasks` and `damaged`; `Scenario.db_tasks: int = 0` holds N
  for `@db tasks N` (N an integer of 1 or more; `@db tasks` without N, `@db tasks 0` and
  `@db tasks x` are unknown directives, as today's bad values are).
- `Scenario.noenter: bool = False` (`@noenter`, no value),
  `Scenario.data_link_to_mnt: bool = False` (`@data-link-to-mnt`, no value),
  `Scenario.fake_powershell: str | None = None` (`@fake-powershell` gives `"ok"`,
  `@fake-powershell fail` gives `"fail"`; another value is an unknown directive).
- Clashes, each a `ScenarioError` naming the heading as the existing one does:
  - `<heading>: @data-under-mnt cannot be combined with @db or @readonly` (today), now also
    with `@noenter` and `@data-link-to-mnt`:
    `<heading>: @data-under-mnt cannot be combined with @db, @readonly, @noenter or @data-link-to-mnt`;
  - `<heading>: @data-link-to-mnt cannot be combined with @db, @readonly or @noenter`;
  - `<where>: @tty cannot apply to a command run with @parallel or @stdout-closed`.
- `expand_command(text: str) -> str` in `expand.py`: expands `<RANGE:a-b>` as today and
  `<DIGITS:n>` (n an integer of 1 or more) into `"1" + "0" * (n - 1)`; `<DIGITS:0>` raises
  `ScenarioError("digits <DIGITS:0> needs at least one digit")`. `run_command` and `explore`
  call it instead of `expand_ranges`, which stays for its callers.

## D2. Setup (`sandbox.py`, or a new module if it would pass 200 lines)

- `@db tasks N`: run the installed `tq add task 1` once in the scenario's environment, then
  in one transaction copy that row N−1 times with the id and title changed (`task 2` …
  `task N`), reading the column names from `PRAGMA table_info(tasks)` so the runner does not
  restate the schema. N = 1000 must take well under a second.
- `@db damaged`: run `tq add task 1`, then overwrite the `tasks` table's first page (its
  `rootpage` in `sqlite_master`, the page size from `PRAGMA page_size`) with `0xFF` bytes.
  Corrected during apply: the last page may be an index page that a read never touches.
- `@noenter`: the data folder exists (made as today) and its mode is `0o600` after any
  `@db` set-up; the clean-up gives it back `0o700` (as `@readonly`'s does).
- `@data-link-to-mnt`: `data_home` returns `root / "data-link"`; `prepare` makes it a
  symbolic link to `/mnt/tq-qa-<root's name>` (which does not exist) and creates nothing
  else; after the commands, the scenario fails with
  `tq created /mnt/tq-qa-<name>, which is under /mnt` if the target exists (as
  `created_under_mnt` says today). Nothing under `/mnt` is ever deleted.
- `@fake-powershell`: a folder `root / "bin"` holding an executable `powershell.exe` (a
  short Python script with the runner's interpreter) is put first on the commands' `PATH`
  (`build_env` keeps refusing a scenario's own `PATH`). The fake reads all its standard
  input and exits 0; with `fail` it prints `fake powershell failed` on standard error and
  exits 1.

## D3. The terminal (`process.py`, or a new module)

For a command with `tty`, the runner opens a pseudo-terminal pair (`pty.openpty()`), gives
the child the follower as standard input (standard output and error stay pipes), writes
the `@stdin` text (if any) to the leader after start, and closes the leader once the
command ends. A `\x04` in the text is Ctrl-D, which ends input at the start of a line. On
`@signal`, the signal goes to the process as today.

## D5. Corrected during VERIFY (code review F-01 to F-13)

- `@db tasks N` and `@db damaged` check the set-up `tq add task 1`: a non-zero exit raises
  `SandboxError("@db set-up: tq add task 1 failed with exit status <N>: <its last standard-error
  line>")`, and a set-up that passes its 60 s raises
  `SandboxError("@db set-up: tq add task 1 timed out after 60s")`, so the scenario FAILs and
  the run goes on (F-01, round 2 F-15).
- `<RANGE>` and `<DIGITS>` tokens are checked when the scenario is read (`transcript`
  expands them once and drops the result), so a bad token is a `ScenarioError` naming its
  file and line, and `--list` finds it (F-05); the command is expanded again when it runs,
  and `Command.text` keeps the tokens so messages stay short.
- F-06 (a long `@tty` text blocking the runner) is dismissed: a test with 100,000 typed
  characters and a command that never reads ends at its timeout on today's code (a
  terminal in canonical mode drops input past its line limit rather than blocking the
  writer). The test stays as a guard; the write stays as it is.
- `spawn` keeps to about 25 lines, with its stream set-up in a helper (F-08); the fake
  `powershell.exe` moves into its own module, `scripts/qa_lib/fake_powershell.py` (F-09);
  `directives.py` uses plain `elif` branches, not a name-to-attribute table (F-10);
  `build_env` and `add_fake_powershell` say in their docstrings that the fake folder must
  exist before `build_env` runs (F-11); one `mnt_location(root: Path) -> Path` builds the
  `/mnt` path for both `@data-under-mnt` and `@data-link-to-mnt` (F-12).

## D4. Docs (Lead)

`qa/README.md`: the format block and "What the directives mean in detail" gain the seven
features with their clashes; the token list gains `<DIGITS:n>`.

## Package tree and layers

Scripts only, in `scripts/qa_lib/`. A new module only where a file would pass 200 lines.

## Test strategy

- Unit tests in `tests/unit/qa/test_more_directives.py`: parsing (each directive, its bad
  values, each clash message), `expand_command`, and run-level tests through `run_one`
  (`tests/support/qa_fakes.py`) with the existing fake `tq` where possible: the fake reports
  whether its standard input is a terminal and echoes a typed line; `@db tasks 1000` gives
  1000 rows; `@db damaged` makes `sqlite3` reading `tasks` raise; `@noenter` folder mode;
  `@data-link-to-mnt` link and target; `@fake-powershell` on `PATH` and its two outcomes.
  Some run-level tests need the real installed `tq` (as `test_run_directives.py` does with
  its `tq` fixture).
- Coverage stays 100% of `scripts/`.

## Estimate

Size: large. Drivers: 7 runner features across parsing, set-up and process; 1 new test
file; README; scripts only. Comparable: close-qa-runner-gaps (large, $22.29), add-workflow-script
(large, $30.30). The plan row was $10-18, 30-60 min (before scoping); revised.

Estimate: $18-32, 45-90 minutes from G1 to G2.

## Risks

- This change, low/medium: a pseudo-terminal left open hangs a run. Mitigation: the leader
  is closed when the command ends or times out, and a test runs `@tty` with no input.
- This change, low/low: `@data-link-to-mnt` must never create anything under `/mnt`. The
  link target cannot be created by a user (root-owned `/mnt`), and the runner only reads it.
