# Acceptance: offload-verify-checks

## Outcome
VERIFY's mutation checks no longer run in the Lead's context. The Lead gives one background
run of a general-purpose agent on sonnet, in its own git worktree, every mutation of a round
together with the main tree's `git status` lines; the run copies the uncommitted change into
its worktree, checks that each named test passes there unmutated, runs each mutation as
`mutation-spot-check` says, and reports CAUGHT or SURVIVED per mutation. The Lead removes the
worktree afterwards (`.gitignore` leaves `.claude/worktrees/` out). When a round brings more
than two fixes to files only the Lead may edit, the `drafter` returns their old and new text.

## Demo
Two real runs during this change, on calibrate-estimates' committed code:
- Trial 1 (first wording): 2 of 2 mutations caught (`LOW_LIMIT` 0.80 to 0.81, `HIGH_LIMIT`
  1.25 to 1.24, both by `test_correction_at_exactly_the_limits_is_none`); it showed three
  gaps: the worktree guard refuses `git -C <main tree>`, its work record was not in the
  standard form, and the copy kept the worktree from being removed.
- Trial 2 (corrected wording): worktree matched (its `git status` equal to the main tree's
  change), baseline 2 passed; 2 of 2 caught (`max` to `min` in `correction`, by
  `test_correction_with_both_below_is_the_larger`: `assert 0.62 == 0.66`; `window_numbers`
  always a range, by `test_window_numbers_names_one_change_or_a_range`: `assert '3-3' ==
  '3'`); files restored byte-identical; standard work record; worktree and branch removed.

## Gates
Last full gate: ok uv sync; ok ruff check; ok ruff format --check (1002 files); ok mypy (160
source files); ok pytest --cov (5987 passed, 100% branch coverage); ok traceability; ok
openspec validate (16 passed). 7 of 7 gates passed. The first `verify` run failed 2 tests
(`verify.md` over 100 lines without a table of contents); the Lead added one and the rerun
passed 7 of 7, no TRIGGER. QA pack (`qa-end`): 218 scenarios: 218 passed, 0 known, 0 failed,
0 fixed?; 0 open defects, 0 blocking.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| prompt-auditor (2 runs) | opus / high | 5 (2 major, 3 minor) | 5 | 0 | 0 | 0 |
| general-purpose mutation (2 runs) | sonnet / medium | 0 (4 of 4 mutations caught) | - | - | - | - |
| qa-engineer (1 run, R-59) | haiku / high | 0 | - | - | - | - |

## Findings
Prompt-auditor, round 1:
- F-01 unfollowable-step major: the run's own worktree would be listed by the main tree's `git status` and copied into itself; auto-fixed by the Lead (`.gitignore` leaves `.claude/worktrees/` out; the Lead gives the `git status --porcelain --untracked-files=all` lines).
- F-02 contradiction major: the copy keeps the Agent tool from removing the worktree, and no step removed it; auto-fixed (the Lead removes worktree and branch; design D1 corrected).
- F-03 unfollowable-step minor: the skill named only by name to an agent that loads no skills; auto-fixed (named by path).
- F-04 ambiguous-instruction minor: step 5's "no leftover change" reads wrong in a worktree; auto-fixed (compare with a saved copy).
Round 2:
- F-01 ambiguous-instruction minor: "save a copy" came after the mutation; auto-fixed (steps 1, 4 and 5).
- Seen in passing: design D1's brief list described the old brief; auto-fixed.
Trial-run findings (the Lead's): the run cannot run git against the main tree, its work record was malformed, the worktree stayed: all three fixed in the same edit as F-01 and F-02.

Decisions made for you:
- No code-reviewer run: the diff holds only instruction files and `.gitignore`, which the prompt audit covers, and no code or test to review; task 2.2 planned one.
- The mutation trials used calibrate-estimates' committed code, since this change has no code of its own.

Process: trial 1's run has no work record (malformed; its brief named the skill by path, which led to the fix); trial 1's worktree was left behind and removed by the Lead. No time-box overrun (0 of 6 runs). The watchdog ran for the whole unattended stretch; no notice failed. Reinstalls: none.

## Maker edits to watched paths
None: no maker ran; the Lead edited `.claude/skills/change-lifecycle/verify.md`,
`.claude/skills/mutation-spot-check/SKILL.md`, `.claude/agents/code-reviewer.md` and
`.gitignore`.

## Decisions for you
None.

## Team cost
Agents: drafter 1 run $0.15; general-purpose (mutation) 2 runs $0.31; prompt-auditor 2 runs
$0.95; qa-engineer 1 run $0.01. Total $1.42 over 6 runs. Lead session $9.91 (it also closed
calibrate-estimates and added B-165 and B-166 at the user's requests, so it overstates this
change).

KPIs of offload-verify-checks:
- Turnaround: 8 min from G1, estimate 10-15: met
- Cost per change: $11.33 (agents $1.42, Lead session $9.91), estimate $5-9: not met. Cause:
  the Lead session figure holds calibrate-estimates' CLOSE and two backlog additions; the
  change's own agents cost $1.42.
- Escaped defects: counted at retros, once found
- QA pack time: no qa-end pass recorded (the `qa-end` call ran in the background: 104 s)
- QA engineer time: 0.8 min: met (≤ 20 min)
- Lead's share of cost: 87%: not met (≤ 50%). Cause: no maker run (a Lead-lane change), and
  the session's other work. The mutation runs this change adds cost $0.12-0.18 each on
  sonnet; B-163 weighs them at R-11.
- Time-box overruns: 0%, 0 of 6 runs: met (≤ 10%)

Estimate against actuals: small; cost $11.33 above $5-9 (the first estimate corrected by
x0.66; the session's other work explains most of it); time 8 min under 10-15.

## Tier changes
None.

Accepted by the Lead under L-70.
