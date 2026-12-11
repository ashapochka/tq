# Acceptance: accept-dotted-year-dates

## Outcome

`tq` now reads a year-first date written with dots, `2027.01.31`, exactly like `2027-01-31`
and `2027/01/31`: alone (09:00), with a time after a space or a `T`, with a one-digit hour or
am/pm, in `tq add`, `tq when` and every command that takes a due time. A trailing dot
(`2027.01.31.`), spaces after the dots (`2027. 01. 31`), mixed separators (`2027.03-05`) and
one-digit parts (`2027.1.31`) are still refused, and the general refusal's list now names
`YYYY.MM.DD HH:MM`, so a user who typed the dot form slightly wrong sees what works. Day-first
dotted dates (`31.01.2027`) keep their four-digit-year refusal. The traceability gate also
learned that a started change may remove a scenario (ADR-45, proposed).

## Demo

Run 2026-12-11 14:24 EET with the checkout's `tq` on a throwaway data directory:

```
$ tq add review --due 2027.01.31
added #1  review  (due Sun 31 Jan 2027 09:00)
[exit 0]

$ tq add visa --due 2027.03.05T14:00
added #2  visa  (due Fri 5 Mar 2027 14:00)
[exit 0]

$ tq add call --due 2027.03.05 9:30
added #3  call  (due Fri 5 Mar 2027 09:30)
[exit 0]

$ tq when 2027.01.31 5pm
Sun 31 Jan 2027 17:00
[exit 0]

$ tq add x --due 2027.01.31.
tq: Unrecognized due time '2027.01.31.'. Use YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM (for example 2026-11-25 09:00), a day or date with an optional time (tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m, +2h, +1d, +1h30m, in 2 hours, or HH:MM.
[exit 1]

$ tq add x --due 2027. 01. 31
tq: Unrecognized due time '2027. 01. 31'. Use YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM (for example 2026-11-25 09:00), ...
[exit 1]

$ tq add x --due 31.01.2027
tq: '31.01.2027' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31.
[exit 1]

$ tq add x --due 2027.02.30
tq: '2027.02.30' is not a real date and time. Use YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM (for example 2026-11-25 09:00), ...
[exit 1]
```

No later fix changed this output.

## Gates

```
ok    uv sync                 0.0s  Checked 69 packages in 0.50ms
ok    ruff check              0.1s  All checks passed!
ok    ruff format --check     0.1s  1167 files already formatted
ok    mypy                    0.3s  Success: no issues found in 179 source files
ok    pytest --cov           49.3s  6571 passed in 48.15s | TOTAL 8853 0 2330 0 100%
ok    traceability            0.1s  Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       0.6s  Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed.
```

- QA pass R-76, the scripted pass before the fixes: 193 scenarios: 189 passed, 4 failed (the
  four scenarios that quoted the old accepted-forms text, updated in the pass).
- QA pack after the fixes (the `fixes` task): 240 scenarios: 240 passed, 0 known, 0 failed, 0 fixed.

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer | claude-opus-5-5 / medium | 5 | 5 | 0 | 0 | 0 |
| subject-matter-expert (3 runs: consult, spec, demo) | claude-opus-5-5 / medium | 3 | 1 | 2 | 0 | 0 |
| code-reviewer (2 runs) | claude-opus-5-5 / high | 10 | 10 | 0 | 0 | 0 |
| ux-reviewer | claude-opus-5-5 / medium | 2 | 1 | 0 | 0 | 1 |
| prompt-auditor | claude-opus-5-5 / high | 1 | 1 | 0 | 0 | 0 |
| qa-engineer | claude-haiku-5-5 / high | 0 | 0 | 0 | 0 | 0 |

## Findings

PROPOSE
- spec-reviewer F-01 coverage-gap major: auto-fixed (spaced scenario without a trailing dot)
- spec-reviewer F-02 coverage-gap major: auto-fixed (mixed-separator scenario and sentence)
- spec-reviewer F-03 coverage-gap minor: auto-fixed (date-only dotted scenario)
- spec-reviewer F-04 overlap minor: auto-fixed (a space after the dot is no whitespace to ignore)
- spec-reviewer F-05 terminology minor: auto-fixed (scenario renamed "Dot separated year-first date joined to its time by T")
- subject-matter-expert (spec) F-01 surprise minor: backlog B-207 (Hungarian form)
- subject-matter-expert (spec) F-02 missing-case minor: backlog B-208 (one-digit month and day)
- subject-matter-expert (spec) seen in passing, Why wording: auto-fixed

BUILD
- software-engineer F-01 minor: the traceability gate failed while the change removes a scenario; auto-fixed by task group 3 (D5, `scripts/check_traceability.py`), a decision made for the user under L-73, reversible and inside the change

VERIFY, round 1
- code-reviewer F-01 rule-violation major: auto-fixed (ADR-45 proposed; `.claude/rules/testing.md` and `STRUCTURE.md` cite it; design's ADR candidates)
- code-reviewer F-02 test-weakness minor: auto-fixed by the test engineer; its mutation `in_removed = True` CAUGHT
- code-reviewer F-03 rule-violation minor: auto-fixed (dotted rows folded into existing tables)
- code-reviewer F-04 simplification minor: auto-fixed (test engineer)
- code-reviewer F-05 readability minor: auto-fixed (devops engineer, `main_specs`)
- code-reviewer F-06 simplification minor: auto-fixed (devops engineer, `checked_changes`)
- code-reviewer F-07 rule-violation minor: auto-fixed (proposal Impact, design Estimate note)
- ux-reviewer F-01 consistency minor: dismissed: the accepted-forms list was never exhaustive (noon, +1w, 5 pm and full weekday names are absent too) and the slash form was absent before this change; the user asked only to add the dotted form
- ux-reviewer F-02 message-clarity minor: auto-fixed (README bullet: spaced form without a trailing dot, mixed separators)
- subject-matter-expert (demo) F-01 surprise minor: auto-fixed (proposal's Why names the users served; B-207 and B-208 note the Korean form needs both)
- prompt-auditor F-01 duplicate-drift minor: auto-fixed (`testing.md` states the same capability and `--all`)
- qa-engineer: no defects; QA-018, QA-024, QA-025, QA-237 updated for the new text; QA-246, QA-247 added
- mutations (3): all CAUGHT (check_traceability `in_removed = True`; dates `\2` -> `[-/.]`; normalize `.` removed)

VERIFY, round 2 (code-reviewer rerun)
- code-reviewer F-01 readability minor: auto-fixed (task 2.1 text)
- code-reviewer F-02 readability minor: auto-fixed (QA file header R-27 -> R-76, by the Lead)
- code-reviewer F-03 readability minor: auto-fixed (proposal Impact names QA-246, QA-247)

Process findings (Lead)
- minor: the Lead started the mutation run's worktree (inside the project, `.claude/worktrees/`) while the `fixes` gate ran; `test_every_mentioned_decision_exists` read the worktree's copy and failed; rerun after removing the worktree passed. Cost: one extra `fixes` run (about 3 min).
- minor: the Lead first set the expert's and drafter's time boxes at 40 min (twice the `other` box) before correcting the drafter's to 20; no run overran.
- minor: the makers (test engineer, software engineer, devops engineer twice) could not run some of their own checks: a hook rewrote ruff, pytest and the gate command with an `rtk` prefix that the lane guard or the auto-mode check denied; the Lead ran those checks. B-199 (accept-rtk-prefix) is the run's next change.

Watchdog: ran for every unattended stretch (started at the run's start, stopped by the interview notice, restarted at the answers). Notices: all sent, none failed.

Reinstalls: none.

## Maker edits to watched paths

Changed files (`git diff --stat`):

```
 scripts/check_traceability.py           | 65 ++++++++++++++++++++++++++++---
 tests/tooling/unit/test_traceability.py | 68 +++++++++++++++++++++++++++++++++
 2 files changed, 127 insertions(+), 6 deletions(-)
```

Both are the traceability fix of task group 3 (D5, ADR-45). New files: none.

## Decisions for you

- ADR-45 (proposed), what the traceability gate does while a started change removes a
  requirement: it skips that requirement's main-spec scenarios. I recommend accepting it
  because it keeps the main specs untouched until the archive and keeps every other
  scenario checked; in this picked run the Lead's acceptance below accepts it.

## Decisions made for you

- The traceability gate failed at BUILD: the main spec keeps the scenario "Year-first date
  with dots is in no accepted form" until the archive, while the tests follow the delta. I
  took the fix that keeps the lifecycle as it is: `scripts/check_traceability.py` skips a
  main-spec scenario whose requirement a checked live change removes (task group 3, design
  D5), recorded as ADR-45 (proposed; this acceptance accepts it) and cited in
  `.claude/rules/testing.md`. The other options (keep the old Gherkin, keep the name on a new
  scenario, sync the spec before the archive) are weighed in ADR-45. Reversible: one script
  function and its tests.
- UX F-01 (the accepted-forms list names `-` and `.` but not `/`) dismissed: the list has
  never been exhaustive, and the slash form was absent before this change.

## Team cost

Agent cost, change accept-dotted-year-dates (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 1,280,572 | 1.51 | 0.76 |
| devops-engineer | claude-sonnet-5-5 | medium | 2 | 589,675 | 0.31 | 0.15 |
| drafter | claude-sonnet-5-5 | medium | 1 | 350,411 | 0.24 | 0.24 |
| general-purpose | claude-sonnet-5-5 | medium | 1 | 135,324 | 0.13 | 0.13 |
| prompt-auditor | claude-opus-5-5 | high | 1 | 136,818 | 0.24 | 0.24 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 2,045,358 | 0.04 | 0.04 |
| software-engineer | claude-sonnet-5-5 | medium | 1 | 322,652 | 0.14 | 0.14 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 104,249 | 0.29 | 0.29 |
| subject-matter-expert | claude-opus-5-5 | medium | 3 | 627,770 | 1.00 | 0.33 |
| test-engineer | claude-sonnet-5-5 | low | 3 | 1,737,419 | 0.72 | 0.24 |
| ux-reviewer | claude-opus-5-5 | medium | 1 | 96,609 | 0.28 | 0.28 |

Total 4.90 over 17 runs

Agent cost, run bb3699fe-d3b1-4997-9e4a-12e969b81a83 (the Lead's session)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 34,006,837 | 11.06 | 11.06 |

Total 11.06 over 1 runs. First call: 47,620 tokens of context.

Agent work per backlog item (B-198):

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-198 | code-reviewer | 2 | 1.51 | - | 10 (1 major, 9 minor) | 0 |
| B-198 | devops-engineer | 2 | 0.31 | 3.2 | - | 2 |
| B-198 | drafter | 1 | 0.24 | - | - | 4 |
| B-198 | general-purpose | 1 | 0.13 | - | - | 0 |
| B-198 | prompt-auditor | 1 | 0.24 | - | 1 (1 minor) | 0 |
| B-198 | qa-engineer | 1 | 0.04 | - | - | 8 |
| B-198 | software-engineer | 1 | 0.14 | 1.2 | 1 (1 minor) | 3 |
| B-198 | spec-reviewer | 1 | 0.29 | - | 5 (2 major, 3 minor) | 0 |
| B-198 | subject-matter-expert | 3 | 1.00 | - | 3 (3 minor) | 0 |
| B-198 | test-engineer | 3 | 0.72 | 1.1, 3.1 | - | 9 |
| B-198 | ux-reviewer | 1 | 0.28 | - | 2 (2 minor) | 0 |

Total 4.90 over 17 runs

```
KPIs of accept-dotted-year-dates (targets: docs/team/kpis.md)
Lead: $10.55, this change's part of session bb3699fe ($11.06 in all)
- Turnaround: 30 min from G1, estimate 20-35: met
- Cost per change: $15.45 (agents $4.90, Lead $10.55), estimate $4-9: not met
- Escaped defects: counted at retros, once found
- QA pack time: 65 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 2.4 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost in other changes: 68%: not met (≤ 40%)
- Time-box overruns: 0%, 0 of 17 runs: met (≤ 10%)
```

- Cost per change not met: the unplanned traceability fix (2 maker runs, a prompt audit, ADR-45) and a second code-review round; the Lead's part includes the run's interview and setup for all three changes.
- Lead's share in other changes not met (68%, target ≤ 40%): the Lead's part carries the run's start (start choice, interview, probes for three changes) and its own docs, ADR and triage edits; the shared-session split counts all of it to this change.

Estimate against the actuals (design, Estimate):
- Size: small as estimated, by files; the BUILD-found tooling fix (task group 3, ADR-45) and the prompt audit it brought added scope.
- Cost: estimate $4-9, actual $15.45 (agents $4.90, Lead $10.55): outside, above.
- Time: estimate 20-35 min from G1 to G2, actual 30 min: inside.

## Tier changes

None.

Accepted by the Lead under L-73.
