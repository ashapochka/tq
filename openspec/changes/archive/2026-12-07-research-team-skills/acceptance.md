# Acceptance: research-team-skills

## Outcome

You have a sourced survey of the best published skills and guidance for the team's work,
compared file by file with the team's 20 skills, 5 commands and 11 agents, and a ranked
list of seven proposals to pick from. Each proposal modifies an existing file, and none
adds a skill, agent or command. The team's skills already cover every task the surveys
looked at. The gaps are in how the skills are kept:

- `change-lifecycle` is about 11,000 tokens, twice the standard's size. After compaction,
  Claude Code keeps only its first 5,000 tokens.
- The skills check misses the standard's size and description limits.
- No skill has an eval.
- The estimates run high: 21 of 42 changes cost less than their range.

The report is `openspec/changes/research-team-skills/research.md`, also on a private page:
https://claude.ai/artifact/Rigv8ZTUcfMhuzk6NnPcwv

## Demo

No product behavior changed, so there is no `tq` session to show. The report checks clean
and its ranking reads:

```
$ openspec validate research-team-skills --strict
Change 'research-team-skills' is valid
$ grep -oE '^\| [1-7] \| [^|]+\| [^ ]+ [^ ]+' openspec/changes/research-team-skills/research.md
| 1 | modify | `change-lifecycle` (skill):
| 2 | modify | Extend `test_every_skill_has_a_name_and_description_and_no_tools`
| 3 | modify | `effort-estimation` and
| 4 | modify (trial) | Evals first
| 5 | modify | `tdd-red-green`: add
| 6 | modify | `team-retro` step
| 7 | modify | `exploratory-testing`: add
```

## Gates

```
7 of 7 gates passed (verify task, full gate, 2026-12-07; gates step 60.8 s)
ok    uv sync
ok    ruff check              All checks passed!
ok    ruff format --check
ok    mypy                    Success: no issues found in 152 source files
ok    pytest --cov            5611 passed in 59.09s | total coverage 100.00% (required 100%)
ok    traceability
ok    openspec validate       Totals: 16 passed, 0 failed (16 items)
```

- Architecture candidates: no TRIGGER, so no architecture review.
- After the review fixes only `research.md` changed (the change folder, no code), so no `fixes` task run.
- QA, `qa-start --change research-team-skills`: the scripted pass selected 3 of 213 scenarios (smoke only; every changed path maps to no area): 3 passed, 0 known, 0 failed, 0 fixed?.
- QA engineer run R-51 (haiku / high, 0.7 min): no gaps named, no scenario added, no defect; logged in `qa/LOG.md`.
- `qa-end --since HEAD`: baseline unchanged; pack 211 scenarios: 211 passed, 0 known, 0 failed, 0 fixed? in 125.7 s; defect check 0 open, 0 blocking.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| code-reviewer (2 runs) | opus / high | 9 (3 major, 6 minor): round 1, 6 (2 major, 4 minor); round 2 (diff of the fixes), 3 (1 major, 2 minor) | 8 | 0 | 1 (round 2 R2-F-01, major) | 0 |
| qa-engineer | haiku / high | 0 | - | - | - | - |

No UX review (no user-visible text path), no prompt audit (no agent, skill, command or instruction record edited), no architecture review (no TRIGGER), no spec review (no delta specs); no mutations proposed.

## Findings

Code reviewer, round 1 (all auto-fixed):

- F-01 correctness, major, auto-fixed: `research.md` claimed no skill-frontmatter check exists; `tests/records/unit/test_team_profile.py:225` checks name = folder, a description, no tools. Fixed: rank 2 now extends that test; the skills-ref row and Gaps corrected; estimate lowered to small, $3-6, 15-30 min.
- F-02 correctness, major, auto-fixed: rank 5 proposed a charter form `exploratory-testing` already has. Fixed: cut to the SFDPOT heuristic only, moved to rank 7, estimate small, $2-4, 10-20 min.
- F-03 correctness, minor, auto-fixed: rank 5 (now) tdd-red-green's why overstated ("say nothing on what a test may replace"). Reworded.
- F-04 correctness, minor, auto-fixed: rank 6 (now) team-retro overlapped step 5's skill line counts; rank 1 now cites step 5 and RK-25.
- F-05 correctness, minor, auto-fixed: rank 1 implied the skill's size drives the Lead's 64% share. Replaced by the quantified share (about 5% of a Lead call's ~220,000 re-read tokens, B-128).
- F-06 correctness, minor, auto-fixed: "12 Area B tasks" changed to 9; the Codex row matched to skill-creator; Gaps names skill creation.

Code reviewer, round 2 (on the fix diff):

- R2-F-01 contract-drift, major, escalated (dismissal of a major finding goes to the user): the hypothesis that the private page still showed the old ranking. Wrong on inspection: the page was republished (version 1796643385-cfd4, 11:36Z) before the round-2 review, and again after the round-2 minor fixes (version 1796643472-2223, 11:37Z); the published file's Proposal table reads 5 tdd-red-green, 6 team-retro, 7 exploratory-testing, and none of "64%", "No skill-frontmatter check exists", "12 Area B" appears. Recommend: dismiss.
- R2-F-02 correctness, minor, auto-fixed: the skills-ref row gave the named test a check ("every skill is used") that belongs to another test. Dropped.
- R2-F-03 correctness, minor, auto-fixed: the `claude plugin validate` / `/skill-doctor` / `skillOverrides` row now names `test_team_profile.py` (skills) beside `test_team_docs.py` (agents).

QA engineer: no findings.

Watchdog: ran for every unattended stretch (drafter before G1; research, comparison, verify, QA and review after G1); no notice failed.

Reinstalls: none

## Maker edits to watched paths

None. Both watched-paths steps (changed files and new files) printed nothing.

## Decisions for you

1. **Which proposals to take (research.md, Proposal).** I recommend taking all seven as
   backlog items at CLOSE:
   - Place ranks 1 to 4 at the next grooming, with rank 2 after rank 1 and rank 4 as a
     trial inside rank 1. They fix the two size facts the standard sets, add a check that
     keeps them fixed, and correct the estimates' bias. Together they cost about $20-40.
   - Park ranks 5 to 7 until the next change that edits `tdd-red-green`, `team-retro` or
     `exploratory-testing`. Each is a few lines and cheap only when it rides on such a
     change (L-46, L-49).

   Say "accept" to take this as written, or name the ranks you want.
2. **Round 2, F-01 (major, code reviewer): dismiss.** The reviewer guessed that the
   private page still showed the old ranking. It does not: I republished the page before
   that review round, and again after its minor fixes, and checked the published file.
   Its ranks read 5 tdd-red-green, 6 team-retro and 7 exploratory-testing, and none of
   the corrected claims appear. The lifecycle sends every dismissal of a major finding to
   you.

**The user's answer (2026-12-07): accept.** All seven proposals go to the backlog and the
plan (none parked), with three more skills the Lead named when asked what is still
missing: a skill for writing skills and agents (top priority), a skill for adopting the
team in a new project (high), and a research run on a debugging skill. Order: the two new
skills first, then the seven proposals in their rank order. R2-F-01 dismissed.

## Team cost

```
ok    harvest                  13.7s  skipped (not read): 36d46c92-c483-4670-b7ed-e6aaed74d2ed/subagents/workflows/wf_042a029b-f92/agent-a2d9ba69b0da9472f.jsonl is a workflow agent run
ok    change cost               0.1s  Total 3.57 over 8 runs
```

Agent cost, change research-team-skills (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,359,582 | 1.42 | 0.71 |
| drafter | claude-sonnet-5-5 | medium | 2 | 638,159 | 0.53 | 0.26 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 432,383 | 0.01 | 0.01 |
| stack-evaluator | claude-opus-5-5 | high | 2 | 1,662,865 | 1.61 | 0.80 |
| web-fetch | claude-haiku-5-5 | medium | 1 | 31,399 | 0.00 | 0.00 |

Total 3.57 over 8 runs

First call: 45,529 tokens of context.

Agent cost, run 195c35ff-3f03-441b-b8f6-dcf0ea7da231 (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 11,704,686 | 4.82 | 4.82 |

Total 4.82 over 1 runs
First call: 45,529 tokens of context.

KPIs of research-team-skills (targets: docs/team/kpis.md)
- Turnaround: 18 min from G1, estimate 45-90: met
- Cost per change: $8.39 (agents $3.57, Lead session $4.82), estimate $10-20: met
- Escaped defects: counted at retros, once found
- QA pack time: 126 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.7 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 57%: not met (≤ 50%)
- Time-box overruns: 0%, 0 of 8 runs: met (≤ 10%)

Lead's share 57% (target 50% or less): the agents' part was small ($3.57) while the Lead kept the proposal's judgment, two review triages, the page build and the publishes.

Agent work, change research-team-skills (USD, API list-price equivalent)

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-143 | code-reviewer | 2 | 1.42 | - | 9 (3 major, 6 minor) | 0 |
| B-143 | drafter | 2 | 0.53 | - | - | 4 |
| B-143 | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-143 | stack-evaluator | 2 | 1.61 | - | - | 0 |
| B-143 | web-fetch | 1 | 0.00 | - | - | 0 |

Total 3.57 over 8 runs

Estimate against actuals (design: medium, $10-20, 45-90 min):

- Size: medium (4 task groups, 6 files): inside.
- Cost: $8.39 (agents $3.57, Lead $4.82): below the range. Driver: the research runs were short (3 and 5 min) and QA was a smoke-only confirmation on haiku.
- Time: 18 min from G1 (11:20Z) to the report: below the range. Same driver; the comparables' ranges run high, as rank 3 of the proposal finds across 42 changes.
- The figures were harvested before the acceptance report's own drafter run (about $0.2) and the Lead's last calls; CLOSE's harvest adds them. The Lead's session total also includes INTAKE and PROPOSE before G1.

## Tier changes

None.

Reply "accept", or say what to change.
