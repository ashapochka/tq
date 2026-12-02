# Acceptance: polish-task-id-form

## Outcome

- `tq 3 done` (and `undo`, `rm`, `restore`, `purge`, or `dup` after one ID) ends its usage
  error with `tq: to run done on these tasks, write: tq done 3`, exit status 2. The other
  words keep their order and are written for the shell (`tq rm 1 '#2' 3`). (B-105)
- `tq 3` and purge's list, question and refusals no longer wait while another program
  writes; erasing after a `y` still waits and says the database is busy. (B-104)
- The command-line parser's own error lines follow the quoting rule: `unrecognized
  arguments:` escapes control characters, and `ignored explicit argument 'don't'` uses
  single quotes. Every parser is now a `CommandParser`, and a fitness test keeps it so.
  (B-108)

## Demo

Against a throwaway data directory:

```
$ tq add first; tq 1 done
added #1  first
usage: tq ID [ID ...] [--due WORD [WORD ...]]
tq: error: argument ID: 'done' is not a task ID. Write the number, like 3 or #3.
tq: to run done on these tasks, write: tq done 1
[exit 2]
$ tq 4 dup --due nov 25
...
tq: to run dup on these tasks, write: tq dup 4 --due nov 25
$ tq list --done="don't"
usage: tq list [-h] [--done | --bin]
tq list: error: argument --done: ignored explicit argument 'don't'
```

## Gates

```
ok    uv sync, ruff check, ruff format --check (625 files), mypy (107 source files)
ok    pytest --cov   3825 passed | TOTAL 4404 0 1060 0 100%
ok    traceability, openspec validate (14 passed)
7 of 7 gates passed (after the second-round fixes and the QA log heading fix).
```

QA: the first scripted pass ran on code that the first review round then changed, so I
stopped it (to add B-109, which the user asked for, and because it had to run again).
On the fixed code: 193 scenarios, 192 passed; QA-135 expected purge to wait for the lock
before refusing a task not in the bin, which the new contract changes; QA updated it. QA
added QA-199 to QA-205. After QA: 200 of 200 passed, 0 open defects; `qa-end`'s pass is
in the CLOSE commit message.

RK-01's re-measure: `watch --once` round medians 42.4-42.8 ms with this change, HEAD
41.7-42.6 ms in the same sitting: unchanged.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer | opus / medium | 5 | 5 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 9 | 9 | 0 | 0 | 0 |
| solution-architect review (2 runs) | opus / medium | 6 | 6 | 0 | 0 | 0 |
| ux-reviewer | opus / medium | 2 | 1 | 0 | 0 | 0 (1 kept as specified, below) |
| prompt-auditor (2 runs) | opus / high | 7 | 7 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 defects, 3 observations | - | - | - | - |
| software-engineer (2 runs) | sonnet / medium | 2 test-disputes, 2 gaps | 4 | 0 | 0 | 0 |
| test-engineer (5 runs) | sonnet / low | 0 | - | - | - | - |

## Findings

Spec review (PROPOSE, `docs/reviews/spec-review/2026-12-02-polish-task-id-form.md`):
F-01 major (the hint's quoting against program-help's), F-02 major (the lock scenario
could not see unsaved changes), F-03, F-04, F-05 minor; all fixed in the delta (F-05 at
archive: program-help's Purpose).

BUILD:
- software-engineer F-01, F-02 | test-dispute | major: the inheritance rule and the
  shared-cli-modules list refused `CommandParser`; see Decisions made for you.
- software-engineer F-03, F-04 | gap | minor: an import order and the design's code
  block; fixed.

VERIFY, round 1:
- code-reviewer F-01 | correctness | major | fixed: the `dup` hint counted due-time numbers (`nov 25`) as task IDs; now the leading IDs plus those right after the command; D3 corrected; red-then-green test.
- code-reviewer F-02, F-03 | test-weakness | minor | fixed: tests over the five commands and the first-word rule; both proposed mutations now fail tests.
- code-reviewer F-04 | readability | minor | fixed: one private `_transaction` helper for both transaction kinds.
- code-reviewer F-05 | simplification | minor | fixed: one "exits with status N before the lock is released" step.
- solution-architect F-01, F-02, F-03 | minor | fixed: storage.md says when to use `read_transaction`, ADR-02 got a dated line, and three fitness tests (no write SQL in a read transaction, `_ID_COMMANDS` against the dispatch table, `ArgumentParser` imported or called); RK-04 amended, RK-19's figure updated.
- ux-reviewer F-01 | minor | fixed: the README says erasing still waits.
- ux-reviewer F-02 | minor: the hint copies options the target command does not take; see Decisions made for you.
- prompt-auditor F-01, F-02, F-03 | minor | fixed: the rule lines say when `escaped` replaces `quoted` and what the parser test finds; the R-07 bullet names its data and output.

VERIFY, round 2 (reruns), all minor except one, all fixed with no third review:
- code-reviewer F-01..F-04: purge's `nargs="*"` now compared (the mutation dropping `purge` from `_ID_COMMANDS` fails the fitness test), the read-transaction block count guard (≥2), the test's name, `ap.ArgumentParser` caught.
- solution-architect F-01..F-03: the same parser gap, storage.md names its test and blind spot, RK-04's statement made one If/then sentence and its review names the scenario; the write-SQL mutation in `erasure.bin_tasks` fails the fitness test.
- prompt-auditor F-01 | unfollowable-step | major: the R-07 bullet named per-scenario QA times the runner does not record; reworded (a scratchpad timing script around `scripts/qa_lib`, the runner unchanged), as the Lead's recommendation under L-53. F-02..F-04 minor: the Artifact tool named with a fallback, the parser rule's spellings, the user's output choice moved to L-53's evidence.

QA observations (low): the `dup` hint does not check that the task exists (QA-200 pins
that); the runner joins a typed answer to the next line; no scenario pins the `undo`,
`restore`, `purge` hints (unit tests do). Process: QA-34's log heading lacked its `|
commit:` field; the Lead added it (a check in `tests/unit/test_qa_files.py` caught it);
the QA engineer also ran scratch probes the brief did not ask for (L-52), cheaply.

Process (Lead, minor): no run passed its time box. The Lead stopped one QA pass by hand
(B-109); `pkill -f` also matched its own shell (exit 144), with no harm.

## Maker edits to watched paths

- `tests/unit/test_architecture_rules.py`: new fitness tests (`test_every_parser_is_a_command_parser`, `test_no_write_sql_inside_a_read_transaction_of_storage`, the two `_ID_COMMANDS` tests) and the inheritance exception `ALLOWED_PAIRS = {("CommandParser", "argparse.ArgumentParser")}` plus `command_parser` in `SHARED_CLI_MODULES`, both decided by the Lead (below); no existing check loosened otherwise.

## Decisions for you

None.

## Decisions made for you

- The "no inheritance for code reuse" rule allows exactly `CommandParser(argparse.ArgumentParser)`. Recommendation taken: overriding `error` is argparse's documented hook, the only way to fix the parser's own lines in one place; the architect agreed.
- `command_parser` counts as a shared cli module (ADR-25). Recommendation taken: it is the tool every parser is built with, not a command.
- The hint copies every other word, as the spec says, even an option the target command does not take (`tq 3 done --due fri` suggests `tq done 3 --due fri`, whose own usage error then explains). Recommendation taken: keep the approved contract; the case is rare.
- RK-04 amended (argparse's wording of `ignored explicit argument`), RK-19's figure updated, RK-01 re-measured: register changes accepted under L-53.

## Team cost

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,396,454 | 1.68 | 0.84 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 1,147,003 | 1.20 | 0.60 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 2,349,634 | 0.06 | 0.06 |
| software-engineer | claude-sonnet-5-5 | medium | 2 | 1,268,614 | 0.57 | 0.28 |
| solution-architect | claude-opus-5-5 | medium | 2 | 705,432 | 1.13 | 0.56 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 105,821 | 0.35 | 0.35 |
| test-engineer | claude-sonnet-5-5 | low | 5 | 2,914,544 | 1.30 | 0.26 |
| ux-reviewer | claude-opus-5-5 | medium | 1 | 163,036 | 0.40 | 0.40 |

Total 6.69 over 16 runs (the last round-2 test-engineer run was harvested after the report).
Lead: about $13.92 for this change (the session's total rose from $15.07 to $28.99,
including the user's messages, the B-109 and L-54 records and the backlog research for the
grooming). Every run has a work record.

Estimate against actuals:
- Size: medium as estimated (about 30 files).
- Cost: about $20.6, inside $11-24.
- Time: about 60 minutes from G1 (09:08) to this report, inside 35-75.

## Not audited in this change

L-54 (the user's correction during VERIFY: work in parallel, explore ahead instead of
idling) and its line in `change-lifecycle` (Starting agents) were written after this
change's prompt audits; split-due-expressions' prompt audit covers them.

## Tier changes

None.

Accepted by the Lead under L-53.
