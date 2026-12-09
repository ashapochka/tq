# Acceptance: choose-what-to-start

## Outcome
- `start <change-name>` and `start B-nn` work as before. A parked or unplaced item named
  this way now also gets its plan row.
- A bare `start`, `start next` or "what next" shows a numbered list and stops. The list
  holds every plan change not done, in the plan's order, then every parked item. Each line
  gives the name, status (`light lane` marked), size, cost and time, with what it gives
  underneath. You reply `go` for the default (the change in progress, else the next one),
  or with numbers.
- Picking several starts an unattended run in the list's order. One interview first asks
  every picked change's questions, a spending cap and whether to push. I then pass G1 and
  G2 myself under the roster's new standing entry (L-73), close each change, and stop at a
  cap or at a non-reversible escalation. Rituals wait until the last CLOSE.
- New risk RK-49 (low/medium): I could accept a change in such a run that you would have
  rejected.

## Demo
No product command changed. This is the list the new text produced for a bare `start` in
the evals (run P1 on sonnet, against this plan at HEAD; excerpt, 18 entries in all):

```
Start what? In the plan's order; reply "go" for 1.

 1. choose-what-to-start · next · small · $4-8 · 10-20 min
    A bare start shows the plan's changes in order, the next one chosen, with their estimates
 2. add-performance-review · planned · large · $20-40 · 55-110 min
    A performance reviewer agent reviews every agent, the Lead and every skill about every 10 changes, tied to the KPIs
 3. red-accepts-passing-only · planned, light lane · small · $2-4 · 10-20 min
 ...
 9. B-115 Answer the team from the phone · parked until the user asks · large · $18-35 · 60-120 min
    Replies to a notice reach the Lead
 ...
Reply with the numbers (1, or 1,3,4), or "go" for 1. Several run unattended in this order, with every question asked first.
```

The baseline (the old text) answered the same `start` by starting choose-what-to-start's
interview, with no list. All evals are in `evals.md`: P1 passes all 5 kept assertions,
P2 passes both after two revisions, and P3's G1 stop is gone.

## Gates
Last full gate (the gate command, full, after audit round 2; the first run of that round failed on one timing test, see Findings): ok uv sync; ok ruff check (All checks passed!); ok ruff format --check (1045 files already formatted); ok mypy (Success: no issues found in 163 source files); ok pytest --cov (6217 passed in 32.77s; TOTAL 7920 statements, 0 missed, 2118 branches, 0 partial, 100%); ok traceability (OK); ok openspec validate (Totals: 16 passed, 0 failed, 16 items). 7 of 7 gates passed. Architecture candidates: no TRIGGER. QA pack (`qa-end`): 228 scenarios: 228 passed, 0 known, 0 failed, 0 fixed?, in 118 s; run log ok; defect check 0 open, 0 blocking. QA smoke (`qa-start`): 3 of 230 scenarios (smoke only): 3 passed.

Gate runs of this change: first full gate 7 of 7 (6217 passed); after audit round 1, 6 of 7 (the skill standard test: `close.md` named `propose.md`, a second level of reference), fixed, then 7 of 7 (6217 passed); after audit round 2, 6 of 7 (`test_watch_says_how_to_stop_and_ends_with_status_0_on_ctrl_c` timed out after 20 s under load; the test alone passed, 5 passed in 1.21 s), then 7 of 7.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| prompt-auditor round 1 | opus / high | 9 (3 major, 6 minor) | 9 | 0 | 0 | 0 |
| prompt-auditor round 2 (rerun on the diff since round 1) | opus / high | 5 (1 major, 4 minor), plus 1 wording note | 4 (and the note) | 0 | 1 | 0 |
| qa-engineer (1 run, R-65) | haiku / high | 0 (2 observations) | - | - | - | - |
| general-purpose, evals (8 runs) | sonnet / medium | 0 | - | - | - | - |

No code-reviewer (no code changed, task 2.2), no solution-architect (no TRIGGER), no ux-reviewer (no user-visible text path touched), no spec reviewer and no subject-matter-expert (`skip_specs`, a team change). The `drafter` (1 run) drafted planning files; it is not a reviewer.

## Findings
Prompt-auditor, round 1:
- F-01 contradiction major: the run's CLOSE-time rules (push, rituals) were only in the INTAKE file, while `close.md` and `SKILL.md` said the opposite; auto-fixed (`close.md` "The picked run" paragraph; `SKILL.md` Rituals intro; `propose.md` holds every ritual but keeping the work plan).
- F-02 unfollowable-step major: the spending cap was never checked; auto-fixed (checked after each CLOSE against `report --run` plus the next change's high estimate, stop with a notice; the roster points to it).
- F-03 format-drift major: a parked item's plan row would take the backlog's kind (tooling), which the plan test refuses; auto-fixed (kind `team` or `other` as `effort-estimation` sets it; placed above the row in progress or next).
- F-04 contradiction minor: the fresh-session rule against the run; auto-fixed (`SKILL.md` excepts a picked run).
- F-05 ambiguous-instruction minor: `start B-nn` of a parked or unplaced item had no row rule; auto-fixed (covered).
- F-06 ambiguous-instruction minor: later questions in a run; auto-fixed (roster: as for the rest of wave 3).
- F-07 contradiction minor: `CLAUDE.md`'s list of when to ask the user; auto-fixed (names the start choice).
- F-08 duplicate-drift minor: the `SKILL.md` Rituals row and `CLAUDE.md` still said "take the next change"; auto-fixed (reworded).
- F-09 stale-reference minor: L-73's applied-in citation; auto-fixed (names the sections).

Prompt-auditor, round 2 (numbered again from F-01):
- F-01 format-drift major: a pick made while another row is `in progress` leaves two rows in progress, which the plan test refuses; escalate (not fixed: in a second round majors go to the user as they are; under Decisions for you).
- F-02 minor: the cap was not checked before the first change, and a cap stop's held rituals were unclear; auto-fixed (checked before the first change too, stop before any held ritual, the notice lists the rituals due).
- F-03 minor: `close.md`'s push and rituals read as unconditional before the exception; auto-fixed inline.
- F-04 minor: `SKILL.md`'s pointer delayed every ritual, keeping the work plan included; auto-fixed.
- F-05 minor: a not-yet-placed item has no "What it is", and its backlog trigger and the At a glance line stayed stale; auto-fixed (title as fallback; set its trigger; update At a glance).
- Wording note, not a finding: the `CLAUDE.md` plan line mixed a statement and an imperative; auto-fixed.

Prompt-auditor, after G2 (the 1a edit, ADR-30 rule 4):
- F-01 ambiguous-instruction major: CLOSE's "mark the following one `next`" could skip a row put back to `planned` earlier in the plan; auto-fixed (CLOSE marks `next` the first row not done; step 1 says so).
- F-02 ambiguous-instruction minor: "resumed" was not defined for a change; auto-fixed (step 1 takes a row with a change folder up at the phase its folder reached).
- Full gate after the fixes: 7 of 7, 6217 passed.

Gate (Lead, not an agent):
- Flake: `test_watch_e2e` timed out under load (46 s full run against the usual 33 s), passed alone; backlog B-176 (another module; not yet placed).

QA (qa-engineer, observations, not findings): (1) task 2.3 says the pack, and the qa-engineer's run was the smoke pass; the `qa-end` task then ran the pack (228 of 228 passed); (2) `risks.md` was not in the proposal's Impact; fixed (Impact lists it and `PLAN.md`).

Dismissed: none.

Process (minor):
- The 9 fixes of audit round 1 were applied by the Lead from the auditor's exact proposals, without a drafter run, though `verify.md` asks for one when a round has more than two.
- Time-box overrun: the prompt-auditor rerun took 10.7 min against its 10 min box (27 tool calls, widened across 9 files). Overruns: 1 of 12 runs.

Watchdog: started at "start next", at the interview answer and at "apply"; every unattended stretch watched. Notices sent: PROPOSE interview, G1; none failed. Reinstalls: none.

## Maker edits to watched paths
None.

## Decisions for you
1. **A start picked while another change is in progress** (the prompt audit's second
   round, F-01 major). Suppose a change is left `in progress` from an earlier session and
   you pick another one. INTAKE step 1 sets the new row `in progress` and moves only a
   `next` row back to `planned`. The plan then holds two rows `in progress`, which its test
   refuses. Second-round majors come to you unfixed.
   - 1a (recommended): step 1 also sets that row back to `planned`, and its change folder
     stays as it is, to be resumed when its row comes up again. I recommend it because it
     is one clause, it keeps the plan valid, and it loses no work.
   - 1b: the list offers only the change in progress until it is closed or you drop it.

   Reply with "accept" to take 1a, or name 1b.

   The user answered "1a accept" (2026-12-09): step 1 now sets another row `next` or
   `in progress` back to `planned`, its change folder kept.

RK-49 (new, in the register): the standing run authorization. "accept" keeps it as
written.

## Team cost
Agents: drafter 1 run $0.15; general-purpose 8 runs $1.61; prompt-auditor 2 runs $1.86; qa-engineer 1 run $0.01. Total $3.63 over 12 runs. Lead session $6.17 (16,437,295 tokens; first call 46,494 tokens of context; includes PROPOSE).

Agent cost, change choose-what-to-start (USD, API list-price equivalent):
| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| drafter | claude-sonnet-5-5 | medium | 1 | 126,979 | 0.15 | 0.15 |
| general-purpose | claude-sonnet-5-5 | medium | 8 | 1,799,227 | 1.61 | 0.20 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 1,534,182 | 1.86 | 0.93 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 324,876 | 0.01 | 0.01 |

Lead session (run 2509d4b6-b92f-472d-8f1a-8ea571172773):
| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 16,437,295 | 6.17 | 6.17 |

Agent work per backlog item (`work --change`):
| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-173 | drafter | 1 | 0.15 | - | - | 3 |
| B-173 | general-purpose | 8 | 1.61 | - | - | 0 |
| B-173 | prompt-auditor | 2 | 1.86 | - | 14 (4 major, 10 minor) | 0 |
| B-173 | qa-engineer | 1 | 0.01 | - | - | 1 |

KPIs of choose-what-to-start (targets: docs/team/kpis.md)
- Turnaround: 24 min from G1, estimate 10-20: not met
- Cost per change: $9.81 (agents $3.63, Lead session $6.17), estimate $4-8: not met
- Escaped defects: counted at retros, once found
- QA pack time: 119 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.5 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost in team changes: 63%: met (≤ 70%)
- Time-box overruns: 8%, 1 of 12 runs: met (≤ 10%); over: prompt-auditor 10.7 min (box 10)

KPIs not met, with their cause:
- Turnaround: the second audit round (10.7 min) and its fixes.
- Cost per change: 8 eval runs where the estimate counted 6, and two opus prompt-audit rounds with 14 findings and their fixes.

Estimate against actuals (design: small, $4-8, 10-20 min from G1 to G2): size small, as estimated, inside; cost $9.81 against $4-8, outside (over); time 24 min against 10-20, outside (over). The harvest ran before this report's own drafter run, which CLOSE's harvest adds.

## Tier changes
None.

Reply "accept", or say what to change.
