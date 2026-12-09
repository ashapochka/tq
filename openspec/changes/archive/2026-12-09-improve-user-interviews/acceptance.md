# Acceptance: improve-user-interviews

## Outcome
Every question the Lead asks you now opens with its subject: what it is about, why it comes
up now, and what each backlog item, risk, decision record, defect or finding it names by ID
is. What decides sits in the text that shows in full colour (the question and the option
labels, at most five words each); the dim descriptions only add detail. Longer examples go
in the question text. When an option needs more than its label and a one-line example, the
Lead asks in plain chat, numbered (1a, 1b, 2a), and you answer by typing them. When an
answer opens a branch, a follow-up round asks about it. The rule is one bullet in the
lifecycle's core file ("Asking the user", Starting a change); the G1, G2 and grooming
templates and the team-adoption round point at it; lesson L-71 records your request.

## Demo
No product command changed, so there is no `tq` transcript. This change's own PROPOSE
interview (2026-12-09) was the trial of the new style: one round of two questions, each
opening with its subject ("READABILITY. Backlog item B-164, point 4, ..."), labels holding
the key words ("Key words in labels (Recommended)"), and the second question's example in
the question text. Your answers set the rule: key words in labels, plain chat for long
options, examples in the question text. The decision below is asked the new way.

## Gates
Last full gate (the `verify` task, rerun on its own): ok uv sync; ok ruff check (All checks
passed!); ok ruff format --check (1026 files already formatted); ok mypy (no issues found in
160 source files); ok pytest --cov (6002 passed; TOTAL 7710 statements, 0 missed, 2044
branches, 0 partial, 100%); ok traceability; ok openspec validate (16 passed, 0 failed). 7 of 7
gates passed. Architecture candidates: no TRIGGER. QA pack (`qa-end`): 225 scenarios: 225
passed, 0 known, 0 failed, 0 fixed?, in 116 s; defect check 0 open, 0 blocking. QA smoke
(`qa-start`): 3 scenarios: 3 passed, 0 known, 0 failed, 0 fixed?.

## Reviews
| Agent | Model / effort | Findings | Auto-fixed | Backlog | Escalated | Dismissed |
|---|---|---|---|---|---|---|
| prompt-auditor (2 runs) | opus / high | 5 (5 minor), plus 1 minor seen in passing | 6 | 0 | 0 | 0 |
| qa-engineer (1 run, R-63) | haiku / high | 0 (1 observation) | - | - | - | - |

No code-reviewer (no code), no mutation run, no solution-architect (no TRIGGER), no
ux-reviewer (no user-visible text path), no subject-matter-expert (a tooling change). The
`drafter` (2 runs) drafted the planning files and the fixes' old and new text; it is not a
reviewer.

## Findings
Prompt-auditor, round 1 (round 2, fixes only: no findings):
- F-01 contradiction minor: `propose.md` step 2 named the question tool only and
  "recommendation first", against the new rule's plain-chat questions and subject-first line;
  auto-fixed (the step allows the question tool or numbered plain chat text, each question
  opening with its subject).
- F-02 ambiguous-instruction minor: the subject line was defined only through an item named by
  ID; auto-fixed (it says what the question is about and why now, and what each named item is
  about).
- F-03 contradiction minor: `team-adoption`'s "one short round" against the rule's follow-up
  round; auto-fixed (one short round, and a follow-up round only for a branch an answer opens).
- F-04 contradiction minor: L-71 cited lifecycle phase files directly, against the lessons
  record's citation format; auto-fixed (one `SKILL.md` line by section names).
- F-05 ambiguous-instruction minor: the templates cited "(Asking the user)", a bullet, not a
  section; auto-fixed ("(Starting a change, Asking the user)").
- F-06 privacy minor (seen in passing): the new text named the user's medical condition in a
  public repository; auto-fixed (neutral words in L-71's evidence and in the change's proposal
  and design). The committed `BACKLOG.md` line 33 still names it: a decision for the user (the
  Lead writes it).

Dismissed: none.

QA observation (qa-engineer, not a finding): task 2.3 says the pack, and the agent's run was
the smoke pass; the `qa-end` task then ran the pack (225 of 225 passed).

Process: the phase guard did not count the first verify run (run with a pipe and a second
command in the same call); the verify task was rerun on its own and passed. Minor process
finding, no overrun. Time-box overruns: none (0 of 5 runs).

Watchdog: ran for every unattended stretch (restarted after each notice); notices sent:
Interview, G1; none failed. Reinstalls: none.

## Maker edits to watched paths
None: the `report` task's watched-paths steps list no changed and no new file.

## Decisions for you
1. The eye-condition name in the backlog. Subject: B-164 (this change's backlog item)
   quotes your words, including the name of your eye condition, in `BACKLOG.md` line 33;
   the repository is public. This change already wrote neutral words in its own new text
   (F-06). I recommend 1a because it takes the name off the current files at no risk; the
   old commits keep it, and only a history rewrite (a force push) would remove it there.
   - 1a Neutral words now: B-164's quote reads "[an eye condition]", committed with this
     change.
   - 1b Leave it as it is.
   - 1c Also rewrite the history: an outward-facing force push to the public repository;
     I would ask again before doing it.
   "accept" takes 1a.

## Team cost
Agents: drafter 2 runs $0.34; prompt-auditor 2 runs $0.95; qa-engineer 1 run $0.01. Total
$1.30 over 5 runs. Lead session $3.03 (5,464,001 tokens; first call 46,272 tokens of context).

Agent work per backlog item (`work --change`):
| Item | Agent | Runs | Cost | Tasks | Findings | Files |
|---|---|---|---|---|---|---|
| B-164 | drafter | 2 | 0.34 | - | - | 3 |
| B-164 | prompt-auditor | 2 | 0.95 | - | 5 (5 minor) | 0 |
| B-164 | qa-engineer | 1 | 0.01 | 2.3 | - | 1 |

KPIs of improve-user-interviews:
- Turnaround: 8 min from G1, estimate 5-15: met
- Cost per change: $4.33 (agents $1.30, Lead session $3.03), estimate $5-10: met
- Escaped defects: counted at retros, once found
- QA pack time: 81 s, the median of 1 qa-end pass: met (≤ 150 s)
- QA engineer time: 0.7 min, the longest of 1 run: met (≤ 20 min)
- Lead's share of cost: 70%: not met (≤ 50%). Cause: a team-improvement change; every edit is
  skill and team-record text outside every maker's lane, so only the Lead may make it. B-162
  (split-lead-share-kpi, next in the plan) sets 70% for such changes; this change would meet it.
- Time-box overruns: 0%, 0 of 5 runs: met (≤ 10%)

Estimate against actuals (design: small, $5-10, 5-15 min; comparable: tune-team-skills): size
small (six team files, about 60 lines of text), inside; cost $4.33 against $5-10, outside
(below the range); time 8 min against 5-15, inside.

## Tier changes
None.

Reply "accept", or say what to change.
