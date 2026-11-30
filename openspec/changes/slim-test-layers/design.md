# Design: slim-test-layers

## Interview

None for this change: the user's answers at the start of wave 4 (L-51, see
speed-up-test-suite's design) cover it, and the review-test-suite G2 answers (Q3, Q5)
settle the two questions the cuts file left open.

## D1. The layer rule (Lead, `.claude/rules/testing.md`)

Corrected during VERIFY (prompt audit F-01, F-02): the rule as written in `testing.md`
also names the real environment (`TZ`, `XDG_DATA_HOME`), says exit statuses and streams
reach a shell (not each command's error cases again), cites the review document, and names
`tests/support/e2e_helpers.py`. The first wording follows.

After the bullet that names the three layers, add:

```
- A check lives at the lowest layer that can make it (AR-F01): a rule of the domain or the
  parser in a unit test; a command's behavior, output and errors in its behavior scenario;
  an end-to-end test checks only what the installed process adds: real standard input and
  a real clock, real processes running at once, exit statuses and streams through a shell,
  and the installed entry point itself. Do not write a behavior scenario again end-to-end.
```

## D2. End-to-end cuts and helpers (B-75; C-F01, C-F05 to C-F09)

As `docs/reviews/test-suite/2026-11-28-cuts.md` gives them, each line re-found:

- C-F01 per file: `test_add_e2e.py` cut 13 keep 5; `test_flexible_due_e2e.py` cut all 24
  (the `today` test included: C-F05's unit case is in place since review-test-suite);
  `test_priority_e2e.py` cut 14 keep 2; `test_list_e2e.py` cut 7 keep 2;
  `test_done_rm_e2e.py` cut 7 keep 2; `test_failures_e2e.py` cut 6 keep 3 (the lock, the
  closed pipe and the short list); `test_command_line_e2e.py` cut 1. A file left with no
  test is deleted.
- C-F06: delete `test_add_e2e.py::test_two_commands_at_the_same_time_both_succeed`, drop the
  distinct-ID lines, add `assert listings` in `test_list_e2e.py`.
- C-F07: a test that runs `tq add` processes only as setup seeds with
  `seed_active_tasks` instead.
- C-F08: `stored_tasks(data_home: Path) -> list[tuple[...]]`,
  `schema_version(data_home: Path) -> int` and `start_tq(...)` move to
  `tests/e2e/conftest.py` as plain functions (imported by the test files), the database path
  built from `configured_settings()`; `stored_tasks` fails (an assertion naming the path)
  when the file is missing.
- C-F09: the comment in `tests/support/steps_failures.py` about 200 tasks and the pipe
  buffer agrees with `test_a_short_list_into_head_ends_normally`'s (one 8192-byte write).
- C-F03 is declined (the real 5 s timeout test stays, Q3); C-F02 was done in
  speed-up-test-suite.
- Corrected during apply and VERIFY (code review F-01 to F-08, prompt audit F-01, F-02):
  - tests added after the 2026-11-28 review stay unless the new rule plainly cuts them:
    `test_add_e2e.py` keeps 6 (the relative `XDG_DATA_HOME` test too), `test_list_e2e.py`
    3 (the write-lock listing too), `test_failures_e2e.py` the damaged, newer, folder and
    cannot-open tests besides the lock, the closed pipe and the short list;
  - cut under the rule (F-05): `test_priority_e2e.py::test_a_database_from_a_newer_tq_is_refused_and_left_alone`
    (the stricter `test_failures_e2e.py` newer-database test and its scenario keep it) and
    `test_done_rm_e2e.py::test_a_done_task_is_undone_and_listed_again` (the undo scenarios);
  - C-F07 applies to `test_done_rm_e2e.py::test_many_commands_at_once_all_succeed_and_every_task_is_done`
    (seeded with `seed_active_tasks`; its 8 concurrent `done` processes stay), and also
    to `test_command_line_e2e.py`'s thousands-of-digits test;
  - the helpers live in `tests/support/e2e_helpers.py` (the helper convention), not in the
    conftest: `database_path(data_home: Path) -> Path` (from `configured_settings()`),
    `stored_tasks(data_home: Path) -> list[sqlite3.Row]` and
    `schema_version(data_home: Path) -> int` (both assert the file exists, naming it),
    `start_tq(tq_executable: Path, tq_env: dict[str, str], *args: str) -> Popen[str]`;
    every end-to-end file that builds the database file's path uses `database_path`
    (`test_watch_e2e.py`'s copy too); `test_failures_e2e.py`'s `folder` fixture yields the
    data folder, not the file, and stays;
  - the pipe comments (C-F09) say: Python writes to a pipe in chunks of up to 8192
    bytes; 20 seeded tasks (about 60 bytes a line) fit in one write, and 20,000 overflow
    the 64 KB pipe buffer.

## D3. `tests/unit/test_cli.py` copies (B-75)

A test in `tests/unit/test_cli.py` that checks the same input and the same output as a
Gherkin scenario in `tests/features/` (one for one) is cut. A test that checks something the
scenario does not (a parser detail, a branch no scenario reaches) stays. Each cut names its
scenario and a mutation in `src/tq/` that the scenario catches; coverage stays 100% because
behavior tests are measured.

## D4. Guard tables and weak tests (B-82, B-83)

As the cuts file gives them, adapted: B-F02, B-F04, B-F05, B-F07, B-F08, B-F10 (its
`guard_moves` and `claude_guard` parts), B-F11, B-F12 (its `test_guard_search.py` part);
B-F09, B-F14 (B-83). Skipped because the code they name is gone (delete-real-data-guard):
B-F06 (the real-data rows), B-F12's `test_guard_python.py` rows. B-F01 was done in
speed-up-test-suite; B-F03 is declined (Q5); B-F13 belongs to B-77 (tidy-test-support).
A-F12 (B-83): `tests/unit/qa/test_sandbox.py` asserts that `NEWER_SCHEMA_VERSION` is far
above the product's current schema version constant (read from `tq.storage.schema`), not
that it equals 1000.

## Package tree and layers

No source or script file changes. One new test module, `tests/support/e2e_helpers.py`
(`database_path`, `stored_tasks`, `schema_version`, `start_tq`; each used by two or more
end-to-end files). Corrected during VERIFY: the first plan put three helpers in
`tests/e2e/conftest.py`.

## Test strategy

- Every edit is to tests; every cut and changed test passes on the current code by design.
  Red is proven by the mutations in the cuts file (D2 to D4) and in each run's report,
  which the Lead runs with bytecode writing off (speed-up-test-suite's finding).
- Lint: ruff check and format with `--no-cache`, mypy strict; coverage 100% branch of
  `src/` and `scripts/`, unchanged by the end-to-end cuts (end-to-end is not measured).

## Estimate

Size: large. Drivers: 3 backlog items; about 73 end-to-end cuts, about 160 guard rows, an
unknown number of `test_cli.py` copies; 14 test files in four test-engineer runs; about 30
mutations run by the Lead; one rule line. Comparable: speed-up-test-suite (large, $13.31,
46 min), review-test-suite (medium, $22.03, 35 min). The plan row was $18-32, 25-60 min.

Estimate: $18-32, 25-60 minutes from G1 to G2.

## Risks

- This change, low/medium: a cut whose check no other test makes. Mitigation: each cut's
  remaining test is shown to catch its mutation.
- This change, low/low: a guard row cut whose value guarded a real hole. Mitigation: every
  distinct allowlist value keeps one case (the review's rule), and the protected-script
  cases stay (Q5).
