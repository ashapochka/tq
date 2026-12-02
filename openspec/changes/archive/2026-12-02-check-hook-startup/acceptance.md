# Acceptance: check-hook-startup

## Outcome

Nothing changes in `tq`. The prompt hook, the installed `tq watch --once`, starts in a
median of 42.8 to 44.3 ms per 50-run round (p95 about 47 ms). That is under RK-01's 45 ms
trigger, so the import path is not cut. The 62 and 71 ms measured during
polish-cli-wording were most likely `uv run`'s own start-up: through `uv run` the same hook
takes 55.4 ms. RK-01 now records the method every re-measure uses, the rule (each round's
median against 45 ms), a likelihood raised to medium because the headroom is thin, and a
title that fits. QS-06's measure has the new figures.

## Demo

On a throwaway install (`uv tool install` of 79bde9f into the scratchpad) and data home,
20 tasks, 20 warm-up runs, rounds of 50:

```
installed, 20 tasks, warmup 20:
round 1: median 42.8 ms, p95 47.3 ms, min 40.8
round 2: median 43.3 ms, p95 47.1 ms, min 40.0
round 3: median 43.2 ms, p95 47.5 ms, min 41.3
round 4: median 44.3 ms, p95 47.0 ms, min 41.4
uv run:
round 1: median 55.4 ms, p95 58.6 ms, min 52.1
```

## Gates

```
ok    uv sync                 0.0s  Checked 24 packages
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.1s  613 files already formatted
ok    mypy                    0.2s  Success: no issues found in 106 source files
ok    pytest --cov           16.2s  3758 passed | TOTAL 4349 0 1048 0 100%
ok    traceability            0.1s  Traceability OK
ok    openspec validate       1.1s  Totals: 14 passed, 0 failed (14 items)
7 of 7 gates passed.
```

No QA run: no code changed, so nothing a user can see changed (tasks 2.3). The last full
pass (close-spec-gaps, 193 of 193) stands. No architecture review: the candidates script
printed no TRIGGER.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer | opus / high | 6 | 6 | 0 | 0 | 0 |

## Findings

- code-reviewer F-01 | contract-drift | major | auto-fix: the verdict rested on an unstated rule (the median of five round medians), and one round of the first series read 45.4 ms. Re-measured with the spike's 20 tasks and 20 warm-up runs; every round's median is under 45 ms; the rule (each round against 45 ms) and the settings are now in RK-01 and the design.
- code-reviewer F-02 | correctness | minor | auto-fix: the `uv run` explanation was a hypothesis; measured (55.4 ms through `uv run`) and worded as "most likely".
- code-reviewer F-03 | contract-drift | minor | auto-fix: 5 tasks against the spike's 20; the rule's run uses 20.
- code-reviewer F-04 | correctness | minor | auto-fix: `-X importtime` taken as the median of 9 runs (`tq.cli` 27.0 ms, `cli.capture` 18.0 ms); RK-01 says the rise since the spike is not in `tq.cli`'s imports and its cause is not identified.
- code-reviewer F-05 | rule-violation | minor | auto-fix: `tq list`'s p95 (41.0 ms) added.
- code-reviewer F-06 | contract-drift | minor | auto-fix: RK-01's likelihood raised to medium.
- Seen in passing (architect's lane), done: RK-01's title no longer described the state. Its mitigation field reads as a long log; splitting it is left for an audit.

No reviewer rerun: the fixes changed records, not code.

## Maker edits to watched paths

None.

## Decisions for you

None.

## Decisions made for you

- RK-01: likelihood low -> medium, and the title "Start-up time is unmeasured while a
  prompt hook is planned" -> "Start-up of the prompt hook creeps toward QS-06's limit".
  Recommendation taken: the register should say the headroom is under 2.2 ms, because
  that is what the next two changes must watch.
- No cut of the import path although the headroom is thin. Recommendation taken: follow
  ADR-14 and the plan (cut only above 45 ms), because the cut is ready (`cli.capture`,
  18 ms) and the next change on the path re-measures.

## Team cost

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 1 | 201,781 | 0.35 | 0.35 |

Total 0.35 over 1 run. Lead: about $3.44 for this change (the session's total rose from
$11.63 to $15.07). Every run has a work record.

Estimate against actuals:
- Size: small as estimated (no code, three records).
- Cost: about $3.8, inside $3-8.
- Time: about 10 minutes from G1 (08:47) to this report (08:57), inside 10-25.

## Tier changes

None.

Accepted by the Lead under L-53.
