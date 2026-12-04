# Acceptance: decide-engine-level-2

## Outcome

The team now has a decision on level 2 of the workflow engine; nothing in `tq` changes.
ADR-35 (proposed) keeps level 2 deferred: the Lead still starts every maker with the Agent
tool. The spike showed why, on Claude Code 2.1.336:

- **`claude -p --agent`** fires the maker's hooks (a write outside the lane and a
  disallowed Bash option were both refused) and chains with the `red` task unchanged, but
  the agent's skills do not load (no `tdd-red-green`, no `work-record`), its effort comes
  from the shell, its transcript lands where harvest never looks, and it inherits the
  shell's API key.
- **A Claude Code workflow** loads the skills and fires the hooks, but cannot stop for
  the Lead's red check inside a run, so it saves no call; its worktree sits inside the
  project and the maker guard refused even the maker's own lane; harvest misses its
  agents.
- **The saving** would be about 2 Lead calls per maker task group, 2 to 4% of the Lead's
  cost per change.

ADR-35 records the four conditions an adoption must build (harvest's attribution, no
maker left running, the Lead's red check, the time boxes) and a two-step comeback: when a
retro after R-09 still shows the Lead above 50% with few BUILD calls, B-129 re-spikes, and
adoption is placed only if the skills then load. B-130 makes harvest warn about
transcripts it does not read.

## Demo

No product change, so there is no `tq` transcript. The evidence is the spike's measures
table in `openspec/changes/decide-engine-level-2/spike.md`: four runs (S1 to S3 headless,
W1 a workflow), $0.0943 spent of the $3 allowed, the main checkout unchanged and every
worktree removed.

## Gates

```
ok    uv sync                 0.0s  Checked 66 packages in 0.55ms
ok    ruff check              0.2s  All checks passed!
ok    ruff format --check     0.2s  811 files already formatted
ok    mypy                    0.6s  Success: no issues found in 145 source files
ok    pytest --cov           43.0s  5090 passed in 41.69s | TOTAL 6491 0 1620 0 100%
ok    traceability            0.2s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.7s  Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed.
```

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| solution-architect decide (1 run) | opus / medium | 1 (1 minor), plus 1 seen in passing | 0 | 1 (B-130) | 0 | 1 (seen in passing) |
| code-reviewer (2 runs) | opus / high | 10 (3 major, 7 minor): round 1, 7 (2 major, 5 minor); round 2, 3 (1 major, 2 minor) | 9 (and the seen-in-passing in round 2) | 0 | 1 (round 2 F-01, major) | 0 |
| qa-engineer | haiku / high | 0 | – | – | – | – |
| general-purpose (the spike) | sonnet / medium | 0 (a measuring run) | – | – | – | – |

The code reviewer's round 2 ran on the fix diff. Round 2's minor fixes: rule 4 (b) and
B-129's trigger now say a re-parked B-129 waits until (a) holds at a later retro on a newer
Claude Code version; D3's decline case names the PLAN entries; PLAN's Changes entry says
the To-do line was recomputed. QA (run R-45): the scripted pass selected the 3 smoke
scenarios, 3 passed; the whole pack in `qa-end` 205 of 205 passed; defect check 0 open.

## Findings

Solution architect (decide):

- F-01 fitness-gap, minor: harvest is silent about transcripts it does not read. Backlog
  B-130 (the fix belongs to another module, `scripts/team_lib/transcripts.py`, the devops
  lane, with a test; not this decision change).
- Seen in passing, dismissed: test engineer effort low against ADR-19 rule 8 medium; the
  roster records sonnet / low as the user's decision of 2026-11-28, confirmed at R-05.

Code reviewer, round 1 (all auto-fixed):

- F-01 correctness, major: the comeback condition can never fire. Fixed: ADR-35 rule 4 in
  two steps; B-129's trigger; PLAN's Parked row.
- F-02 correctness, major: rule 3.2 against 3.4 on background runs. Fixed: 3.2 waits for
  its maker; in 3.4 the Lead backgrounds the task.
- F-03 correctness, minor: direction of the sensitivity point. Fixed.
- F-04 rule-violation, minor: ADR-23 pointer status and the decline case. Fixed.
- F-05 docs-sync, minor: the change folder described the plan, not the build. Fixed (drafter).
- F-06 docs-sync, minor: PLAN's To-do was stale ($56-112, 175-345 min; now $68-134, 200-400
  min). Fixed (drafter).
- F-07 readability, minor: the BUILD calls measure was undefined. Fixed in rule 4 (a).
- Seen in passing: B-73 Done at CLOSE is consistent; no action.

Code reviewer, round 2 (on the fix diff):

- F-01 correctness, major: rule 4 (a) counts BUILD calls from `docs/team/lead-calls.csv`,
  which holds only scripted Bash calls, not agent starts, so a retro following it would
  count low. Not fixed: round-2 majors go to the user. Escalated (see Decisions for you).
- F-02 correctness, minor: rule 4 (b) and B-129's trigger. Fixed (auto-fix).
- F-03 correctness, minor: D3's decline case did not name the PLAN entries. Fixed (auto-fix).
- Seen in passing: PLAN's Changes entry said "recomputed" for the To-do line. Fixed.

QA engineer: no findings.

Process (minor):

- The drafter's second brief asked it to run pytest, which its guard refuses; the Lead ran
  the record tests; the brief's B-129 estimate wording failed `test_backlog`'s format; fixed
  by the Lead. Source: the Lead (class: process).
- The first watchdog start with `& disown` did not run; restarted as a background command a
  few seconds later (no unattended stretch missed). Source: the Lead (class: process).
- The spike agent unset ANTHROPIC_API_KEY (refused by the API, 401) to use the user's own
  login; within the $3 the user allowed; spend $0.0943. Source: the spike agent (class: process).

Watchdog: ran for every unattended stretch (restarted after each notice); no notice failed.

Reinstalls: none

## Maker edits to watched paths

None. Both watched-paths steps (changed files and new files) printed nothing.

## Decisions for you

1. **Accept ADR-35 (proposed).** I recommend accept because the spike answers ADR-23's
   open points and the saving (2 to 4% of the Lead's cost) does not pay for losing the
   makers' skills and harvest's accuracy.
2. **The code review's round-2 major finding (F-01):** rule 4 (a) counts BUILD calls from
   `docs/team/lead-calls.csv`, which holds only scripted Bash calls, not agent starts, so a
   retro following it would count low. I recommend fixing it at your accept with the
   reviewer's wording: "the change's rows in `docs/team/lead-calls.csv` before its first
   `review diff` row, plus its maker runs in `docs/team/agent-times.csv`, divided by its
   maker task groups; VERIFY left out, unlike R-06's figure", because it is a wording fix
   to a proposed record and B-129 refers to the rule rather than repeating it.

Also: the headless runs left their transcripts in
`~/.claude/projects/-tmp-claude-1000-s-159797454194-scratchpad-spike-wt/` (outside the
repository); you may delete that folder.

## Team cost

Agent cost, change decide-engine-level-2 (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 865,523 | 1.14 | 0.57 |
| drafter | claude-sonnet-5-5 | medium | 3 | 337,743 | 0.38 | 0.13 |
| general-purpose | claude-sonnet-5-5 | medium | 1 | 510,413 | 0.24 | 0.24 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 234,251 | 0.01 | 0.01 |
| solution-architect | claude-opus-5-5 | medium | 1 | 493,129 | 0.80 | 0.80 |

Total 2.58 over 8 runs

Agent cost, run 36d46c92-c483-4670-b7ed-e6aaed74d2ed (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 11,937,111 | 5.05 | 5.05 |

Total 5.05 over 1 runs
First call: 45,267 tokens of context.

KPIs of decide-engine-level-2 (targets: docs/team/kpis.md)
- Turnaround: 17 min from G1, estimate 30-60: met
- Cost per change: $7.63 (agents $2.58, Lead session $5.05), estimate $10-20: met
- Escaped defects: counted at retros, once found
- QA pack time: 94 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.5 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 66%: not met (≤ 50%)
- Time-box overruns: 0%, 0 of 8 runs: met (≤ 10%)

Lead's share 66% (target 50% or less): the Lead wrote ADR-35 in full from the architect's
draft and made the fix edits to the ADRs itself (outside the drafter's lane), and the
triage of two review rounds stays the Lead's.

Agent work, change decide-engine-level-2 (USD, API list-price equivalent)

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-73 | code-reviewer | 2 | 1.14 | - | 10 (3 major, 7 minor) | 0 |
| B-73 | drafter | 3 | 0.38 | 2.2 | - | 10 |
| B-73 | general-purpose | 1 | 0.24 | - | - | 0 |
| B-73 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-73 | solution-architect | 1 | 0.80 | - | 1 (1 minor) | 0 |

Total 2.58 over 8 runs. Every run has a work record.

Added by hand, outside harvest: the spike's three headless runs, $0.0943
(`total_cost_usd`), and W1's workflow agent (18,337 tokens on sonnet, about $0.02 at list
price; harvest's glob misses `subagents/workflows/`, B-130). Change total: about $7.75
($2.58 agents + $5.05 Lead + $0.11 outside harvest).

Estimate against actuals: size medium (as estimated); cost about $7.75 against $10-20,
under the range; time 17 min from G1 (2026-12-04T06:14Z) against 30-60 min, under the
range.

## Tier changes

None.

Reply "accept", or say what to change.

## The user's answer

2026-12-04: "accept". ADR-35 accepted; decision 2 applied: rule 4 (a) counts BUILD calls
from `docs/team/lead-calls.csv` rows before the first `review diff` row plus the maker runs
in `docs/team/agent-times.csv`, over the maker task groups, VERIFY left out.
