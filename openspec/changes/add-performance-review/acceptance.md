# Acceptance: add-performance-review

## Outcome

The team now reviews its own performance at every retro. A new `performance-reviewer`
agent (opus / high, read-only) judges each agent that ran in 4 or more changes of the
window, and the Lead. It works from an evidence pack: the per-role KPIs, the subject's runs, cost, findings and
escapes, and about 5 condensed trajectories per subject (the costliest, the longest, the
overruns and a median run). It judges blind first. Then it compares its judgement with the subject's own
self-evaluation and proposes changes, which become backlog items placed at the retro's
grooming. `team-retro` gains this as step 6 (the retro-log entry is now step 7, the
grooming step 8). Retros now come every 10 archived changes instead of 8, and the KPI
windows (the KPI table, `bias`, the notebook) are 10 changes too. The KPI record names an
owner for each team KPI and gains four per-agent KPIs (findings kept, runs per task
group, role overruns, cost per run), all trends until the first review's baseline. The
agent costs script gains `roles`, `trajectory` and `sample`, and the analytics notebook
shows the per-role table under its KPIs.


## Demo

Run on 2026-12-09T19:38Z, read-only on the team records (the product `tq` is unchanged):

```
$ uv run python scripts/team/agent_costs.py roles
**Newest window, changes 59-68:** 10 roles with runs; every KPI is a trend (no target yet).

| Role | Runs | Findings kept | Runs per group | Role overruns | Cost per run |
|---|---:|---:|---:|---:|---:|
| test-engineer | 16 | - | 1.5 runs | 0% | $0.15 |
| devops-engineer | 7 | - | 1.3 runs | 0% | $0.16 |
| code-reviewer | 14 | 100% | - | 0% | $0.79 |
| prompt-auditor | 13 | 100% | - | 8% | $0.42 |
| drafter | 27 | - | - | 0% | $0.15 |
| general-purpose | 16 | - | - | 0% | $0.19 |
| qa-engineer | 10 | 67% | - | 0% | $0.01 |
| solution-architect | 2 | 100% | - | 0% | $0.98 |
| spec-reviewer | 1 | 100% | - | 0% | $0.58 |
| stack-evaluator | 2 | 100% | - | 0% | $0.89 |

`-` does not apply to the role (its Roles cell in the KPI record) or no data. Rows follow the KPI record's time-box table, then the other roles by name; a role with no run in the window is left out; overruns count against the role's time box, or `other`'s for a role the KPI record does not list.
exit 0

$ uv run python scripts/team/agent_costs.py sample --since 2026-12-08   (excerpt)
### code-reviewer
aba3755647a605208 costliest add-performance-review 2.08 4.25
a98e860b6d298d4de longest review-test-parametrization 1.78 8.18
a6b52e11f676bb1bb median charge-own-session-share 0.76 2.84
...
### lead
62deaec2-... 2026-12-09T18:34:47Z 2026-12-09T19:08:43Z add-performance-review BUILD 11.43
a7760bf8-... 2026-12-09T15:39:37Z 2026-12-09T16:14:06Z review-test-parametrization VERIFY 9.36
f22a0ba8-... 2026-12-08T13:36:33Z 2026-12-08T14:00:31Z split-change-lifecycle BUILD 7.42
exit 0

$ uv run python scripts/team/agent_costs.py trajectory ad186e2632fd95bea   (first call lines and the summary)
1 0.0 min Read /home/asher/prj/tq/openspec/changes/add-performance-review/design.md 26078 ok
2 0.0 min Read /home/asher/prj/tq/openspec/changes/add-performance-review/tasks.md 8232 ok
3 0.0 min Bash ls /home/asher/prj/tq/tests/team/unit /home/asher/prj/tq/tests/team/team_support 945 ok
...
Summary: 51 calls (Read 14, Bash 23, Write 5, Edit 8, SubagentHandback 1), 6 repeats, 5 errors, 4.5 min
```


## Gates
ok    uv sync                 0.0s  Checked 66 packages in 0.29ms
ok    ruff check              0.0s  All checks passed!
ok    ruff format --check     0.1s  1079 files already formatted
ok    mypy                    0.2s  Success: no issues found in 171 source files
ok    pytest --cov           30.0s  6359 passed in 29.22s | TOTAL 8299 0 2206 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.6s  Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed (the full gate after the G2 fixes; the run before it failed once on the notebook-kernel flake, B-189).

QA pack 228 scenarios: 228 passed, 0 known, 0 failed; defect check 0 open, 0 blocking.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 20 | 19 | 0 | 1 | 0 |
| prompt-auditor (2 runs) | opus / high | 17 | 15 | 0 | 2 | 0 |
| ux-reviewer (2 runs, the notebook rendered) | opus / medium | 8 | 8 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 defects, 2 observations | 0 | 0 | 0 | 0 |

## Findings
Round 1 (code-reviewer, prompt-auditor, ux-reviewer):
- code-reviewer F-01 major auto-fix: the checker is the leading role token (review_counts); kpis.md wording.
- code-reviewer F-02 major auto-fix: sample uses only runs dated on or after `since`.
- code-reviewer F-03 major auto-fix: condense pairs results over the whole file.
- code-reviewer F-04 major auto-fix: `- none (<why>)` accepted in Proposals; D8, step 6 (same as prompt-auditor F-03).
- code-reviewer F-05 major auto-fix: text lines only from assistant lines.
- code-reviewer F-06 major auto-fix: sample always prints `### lead`.
- code-reviewer F-07 minor auto-fix: a missing agent KPI key, Reviews column or short row raises ValueError, exit 3.
- code-reviewer F-08 minor auto-fix: adhoc, session and R-nn are not changes; roles without an agent file are not subjects (step 6 text).
- code-reviewer F-09 minor auto-fix: repeat only with a target; Grep/Glob target is pattern plus path.
- code-reviewer F-10 minor auto-fix: drop `--work`, use `--records`.
- code-reviewer F-11 minor auto-fix: `transcript_of` moved to team_lib/transcripts.py.
- code-reviewer F-12 minor auto-fix: kpi_records `what` parameter; findings_counts condition split.
- code-reviewer F-13 minor auto-fix: test strengthened (plus a mutation found = []).
- code-reviewer F-14 minor auto-fix (Lead): tasks 2.2 names agent_report.py; the proposal's test path.
- code-reviewer Seen: PLAN row 65 kind and estimate changed at INTAKE from the design's estimate: not a finding.
- prompt-auditor F-01 major auto-fix: the Lead builds the pack (team-retro step 6, agent file, D6).
- prompt-auditor F-02 major auto-fix: record format stated in step 6.
- prompt-auditor F-03 major auto-fix: same as code-reviewer F-04.
- prompt-auditor F-04 major auto-fix: roles `--window 1` and the previous retro-log row in the pack.
- prompt-auditor F-05 minor auto-fix: save the self-evaluation; continue or start a new compare run.
- prompt-auditor F-06 minor auto-fix: the reviewer reads effort-estimation and the estimates record.
- prompt-auditor F-07 minor auto-fix: proposal severity rule.
- prompt-auditor F-08 minor auto-fix: `<date of last retro>`.
- prompt-auditor F-09 minor auto-fix: the Lead's self-evaluation in the brief's sections.
- prompt-auditor F-10 minor auto-fix: `[R-nn] <role>`, harvest again, `report --change R-nn`.
- prompt-auditor F-11 minor auto-fix: "the backlog items its proposals became".
- prompt-auditor F-12 minor auto-fix: lessons.md pointer step 7 to 8.
- prompt-auditor Seen: RASI row restored (D9), Drafter S; the test's DRAFTER_S_ROWS updated.
- ux-reviewer F-01 major auto-fix: notebook text says `-` is not applicable or no data; legend.
- ux-reviewer F-02 minor auto-fix: line above and legend under the role table.
- ux-reviewer F-03 minor auto-fix: right-aligned number columns.
- ux-reviewer F-04 minor auto-fix: KPI legend "the oldest may hold fewer".
- ux-reviewer F-05 minor auto-fix: "the share of the role's runs over its time box".
- ux-reviewer Seen: qa-engineer $0.01 per run: dismissed, it matches the haiku runs' ledger rows (0.01 each).
- QA (R-68): smoke 3/3; pack 228/228; log ok; defects 0 open, 0 blocking.

Round 2:
- code-reviewer F-01 (round 2) major escalated: the repeat mark keys on the printed target, so Grep listing-then-content and paged Reads count as repeats (see "Decisions for you").
- code-reviewer F-02 (round 2) minor auto-fix (Lead): STRUCTURE and the design tree no longer place `transcript_of` in agent_trace.py.
- code-reviewer F-03 (round 2) minor auto-fix: test comment cites names, not line numbers.
- code-reviewer F-04 (round 2) minor auto-fix: transcripts.py docstrings restore the whys.
- code-reviewer F-05 (round 2) minor auto-fix: plain match or loop instead of `next(iter())`.
- code-reviewer F-06 (round 2) minor auto-fix: records-test message names both forms.
- prompt-auditor F-01 (round 2) major escalated: `[R-nn] <role>` naming is not in agents.md and comes after the runs start (see "Decisions for you").
- prompt-auditor F-02 (round 2) major escalated: self-evaluations are saved into the pack folder the blind run reads (see "Decisions for you").
- prompt-auditor F-03 (round 2) minor auto-fix (Lead): the agent file and skill say how a new compare run reads its saved evaluate report.
- prompt-auditor F-04 (round 2) minor auto-fix (Lead): a major proposal the Lead would dismiss goes to the grooming brief's questions.
- prompt-auditor F-05 (round 2) minor auto-fix (Lead): the roster Skills row names effort-estimation by path.
- prompt-auditor Seen (round 2): design D7 stale sentence fixed (Lead). Hypothesis "R-nn runs picked by sample": fixed for runs (never picked); the Lead-stretch part was dropped (see the test-engineer doubts line).
- ux-reviewer F-01 (round 2) minor auto-fix: legend "`other`'s for a role the KPI record does not list".
- ux-reviewer F-02 (round 2) minor auto-fix: no marks in the legend while every KPI is a trend; the line above says so.
- ux-reviewer F-03 (round 2) minor auto-fix: legend says the row order.
- ux-reviewer Seen (round 2): "Runs per group" header shortens the KPI name: dismissed (column width; the KPI name stays in the record and the text).

After G2 (the user's "fix all three"), the audit of the skill edits before the commit (ADR-30 rule 4):
- prompt-auditor F-01 (G2 audit) major auto-fix: step 6 saves each blind `evaluate` report when it arrives, not only in the fallback (within the user's decision 3).
- prompt-auditor F-02 (G2 audit) minor auto-fix: an `[adhoc] harvest` call after the review returns the Lead's later calls to the rituals.
- prompt-auditor Seen (G2 audit): `times.change_of` treats an explicit `[adhoc]` like no prefix, so the run-times record keeps the last change (pre-existing; `lead_phases` is right); the Lead's own `retro-nn` stretch may be sampled at the next review: accepted, it is Lead work.
- Lead: a notebook-kernel test failed once in a full parallel gate ("Kernel died before replying to kernel_info") and passed alone and on the rerun, as one did in the first full run: backlog B-189.

Other lines:
- Test-engineer doubts settled: the records rule for retro names, the error placement in `read_reviews`, and the Lead-stretch retro rule dropped from D6 (no transcript yields a retro change name today: the reader accepts only lowercase-first names).
- Process: the evals ran general-purpose stand-ins on the agent's tier (the new agent was not loaded this session); the two test-engineer runs of groups 1 and 2 ran in parallel under one 20-min box (the role's box is 10); overruns: none (0 of 34 runs).
- Process (minor, the Lead's): 5 runs have no work record, all general-purpose runs of the evals, started without the work-record instruction.
- Process: the skill fixes of round 1 were applied by the Lead from the auditor's exact proposed text, without a drafter run.
- Watchdog: it ran for every unattended stretch; failed notices: none.
- Reinstalls: none.

## Maker edits to watched paths
Changed (`git diff --stat`):

```
 scripts/team/agent_args.py             |  26 ++++++++
 scripts/team/agent_costs.py            | 114 +++++++++------------------------
 scripts/team/agent_kpis.py             |  65 +++++++++++++++----
 scripts/team/team_lib/estimate_bias.py |   2 +-
 scripts/team/team_lib/kpi_measure.py   |   7 +-
 scripts/team/team_lib/kpi_records.py   |  61 ++++++++++++------
 scripts/team/team_lib/kpis.py          |   7 +-
 scripts/team/team_lib/lead_measures.py |   6 +-
 scripts/team/team_lib/lead_phases.py   |   9 ++-
 scripts/team/team_lib/transcripts.py   |  74 +++++++--------------
 tests/records/unit/test_team_docs.py   |   1 +
 11 files changed, 200 insertions(+), 172 deletions(-)
```

New:
- scripts/team/agent_report.py
- scripts/team/agent_trace.py
- scripts/team/team_lib/review_counts.py
- scripts/team/team_lib/role_kpis.py
- scripts/team/team_lib/run_content.py
- scripts/team/team_lib/sampler.py
- scripts/team/team_lib/stretches.py
- scripts/team/team_lib/trajectory.py

## Decisions for you

1. **The `repeat` mark of `trajectory` (code review round 2, F-01, major).** It comes up
   now because the reviewer reads repeats as wasted calls. Today a call is a repeat when
   the same tool and printed target came before. So two things the team's own rules ask
   for count against an agent: a Grep that lists files and then reads their content, and
   a large file read in pages. I recommend fixing it in this change, because the first
   review cycle would otherwise count good behaviour as waste: a repeat becomes the same tool with
   exactly the same input (one D5 sentence, one test, two code lines; about $1-2).
2. **The names of the review's runs (prompt audit round 2, F-01, major).** It comes up
   now because the retro reports the review's cost from the runs named `[R-nn] <role>`.
   But the transcript reader only attributes names that start with a lowercase letter, and
   `agents.md` prescribes `[adhoc]` outside a change. So `report --change R-nn` would find
   nothing and the review's cost would show as $0. I recommend fixing it in this change.
   Name the runs `[retro-nn] <role>` where step 6 starts them, add the rule to
   `agents.md`'s naming bullet, and have `sample` leave out `retro-` names as it now leaves
   out `R-nn` (one test, a few lines; about $1-2).
3. **Where the self-evaluations are saved (prompt audit round 2, F-02, major).** It comes
   up now because step 6 saves each subject's self-evaluation into the pack folder. That is
   the folder the blind reviewer reads whole, possibly while it still runs. So the
   self-evaluation could anchor the blind judgement the design protects. I recommend
   fixing it in this change: save them as `self/<subject>.md` and the blind reports as
   `evaluate/<subject>.md` in the scratchpad, outside the packs (text only, no code).

**Answered at G2 (2026-12-09):** the user chose "fix all three, then accept". Fixed
before CLOSE:
1. `repeat` now marks only the same tool with exactly the same input (D5): 2 new red tests
   and 1 guard (test engineer), the key in `trajectory.py` (devops engineer).
2. A retro's runs are named `[retro-nn] <role>` where step 6 starts them, the rule is in
   `agents.md`'s naming bullet, the cost comes from `report --change retro-nn`, and
   `sample` leaves out `retro-` names (D6): 3 tests changed (test engineer), `sampler.py`
   (devops engineer).
3. Self-evaluations are saved as `self/<subject>.md` and saved blind reports as
   `evaluate/<subject>.md` in the scratchpad, outside the packs (step 6, the Lead).

The skill edits were audited before the commit (ADR-30 rule 4); the gate ran again in
full.

## Team cost
Agent cost, change add-performance-review (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 5,213,475 | 3.21 | 1.61 |
| devops-engineer | claude-sonnet-5-5 | medium | 6 | 11,701,166 | 3.34 | 0.56 |
| drafter | claude-sonnet-5-5 | medium | 2 | 942,724 | 0.71 | 0.36 |
| general-purpose | claude-sonnet-5-5 | medium | 8 | 904,408 | 0.98 | 0.12 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 3,565,551 | 2.64 | 1.32 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 229,317 | 0.01 | 0.01 |
| test-engineer | claude-sonnet-5-5 | low | 11 | 9,079,182 | 3.79 | 0.34 |
| ux-reviewer | claude-opus-5-5 | medium | 2 | 329,465 | 0.62 | 0.31 |

Total 15.30 over 34 runs

Lead session (run 62deaec2-30a8-4164-a102-093977a5dddb): lead, claude-opus-5-5, high, 1 run, 57,922,507 tokens, 19.54 (the Lead's whole session). First call: 46,661 tokens of context.

change KPIs:
- Time-box overruns: 0%, 0 of 34 runs: met (≤ 10%)
- KPIs of add-performance-review (targets: docs/team/kpis.md)
- Lead: $19.33, this change's part of session 62deaec2 ($19.54 in all)
- Turnaround: 60 min from G1, estimate 15-55: not met
- Cost per change: $34.63 (agents $15.30, Lead $19.33), estimate $17-28: not met
- Escaped defects: counted at retros, once found
- QA pack time: 64 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.5 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost in other changes: 56%: not met (≤ 40%)
- Time-box overruns: 0%, 0 of 34 runs: met (≤ 10%)

KPIs not met:
- Turnaround and Cost per change: two review rounds (45 findings: 31 in round 1, 14 in round 2) and their fix loops (6 test-engineer and 4 devops follow-up runs).
- Lead's share in other changes 56%: the Lead's own lane was large (the skill, the agent, the self-evaluation brief, the evals, the retro step, the roster, the KPI record, the notebook) and it triaged 45 findings.

Agent work, change add-performance-review (USD, API list-price equivalent)

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-156 | code-reviewer | 2 | 3.21 | - | 20 (7 major, 13 minor) | 0 |
| B-156 | devops-engineer | 6 | 3.34 | 1, 1.2, 2, 2.2 | 2 (2 minor) | 38 |
| B-156 | drafter | 2 | 0.71 | - | - | 3 |
| B-156 | general-purpose | 3 | 0.38 | - | 10 (5 major, 5 minor) | 0 |
| B-156 | prompt-auditor | 2 | 2.64 | - | 17 (6 major, 11 minor) | 0 |
| B-156 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-156 | test-engineer | 11 | 3.79 | 1, 1.1, 2, 2.1 | 8 (2 major, 6 minor) | 39 |
| B-156 | ux-reviewer | 2 | 0.62 | - | 8 (1 major, 7 minor) | 0 |
| no item | general-purpose | 5 | 0.60 | - | - | 0 |

Total 15.30 over 34 runs; 5 runs without a record (named under Findings).

Estimate against the actuals:
- size: large (estimate large): inside.
- cost: $34.63 against $17-28: outside, above.
- time: 60 min against 15-55: outside, above.

## Tier changes

None.


Reply "accept", or say what to change.
