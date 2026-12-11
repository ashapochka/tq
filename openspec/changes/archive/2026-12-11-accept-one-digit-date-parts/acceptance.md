# Acceptance: accept-one-digit-date-parts

## Outcome

A year-first date may now drop the leading zero of its month or day: `2027.1.31`, `2027-1-31`,
`2027/1/31` and mixed widths such as `2027-01-5` are read, alone, with a time after a space
(`2027/1/31 09:00`) or joined by `T` (`2027-3-5T9:30`). A one-digit date that is not on the
calendar (`2027-2-30`, `2027-1-0`) is refused as "not a real date and time", as its two-digit
form is. Three-digit parts, a year and a month alone (`2027-1`) and a one-digit minute stay
refused. The help and both refusals list the forms with "leading zeros optional (for example
2026-11-25 09:00 or 2027.1.31 9:00)"; the README says the same and that a minute takes two
digits.

## Demo

Recorded 2026-12-11 15:14 UTC with the change's code (`uv run tq`), on a throwaway data
directory, `TZ=UTC` (full transcript in the session scratchpad, `c1/demo.md`; the README minute
bullet came after it and changes no output):

```
$ tq add demo --due 2027.1.31
added #1  demo  (due Sun 31 Jan 2027 09:00)            [exit 0]
$ tq add demo --due 2027-01-5
added #4  demo  (due Tue 5 Jan 2027 09:00)             [exit 0]
$ tq add demo --due "2027/1/31 09:00"
added #5  demo  (due Sun 31 Jan 2027 09:00)            [exit 0]
$ tq add demo --due 2027-3-5T9:30
added #7  demo  (due Fri 5 Mar 2027 09:30)             [exit 0]
$ tq add demo --due 2027-2-30
tq: '2027-2-30' is not a real date and time. Use YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional (for example 2026-11-25 09:00 or 2027.1.31 9:00), a day or date with an optional time (...), +30m, +2h, +1d, +1h30m, in 2 hours, or HH:MM.   [exit 1]
$ tq add demo --due 2027-001-31
tq: Unrecognized due time '2027-001-31'. Use YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional (...)   [exit 1]
$ tq add demo --due "2027-03-05 9:5"
tq: Unrecognized due time '2027-03-05 9:5'. Use YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional (...) Only '2027-03-05' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.   [exit 1]
$ tq add demo --due 1/31
tq: '1/31' is refused: a numeric date must start with a four-digit year. Write YYYY-MM-DD or a month name, for example 2027-01-31 or jan 31.   [exit 1]
```

## Gates

```
ok    uv sync                 Resolved 72 packages; Checked 69 packages
ok    ruff check              All checks passed!
ok    ruff format --check     1174 files already formatted
ok    mypy                    Success: no issues found in 179 source files
ok    pytest --cov            6783 passed in 81.39s | TOTAL 8888 0 2348 0 100%
ok    traceability            Traceability OK: every checked spec scenario has a Gherkin scenario.
ok    openspec validate       Totals: 16 passed, 0 failed (16 items)
7 of 7 gates passed.
```

- QA pass, scripted, before the fixes: 195 of 242 selected scenarios: 190 passed, 5 failed (QA-018, QA-024, QA-025, QA-237, QA-247: the pinned old forms text, updated by the QA engineer as task 2.2 planned); 4 scenarios added (QA-248..QA-251); by ID 9 of 9 passed.
- QA pack at qa-end: 244 of 244 passed, run log ok, 0 open defects. QA pack after the fixes (the `fixes` task): 244 of 244.
- Mutations: 6 proposed by the code reviewer, 6 CAUGHT (one run in a worktree, removed after).

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| spec-reviewer | claude-opus-5-5 / medium | 2 | 2 | 0 | 0 | 0 |
| subject-matter-expert (3 runs: consult, spec, demo) | claude-opus-5-5 / medium | 6 | 4 | 2 | 0 | 0 |
| code-reviewer (2 runs: review, rerun) | claude-opus-5-5 / high | 2 | 2 | 0 | 0 | 0 |
| ux-reviewer | claude-opus-5-5 / medium | 1 | 1 | 0 | 0 | 0 |
| qa-engineer | claude-haiku-5-5 / high | 1 | 0 | 0 | 0 | 1 |
| general-purpose (mutation run) | claude-sonnet-5-5 / medium | 0 | 0 | 0 | 0 | 0 |

The Lead's process finding (B-212) is not an agent run and is not in the table. The subject-matter-expert's demo F-01 is counted as auto-fixed: it is the decided point, listed under "Decisions made for you".

## Findings

PROPOSE
- spec-reviewer F-01 major: auto-fixed at PROPOSE (the text "leading zeros optional" reads as covering the minute; the user's wording kept, their answer 10a; scenario "Time with a one-digit minute is in no accepted form" added; the narrower wording goes under "Decisions made for you")
- spec-reviewer F-02 minor: auto-fixed at PROPOSE (day 0 had no scenario; `2027-1-0` added to "One-digit date outside the calendar refused with the accepted forms")
- subject-matter-expert (spec) F-01 minor: auto-fixed (scenario "Year-first date with one-digit parts and a time after a space")
- subject-matter-expert (spec) F-02 minor: auto-fixed (scenario "Year-first date with only a year and a month is in no accepted form")
- subject-matter-expert (spec) F-03 minor: auto-fixed with spec-reviewer F-01 (same point)

VERIFY, round 1
- code-reviewer F-01 minor: auto-fixed (two unit tests still named "dotted"; the one-digit-minute row mixed into a date-rule table; the test engineer renamed both and moved the row to `test_a_one_digit_minute_is_unrecognized`; the rerun confirmed)
- code-reviewer F-02 minor: auto-fixed by the Lead (design D3 and the Estimate described the plan, not what was built; D3's bullet reworded, "(nine built)"; the rerun confirmed)
- ux-reviewer F-01 minor: auto-fixed by the Lead (README bullet: "A **minute** always takes two digits: `9:5` is refused. Write `9:05`.")
- subject-matter-expert (demo) F-01 minor: the decided point (the demo shows `9:5` refused after "leading zeros optional"); listed under "Decisions made for you" with the demo pair
- subject-matter-expert (demo) F-02 minor: backlog B-210 (idea: accept a one-digit minute)
- subject-matter-expert (demo), seen in passing, minor: backlog B-211 (the title hint after a refused due text that was one quoted word points the wrong way; older than this change)
- qa-engineer observation 4 minor: dismissed as a finding of this change: the rtk hook rewrote two of its read-only Bash calls and it read the files with Read instead; no work lost; the guards already accept a leading `rtk` (B-199), B-209 follows in this run

VERIFY, round 2 (code-reviewer rerun)
- no findings

Process findings (Lead)
- minor: the Lead sent a G1 notice in a picked run; the phase guard then held BUILD until the user's "apply" (one stop for the user): backlog B-212

Watchdog: ran for every unattended stretch (restarted after each notice). Notices: failed notices: none.

Reinstalls: none.

## Maker edits to watched paths

None.

## Decisions for you

None.

## Decisions made for you

- **The forms text's "leading zeros optional" and the minute** (spec review F-01, the expert's
  F-03 and demo F-01). Your wording (interview answer 10a) puts "leading zeros optional" right
  after `HH:MM`, so it can be read as covering the minute too, while tq refuses `9:5` (the demo
  above shows the pair). Taken: keep your wording, and pin the minute's refusal with the
  scenario "Time with a one-digit minute is in no accepted form" and a README bullet ("A
  **minute** always takes two digits"), because the wording was your explicit choice and a
  scenario makes the scope testable. The alternative, reversible in one line and the QA
  scenarios that pin the text: `YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in the month, day and
  hour (for example ...)`; or accept the minute too (B-210).

## Team cost

Agent cost, change accept-one-digit-date-parts (USD, API list-price equivalent)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 879,826 | 1.03 | 0.51 |
| drafter | claude-sonnet-5-5 | medium | 1 | 106,391 | 0.21 | 0.21 |
| general-purpose | claude-sonnet-5-5 | medium | 1 | 140,870 | 0.15 | 0.15 |
| qa-engineer | claude-haiku-5-5 | high | 1 | 1,239,299 | 0.10 | 0.10 |
| software-engineer | claude-sonnet-5-5 | medium | 1 | 338,974 | 0.13 | 0.13 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 144,848 | 0.29 | 0.29 |
| subject-matter-expert | claude-opus-5-5 | medium | 3 | 872,548 | 1.10 | 0.37 |
| test-engineer | claude-sonnet-5-5 | low | 2 | 735,158 | 0.42 | 0.21 |
| ux-reviewer | claude-opus-5-5 | medium | 1 | 126,700 | 0.29 | 0.29 |

Total 3.72 over 13 runs

Agent cost, run 4f01a4fd-7f4d-48d9-a6e5-93c523e28c5b (the Lead's session)

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| lead | claude-opus-5-5 | high | 1 | 22,823,758 | 8.43 | 8.43 |

Total 8.43 over 1 runs. First call: 47,593 tokens of context.

Agent work per backlog item (B-208):

| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-208 | code-reviewer | 2 | 1.03 | - | 2 (2 minor) | 0 |
| B-208 | drafter | 1 | 0.21 | 1.1, 1.2, 2.1, 2.2 | - | 4 |
| B-208 | general-purpose | 1 | 0.15 | - | - | 0 |
| B-208 | qa-engineer | 1 | 0.10 | - | - | 6 |
| B-208 | software-engineer | 1 | 0.13 | 1.2 | - | 3 |
| B-208 | spec-reviewer | 1 | 0.29 | - | 2 (1 major, 1 minor) | 0 |
| B-208 | subject-matter-expert | 3 | 1.10 | - | 5 (5 minor) | 0 |
| B-208 | test-engineer | 2 | 0.42 | 1.1 | - | 7 |
| B-208 | ux-reviewer | 1 | 0.29 | - | 1 (1 minor) | 0 |

Total 3.72 over 13 runs

```
KPIs of accept-one-digit-date-parts (targets: docs/team/kpis.md)
Lead: $7.32, this change's part of session 4f01a4fd ($8.43 in all)
- Turnaround: 23 min from G1, estimate 20-35: met
- Cost per change: $11.04 (agents $3.72, Lead $7.32), estimate $5-12: met
- Escaped defects: counted at retros, once found
- QA pack time: 145 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 2.1 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost in other changes: 66%: not met (≤ 40%)
- Time-box overruns: 0%, 0 of 13 runs: met (≤ 10%)
```

- Lead's share of cost in other changes not met (66%, target ≤ 40%): the Lead held PROPOSE's triage and fixed the delta spec itself (5 findings), wrote the README and design fixes, and the session paid for a stop at the misrecorded G1 (B-212).

Estimate against the actuals (design, Estimate):
- Size: small, as estimated.
- Cost: estimate $5-12, actual $11.04 (agents $3.72, Lead $7.32): inside.
- Time: estimate 20-35 min from G1 to G2, actual 23 min: inside.

## Tier changes

None.

Accepted by the Lead under L-73.
