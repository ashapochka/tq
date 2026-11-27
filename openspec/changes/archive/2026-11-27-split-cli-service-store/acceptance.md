# Acceptance: split-cli-service-store

## Outcome

Nothing changes for you when you use `tq`: every command, message, exit code and the
database stay as they were. Inside, the three files that were at the 200-line limit are
split by job, so the next actions (purge B-15, reopen B-16, watch B-07) and the B-21 hints
fit without another emergency split:

| Area | Before | After (largest module) |
|---|---|---|
| `cli` | `__init__.py` 200 | `__init__.py` 93 (dispatch); handlers in `capture.py` 62, `listing.py` 42, `changes.py` 75 |
| `service` | `service.py` 196 | `service/tasks.py` 136; `due_text.py` 43; `opening.py` 26 |
| `storage` | `task_store.py` 196 | `task_store.py` 127; `task_changes.py` 99 |

`cli/__init__.py` now only dispatches; the exit codes live in `cli/exits.py`, so no handler
imports the package root (B-17). `service` is a package with one module per job (H-01
finding 3). The state changes are a `TaskChanges` object the service reaches as
`store.changes`, so the service still receives one store (ADR-04).

## Demo

Run against a throwaway data directory (`XDG_DATA_HOME=$(mktemp -d)`), 27 Nov 2026:

```
$ tq add write report --due tomorrow 9am -p high
added #1  write report  [high]  (due Sat 28 Nov 09:00)          [exit 0]
$ tq add buy milk
added #2  buy milk                                               [exit 0]
$ tq when tomorrow 9am call dentist
tq: Unrecognized due time 'tomorrow 9am call dentist'. Use ... Only 'tomorrow 9am' reads
as a due time. If the rest is your title, put the title first, or write -- after the
due time.                                                        [exit 1]
$ tq done 2
done #2  buy milk                                                [exit 0]
$ tq rm 1
removed #1  write report  (restore with: tq restore 1)           [exit 0]
$ tq list --bin
#1  high  Fri 27 Nov 11:50  write report                         [exit 0]
$ tq restore 1
restored #1  write report                                        [exit 0]
$ tq list
#1  high  Sat 28 Nov 09:00  write report                         [exit 0]
$ tq done 7
tq: There is no task #7.                                         [exit 1]
$ tq frob
tq: unknown command 'frob'. Try 'tq --help'.                     [exit 2]
```

## Gates

| Gate | Result |
|---|---|
| `uv sync` | ok |
| `uv run ruff check --no-cache` | All checks passed |
| `uv run ruff format --check --no-cache` | 311 files already formatted |
| `uv run mypy` | no issues in 66 source files |
| `uv run pytest --cov` | 1657 passed, 0 failed, 0 skipped; branch coverage 100.00% (1648 before the change; +2 in BUILD, +7 from the reviews) |
| `uv run python scripts/check_traceability.py` | OK |
| `openspec validate --all --strict` | 8 passed, 0 failed |
| QA, `qa_run.py --all` (R-09) | 61 scenarios: 57 passed, 4 known (D-04, D-05, D-06, D-10), 0 failed |
| QA archive gate, `--check-defects` | 4 open, 0 blocking |

The behavior (Gherkin) and end-to-end suites passed without any edit. Mutation checks
(applied and restored by the Lead), each caught: failure translation dropped in
`TaskChanges.complete` (by the fitness test, and after the review fixes also by
`test_a_lock_held_past_the_timeout_is_busy_for_a_state_change`); connection left open on a
failed schema step (`test_an_upgrade_that_fails_partway_leaves_the_database_as_it_was` and
two more); the title-first hint dropped (6 tests in unit, behavior and e2e); `TqError` mapped
to exit 2 (54 tests); and the four gap-closing mutations of the review fixes (one test each).

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 passes) | opus-5-5 / high | 6 minor | 4 | 0 | 0 (2 open, see Decisions) | 0 |
| solution-architect (2 passes) | opus-5-5 / medium | 6 minor, 2 notes | 6 (5 findings, 1 note) | 0 | 0 (1 open, see Decisions) | 1 note |
| ux-reviewer | opus-5-5 / medium | 1 minor, 2 notes | 2 | 0 | 0 (1 note open, see Decisions) | 0 |
| qa-engineer (R-09) | sonnet-5-5 / high | 0 defects, 4 observations | 0 | 1 (B-21 extended) | 0 | 3 |
| Lead (BUILD, mutations) | opus-5-5 / high | 2 process | 0 | 1 (B-43) | 0 | 1 |

## Findings

First round (all fixed and rerun through the gates):

- ux-reviewer F-01 message-clarity minor: the README tree dropped "silently" for status 141. Auto-fixed (Lead).
- ux-reviewer note: the README called `service/__init__.py` only a "package marker". Auto-fixed (Lead).
- code-reviewer F-03 and solution-architect F-01, rule-violation and stale-decision minor (same finding): `.claude/rules/storage.md` named only `TaskStore` for failure translation. Auto-fixed (Lead).
- code-reviewer F-01 test-weakness minor: no storage failure ran through `store.changes`. The mutation `db_path` -> `db_path.parent` survived. Auto-fixed: the test engineer added the busy-lock test, which now catches it.
- code-reviewer F-02 test-weakness minor: the service boundary test compared the union of imports. Adding `database_path` to `tasks.py` survived. Auto-fixed: the test now compares per module and catches it.
- solution-architect F-02 undocumented-decision minor: layer markers re-export nothing, and ADR-04 should record the split. Auto-fixed: a rule line, a fitness test with a failing sample, and task 2.5 (ADR-04's origin and a Consequences bullet, written at archive).
- solution-architect F-03 fitness-gap minor: `TaskChanges.__init__` was exempt from the translation check. Auto-fixed: a fitness test that it only keeps its arguments.
- solution-architect F-04 rule-violation minor: the public handlers had one-line docstrings. Auto-fixed (software engineer): the handler contract is in each handler module's docstring.
- solution-architect note: the README said `cli` imports `domain` only for errors and help text. Auto-fixed (Lead).
- solution-architect note: `TaskService`'s state-change methods list no storage failures in `Raises:`. Dismissed: this predates the change, and the move did not touch these contracts.
- Lead mutation check: the design expected a failures test to catch dropped translation in `TaskChanges`, but only the fitness test did. Closed by code-reviewer F-01's test.
- Lead, process: the maker guard refuses `git mv` and `rm`, so the software engineer could not remove `service.py` and the user removed it by hand. Backlog B-43.
- Lead, process: `tests/unit/test_agent_costs.py::test_report_prints_the_change_table` failed once during a mutation run. Dismissed: it was not reproduced in three isolated runs or in any later full run.
- qa-engineer observation 1: `tq when` gives advice about a title. Already in B-21.
- qa-engineer observation 2: with a corrupt database, `add --due blah` reports the due error first, which no spec states. Backlog: added to B-21.
- qa-engineer observation 3: `STRUCTURE.md` is not in `qa/areas.json`. Dismissed: the areas map product sources, which `STRUCTURE.md` is not.
- qa-engineer observation 4: very long error lines for many unknown IDs. Dismissed: known since R-03 and unchanged by this change.

Second round (new findings go to G2 as they are; the first two were fixed because they only correct this change's own records):

- code-reviewer F-03 contract-drift minor: design, tasks and proposal still said "no assertion changes" and left out the rule files and backlog. Fixed (Lead, the change's own artifacts, marked "corrected during review").
- solution-architect F-01 stale-decision minor: no task recorded the ADR-04 update. Fixed: task 2.5 added.
- code-reviewer F-01 test-weakness minor: `is_one_translation_block` skips every expression statement, not only the docstring, so a bare `self._connection.execute(...)` before the `with` block passes. The Lead's mutation survived the whole suite (1657 passed). Fixed after G2 (test engineer): the helper skips only a leading docstring, and the sample shows a bare call before the block; the mutation now fails `test_every_state_change_translates_its_failures`.
- code-reviewer F-02 readability minor: in the three handler docstrings, `SystemExit` reads as part of the `TqError` entry. Fixed after G2 (software engineer): its own `Raises:` entry.
- solution-architect F-02 rule-violation minor, with the code reviewer's note: the new rule line in `architecture.md` is too broad (the root `tq/__init__.py` holds `COMMAND_NAME`, and "`cli` is one job" no longer reads right). Fixed after G2 (Lead): the rule names the layer markers and the three `__init__.py` entry points (`tq`, `cli`, `domain/due`).
- ux-reviewer and code-reviewer note: `EXIT_REFUSED` and `EXIT_FAILED_OUTPUT` are both 1, with no comment saying why. Fixed after G2 (software engineer): a one-line comment.

## Decisions for you

Answered "accept, fix the four items first": the four were fixed, and the gates were rerun
(1657 passed, 100.00% branch coverage, every other gate green, 0 blocking defects), with no
further review round.

1. The four open second-round items, all minor. I recommend fixing them in this change
   before the commit: one test-engineer run (the checker loophole, with a sample that shows it
   can fail), one software-engineer run (a separate `SystemExit` entry in the three handler
   docstrings, and a one-line comment on the two exit codes that share status 1), and my edit
   of the rule line. Then I rerun the gates, with no further review round. I recommend it
   because this change now routes `TaskChanges` through that checker, and the cost is about
   $0.50. If you would rather not, I file one backlog item for all four.
2. Applied at G1, by your "apply": B-40 stays separate, and its trigger now reads "the next
   change that edits the profile's Paths or `STRUCTURE.md`". Storage makes room with
   `TaskChanges` as `store.changes`.

No ADR is proposed. ADR-04 gains an origin and a Consequences bullet at archive (task 2.5);
that is an addition to it, not a new decision.

## Team cost

`uv run python scripts/agent_costs.py report --change split-cli-service-store` (after `harvest`):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,868,218 | 1.84 | 0.92 |
| qa-engineer | claude-sonnet-5-5 | high | 1 | 1,453,811 | 0.57 | 0.57 |
| software-engineer | claude-sonnet-5-5 | medium | 2 | 623,120 | 0.48 | 0.24 |
| solution-architect | claude-opus-5-5 | medium | 2 | 1,136,424 | 1.20 | 0.60 |
| test-engineer | claude-sonnet-5-5 | medium | 2 | 912,246 | 0.46 | 0.23 |
| ux-reviewer | claude-opus-5-5 | medium | 1 | 124,785 | 0.35 | 0.35 |

Total 4.90 over 10 runs. Lead, `report --run e5b2c344-689a-4699-889a-f4c075a97fef` (a
session total: it also covers a short unrelated question at the start): 18,890,283 tokens,
$7.11. The Lead is 59% of the change's $12.01.

`work --change split-cli-service-store`: every one of the 10 runs has a work record (none
missing or malformed). Each run served B-23 and B-17:

| Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|
| code-reviewer | 2 | 1.84 | - | 6 (6 minor) | 0 |
| qa-engineer | 1 | 0.57 | 2.3 | - | 4 |
| software-engineer | 2 | 0.48 | 1.3 | - | 14 |
| solution-architect | 2 | 1.20 | - | 6 (6 minor) | 0 |
| test-engineer | 2 | 0.46 | 1, 1.2 | - | 5 |
| ux-reviewer | 1 | 0.35 | - | 1 (1 minor) | 0 |

After G2 (the four fixes, then CLOSE), harvested again: agents $5.17 over 12 runs (a
test-engineer and a software-engineer run added, both with work records); Lead session
$8.94. Change total $14.11, the Lead 63%.

## Tier changes

None.

Reply "accept", or say what to change.
