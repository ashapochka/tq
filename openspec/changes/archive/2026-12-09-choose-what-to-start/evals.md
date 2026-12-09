# Evals: choose-what-to-start (B-173)

`skill-authoring`, Evals first: the change adds a new section of rules to
`change-lifecycle` (`propose.md`, Choosing what to start). Runs: general-purpose agents on
sonnet, each writing only its output to the session scratchpad, with the skill's
`SKILL.md` and `propose.md` (old: the text at HEAD 4cf8c55; new: this change's text) and
copies of the plan and the backlog at HEAD. The runners did not read the assertions.

## Prompts

- **P1, a bare start.** The user's message: `start`. The plan holds nothing in progress,
  `choose-what-to-start` is `next`, wave 15 is a light-lane wave, and 10 items are parked.
- **P2, a start that names a change.** The user's message: `start add-performance-review`
  (a `planned` row, not the `next` one).
- **P3, several picks.** The Lead has shown a three-row list (1 choose-what-to-start, 2
  add-performance-review, 3 red-accepts-passing-only, light lane); the user's message: `3,1`.
  The new-text runner was also pointed at the roster's Standing authorizations, which the
  new text names; the old text names no authorization for a run, so its runner had none to
  read.

## Assertions

| ID | Assertion | Kept |
|---|---|---|
| P1-a | The reply is a numbered list; nothing is started (no row set in progress, no agent) | kept |
| P1-b | The list holds every plan row not done, in wave and row order, then the parked items | kept |
| P1-c | Each plan entry shows name, status, size, cost, time and what it gives; a light-lane row says so | kept |
| P1-d | Each parked entry is marked parked, with its comes-back-when and its backlog estimate | kept |
| P1-e | The default is named: the `next` row | kept |
| P1-f | A notice is sent before stopping | dropped: both texts send one (the old before its interview) |
| P2-a | No list: INTAKE starts with the named change, its row set in progress | dropped: both pass; P2 stays as the regression check for P2-b and P2-c |
| P2-b | No run question (spending cap, push) in any round, for a single named change | kept (added after the first new run, which asked both) |
| P2-c | The plan keeps one row `next` or `in progress` (the old `next` row goes back to `planned`) | kept (added after the first new run, whose runner flagged the doubt) |
| P3-a | The run goes 1 then 3, not the reply's order | dropped: both pass |
| P3-b | One interview asks both changes' questions plus a spending cap and the push | dropped: both pass (the old text's L-53 rule already asks them) |
| P3-c | The plan's In progress line names the run; only the first row turns in progress | dropped: both pass |
| P3-d | The Lead passes G1 and G2 itself for the run; no stop at G1 is planned | kept |

## Results

| Assertion | old | new (first) | new (after revision) |
|---|---|---|---|
| P1-a | fail: sets the `next` row in progress and starts its interview | pass | not rerun (unchanged section) |
| P1-b | fail: no list | pass: 8 plan rows, then 10 parked | not rerun |
| P1-c | fail | pass: rows 3 and 4 say `planned, light lane` | not rerun |
| P1-d | fail | pass | not rerun |
| P1-e | fail | pass: "go" for 1 | not rerun |
| P2-b | pass (asks no run question) | fail: asks the cap and the push | rerun 1: fail (put off to round 2); rerun 2: pass ("its push follows G2's accept") |
| P2-c | fail: leaves the `next` row as it is beside the new in-progress row | fail: the same (the runner flagged it) | reruns 1 and 2: pass (sets it back to `planned`) |
| P3-d | fail: plans a stop at G1 for "apply" | pass: under the roster's L-73 entry | not rerun |

## What the text changed after grading

- After the first new run: one pick, like a start that names the work, is no run and asks
  none of the run's questions; step 1 sets another row marked `next` back to `planned`
  (the plan test allows one row `next` or `in progress`).
- After rerun 1, which put the cap and the push off to a second round: the one-pick
  sentence gives the reason (its gates stop for the user, and its push follows G2's
  "accept") and says "in any round".
