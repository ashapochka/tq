# Acceptance: refine-due-time-refusal

## Outcome

- Every due-time refusal, and the `--due` help of `add`, `when`, the task ID form and `dup`, now says leading zeros are optional in the month, day and hour, not in the minute. `9:5` is still refused, and nothing in the text suggests otherwise any more (B-210).
- `add` gives its advice "If the rest is your title, put the title first, or write -- after the due time." only when the words left after the readable part hold a plain word: a word with a letter of any alphabet and no digit, other than `am`, `pm`, `a`, `p`, `z` or `utc` in any letter case, with or without dots. A broken time such as `"2027-03-05 9:5"`, `9:5 PM`, `5:30 p.m.` or `at 9:5` no longer gets advice that points the wrong way. Swallowed title words such as `call dentist` or `3 copies` still get it (B-211).
- The sentence `Only '<run>' reads as a due time.` stays in every case, as `when` already showed it.

## Demo

Recorded again at 2026-12-13T17:48Z after the VERIFY fixes, on a throwaway data directory in the session scratchpad, with `XDG_DATA_HOME` set inline on every call. `<forms>` stands for the forms text shown in full on the first line.

```
$ tq add review --due blah
tq: Unrecognized due time 'blah'. Use YYYY-MM-DD HH:MM or YYYY.MM.DD HH:MM, leading zeros optional in the month, day and hour, not in the minute (for example 2026-11-25 09:00 or 2027.1.31 9:00), a day or date with an optional time (tomorrow 9am, fri 17:30, nov 25, 25 nov 10:00), +30m, +2h, +1d, +1h30m, in 2 hours, or HH:MM.
[exit 1]

$ tq add demo --due "2027-03-05 9:5"
tq: Unrecognized due time '2027-03-05 9:5'. Use <forms>. Only '2027-03-05' reads as a due time.
[exit 1]

$ tq add demo --due 2027-03-05 9:5 PM
tq: Unrecognized due time '2027-03-05 9:5 PM'. Use <forms>. Only '2027-03-05' reads as a due time.
[exit 1]

$ tq add call --due tomorrow 5:30 p.m.
tq: Unrecognized due time 'tomorrow 5:30 p.m.'. Use <forms>. Only 'tomorrow 5:30' reads as a due time.
[exit 1]

$ tq add demo --due tomorrow at 9:5
tq: Unrecognized due time 'tomorrow at 9:5'. Use <forms>. Only 'tomorrow at' reads as a due time.
[exit 1]

$ tq add --due tomorrow 3 copies
tq: Unrecognized due time 'tomorrow 3 copies'. Use <forms>. Only 'tomorrow' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.
[exit 1]

$ tq add --due tomorrow 9am call dentist
tq: Unrecognized due time 'tomorrow 9am call dentist'. Use <forms>. Only 'tomorrow 9am' reads as a due time. If the rest is your title, put the title first, or write -- after the due time.
[exit 1]

$ tq when 2027-03-05 9:5
tq: Unrecognized due time '2027-03-05 9:5'. Use <forms>. Only '2027-03-05' reads as a due time.
[exit 1]

$ tq add demo --due "2027-3-5 9:05"
added #1  demo  (due Fri 5 Mar 2027 09:05)
[exit 0]

$ tq list
#1  -  Fri 5 Mar 2027 09:05  demo
[exit 0]
```

## Gates

The `fixes` task's full gate run (no options), after the last fix:

- uv sync: Checked 70 packages
- ruff check: All checks passed!
- ruff format --check: 1207 files already formatted
- mypy: Success: no issues found in 183 source files
- secret scan: no leaks in 1358 files
- pytest --cov: 6929 passed in 92.09s, 100% branch coverage
- traceability: every checked spec scenario has a Gherkin scenario
- openspec validate --all --strict: 16 passed, 0 failed (16 items)

QA: R-80 (first round) and R-81 (the fix round). The last `qa-end` and the `fixes` task's pack: 250 scenarios: 250 passed, 0 known, 0 failed, 0 fixed?; run log check ok; defect check 0 open, 0 blocking. R-80 re-pinned 7 scenarios (QA-018, QA-024, QA-025, QA-237, QA-247, QA-250, QA-251) and added QA-252 to QA-256; R-81 re-pinned the same 7 to the user's answer 2a and added QA-257. No defect found.

Mutations: 6 in two worktree runs, 6 caught (M1-M5 from the code review's first round, M6 proving its second round's F-02 fix).

## Reviews

| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| subject-matter-expert consult | opus / medium | 3 | 0 | 1 | 2 | 0 |
| spec-reviewer | opus / medium | 4 | 4 | 0 | 0 | 0 |
| subject-matter-expert spec | opus / medium | 3 | 2 | 1 | 0 | 0 |
| code-reviewer (2 runs) | opus / high | 8 | 8 | 0 | 0 | 0 |
| solution-architect review (1 run) | opus / medium | 1 | 1 | 0 | 0 | 0 |
| ux-reviewer (2 runs) | opus / medium | 2 | 0 | 0 | 2 | 0 |
| subject-matter-expert demo | opus / medium | 2 | 0 | 1 | 0 | 1 |
| qa-engineer (2 runs) | haiku / high | 0 | 0 | 0 | 0 | 0 |

## Findings

- subject-matter-expert consult F-01 missing-case major: the grooming's literal rule (digits, `:`, `.`) misses `9:5pm`, `T9:5Z`: escalated at the interview, settled by answer 1a (the plain-word test).
- subject-matter-expert consult F-02 idea minor: no advice after a quoted due value: backlog B-217 (answer 3a).
- subject-matter-expert consult F-03 term minor: name the fields that drop a zero: escalated at the interview, settled by answer 2a.
- spec-reviewer F-01 terminology-drift major: "title word" already meant any title word: auto-fixed, the concept is "plain word" and the requirement "Title advice only when a plain word is left".
- spec-reviewer F-02 coverage-gap major: no scenario for the exception list: auto-fixed, scenario "A broken time with a separate PM gets no title advice".
- spec-reviewer F-03 ambiguous-wording minor: which letters count: auto-fixed, "a letter of any alphabet", unit row with `купить`.
- spec-reviewer F-04 terminology-drift minor: "due date" in a scenario name: auto-fixed, "after a date".
- subject-matter-expert spec F-01 missing-case major: `at` might count as a title word: wrong on inspection (the readable run takes in `at`), fixed all the same by the scenario "A broken time after at gets no title advice".
- subject-matter-expert spec F-02 missing-case minor: other trackers' date words (`next week`, `eod`) keep the advice: auto-fixed, a design note says it is on purpose.
- subject-matter-expert spec F-03 idea minor: name the word that did not read: backlog B-218.
- code-reviewer F-01 rule-violation minor: QA file 79 missing from task 2.2: auto-fixed.
- code-reviewer F-02 readability minor: docstring and README said "title word" and "title-like word": auto-fixed.
- code-reviewer F-03 simplification minor: re-wrapping the error in a new `TqError`: auto-fixed, a plain re-raise.
- code-reviewer F-04 readability minor: one test checked two intents: auto-fixed, `test_check_due_text_keeps_the_words_after_the_readable_run`.
- code-reviewer round 2 F-01 contract-drift major: 7 QA scenarios pinned the wording before answer 2a: the review ran between the code fix and task 2.2's planned re-pin; R-81 re-pinned them, and the pack passes 250 of 250. No change beyond the planned step.
- code-reviewer round 2 F-02 test-weakness minor: no plain-word row with a dot: auto-fixed, row `approx.`, proved by mutation M6 (caught).
- code-reviewer round 2 F-03 readability minor: design and task lines from before the fixes: auto-fixed.
- code-reviewer round 2 F-04 readability minor: B-217 used the old requirement name: auto-fixed (backlog and plan).
- solution-architect F-01 rule-violation minor: `domain/errors.py` at 180 of 200 lines unnamed in the design (RK-19): auto-fixed, a Risks line; the register updates are under Decisions for you.
- ux-reviewer F-01 message-clarity minor: the semicolon in the forms text: escalated during VERIFY, the user's answer 2a ("…, not in the minute (…"), fixed.
- ux-reviewer F-02 message-clarity minor: `5:30 p.m.` still got the advice (following it would give 05:30): escalated during VERIFY, the user's answer 1a (dots ignored), fixed with a scenario.
- subject-matter-expert demo F-01 missing-case minor: a title whose every word holds a digit (`1:1`, `Q4`) gets no advice: backlog B-219.
- subject-matter-expert demo F-02 idea minor: accept `9:5` as 09:05: dismissed, the user decided at the grooming of 2026-12-13 (answer 2a) to keep refusing it.
- Lead, process, major: the demo re-recording ran 10 commands against the user's real database: a no-op `sed` failed in a `&&` chain before `cd` and `export XDG_DATA_HOME`, and the loop after a `;` ran with the variable unset. It added task #5 `demo`; at the user's request (`b`) the Lead ran `tq rm 5`, so it is in the bin. Where it went: a line under Decisions for you (a lesson and a rule).
- Lead, process, minor: the escalation notice during VERIFY stopped the watchdog while the QA engineer and the mutation run still worked, until the user's answer started it again. Every other unattended stretch had the watchdog. Where it went: a line under Decisions for you, folded into the lesson below. No notice failed.
- QA observation (not a finding): no QA scenario pins the `add` and `when` help wording; the forms text in help is covered by QA-237 (the task ID form) and the unit tests of the constant.
- Overruns: none (0 of 20 runs).
- Reinstalls: none.

## Maker edits to watched paths

None (the `report` task's two watched-paths steps listed no changed and no new file).

## Decisions for you

1. **Risk register updates the architect proposed (RK-19, RK-01).** RK-19 tracks modules near the 200-line limit; RK-01 tracks the prompt hook's start-up path. I recommend accepting both, because they only bring the register up to date:
   - RK-19 mitigation: `domain/errors.py` 178 → 180 lines.
   - RK-01 mitigation, a line added: "refine-due-time-refusal: trigger checked, `tq.domain.due.plain_words` joins the start-up path, no new extension import."
2. **A lesson from the real-database incident.** The demo once ran against `~/.local/share/tq/tq.db` (Findings, the Lead's process finding). I recommend accepting a lesson in the lessons record and one rule in VERIFY's Demo bullet (`verify.md`), checked by the prompt auditor before the commit: "run every product command with `XDG_DATA_HOME=<absolute folder>` inline in front of it, and stop a script whose folder variable is empty; never set it with an `export` that depends on an earlier command succeeding". The same lesson notes that an escalation notice mid-run stops the watchdog, so the Lead starts it again at once while agents still run.

## Team cost

Agent cost, change refine-due-time-refusal (USD, API list-price equivalent):

| Agent | Model | Effort | Runs | Tokens | Cost | Per run |
|---|---|---|---|---|---|---|
| code-reviewer | claude-opus-5-5 | high | 2 | 934,313 | 1.11 | 0.56 |
| drafter | claude-sonnet-5-5 | medium | 1 | 202,620 | 0.23 | 0.23 |
| general-purpose | claude-sonnet-5-5 | medium | 2 | 224,176 | 0.22 | 0.11 |
| qa-engineer | claude-haiku-5-5 | high | 2 | 3,506,637 | 0.08 | 0.04 |
| software-engineer | claude-sonnet-5-5 | medium | 2 | 651,879 | 0.31 | 0.15 |
| solution-architect | claude-opus-5-5 | medium | 1 | 729,908 | 0.73 | 0.73 |
| spec-reviewer | claude-opus-5-5 | medium | 1 | 182,162 | 0.37 | 0.37 |
| subject-matter-expert | claude-opus-5-5 | medium | 3 | 457,155 | 0.89 | 0.30 |
| test-engineer | claude-sonnet-5-5 | low | 4 | 734,724 | 0.50 | 0.12 |
| ux-reviewer | claude-opus-5-5 | medium | 2 | 391,503 | 0.66 | 0.33 |

Total 5.11 over 20 runs. Lead session 26dc4f63: $10.84 in all, $10.08 of it this change's part. First call: 46,978 tokens of context (under 50,000).

Change KPIs (targets: `docs/team/kpis.md`):

- Turnaround: 34 min from G1, estimate 25-50: met
- Cost per change: $15.19 (agents $5.11, Lead $10.08), estimate $6-14: not met. Cause: the user's VERIFY escalation (answers 1a, 2a) added a second build and QA round (two test-engineer, one software-engineer and one QA run, a second `fixes` pack), and the real-database incident took Lead calls.
- Escaped defects: counted at retros, once found
- QA pack time: 26 s, the median of 3 qa-end passes: met (≤ 150 s)
- QA engineer time: 3.0 min, the longest of 2 runs: met (≤ 20 min)
- Lead's share of cost in other changes: 66%: not met (≤ 40%). Cause: the Lead triaged 23 findings from 8 reviewer runs, wrote the acceptance report itself (a small change), and handled the incident.
- Time-box overruns: 0%, 0 of 20 runs: met (≤ 10%)

Work per backlog item (`work --change`): every run of the 20 carried a work record; each served B-210 and B-211 but the lint fix, the dotted-row fix and the second mutation run (B-211 only). Tasks 1.1-1.4 by the test and software engineers, 2.2 by the QA engineer; findings as in Reviews.

Estimate against actuals: size small, as estimated; cost $15.19 against $6-14, above the range; time 34 min against 25-50 min, inside.

## Tier changes

None.

Reply "accept", or say what to change.
