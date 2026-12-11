# Acceptance: apply-retro-12-proposals

## Outcome

The team's instructions now carry the lines retro R-12 accepted (B-200 to B-205) and B-212:
- The test engineer names, for each test, the wrong result it rules out. It lists an assertion with none under Doubts and reports what it could not run.
- The devops engineer has its often-denied forms and the size limit in front of it. The limit is now stated in the profile.
- The QA engineer files an untrue pinned message as a defect and reads a failing new scenario back before editing it.
- The code-review checklist asks whether a message assertion tells neighbouring cases apart. The UX heuristics add that a message must be true for every input that reaches it.
- The spec reviewer reads a delta in a fixed, bounded order.
- The prompt audit reads the guard behind a moved step.
- The drafter searches with its tools where its session offers them and never reads a whole record file.
- The Lead's lifecycle rules:
  - edits are made as old/new pairs with Edit;
  - a timer matches its role's box and is stopped with TaskStop;
  - every process finding says where it went;
  - a small change's report may be written by the Lead;
  - a picked run sends no G1 notice (B-212, the stop this run had in its first change).

## Demo

No product change, so no product demo. The rule the change adds for B-212 was followed in
this change: it passed G1 under L-73 with no G1 notice, and BUILD started without the user's
"apply". The edited spec reviewer was run as a stand-in on both calibration fixtures: the
seeded one named all 7 planted defects and the clean one none (Result pass, both reports in
`docs/reviews/spec-review/2026-12-11-calibration-*.md`).

## Gates

Final full gate (`c3/gates-final.txt`):

```
ok    uv sync                 0.0s  Checked 69 packages in 0.62ms
ok    ruff check              0.3s  All checks passed!
ok    ruff format --check     0.3s  1180 files already formatted
ok    mypy                    1.0s  Success: no issues found in 179 source files
ok    pytest --cov           99.0s  6789 passed in 97.17s (0:01:37) | TOTAL 8888 0 2348 0 100%
ok    traceability            0.3s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       1.0s  Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed.
```

- The first gate run after the BUILD edits failed 1 test (6788 passed, 1 failed): `test_the_agent_file_table_matches_the_guard[devops-engineer]`; the D2 table had a heredoc row and a two-command cell. The Lead fixed it at BUILD (the heredoc rule and "one command per call" moved to prose); the test then passed (4 passed in that file) and the verify task's gate was 7 of 7 (source: `triage.md`, BUILD).
- QA pass: qa-start 3 scenarios, 3 passed (smoke). qa-end: baseline unchanged, pack 244 of 244 passed in 157 s, run log ok, 0 open defects, 0 blocking (source: `triage.md`, QA; the `report` KPI line shows 158 s).
- Not run by design: code-reviewer, mutations, UX review, demo, architecture review (no TRIGGER), subject-matter expert (a team change).

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| prompt-auditor (2 runs: round 1, rerun) | claude-opus-5-5 / high | 10 | 10 | 0 | 0 | 0 |
| general-purpose (2 runs: spec reviewer's calibration, seeded and clean) | claude-opus-5-5 / high | 0 | 0 | 0 | 0 | 0 |
| qa-engineer | claude-haiku-5-5 / high | 0 | 0 | 0 | 0 | 0 |

The calibration stand-ins are not reviews of the change: the seeded run's 16 findings (10 major, 6 minor) are about its fixture, with K-1..K-7 all named (Result pass), and the clean run found nothing (Result pass); the `report` work table counts the 16 under B-204, and none is a finding against this change. The prompt-auditor's 10 are round 1's 9 and round 2's 1 (the table's 3 major, 7 minor). The prompt-auditor's roster row says opus / medium; the ledger shows effort high.

## Findings

Prompt audit, round 1 (9 findings, all auto-fixed by the Lead; one drafter run returned the old and new pairs)
- prompt-auditor F-01 contradiction major: auto-fixed (test-engineer's third "passes by design" kind contradicted build.md step 2 and tdd-red-green; the third kind dropped)
- prompt-auditor F-02 unfollowable-step major: auto-fixed (spec-reviewer's one Grep was cut off at 250 lines; head_limit 0)
- prompt-auditor F-03 contradiction major: auto-fixed (qa-engineer logged an untrue message as an observation; now a defect with a known-tagged scenario)
- prompt-auditor F-04 contradiction minor: auto-fixed, changed by the Lead (the drafter table and lane list sent it to Bash grep; the fix drafter reported its session offered no Grep tool, so "Grep and Glob, not Bash" became "where your session offers them" and the table row kept Bash grep)
- prompt-auditor F-05 ambiguous-instruction minor: auto-fixed (Doubts category: test-weakness)
- prompt-auditor F-06 ambiguous-instruction minor: auto-fixed (shared timer stop rule)
- prompt-auditor F-07 ambiguous-instruction minor: auto-fixed (ux reviewer cannot "try" inputs; "name ... and check")
- prompt-auditor F-08 ambiguous-instruction minor: auto-fixed (devops "never search outside"; a file the brief names, read with Read)
- prompt-auditor F-09 ambiguous-instruction minor: auto-fixed ("class" overloaded in accept.md; "names where it went")

Prompt audit, round 2 (rerun on `audit2.diff`)
- prompt-auditor F-01 ambiguous-instruction minor: auto-fixed (qa-engineer step 4 "confirm each passes" against a known-tagged scenario that reports KNOWN; a second-round minor, fixed with no third review). Seen in passing: proposal.md's "third kind" line, fixed.

Calibration: 0 findings against the change (fixture findings only; see Reviews).

QA: no gaps; log only (R-78); 0 findings.

Process findings (Lead)
- minor: the edited agent files (test, devops, QA, code-review, spec reviewers, drafter) run their old text for the rest of this session (L-37); the edits take effect from the next session, and the calibration ran as stand-ins. Where it went: nowhere new; it is the known L-37 limit.
- minor: R-12's drafter finding ("no Grep or Glob call in two runs") likely had this cause: an agent with Bash gets no Grep or Glob tool in this harness. Where it went: fixed in this change (D8 wording), no backlog item.

Watchdog: ran through the whole run (started after "apply" in accept-one-digit-date-parts); no notice was sent in this change. Failed notices: none.

Reinstalls: none.

Runs without a work record: none (the `report` footer counts 7 runs, all with records).

## Maker edits to watched paths

None. Both `report` steps (`watched paths changed`, `watched paths new`) passed and listed no file (`report.txt`).

## Decisions for you

None.

## Decisions made for you

- **No third "passes by design" kind for the test engineer** (B-200; audit F-01). The R-12
  proposal named "a third kind that passes by design" without defining it, and the drafter's
  reading (a test that keeps a result a scenario names) contradicted BUILD step 2 and
  `tdd-red-green`, which allow two. Taken: drop it and keep the "rules out" naming, which
  is the part the evidence asked for. Alternative: define it in all three files with a
  mutation as its red check (reversible; a backlog item if a later retro shows the need).
- **B-212 as one skill line, not a guard change.** The backlog offered both. Taken: the
  line in `propose.md` step 7 (the guard already does the right thing when no G1 notice
  is sent), because harness changes stay small (L-46). Alternative: the phase guard skips
  the `g1` mark while a picked run is set, with a test.
- **The drafter's search rule says "where your session offers them".** R-12 read "no Grep
  or Glob call" as a habit; this session showed an agent with Bash gets no Grep or Glob
  tool here, so "not Bash" would be an order it cannot follow.

## Team cost

Agent cost, change apply-retro-12-proposals (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| drafter | claude-sonnet-5-5 | medium | 2 | 2,487,963 | 1.26 | 0.63 |
| general-purpose | claude-opus-5-5 | high | 2 | 352,656 | 0.76 | 0.38 |
| prompt-auditor | claude-opus-5-5 | high | 2 | 3,368,515 | 2.11 | 1.06 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 349,379 | 0.01 | 0.01 |

Total 4.14 over 7 runs

Agent cost, run 4f01a4fd-7f4d-48d9-a6e5-93c523e28c5b (the Lead's session)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 54,588,388 | 19.04 | 19.04 |

Total 19.04 over 1 runs. First call: 47,593 tokens of context.

Agent work per backlog item (B-200, B-201, B-202, B-203, B-204, B-205, B-212). The `report` task prints the same four-row block for each item (the runs are not split among items), so it is shown once; B-204 also carries the two general-purpose calibration runs:

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| each of the 7 items | drafter | 2 | 1.26 | - | - | 4 |
| each of the 7 items | prompt-auditor | 2 | 2.11 | - | 10 (3 major, 7 minor) | 0 |
| each of the 7 items | qa-engineer | 1 | 0.01 | - | - | 1 |
| B-204 only | general-purpose | 2 | 0.76 | - | 16 (10 major, 6 minor) | 0 |

Total 4.14 over 7 runs

```
KPIs of apply-retro-12-proposals (targets: docs/team/kpis.md)
Lead: $5.40, this change's part of session 4f01a4fd ($19.04 in all)
- Turnaround: 20 min from G1, estimate 55-110: met
- Cost per change: $9.54 (agents $4.14, Lead $5.40), estimate $16-35: met
- Escaped defects: counted at retros, once found
- QA pack time: 158 s, the median of 1 qa-end pass: not met (≤ 150 s)
- QA engineer time: 0.5 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost in team changes: 57%: met (≤ 70%)
- Time-box overruns: 0%, 0 of 7 runs: met (≤ 10%)
```

- QA pack time not met (158 s, target ≤ 150 s): machine load this afternoon; the same day's pytest gate took 93-99 s against its 39 s median (PLAN Watch line); the product and the QA scenarios are unchanged.

Estimate against the actuals (design, Estimate):
- Size: medium, as estimated.
- Cost: estimate $16-35, actual $9.54 (agents $4.14, Lead $5.40): outside, below the low end.
- Time: estimate 55-110 min from G1 to G2, actual 20 min: outside, below the low end.
- Cause: the edits came as exact pairs from one drafter run, and no code review or mutations ran.

## Tier changes

None.

Accepted by the Lead under L-73.
