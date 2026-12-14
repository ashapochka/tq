# Acceptance: investigate-google-calendar

## Outcome
tq has a decided, checked plan for showing your tasks in your Google Calendar, and its
safety net is in place before any code touches the network:

- **ADR-47** (proposed) records the design you chose: a one-way push of the open tasks that
  have a due time into a calendar tq creates (scope `calendar.app.created`), date-only tasks
  at their stored 09:00, your own Desktop OAuth client, events tq did not create left alone.
  It sets the security rules connect-google-calendar must follow (credentials file `0600`,
  `O_NOFOLLOW`, revoke before delete, no secret in any output, deny rules for the file).
- **The spike on your machine proved the hard parts**: the narrow scope is granted as asked;
  Internal refuses a personal Gmail account (`org_internal`), so the client is External, in
  Testing for now; a deleted event's ID stays taken and an update brings it back, so the
  sync can be stateless; revoke answered 200 and no credential file is left.
- **The secret gates know Google's secrets**: the gitleaks config and the repository test
  now catch a Google client secret and a refresh token. Before this change gitleaks missed
  a bare refresh token entirely (probe P1); now probe P1b catches 4 of 4 shapes.
- `.gitignore` leaves out the console's `client_secret*.json` download and tq's
  `google-calendar.json`.
- **The records follow**: a new quality attribute "Shows tasks in the user's calendar"
  with QS-18 and QS-19, the "no network service" constraint lifted for this one outgoing
  use, risks RK-54 to RK-56, B-215 re-estimated ($35-75, 120-240 min) with its full
  scope, and three new backlog items (B-221 all-day events, B-222 calendar events shown in
  tq, B-223 a smoother connect).

## Demo
No product change, so no product demo. What stands in for it:
- the spike on your machine (design, "Spike results"), run by you in your own terminal,
  with only the allow-listed results read by the Lead;
- probe P1b: four throwaway repositories with fake Google-shaped values, scanned with
  `uv run python scripts/secret_scan.py --root <tree>`: each exit 1, each named by its
  Google rule (`google-oauth-client-secret` twice, `google-refresh-token` twice).

## Gates
```
ok    uv sync                 0.0s  Checked 70 packages in 0.30ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.1s  1216 files already formatted
ok    mypy                    0.2s  Success: no issues found in 183 source files
ok    secret scan             0.9s  secret scan: no leaks in 1368 files
ok    pytest --cov           48.8s  6940 passed in 48.00s | TOTAL 9057 0 2376 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.6s  Totals: 16 passed, 0 failed (16 items)
8 of 8 gates passed.
```

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| subject-matter-expert | opus / medium | 0 | 0 | 0 | 0 | 0 |
| stack-evaluator | opus / high | 2 | 2 | 0 | 0 | 0 |
| solution-architect (decide, 1 run) | opus / medium | 5 | 5 | 0 | 0 | 0 |
| security-architect | opus / medium | 8 | 8 | 0 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 8 | 8 | 0 | 0 | 0 |
| qa-engineer | haiku / high | 0 | 0 | 0 | 0 | 0 |

The general-purpose runs (3, sonnet / medium: probe P1, the mutation run, probe P1b) raised no findings. The architect's code work goes to B-215 (design D1), not as a backlog item for a finding.

## Findings
- stack-evaluator, auto-fix, major: F-01 no integration outscores every integration on the drivers as written. The ADR record adds the need and lifts "any network service" for this one use.
- stack-evaluator, auto-fix, minor: F-02 two facts unverified. The spike settled them.
- solution-architect, auto-fix, major: F-01 start-up imports. Fitness test and lazy imports, written into ADR-47 rule 9.
- solution-architect, auto-fix, major: F-02 the sync state. A stateless reconcile, ADR-47 rules 5 to 7.
- solution-architect, auto-fix, minor: F-03, F-04, F-05 room in modules near their limit, storage's boundary list, two settings. Written into ADR-47 rules 8 and 10 and its consequence lines.
- security-architect, auto-fix, major: F-01 CWE-532 the spike could leak secrets into the kept transcript. D2's safety rules rewritten.
- security-architect, auto-fix, major: F-02 LLM02 the deny rule covers one path and two tools. ADR-47 rule 4 and B-215 take a glob deny rule, a Bash deny, and the rule that agents never run connect, sync or disconnect.
- security-architect, auto-fix, major: F-03 CWE-798 no gate knows Google's secret shapes. D6 adds both shapes to the two gates and `.gitignore` before the spike; probes P1 and P1b confirmed it.
- security-architect, auto-fix, minor: F-04 CWE-532 reading "the first characters" of a secret shows it. D2 rewritten.
- security-architect, auto-fix, minor: F-05 CWE-522, F-06 ASVS V12, F-07 LINDDUN unawareness, F-08 NIST SSDF PW.8. Taken as ADR-47 rules (TLS and redirects, file open and mode, revoke before delete, a network-refusing test fixture).
- code-reviewer, auto-fix, minor: F-01 test-weakness, Google samples not at the limit length and no embedded `1//` near miss (mutation M1 survived). Test engineer fixed; all three mutations now caught.
- code-reviewer, auto-fix, minor: F-02 correctness, ADR-47 rule 6 delete and update conditions. Lead fixed.
- code-reviewer, auto-fix, minor: F-03 readability, raw strings for the config constants. Test engineer and devops engineer fixed.
- code-reviewer, auto-fix, minor: F-04 docs-sync, ADR-46 consequence line and the secret_scan.py comment citing ADR-47. Lead and devops engineer fixed.
- code-reviewer, auto-fix, minor: F-05 docs-sync, RK-54 mitigation rewritten from ADR-47 rule 4 with QS-19 cited. Lead fixed.
- code-reviewer, auto-fix, minor: F-06 docs-sync, B-166 estimate and the plan BUILD entry. Lead fixed.
- code-reviewer, auto-fix, minor: F-07 simplification, two stale rows removed from ADR-47 Deferred. Lead fixed.
- code-reviewer (round 2), auto-fix, minor: F-08 readability, the PLAN.md BUILD entry read as if B-166's kind changed. Lead fixed; no third round.
- code-reviewer, auto-fix, minor: seen in passing, ADR-47 Out of reach (two-way sync is direction c). Lead fixed.
- Watchdog: ran from the go-ahead through every unattended stretch. Failed notices: none so far.
- Reinstalls: none.
- Process finding, minor: 1 test-engineer run without a work record ($0.25, "no item", missing or malformed). Noted, no item: it repeats nothing.

## Security
No blocker-severity finding: the record 2026-12-14-investigate-google-calendar.md holds F-01 to F-03 major and F-04 to F-08 minor. All eight were accepted and fixed in this change.

## Maker edits to watched paths
Changed files (2 files changed, 80 insertions(+), 1 deletion(-)):
- scripts/secret_scan.py: 16 lines changed
- tests/tooling/unit/test_secret_scan.py: 65 lines added

New files: none.

## Decisions for you
1. **ADR-47, the Google Calendar decision (proposed).** It is the record connect-google-calendar
   (B-215) builds from: the one-way push, OAuth with PKCE and a pasted redirect address, the
   credentials file and its security rules. I recommend accepting it, because every choice
   in it is yours from the interview and the spike confirmed the parts that could have
   failed.
2. **Risk register entries this change adds** (accept keeps them as written):
   - RK-54 The Google refresh token leaks (low / medium; reduce by ADR-47 rule 4).
   - RK-55 Google's client rules force a weekly reconnect or block the owner (high /
     medium): high because you keep the client in Testing, where Google ends the refresh
     token after 7 days; accepted for now, the refusal names `tq calendar connect`, the
     README explains publishing.
   - RK-56 tq's push overwrites your edits in Google (medium / low; transfer: the connect
     text and the README say tq wins over edits made in Google).
   - RK-21 (notifier secret): its mitigation now names ADR-47's separate secret, and its
     links gain ADR-47.
   I recommend accepting them, because they are what the decision leaves open.
3. **A grooming is due at CLOSE.** Four items wait unplaced: B-220 agent-friendly logging,
   B-221 all-day events, B-222 calendar events shown in tq, B-223 a smoother connect. After
   "accept" I will close the change and then bring you the grooming plan; connect-google-
   calendar (B-215) stays next in the plan.

## Team cost
```
      Agent cost, change investigate-google-calendar (USD, API list-price equivalent)

      | Agent | Model | Effort | Runs | Tokens | Cost | Per run |
      |---|---|---|---|---|---|---|
      | code-reviewer | claude-opus-5-5 | high | 2 | 1,528,195 | 1.45 | 0.72 |
      | devops-engineer | claude-sonnet-5-5 | medium | 3 | 538,311 | 0.27 | 0.09 |
      | drafter | claude-sonnet-5-5 | medium | 1 | 250,238 | 0.23 | 0.23 |
      | general-purpose | claude-sonnet-5-5 | medium | 3 | 317,870 | 0.33 | 0.11 |
      | qa-engineer | claude-haiku-5-5 | high | 1 | 259,137 | 0.01 | 0.01 |
      | security-architect | claude-opus-5-5 | medium | 1 | 338,286 | 0.75 | 0.75 |
      | solution-architect | claude-opus-5-5 | medium | 1 | 609,228 | 1.19 | 1.19 |
      | stack-evaluator | claude-opus-5-5 | high | 1 | 1,261,348 | 1.30 | 1.30 |
      | subject-matter-expert | claude-opus-5-5 | medium | 1 | 928,420 | 0.76 | 0.76 |
      | test-engineer | claude-sonnet-5-5 | low | 3 | 869,764 | 0.52 | 0.17 |

      Total 6.81 over 17 runs

      Lead session cost: First call: 47,127 tokens of context.
      Agent cost, run 4e16e1a6-57a4-4831-ac29-6c948d24de80 (USD, API list-price equivalent)

      | Agent | Model | Effort | Runs | Tokens | Cost | Per run |
      |---|---|---|---|---|---|---|
      | lead | claude-opus-5-5 | high | 1 | 41,463,173 | 14.99 | 14.99 |

      Total 14.99 over 1 runs
      First call: 47,127 tokens of context.

      Agent work, change investigate-google-calendar (USD, API list-price equivalent)

      | Item | Agent | Runs | Cost | Tasks | Findings | Files |
      |---|---|---|---|---|---|---|
      | B-166 | code-reviewer | 2 | 1.45 | - | 8 (8 minor) | 0 |
      | B-166 | devops-engineer | 3 | 0.27 | 1, 1.2, 1.4 | - | 3 |
      | B-166 | drafter | 1 | 0.23 | - | - | 3 |
      | B-166 | general-purpose | 3 | 0.33 | 4.2 | - | 0 |
      | B-166 | qa-engineer | 1 | 0.01 | - | - | 1 |
      | B-166 | security-architect | 1 | 0.75 | - | 8 (3 major, 5 minor) | 0 |
      | B-166 | solution-architect | 1 | 1.19 | - | 5 (2 major, 3 minor) | 0 |
      | B-166 | stack-evaluator | 1 | 1.30 | - | 2 (1 major, 1 minor) | 0 |
      | B-166 | subject-matter-expert | 1 | 0.76 | - | - | 0 |
      | B-166 | test-engineer | 2 | 0.27 | 1, 1.4 | - | 4 |
      | no item | test-engineer | 1 | 0.25 | - | - | 2 |

      Total 6.81 over 17 runs; 1 run without a record
```

Change KPIs, as printed:

```
- Time-box overruns: 0%, 0 of 17 runs: met (≤ 10%)
KPIs of investigate-google-calendar (targets: docs/team/kpis.md)
Lead: $14.32, this change's part of session 4e16e1a6 ($14.99 in all)
- Turnaround: 73 min from G1, estimate 70-130: met
- Cost per change: $21.13 (agents $6.81, Lead $14.32), estimate $18-35: met
- Escaped defects: counted at retros, once found
- QA pack time: 120 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.7 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost in team changes: 68%: met (≤ 70%)
- Time-box overruns: 0%, 0 of 17 runs: met (≤ 10%)
```

All KPIs met; none needs a cause.

Estimate against actuals (design: medium, $18-35, 70-130 min, kind team):
- Size: medium as estimated (about 17 files, 4 task groups): inside.
- Cost: $21.13 (agents $6.81, Lead $14.32): inside $18-35.
- Time: 73 min from G1 (2026-12-14T07:58Z): inside 70-130 min.

## Tier changes
None.

Reply "accept", or say what to change.
