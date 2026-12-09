# Design

## Context

Proposals P-1 and P-7 of the test review `docs/reviews/test-suite/2026-12-09.md` (sections
"CR-A: tooling", "Proposals" and "Decisions"), with the appendix
`docs/reviews/test-suite/2026-12-09-cuts.md` for the rows and the mutation that proves each
drop. Backlog item B-179 states the scope. Kind `other`: tests and one build file, no spec,
source or script change. The tests pass on today's code by design; this is a refactoring of
tests with one exception, that every kept check must fail under its mutation (D3).

Today the guard tests decide through `claude_guard.decide(mode, payload, project)` and
build payloads with `support.hook_payloads` (`bash()`, `write()`, `PROJECT`).
`test_guard_makers.py` reads `decide(...).kind` through its local `kind()` and checks the
reason by `"gates" in decision.reason`. `claude_guard._fail_safe` answers a known maker mode
with `Decision("deny", REASONS[mode])` (`scripts/claude_guard.py:85`), so the whole
decision is what the test should compare.

## Interview

No questions for this change: the review settled its scope (P-1b and P-1c declined; the
narrow ids reading accepted by the user at the review's G2).

The run's interview, 2026-12-09, for the run `charge-own-session-share` then
`tidy-guard-tests` (L-73): spending cap none; push each accepted change after its CLOSE:
yes. Accepted by the Lead under L-73 at G1 and G2.

## Decisions

### D1 Exact deny assertions (CR-A-F01, major; CR-A-F04's fallback)

A new module `tests/support/guard_asserts.py` (stdlib and `claude_guard`, `guard_makers`
imports only) holds two helpers:

```python
def assert_denied(mode: str, command: str, project: Path = PROJECT) -> None:
    """Assert the guard denies a bash command with the mode's own reason."""


def assert_write_denied(mode: str, path: str, project: Path = PROJECT) -> None:
    """Assert the guard denies a write to the path with the mode's own reason."""
```

Each builds the payload with `bash()` or `write()`, calls `decide(mode, payload, project)`
and asserts `decision == Decision("deny", REASONS[mode])`, with the command or path as the
assertion message. `mode` is a bash mode (`test-bash`, `code-bash`, `ops-bash`) for the
first and a write mode (`test-write`, `code-write`, `ops-write`) for the second.

Why two uses: `test_guard_makers.py` (the eight sites that assert `"gates" in
decision.reason`, lines 204, 339, 429, 450, 502, 586, 760 and the denied-path tests) and
`test_guard_ops.py` (its write tests, which exercise `guard_makers.LANES`) both deny through
the same decision, so the helpers belong in the tests' support folder, not in one test file.
`test_claude_guard.py:212` checks the JSON a hook process prints, not a `Decision`, so it
stays in place and compares `denied["permissionDecisionReason"]` with `REASONS[mode]`.

In `test_guard_ops.py` the helpers replace the five two-line deny asserts (`decision.kind ==
"deny"` then `decision.reason == REASONS[...]`): `assert_write_denied` in
`test_ops_write_denies_everything_else_with_its_reason`,
`test_code_write_is_denied_under_scripts_and_on_build_files` and
`test_ops_write_denies_a_package_or_extension_that_shadows_a_script`; `assert_denied` in
`test_ops_bash_denies_the_rest_with_its_reason` and
`test_ops_bash_denies_a_move_onto_a_package_that_shadows_a_script`.

### D2 The rows

In `tests/tooling/unit/test_guard_makers.py` unless noted; line numbers are the review's.

- **CR-A-F02:** replace the rows at 579 and 750 with rows whose path lies in their lane, so
  they reach the rule their wording names (the glob and `..` rules); drop the other ten
  (lines 573, 488-490, 612, 745, 747-749, 752). 10 cases fewer.
- **CR-A-F03:** delete `test_the_new_guard_scripts_are_protected` (lines 272-282;
  `test_the_protected_scripts_are_exactly_these` holds the list) and eight of the nine
  `scripts/` rows of the code-write deny table; row 85 stays. 15 cases fewer.
- **CR-A-F07:** one `WRITE_DENIED` table of rows `(mode, path)` replaces the write tests
  split by lane and their `for tool in ("Write", "Edit")` loops (no guard code reads the
  tool's name). Each row is asserted through `assert_write_denied`.
- **CR-A-F08:** the two pairs of stdlib-name tests that differ only in the folder become two
  parametrized tests, one on the folder.
- **CR-A-F09:** drop the seven rows that repeat another row's check (lines 152, 181, 457,
  482, 558, 741, 742). 7 cases fewer.
- **CR-A-F10:** the module docstring of `test_guard_makers.py` says that `scripts/` belongs
  to the devops engineer, not the software engineer.

Ids follow the narrow reading (D4): a row of one short string or number needs none; every
other row (tuples, several values, empty or blank strings, lists) carries an explicit id,
`pytest.param(..., id="<what it checks>")` or `ids=`.

### D3 Proof by mutation

Each kept check still fails under its mutation. The Lead runs them at the red check
(`mutation-spot-check`):

- CR-A-F01: `scripts/claude_guard.py:85`, `REASONS[mode]` to `REASONS["test-bash" if mode ==
  "code-bash" else mode]`, must now fail a test (today it survives all 3,830).
- CR-A-F02: `scripts/guard_moves.py:25`, drop `]` from the glob characters, must fail a test
  (today it survives the file).
- Each dropped row's mutation listed in the appendix is still caught by a kept row.

Red here means: the new tests pass on today's code and fail under each mutation.

### D4 The testing rule (P-7)

One bullet in `.claude/rules/testing.md`, made by the Lead from the appendix's two rule
texts (AR-F06 and S) with the narrow ids reading. Exact text:

> - Data-driven tests: parametrize tests of one intent that differ only in data (three or
>   more become one, two may stay apart); keep tests of different intent apart even when
>   their bodies match (allowed against refused), and do not merge them into one table with
>   an expected-result column. The body is straight-line: no `if` or loop on row values, no
>   flag column. Every row carries an id in words (`pytest.param(..., id=...)` or `ids=`),
>   except one short string or number whose automatic id already reads as its check; an
>   empty or blank string always carries one. `strict_parametrization_ids` makes a duplicate
>   id fail collection. Define a table in the test module that uses it, not in
>   `tests/support/`; a new table holds at most about 15 rows (older, longer ones stay until
>   a change splits them by intent); stack parametrize only when every combination checks
>   something; use `indirect=` only when a fixture must build the value; no shared mutable
>   rows, no xfail or skip rows, no subtests in place of a table. A Gherkin Scenario Outline
>   serves one spec scenario with several examples, its first Examples column naming the
>   row; the Outline's title, after `Scenario Outline:`, is the spec scenario's name word for word,
>   with no `<...>` parameter in it, which
>   `scripts/check_traceability.py` accepts as its `Scenario:`. Step texts of the same
>   meaning share one function with stacked step decorators.

The bullet on spec scenarios gains "(or `Scenario Outline:`)". Left out of the appendix's
texts: the sentence on a `broken()` helper (it comes with tidy-records-tests, B-182, which
adds its sentence); AR-F06's end-to-end clause (the lowest-layer bullet already holds it);
and S's "shared steps through typed parsers" (292 step definitions already use `parsers`,
and no step merge is in this change; merge-equal-steps, B-181, may add it). The table
length limit is scoped to new tables, since this change keeps older ones of 23 and 35 rows.
The prompt audit (VERIFY) made the ids sentence, the table's place, subtests and the
Outline's name exact.

### D5 The option (P-7)

`strict_parametrization_ids = true` in `[tool.pytest.ini_options]` of `pyproject.toml`
(pytest 9.2). A probe on 2026-12-09 collected all 6227 tests with `-o
strict_parametrization_ids=true`, so no existing test needs a change. A test reads the
option: `request.config.getini("strict_parametrization_ids")` is true. It goes in
`tests/shared/unit/test_coverage_gate.py`, which already checks `pyproject.toml`'s pytest
options (a shared test: it reads the whole repository's configuration), as one function:

```python
def test_pytest_makes_a_duplicate_parametrization_id_an_error(
    request: pytest.FixtureRequest,
) -> None:
    """The strict-ids option is on, so a duplicate id fails collection."""
```

The test engineer writes it; the devops engineer adds the option. It fails before the option
exists, since `getini` returns false for it, and passes after.

## Test strategy per layer

- **Unit:** all of it. The changed tests are in `tests/tooling/unit/` (the guard tests and
  their support helper in `tests/support/`) and `tests/shared/unit/` (the option test).
- **Behavior (Gherkin):** none; no spec scenario changes, no feature file is touched.
- **End-to-end:** none; the product is unchanged.

Lint tools: ruff check and format, mypy strict on `src/` and `scripts/` (the helpers are
typed), as in `CLAUDE.md`. Coverage floor: 100% branch coverage of `src/` and `scripts/`
together, unchanged; the guards' branches are still reached by the kept rows (D3).

## Package tree

New file: `tests/support/guard_asserts.py` (`assert_denied`, `assert_write_denied`). No
`src/` or `scripts/` file changes. `STRUCTURE.md` and `README.md` list no support helper
individually; the testing rule's shared-support bullet gains `guard_asserts.py` (D4's
neighbour), made by the Lead.

## Estimate

- Task groups 3 (test engineer; test engineer and devops engineer; Lead); maker runs 2
  (one test-engineer run for groups 1 and 2, one devops-engineer edit of `pyproject.toml`).
- Files about 7: the three guard test files, `tests/support/guard_asserts.py`,
  `tests/shared/unit/test_coverage_gate.py`, `pyproject.toml`, `.claude/rules/testing.md`.
- Scenarios: none. New public functions: two test helpers. Decision draft: none.
- Size: **small**.
- About 95 lines and 35 cases fewer.
- **Estimate: small, $5-11, 15-35 min from G1 to G2**, as the plan row says.

## Risks

- **This change: a guard loses a boundary case** (a dropped or replaced row held a check no
  kept row makes). Likelihood low, impact medium. Mitigation: the mutations of D3 and the
  exact `Decision` assertion, which makes the kept tests stricter. Owner: the Lead.

None above low otherwise, and none outlives the change, so the risk register is unchanged.
