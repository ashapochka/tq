# Design: calibrate-estimates

## Context

- B-148. Tooling (team core); no product behavior, no spec, no subject matter expert.
- `scripts/team/team_lib/estimates.py` holds `Estimate` (fields `cost`, `cost_low`,
  `cost_high`, `minutes`, `minutes_low`, `minutes_high`); `team_lib/kpis.py` holds
  `windows(estimates, size)`; `agent_kpis.py` holds `kpis_action` and `_shown`;
  `agent_args.py` holds `hidden_paths()`.
- `docs/team/kpis.md` defines the window of 8 changes. Today's figures: cost ratio 0.66 then
  0.62, time ratio 0.50 then 0.31.
- research-team-skills, Proposal, rank 3.

## Decisions

### D1 The module `scripts/team/team_lib/estimate_bias.py` (standard library only)

- `WINDOW = 8`.
- `@dataclass(frozen=True) class Spread: below: int; inside: int; above: int; ratio: float | None`
- `spread(window: list[Estimate], measure: str) -> Spread`. `measure` is `"cost"` or
  `"minutes"` (the `Estimate` fields `cost`/`cost_low`/`cost_high` and
  `minutes`/`minutes_low`/`minutes_high`). Only rows with both an actual and a range count.
  below: actual < low; above: actual > high; inside otherwise (bounds inclusive). ratio: the
  `statistics.median` of actual / ((low + high) / 2); `None` when no row counts.
- `correction(ratios: list[float | None]) -> float | None`: looks at the last two entries;
  `None` when there are fewer than two or either is `None`; when both are below 0.80 it
  returns the larger of the two; when both are above 1.25 the smaller; otherwise `None`.
  (The conservative factor: the one closer to 1.)
- `bias_lines(estimates: list[Estimate], size: int = WINDOW) -> list[str]`: windows cut with
  `kpis.windows(estimates, size)` (oldest first, counted back from the newest), then exactly:
  - `| Changes | Cost below | Cost inside | Cost above | Cost ratio | Time below | Time inside | Time above | Time ratio |`
  - `|---|---:|---:|---:|---:|---:|---:|---:|---:|`
  - one row per window: Changes as the KPI table numbers windows (`1-8`, a one-change window
    `9`), counted from 1; ratio with two decimals, `-` when `None`.
  - an empty line, then `Ratio: the median of the actual over the middle of its estimate's range, among the window's changes with both. Below, inside and above: the actual against the range.`
  - an empty line, then one line each for `Cost` and `Time`:
    - a factor: `Cost correction: x0.66 (the two newest windows' ratios, 0.66 and 0.62, are both below 0.80).`
      (or `both above 1.25`); the ratios printed in window order, older first, two decimals;
      the factor two decimals.
    - none, two ratios: `Cost correction: none (the two newest windows' ratios, 0.97 and 1.10, are not both below 0.80 or both above 1.25).`
    - none, fewer: `Cost correction: none (fewer than two windows have a ratio).`
  - With no rows at all: the header lines, no window rows, then the legend and both "fewer"
    lines. The `Time` lines read `Time correction: ...`.

### D2 The `bias` action

`uv run python scripts/team/agent_costs.py bias`.

- A hidden option `--estimates` (default: the carried records folder's `estimates.md`),
  added to `hidden_paths()` in `agent_args.py` next to `kpis`.
- `bias_action(args: argparse.Namespace) -> int` lives in `agent_kpis.py` (the KPI side),
  registered in `main`'s actions in `agent_costs.py` and in `parse`'s choices; the module
  docstring's Usage gains `bias` and one sentence on it.
- Output: first line `Estimate bias of the estimates record (<path>), windows of 8 changes, oldest first`,
  where `<path>` is relative to the repository when inside it, as `_shown` does; an empty
  line; then `bias_lines`. Exit 0.
- An unreadable or malformed record prints `cannot read the estimates record: <error>` and
  returns 3; nothing else is printed.

### D3 The skill and record edits (the Lead's lane)

Small edits: no evals (`skill-authoring`).

- `effort-estimation`, Range, a step 5: multiply both bounds of the cost range and of the time
  range by the estimates record's `Correction` line (set at each retro from the `bias`
  action), round cost to whole dollars and time to 5 minutes, and name the factors in the
  design's `## Estimate`; a factor of `none` leaves the range as it is. "Estimate a backlog
  item" takes the correction too ("as above").
- `team-retro` step 1: the drafter also runs `bias` and returns its output; step 2: the Lead
  sets the estimates record's `Correction` line from `bias`'s two correction lines; step 6:
  the retro-log entry carries the bias table.
- `docs/team/estimates.md` introduction gains: `Correction: cost x0.66, time x0.50 (set by calibrate-estimates on 2026-12-08 from the agent costs script's `bias` action; each retro sets it again, team-retro step 2).`
  The Lead fills the figures from the script's real output at group 3.
- `docs/team/profile.md`, Scripts: the agent costs line gains `bias`, the estimate misses and
  the correction per window of 8 changes.

### D4 Tests (unit, `tests/team/unit/`)

- `test_estimate_bias.py`: `spread` counts below/inside/above with inclusive bounds; rows
  without an estimate or an actual are left out; the ratio is the median; `None` with no
  row. `correction`: both below 0.80 gives the larger; both above 1.25 the smaller; mixed
  gives `None`; one at exactly 0.80 gives `None`; fewer than two gives `None`; a `None`
  among the last two gives `None`. `bias_lines`: exact lines for two windows (one short), for
  each correction form, and for no rows. Rows come from a helper like `test_kpis.py`'s `est`.
- `test_agent_costs_bias.py`: `agent_costs.main(["bias", "--estimates", <tmp file>])` prints
  the header with the path and the table and returns 0; a malformed record returns 3 with the
  message; the path is shown relative to the repository when inside it (monkeypatch
  `agent_kpis.repository` as `test_agent_costs.py` does for `kpis`).
- **Red.** Both files fail at import or on the missing `bias` choice (the module does not
  exist).

### D5 Corrected during VERIFY (code review and prompt audit)

- D1: `correction` compares each ratio rounded to two decimals with the limits, so the
  printed figures and the verdict agree (code review F-08). A row whose range's middle is
  0 still counts in below, inside and above but gives no ratio, so a `0-0` range cannot
  divide by zero (F-03). `spread` reads a row's three values with `analysis.py`'s range
  reader, made public as `range_and_actual(estimate: Estimate, measure: str) -> tuple[float,
  float, float] | None` (named in its tuple's order, second-round F-04), and `bias_lines` numbers the windows with `kpis.py`'s
  `window_numbers(first: int, last: int) -> str` (made public from `_numbers`); `_correction_line`
  checks for fewer than two ratios before it calls `correction` (F-07; second-round F-02).
- D2: `measures_action` moves from `agent_costs.py` to `agent_kpis.py` as well, unchanged:
  with `bias` added, `agent_costs.py` went over the scripts' size limit of 200 lines
  (corrected during apply; F-06).
- D3: the retro multiplies each current factor by the one `bias` prints and keeps it where
  `bias` prints none, since `bias` measures against ranges the current factors already
  corrected; setting the printed factor alone would switch the correction on and off at
  alternate retros (code review F-01, the prompt audit's seen-in-passing). The drafter's
  guard (`scripts/guard_draft.py`, the Lead's lane) and `drafter.md` allow `bias`, which
  `team-retro` step 1 has the drafter run (F-02). The retro commits the estimates record
  (prompt audit F-01); the backlog-item section applies Range step 5 (F-02, code review F-05).

## Interview

2026-12-08, before the unattended run (L-70). Question: how does the retro get the misses and
the ratio? Answer: "A script prints them" (over "skill text only"). This adds the devops
task group.

## Test strategy

- **Unit, `tests/team/unit/`:** D4's two files. No behavior or end-to-end test: `tq` does not
  change.
- **Gates:** ruff (`--no-cache`), mypy strict, 100% branch coverage of `src/` and `scripts/`
  (the new module and action are covered by D4), traceability, `openspec validate --all --strict`.
- **Package tree:** `scripts/team/team_lib/` gains `estimate_bias.py`; neither the README nor
  `STRUCTURE.md` lists that folder's modules, so no tree changes.
- **Abstractions:** `spread` has two callers (cost and time in `bias_lines`); `correction`
  has two (cost and time); `bias_lines` has two (the action and its tests of the exact text).

## Estimate

Size: small to medium, judged medium (two maker groups and about 10 files). Estimate: $6-12,
30-60 min from G1 to G2 (the user-approved plan figure). Comparables: check-skill-standard
(small, $6.84, 14 min), add-skill-authoring-skill (medium, $12.51, 20 min),
close-spec-review-findings-3 (medium, $10.81, 37 min). No correction applied: the factor
this change introduces does not exist yet.

## Risks

None above low. One low-likelihood, low-impact risk for this change only: a correction from a
window that mixes kinds of change (harness and product) shifts a range the wrong way. The
answer is the conservative factor (the one closer to 1) and the retro's judgment. No
register entry.
