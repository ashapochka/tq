# Design: tidy-test-support

## Interview

None: the wave-4 answers (L-51) cover it.

## D1. The `/mnt` location (B-96)

- `tests/support/steps_common.py`: `WINDOWS_MOUNT_LOCATION = "/mnt/tq-test-no-such-drive/data"`,
  with a comment: `/mnt` belongs to root, so no test can create this path; a broken refusal
  fails the scenario without writing to a Windows drive (B-96).
- The step patterns follow the delta's GIVEN lines: `the data location is under \`/mnt\`` and
  `the data location is a symbolic link to a folder under \`/mnt\``; the feature file's six
  GIVEN lines say the same. Scenario names are unchanged (the traceability key).
- Red: none of today's tests fail on the current product (the refusal works); the step
  rename makes the feature's old GIVEN lines unmatched until both are changed together. The
  Lead proves the location safe by reasoning (root-owned `/mnt`) and by running the scenarios
  with the refusal intact. No mutation of the refusal is run (L-47's spirit; B-96's cause).

## D2. Shared test support (B-77)

New modules in `tests/support/`, each used by two or more test files:

- `cli_runner.py`: the `run` fixture the six `tests/unit/test_cli*.py` files define (calls
  `cli.main(argv, stdin, now, settings)` and returns exit code, standard output and standard
  error, as they do today). Registered through `tests/conftest.py` like the step modules, so
  the files use the fixture without defining it. Where a file's copy differs (an extra
  argument), keep that file's own wrapper on top of the shared one.
- `git_repo.py`: `git(repo: Path, *args: str) -> str`, running `git -C repo ...` with an
  environment that shuts out the developer's configuration: `HOME` set to a folder inside
  the repository's parent, `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`, and fixed
  `GIT_AUTHOR_NAME`, `GIT_AUTHOR_EMAIL`, `GIT_COMMITTER_NAME`, `GIT_COMMITTER_EMAIL`,
  keeping `**os.environ` otherwise (coverage, testing.md). Every test that runs a writing git
  command (`init`, `add`, `commit`, `mv`, `rm`, `checkout`, `config`) goes through it.
- A fitness test in `tests/unit/test_git_helper.py` (new): an AST walk over `tests/` finds
  every call that passes `"git"` as a program to `subprocess.run`, `subprocess.check_call`,
  `subprocess.check_output` or `subprocess.Popen` together with a writing subcommand, and
  fails naming each one outside `tests/support/git_repo.py`; first shown on a sample source
  that breaks it. Mutation (AR-F05): a `GIT_CONFIG_GLOBAL` file with `commit.gpgsign=true`
  makes a direct `git commit` fail while the helper still works.
- `qa_fakes.py`: `scenario(text: str) -> Scenario` and
  `run_one(text: str, tq: Path, tmp_path: Path, timeout: float = 20) -> Result`, used by
  `tests/unit/qa/test_runner.py`, `test_run_directives.py` and `test_sandbox.py`.
- `hook_payloads.py`: `PROJECT`, `bash(command: str) -> dict[str, object]` and
  `write(file_path: str, tool: str = "Write") -> dict[str, object]`, used by
  `tests/unit/test_guard_makers.py` and `tests/unit/test_claude_guard.py`.
- `tests/unit/qa/test_runner.py`: `os.system("chmod -R u+w ...")` becomes a walk with
  `os.chmod` (or `shutil` with an error handler), so no shell runs in a test.
- `.claude/rules/testing.md` (Lead): one line naming the four modules, so briefs can point
  to them.

## D3. The layer tests check the allowed edges (B-48)

In `tests/unit/test_architecture.py`: map each `tq.*` import under `src/tq/<layer>/` to its
layer (`cli`, `render`, `service`, `storage`, `domain`; the package root's `tq` constants
such as `COMMAND_NAME` allowed from every layer) and assert every edge is one ADR-04 allows:
`cli` on `render`, `service` and `domain`; `render` and `storage` on `domain`; `service` on
`storage` and `domain`; a layer on itself. The checker is tried first on a sample "storage
imports tq.render" (an in-memory source), which it must report. The forbidden-list tests
it replaces are removed where the edge test covers them; tests of non-`tq` imports (`argparse`,
`sys`, `os`, `sqlite3` in `render` or `domain`) stay.

## D4. B-100, `watch` and Ctrl-C (Lead)

The Lead runs `test_watch_says_how_to_stop_and_ends_with_status_0_on_ctrl_c` 200 times
while the whole suite runs on all workers, twice. If it fails, the failure's output and the
process state go to the test engineer (a test race) or to QA (a product defect, via `/qa`
and the defect log), and the fix follows the lifecycle. If it does not, B-100 closes with
the counts, and RK-17's entry records the event.

Corrected during apply: the stress script (200 runs, ten at a time, with three whole-suite
runs as load) failed 198 of 200 with `TimeoutExpired ... timed out after 20 seconds`, while
a plain run passed. The cause: the script started its runs as background jobs of a
non-interactive shell, which start with SIGINT ignored; the ignored disposition survives
exec, so Python in `tq watch` never installs its Ctrl-C handler. Reproduced directly: the
test run from a parent that ignores SIGINT gave `1 failed in 20.38s`; after the fix the
file's 5 tests pass under the same parent. `tq` is right to keep an inherited ignore (as
under `nohup`); the test now starts `tq watch` with the default disposition. The gate run
of 15:49 in slim-test-layers was most likely started the same way.

## Package tree and layers

No source or script changes. Four new modules in `tests/support/` (each with two or more
users) and one new test file.

## Test strategy

- The step and feature edits keep the six `/mnt` scenarios passing; the helper moves are
  refactors that keep every test passing; the fitness test and the edge test are red on
  their samples and green on the real tree, proven by their mutations (a direct `git commit`
  under a signing configuration; an import of `tq.render` added to a `storage` module).
- Lint and coverage as always; coverage is unchanged (tests only).

## Estimate

Size: medium. Drivers: 4 items; one small delta spec; 4 new support modules, about 18 test
files touched mostly by import swaps; one fitness test and one edge test with mutations; a
stress run. Comparable: slim-test-layers ($12.16, 62 min), speed-up-test-suite ($13.31, 46
min). The plan row was $16-32, 40-95 min.

Estimate: $16-32, 40-95 minutes from G1 to G2.

## Risks

- This change, low/medium: a shared fixture changes what a test does (a different
  environment or clock). Mitigation: each move keeps the call's behavior; the test counts
  stay the same.
- RK-17: B-100 is its first event; D4 decides it.
