# Tasks

Backlog items: every group serves B-193.

The test engineer writes the seven new Gherkin scenarios; no software-engineer run is planned,
because no behavior changes (design D1). The Lead runs the mutations. Every `Run:` line uses
`-q --tb=line -rf`.

## 1. The new Gherkin scenarios

- [x] 1.1 Tests (test engineer): the seven new scenarios of D2 and D3, each a Gherkin scenario
  of the same name under its requirement's comment line: "Day above twelve in a numeric date
  refused" and "Leap day without a year" (`due_expressions.feature`, beside "Month-first dashed
  date" and "Month and day already passed this year") and "Listing the bin view while another
  program writes" (`task_list.feature`, beside "Listing the done view while another program
  writes"); and from the change's spec review: "Month-name date in a year without that day
  refused", "Month-name date that never exists refused" and "Leap day given on a leap day
  after its default time" (`due_expressions.feature`, the last under the comment of "Default
  time for date-only input") and "A task erased while purge of the whole bin asks keeps the
  bin" (`task_purge.feature`, beside "A task restored while purge of the whole bin asks keeps
  the bin").
  - Tests: `tests/product/features/due_expressions.feature`,
    `tests/product/features/task_list.feature`, `tests/product/features/task_purge.feature`; a
    missing step goes into the step module its neighbours use.
  - Reuse: the steps of "Month-first dashed date", "Month and day already passed this year",
    "Listing the done view while another program writes" and "A task restored while purge of
    the whole bin asks keeps the bin" (find each by its text).
  - Design: D2, D3.
  - Signatures: `cli.main(argv, stdin, now, settings) -> int` (read the real signature in
    `src/tq/cli/__init__.py`).
  - Red: none on the current code (`--passing`); each is red under its D3 mutation.
  - Run: `uv run pytest tests/product/features/test_due_expressions.py tests/product/features/test_task_list.py tests/product/features/test_task_purge.py -q --tb=line -rf`.

## 2. Mutations, review, QA and gates (Lead)

- [x] 2.1 The D3 mutations, each restored, with the result of each.
- [x] 2.2 Code review of the diff, and its triaged findings.
- [x] 2.3 `/qa clarify-spec-wording`, with an exact report of its results.
- [x] 2.4 Gate: `uv run python scripts/run_gates.py` and `openspec validate --all --strict`.
