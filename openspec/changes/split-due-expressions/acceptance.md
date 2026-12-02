# Acceptance: split-due-expressions

## Outcome

Nothing changes in how `tq` behaves; the contract is easier to read and to change:

- A new capability `due-expressions` holds the grammar `add --due` and `tq when` share (17
  requirements moved from task-capture), "How a due time is written" (the one statement of
  the format), and "A time repeated by a daylight-saving change means its first instant"
  (your choice; the code already did it: `2027-10-31 02:30` in Berlin is stored as 00:30
  UTC).
- A new capability `task-storage` holds where tasks are kept and how they survive
  interrupts and crashes.
- task-capture keeps the `add` command line and its confirmation (15 requirements);
  task-list, due-preview and four more specs point at the new homes.
- The merged gaps of B-01 are settled: one message for every due time not in the future
  (`tq: The due time <YYYY-MM-DD HH:MM> is in the past or now. It must be in the
  future.`), dated scenarios, "the accepted forms" and "the task database" as the one
  terms, the time-zone-change scenario in task-list.

## Demo

Against a throwaway data directory:

```
$ TZ=Europe/Berlin tq add call --due "2027-10-31 02:30"
added #1  call  (due Sun 31 Oct 2027 02:30)
$ TZ=UTC tq list
#1  -  Sun 31 Oct 2027 00:30  call
$ tq add x --due "2020-01-01 09:00"
tq: The due time 2020-01-01 09:00 is in the past or now. It must be in the future.
```

## Gates

```
ok    uv sync, ruff check, ruff format --check (642 files), mypy (107 source files)
ok    pytest --cov   3827 passed | TOTAL 4404 0 1060 0 100%
ok    traceability, openspec validate (14 passed)
7 of 7 gates passed.
```

QA: the scripted pass ran all 200 scenarios (specs and Gherkin only changed): 200 passed;
after QA-206: 201 of 201, 0 open defects (the QA engineer's runs and the hand-run pass).

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer | opus / medium | 8 | 8 | 0 | 0 | 0 |
| code-reviewer | opus / high | 4 | 4 | 0 | 0 | 0 |
| prompt-auditor (L-54, from polish-task-id-form) | opus / high | 3 | 3 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 defects, 3 observations | - | - | - | - |
| test-engineer (3 runs) | sonnet / low | 0 | - | - | - | - |

No architecture review: no TRIGGER (no source change).

## Findings

Spec review (PROPOSE, `docs/reviews/spec-review/2026-12-02-split-due-expressions.md`): 3
major, 5 minor, all fixed by a second pass of the build script (the past-time rule's
date-only exception, the old terms left in four more specs, the format stated twice, the
format rule against error messages, an unpinned confirmation, a cross-spec reference, the
"due expression" term).

VERIFY:
- code-reviewer F-01..F-04 | minor | fixed: a duplicate step, task_storage.feature word for word with its delta ("the task database"), six THEN lines joined as in their delta, three orphaned steps deleted.
- prompt-auditor F-01 | ambiguous-instruction | major | fixed: L-54's bullet says what each running job guards (a maker run, a QA pass, a gate run).
- prompt-auditor F-02 | unfollowable-step | major | fixed: drafts for a later session go into the plan's rows at CLOSE step 5.
- prompt-auditor F-03 | contradiction | major | fixed: a correction given during a QA pass is recorded right after `qa-end` (lifecycle and the lessons header).
- The overlap scenario's mutation (`fold=1` in `resolve.py`) fails it (01:30 instead of 00:30).

QA (R-35): 201 of 201, 0 open defects; QA-206 pins the overlap with a 2099 date (so its
expected year cannot go stale). Observations: the overlap scenario pins only the list line;
the 03:00 boundary of the repeated hour is not specified; the spec's 2027 example loses its
year in the list in 2027 (the behavior tests use a fixed 2026 clock).

Process (minor):
- The QA engineer ran past its 20-minute time box (64 minutes): it ran the whole pack twice
  and explored the overlap beyond the brief (L-52); the pack takes about 12.5 minutes.
- `qa-end`'s baseline check failed: the Lead's cost report harvested the ledger
  (`docs/team/agent-runs.csv`) during the QA window. Nothing the scenarios read changed; the
  Lead ran `qa-end`'s full pass and defect check by hand (201 of 201, 0 open, 0 blocking). The new L-54 wording
  names this case.

## Maker edits to watched paths

None.

## Decisions for you

None.

## Decisions made for you

- The overlap rule's QA scenario uses 2099 instead of the spec's 2027 example (the QA
  engineer's choice, kept): a dated expected line must not go stale.
- "the accepted forms" and "the task database" chosen as the one terms (B-02's merged
  item), applied in every spec that used the other.

## Team cost

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 1 | 1,285,188 | 0.97 | 0.97 |
| prompt-auditor | claude-opus-5-5 | high | 1 | 283,313 | 0.46 | 0.46 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 2,182,233 | 0.06 | 0.06 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 338,612 | 0.65 | 0.65 |
| test-engineer | claude-sonnet-5-5 | low | 3 | 1,404,487 | 0.75 | 0.25 |

Total 2.88 over 7 runs. Lead: about $11.83 (the session's total rose from $28.99 to
$40.82, including the R-07 timing scripts and the QA timing run). The prompt audit has no
backlog item (`no item`): it audited the team files of the previous change. Every run has a
work record.

Estimate against actuals:
- Size: large as estimated by spec volume (7 delta specs, 95 scenarios moved), though no
  code changed.
- Cost: about $14.7, under $28-50: no software-engineer run, one migration run, and the
  deltas built by a script.
- Time: about 72 minutes from G1 (10:35) to this report, inside 30-80.

## Tier changes

None.

Accepted by the Lead under L-53.
