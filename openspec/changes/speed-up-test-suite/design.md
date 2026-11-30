# Design: speed-up-test-suite

## Interview

At the start of wave 4 (2026-11-30) the user asked the Lead to run the whole wave
unattended (L-51) and answered:

- Gates: the Lead approves G1 and accepts G2 of each change itself and closes it.
- Escalations: a reversible decision inside the wave takes the Lead's recommendation and
  is listed in the acceptance report under "Decisions made for you".
- Area test sets (B-78): "Architect decides" how the coverage gate holds when a set is
  skipped.
- Budget: no cap.

## What happens today (measured 2026-11-30)

- `uv run python scripts/run_gates.py`: `pytest --cov 66.7s 3691 passed | TOTAL 3939 0 948
  0 100%`; the other gates take under 1 s each.
- `uv run --with pytest-xdist pytest --cov -n auto -q`: 3691 passed in 21.08 s, 22.5 s
  wall, `Required test coverage of 100.0% reached`.

## D1. Workers in the gate command (B-78, ADR-26 step 1)

- `pyproject.toml`: `"pytest-xdist>=3"` in `[dependency-groups] dev`, with the comment
  `# workers in the gate command only, never in addopts (ADR-26)`; `uv lock`.
- `scripts/run_gates.py`: the pytest gate becomes
  `Gate(PYTEST, ("uv", "run", "pytest", "--cov", "--numprocesses=auto"))`. The short name
  `PYTEST = "pytest --cov"` stays, so the report line and its summary keep their shape.
- The profile's Gates line and `CLAUDE.md`'s gate block read
  `uv run pytest --cov --numprocesses=auto`, followed in `CLAUDE.md` by
  `# fails under 100% branch coverage of src/ and scripts/; parallel workers (ADR-26)`.
  `tests/unit/test_run_gates.py` pins `GATES` to the profile, so the three agree.
- The distribution mode: the Lead runs the gate's pytest line three times with the default
  `--dist load` and three times with `--dist loadgroup` (e2e in one group by an
  `xdist_group` mark in `tests/e2e/conftest.py`'s collection hook). `loadgroup` is adopted
  only if its median is at least 2 s faster; otherwise nothing is added. The figures go into
  the acceptance report.
- Revised in BUILD (measured 2026-11-30, three runs each): `--dist load` 18.5, 17.8,
  17.8 s; `--dist loadfile` 14.6, 15.0, 15.3 s. `loadfile` needs no code (each test file
  stays on one worker, so the end-to-end files share fewer installs) and its median is
  2.8 s faster, so the gate argv is
  `("uv", "run", "pytest", "--cov", "--numprocesses=auto", "--dist=loadfile")`, in the
  profile, `CLAUDE.md` and `README.md` alike. `loadgroup` was not tried: it needs a
  collection hook, and `loadfile` already clears the bar.
- Revised in BUILD: `tests/e2e/test_failures_e2e.py::test_a_short_list_into_head_ends_normally`
  failed once under workers with status 141: its 200 lines are more than Python's 8 KB
  pipe buffer, so `head` can leave between two of `tq`'s writes (RK-17). The test engineer
  shortens the list to what one buffered write holds, keeping the check (D4).

## D2. Fitness tests: every gate run is full (ADR-26 decision 5, architect F-01)

In `tests/unit/test_coverage_gate.py`, beside `pytest_problems`, each checker first tested
on samples that break it, as the file's other checkers are:

- `gate_argv_problems(argv: Sequence[str]) -> list[str]`: the problems of the gate's pytest
  argv, from the word after `pytest` on:
  - no `--cov` word: `the gate's pytest run does not measure coverage (--cov)`;
  - an option that narrows or overrides the run, compared by its part before `=`: `-k`,
    `-m`, `--deselect`, `--ignore`, `--ignore-glob`, `--lf`, `--last-failed`, `--sw`,
    `--stepwise`, `--no-cov`, `--cov-fail-under`, `--cov-config`, `-p`:
    `the gate's pytest run is narrowed by <option>`;
  - `--cov=<anything>`: `the gate's pytest run is narrowed by --cov=`;
  - a word that does not start with `-` (a path or node id):
    `the gate's pytest run is narrowed to <word>`.
- `pytest_problems` also reports a worker option in `addopts` (`-n`, `--numprocesses`,
  `--dist`, or `-p` followed by `xdist`): `pytest options start workers with <option>`.
- The real check: `gate_argv_problems` of the `run_gates.GATES` gate named `run_gates.PYTEST`
  is `[]`, and `testpaths` in `pyproject.toml` is `["tests"]`.
- In `tests/unit/test_run_gates.py`:
  `test_the_pytest_gate_runs_on_parallel_workers`: that gate's argv holds
  `--numprocesses=auto`. Red until D1.

- Revised in VERIFY (code review F-02, F-08): the gate argv check became an allow-list.
  Every word after `pytest` must be one of `--cov`, `--numprocesses=auto` and
  `--dist=loadfile`; any other word gives `the gate's pytest run is narrowed by <word>`, and
  a missing `--cov` keeps its message. This closes every spelling at once (joined, stacked,
  configuration overrides). The `addopts` check reports a single-dash word whose letters
  hold `n` (`-n4`, `-qn4`), `--numprocesses` and `--dist`, and a `-p` whose value is exactly
  `xdist` (`-p xdist`, `-pxdist`), not `-p no:xdist`.

## D3. The maker guard allows the worker option (ADR-26, Consequences)

`scripts/guard_makers.py`, `_GATES[("uv", "run", "pytest")]`: the prefix tuple gains
`"--numprocesses="`. `-n` and `--dist load` stay denied. Revised in VERIFY (prompt audit
F-01, code review F-03): the gate's exact `--dist=loadfile` joins the flags (an exact word,
not a prefix), so the profile's gate line runs by hand as written; the deny reason (`_BASH`)
names both options. Tests in `tests/unit/test_guard_makers.py`:
`uv run pytest --cov --numprocesses=auto` and
`uv run pytest --numprocesses=4 -q tests/unit/test_flow.py` are allowed in `test-bash` and
`code-bash`; `uv run pytest -n auto` and `uv run pytest --dist load` stay denied. Red: the
two allowed forms are denied today.

## D4. Shorter real waits (B-79)

As `docs/reviews/test-suite/2026-11-28-cuts.md` gives them, each line re-found (the line
numbers there are of commit b0fba6f):

- A-F02 (lock waits): cut `test_run_directives.py::test_the_command_after_a_lock_starts_only_after_the_lock_time`;
  the shortened waits and bounds listed there.
- A-F03 (signal delays), A-F04 (explore timeout to 0.5 s, expecting
  `[timed out after 0.5s]`), A-F06 (`test_run_gates.py`: the `fourth.done` marker
  handshake, the 0.2 s first gate, the 0.1 s slow gate with `0.08 <= slow.seconds < 5`),
  A-F08 (`test_runner.py`: 0.2 s sleep and the marker handshake instead of the `< 0.6`
  bound, since workers load the machine; RK-17).
- C-F02: the end-to-end lock holder of `test_a_lock_held_past_the_real_timeout` waits on
  its standard input instead of `time.sleep(7)`; the test closes the holder's standard input
  in `finally`. The 5 s wait of `tq` itself stays: it is the check.

Each shortened bound and each cut names its remaining test and mutation in that file; the
Lead runs every mutation (`mutation-spot-check`).

- Revised in VERIFY (code review F-04): the explore timeout is 1 s (expecting
  `[timed out after 1s]`), the three `@lock` scenario texts are 0.5 s again, and the sandbox
  writer test holds its lock 0.3 s with `0.1 <= waited < 3`; those margins outlast a fresh
  Python start under load. The other shortened waits stand.

## D5. Scripts tested in-process (B-80)

- A-F01: `tests/unit/test_lane_fingerprint.py` calls `lane_fingerprint.main(argv)` with
  `monkeypatch.chdir(project)` and `capsys`; it keeps one subprocess test,
  `test_save_writes_the_sums_and_the_tar_and_prints_the_fingerprint`; the template
  repository is built once per module and copied per test.
- A-F05: `tests/unit/test_review_diff.py` the same way through `review_diff.main(argv)`; the
  merge given there.
- B-F01, adapted to today's modes (the real-database mode was deleted in
  delete-real-data-guard): replace the four-input subprocess tests
  `test_garbage_input_denies_for_the_qa_agent` and
  `test_garbage_input_denies_for_the_maker_bash_modes` by one `"not json"` subprocess run per
  mode (`qa-bash`, `qa-write`, `test-bash`, `code-bash`) and an in-process
  `decide(mode, payload, project)` test of the payloads `[1, 2]` and
  `{"tool_input": 5}` for each mode (`deny`); the empty input stays one subprocess case for
  `qa-bash`; `test_garbage_input_to_an_unknown_mode_asks`
  likewise keeps one subprocess input (`"not json"`) and checks the other inputs
  in-process. Delete `test_the_script_allows_each_maker_to_delete_only_in_its_own_lane` and
  `test_the_old_shared_maker_bash_mode_asks`, whose checks the remaining tests named there
  make.
- `.claude/rules/testing.md` gains: `A script is tested through its main(argv) in-process,
  with one subprocess test per script that proves it runs as a command.`

- Revised in VERIFY (code review F-05, F-10; prompt audit F-04): the rule in
  `.claude/rules/testing.md` reads "A script that runs as a command (it has an
  `if __name__ == "__main__":` guard) is tested in-process through its `main(argv)` or the
  functions it calls. It runs as a subprocess only where a real process is the check: one
  test that proves it runs as a command, and for a hook, its reading of standard input in
  each mode." The workers rule gains "A test that fails at random under workers is fixed,
  never rerun or retried by a plugin (RK-17)."

## D6. Small cuts (B-81)

A-F07 (one venv start-up case kept), A-F11 (the two cuts and the reduced areas test),
A-F09's second half (`test_runner.py`'s four sandbox-variable cases cut to
`XDG_DATA_HOME=/x`), as the cuts file gives them, each with its mutation.

## D7. Records (Lead)

- `docs/architecture/decisions/26-parallel-full-gate.md` from the architect's draft, its
  index row in `docs/architecture/README.md`.
- `docs/architecture/risks.md`: RK-17 (the architect's draft); RK-08's mitigation reads
  `reduce: parallel workers in the gate command (ADR-26 step 1); area sets in green on
  ADR-26's trigger (step 2); lowest-layer assignment (B-75)`.
- `.claude/rules/testing.md`: `Tests run on parallel workers in the gate (ADR-26): a test
  owns its files under tmp_path and bounds a wait by a handshake, not by how fast the
  machine is.` and D5's line.
- `BACKLOG.md`: a new parked item for ADR-26 step 2 (area sets in `green`, a full gate at
  VERIFY), with architect F-02 merged in; trigger: the gate's pytest line above 30 s as the
  median of 3 runs, or a time box that overruns on the gate.

## Package tree and layers

No source file changes. `scripts/run_gates.py` and `scripts/guard_makers.py` change one
tuple each. No new module, so no new abstraction.

## Test strategy

- Unit only: the fitness tests and the guard rows are unit tests; the rest edits existing
  unit tests and one end-to-end test.
- Lint: ruff check and format with `--no-cache`, mypy strict; coverage floor 100% branch of
  `src/` and `scripts/`, now measured under workers.
- Tests that pass on the current code: D2's `gate_argv_problems` and `pytest_problems`
  checks of the real files (fitness tests: red by the mutations "drop `--cov` from the gate
  argv" and "add `-n auto` to addopts"); every D4-D6 edit (red by the mutations of the
  cuts file).

## ADR candidates

ADR-26, drafted by the architect (decide mode) for this change.

## Estimate

Size: large. Drivers: 4 backlog items; one ADR; 2 guard/gate scripts with one tuple each;
12 test files (2 test-engineer runs plus one for the fitness group); about 20 mutations run
by the Lead; no product code, no spec. Comparable: review-test-suite (medium, $22.03,
35 min), add-workflow-script (large, $30.30, 68 min), fix-red-ids-and-qa-commands (medium,
$14.40, 35 min). The plan row was $26-46, 40-90 min.

Estimate: $26-46, 40-90 minutes from G1 to G2.

## Risks

- RK-17 (new, from the architect), medium/medium: a test that shares a file, a process or
  a wall-clock bound fails at random under workers. Mitigation: the gate runs three times
  under workers in this change, A-F08's bound becomes a handshake first, every data home is
  in its own `tmp_path`.
- RK-08, its mitigation changes (D7).
- This change, low/medium: a cut whose check no other test makes. Mitigation: each cut's
  remaining test is shown to catch the mutation the cuts file gives before the cut.
