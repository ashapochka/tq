# Proposal

## Why

During polish-cli-wording the Lead measured `tq watch --once` (the prompt hook) at a
median of 62 ms in the working tree and 71 ms at HEAD. That is above RK-01's 45 ms trigger
and near QS-06's 50 ms, but the method was quicker than ADR-14's spike, which measured
37.8 ms (B-103). Either start-up grew, or the method differed. The plan says: measure the
installed command as the spike did; above 45 ms, import `cli.capture` only when needed;
otherwise settle RK-01's trigger.

## What Changes

- Measured on 2026-12-02 as the spike did (HEAD 79bde9f installed with `uv tool install`
  into a throwaway tool folder, 20 tasks, nothing due, 20 warm-up runs, rounds of 50):
  `tq watch --once` round medians 42.8, 43.3, 43.2 and 44.3 ms, p95 47.0 to 47.5 ms.
  Through `uv run` the same hook takes 55.4 ms, which explains most of the earlier 62 and
  71 ms. Every round is under 45 ms, so, as planned, no code changes.
- Records only: RK-01 gets the figures, the method and the rule (each 50-run round's
  median against 45 ms), a likelihood raised to medium and a title that fits; QS-06's
  measure gets the figures; ADR-14's "What would change this" stays as it is (the 45 ms
  rule held).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: records only (`skip_specs: true`).

## Impact

- Code: none.
- Records: `docs/architecture/risks.md` (RK-01), `docs/architecture/drivers.md` (QS-06).
- Decisions: no ADR; ADR-14's threshold held.
- Backlog: completes B-103.
- Risks: RK-01's headroom is 0.7 to 2.2 ms per round: the next import on the hook's path
  may cross it (design, "Risks").
