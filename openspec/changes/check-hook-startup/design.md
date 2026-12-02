# Design

## Interview

Held on 2026-12-01, before the unattended run of the rest of wave 3 (L-53): if `tq watch
--once` is above 45 ms median and importing `cli.capture` only when needed does not bring
it under, the Lead cuts other plainly avoidable imports, then records the figure and a new
trigger in RK-01 and carries on. The measurement came in under 45 ms, so that branch did
not run.

## Method

ADR-14's spike method, on this machine (WSL), warm file cache, with the settings every
re-measure uses (code review F-01, F-03):

1. `UV_TOOL_DIR=<scratch>/tools UV_TOOL_BIN_DIR=<scratch>/bin uv tool install .` at HEAD
   79bde9f: the installed command, not `uv run`, and not the user's own install.
2. A data home in the scratchpad with 20 tasks due in 1 to 20 days, so nothing is due (the
   spike's 20 tasks).
3. A timing script runs the command 20 times to warm up, then 50 times per round, and
   prints each round's median and p95 (the 48th of 50 sorted) of the wall time of
   `subprocess.run`.
4. The rule: each round's median is compared with 45 ms, as ADR-14 reads ("above 45 ms
   median"); one round above it trips RK-01.

## Figures

| Command | Setting | Round medians ms | p95 ms |
|---|---|---|---|
| `tq watch --once` | 20 tasks, 20 warm-ups (the rule's run) | 42.8, 43.3, 43.2, 44.3 | 47.0 to 47.5 |
| `tq watch --once` | 5 tasks, 3 warm-ups (first series) | 45.4, 43.4, 42.6, 42.0, 41.7 | 44.0 to 49.2 |
| `tq watch --once` through `uv run` | 20 tasks, 5 warm-ups | 55.4 | 58.6 |
| `tq list` | 5 tasks, 3 warm-ups | 39.6 | 41.0 |
| interpreter alone (`python -c pass`) | 30 runs | 7.5 | - |

The first series fell steadily from round to round: 3 warm-up runs were too few, so the
rule's run uses 20. Through `uv run` the hook takes about 12 ms more, which explains most
of the 62 and 71 ms of polish-cli-wording (code review F-02).

`-X importtime` for `tq watch --once`, median of 9 runs: `tq.cli` 27.0 ms cumulative, of
which `tq.cli.capture` 18.0 ms. The spike read 30 and 21.7 ms, so the rise in wall time
since the spike (37.8 to about 43 ms) is not in `tq.cli`'s imports; its cause is not
identified (code review F-04).

## Decision

Every round of the rule's run is under 45 ms (the highest is 44.3 ms). So, as planned (and
as ADR-14's "What would change this" says), the import path is not cut. The figures, the
method and the rule go to RK-01 and QS-06. RK-01's likelihood rises from low to medium:
the rounds sit 0.7 to 2.2 ms under the trigger (code review F-06). Its title becomes
"Start-up of the prompt hook creeps toward QS-06's limit": the start-up is no longer
unmeasured and the hook has shipped.

What would change this: the next change that adds an import on the hook's path
re-measures with this method. If one round is above 45 ms, `cli.capture` is imported only
for `add` and `when` (18 of `tq.cli`'s 27 ms).

## Test strategy

No code changes, so no test changes. The gates still run.

## Estimate

Counted: one measurement and two records, no task group for the makers; reviewers: one
code-reviewer run on the records diff. Size **small**. Comparable: the light-lane fixes
and B-103's own estimate. Range **$3-8, 10-25 min** from G1 to G2 (the plan's estimate).

## Risks

RK-01 stays `mitigating`, now medium/medium. Headroom is 0.7 to 2.2 ms per round. The
two changes left in this run (polish-task-id-form, split-due-expressions) touch modules on
the path. Each of them re-measures if it adds an import there (RK-01's trigger).
